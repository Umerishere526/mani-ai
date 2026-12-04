# ABOUTME: Checks the safety pop-up: where a pause is read from, the client's headings and buttons, which number leads,
# ABOUTME: help shown without a pause, and that the chat page cannot be written in while paused. Fake backend; no services.

from __future__ import annotations

import base64
import pathlib
from datetime import datetime, timedelta, timezone

import pytest
from streamlit.testing.v1 import AppTest

import client as mani
import crisis_pause

NOW = datetime(2026, 11, 13, 12, 0, tzinfo=timezone.utc)
# As GET /v1/crisis/resources lists them.
EMERGENCY = {"country": "US", "kind": "emergency", "name": "Emergency services", "phone": "911", "sms": None,
             "url": None, "hours": None, "description": "For immediate danger to you or someone else."}
LIFELINE = {"country": "US", "kind": "support", "name": "988 Suicide & Crisis Lifeline", "phone": "988", "sms": "988",
            "url": "https://988lifeline.org", "hours": "24/7", "description": "Call, text or chat."}
TEXT_LINE = {"country": "US", "kind": "support", "name": "Crisis Text Line", "phone": None, "sms": "741741",
             "url": None, "hours": "24/7", "description": "Text HOME."}
DIRECTORY = {"country": "US", "kind": "directory", "name": "Find a helpline in your country", "phone": None,
             "sms": None, "url": "https://findahelpline.com", "hours": None, "description": "175+ countries."}
RESOURCES = [EMERGENCY, LIFELINE, TEXT_LINE, DIRECTORY]


def test_a_pause_is_read_from_a_turn_a_profile_and_an_error():
    began, ends = "2026-11-13T12:00:00+00:00", "2026-11-13T12:15:00+00:00"
    expected = crisis_pause.Pause(NOW, NOW + timedelta(minutes=15))
    assert crisis_pause.pause_in({"content": "hi", "paused_from": began, "paused_until": ends}) == expected
    assert crisis_pause.pause_in({"nickname": "L", "chat_paused_from": began, "chat_paused_until": ends}) == expected
    refusal = {"error": {"code": "chat_paused", "details": {"paused_from": began, "paused_until": ends}}}
    assert crisis_pause.pause_in(refusal) == expected
    assert crisis_pause.pause_in({"paused_from": None, "paused_until": None}) is None
    assert crisis_pause.pause_in({"chat_paused_from": None, "chat_paused_until": None}) is None
    assert crisis_pause.pause_in({"error": {"code": "validation"}}) is None
    assert crisis_pause.pause_in({}) is None
    led = crisis_pause.pause_in({"paused_from": began, "paused_until": ends, "safety_lead": "911"})
    assert led == crisis_pause.Pause(NOW, NOW + timedelta(minutes=15), lead="911")
    led = crisis_pause.Pause(NOW, NOW + timedelta(minutes=15), lead="911")
    assert crisis_pause.pause_in({"chat_paused_from": began, "chat_paused_until": ends, "chat_paused_lead": "911"}) == led
    refused = {"error": {"code": "chat_paused", "details": {"paused_from": began, "paused_until": ends, "safety_lead": "911"}}}
    assert crisis_pause.pause_in(refused) == led, "the profile and a refused send say which number leads too"


def test_the_pop_up_says_how_long_the_pause_itself_runs():
    """muhammad, 2026-11-16: the drawing says 24 hours and the pause is 15 minutes, so the words follow the pause."""
    assert crisis_pause.length(crisis_pause.Pause(NOW, NOW + timedelta(seconds=30))) == "30 seconds"
    assert crisis_pause.length(crisis_pause.Pause(NOW, NOW + timedelta(minutes=15))) == "15 minutes"
    assert crisis_pause.length(crisis_pause.Pause(NOW, NOW + timedelta(hours=24))) == "24 hours"
    assert crisis_pause.length(crisis_pause.Pause(NOW, NOW + timedelta(hours=1))) == "1 hour"
    assert crisis_pause.length(crisis_pause.Pause(NOW, NOW + timedelta(minutes=1))) == "1 minute"
    assert crisis_pause.length(crisis_pause.Pause(NOW, NOW + timedelta(minutes=90))) == "90 minutes"


def test_the_help_is_picked_by_kind_and_a_missing_kind_is_none():
    found = crisis_pause.pick(RESOURCES)
    assert (found.call, found.emergency) == (LIFELINE, EMERGENCY)

    # A support line with no phone number is not a line to call.
    assert crisis_pause.pick([TEXT_LINE]) == crisis_pause.Help(call=None, emergency=None)
    assert crisis_pause.pick([]) == crisis_pause.Help(call=None, emergency=None)


def test_the_pop_up_leads_with_911_for_an_emergency_and_with_988_otherwise():
    """The client's V2 safety protocol, Part Two 10 and 11: emergency assistance leads for physical or medical
    danger, crisis support for suicide-related distress, and the time left comes after the help."""
    found = crisis_pause.pick(RESOURCES)
    emergency = crisis_pause.words(crisis_pause.Pause(NOW, NOW + timedelta(seconds=30), lead="911"), found)
    assert emergency.index("911") < emergency.index("988") < emergency.index("chat is paused for 30 seconds")
    support = crisis_pause.words(crisis_pause.Pause(NOW, NOW + timedelta(seconds=30), lead="988"), found)
    assert support.index("988") < support.index("911")
    assert crisis_pause.help_line(found, "911") == EMERGENCY and crisis_pause.help_line(found, "988") == LIFELINE
    assert crisis_pause.help_line(found, None) == LIFELINE


def test_the_headings_and_buttons_are_the_clients_words():
    """V2, Part Two 11."""
    assert crisis_pause.RESTRICTED == "Chat is temporarily unavailable."
    assert crisis_pause.SUPPORT_AVAILABLE == "Support is available right now."
    assert (crisis_pause.GET_HELP, crisis_pause.GO_TO_LIBRARY) == ("Get help now", "Go to Library")


class PausedBackend(mani.ManiClient):
    """Answers the routes the page opens with; the profile says the chat is paused for 30 seconds from now,
    and the one conversation is T, with a message Mani sent."""

    def __init__(self, resources: list[dict] = RESOURCES) -> None:
        token = "h." + base64.urlsafe_b64encode(b'{"role":"authenticated"}').decode().rstrip("=") + ".s"
        super().__init__(session=mani.Session("00000000-0000-0000-0000-000000000001", token, "refresh"))
        now = datetime.now(timezone.utc)
        self.began, self.until = now.isoformat(), (now + timedelta(seconds=30)).isoformat()
        self.resources = resources
        self.calls: list[tuple] = []

    def _call(self, method, path, **kwargs):
        self.calls.append((method, path))
        if path == "/v1/profile":
            return {"nickname": None, "chat_paused_from": self.began, "chat_paused_until": self.until}
        if path == "/v1/crisis/resources":
            return self.resources
        if path == "/v1/threads":
            return {"threads": []}
        if path == "/v1/threads/current":
            return {"thread": {"id": "T", "title": None, "message_count": 3, "crisis_detected": True,
                               "conversation_style": "supportive"},
                    "messages": [{"id": "g", "role": "mani", "content": "I hear you", "prompts": [{"label": "Tap me"}]}]}
        if path == "/v1/threads/T/messages" and method == "GET":
            return {"messages": [{"id": "g", "role": "mani", "content": "I hear you", "prompts": [{"label": "Tap me"}]}],
                    "next_cursor": None}
        if path in ("/v1/exercises", "/v1/exercises/topics"):
            return []
        raise AssertionError(f"unexpected {method} {path}")


class OpenThreadBackend(PausedBackend):
    """Not paused, with conversation T open; sending a message in it returns `answer`, or raises it."""

    def __init__(self, answer: dict | Exception) -> None:
        super().__init__()
        self.began = self.until = None
        self.answer = answer

    def _call(self, method, path, **kwargs):
        thread = {"id": "T", "title": None, "message_count": 3, "crisis_detected": False,
                  "conversation_style": "supportive"}
        if path == "/v1/threads/current":
            return {"thread": thread, "messages": []}
        if (method, path) == ("POST", "/v1/threads/T/messages"):
            if isinstance(self.answer, Exception):
                raise self.answer
            return self.answer
        return super()._call(method, path, **kwargs)


@pytest.fixture(autouse=True)
def no_database(monkeypatch):
    monkeypatch.setattr(mani, "DATABASE_URL", "")


def _open(backend: PausedBackend) -> AppTest:
    app = AppTest.from_file(str(pathlib.Path(__file__).with_name("app.py")), default_timeout=20)
    app.session_state["email"], app.session_state["client"] = "a@b.c", backend
    app.session_state["user_id"] = backend.session.user_id
    app.run()
    assert not app.exception
    return app


def _shown(app: AppTest) -> str:
    return " ".join(m.value for m in app.markdown)


def test_a_paused_chat_shows_only_the_clients_pop_up_and_the_library_still_opens():
    """Where to get help comes first and the pause's own length after it, with no ticking countdown; no list of
    situations and no "while you reach out" (her safety test, points 35 to 47)."""
    backend = PausedBackend()
    app = _open(backend)

    shown = _shown(app)
    assert "Blocker" not in shown and "Chat resumes in" not in shown
    assert "For your safety, chat is paused for 30 seconds." in shown
    assert "You can still access our Library resources." in shown
    assert ('If you are thinking about suicide or you need immediate support call or text <a href="tel:988">988</a> '
            "to connect with a trained crisis counselor") in shown
    assert 'If you are in immediate danger, call <a href="tel:911">911</a>.' in shown
    assert "741741" not in shown and "while you reach out" not in shown and "everyone is safe" not in shown
    assert [b.label for b in app.button if b.label == "Go to Library"] == ["Go to Library"]
    assert not app.chat_input[0].disabled, "MANI reads what they send during a pause"
    assert [b for b in app.sidebar.button if "New conversation" in b.label][0].disabled
    assert ("GET", "/v1/threads/opening") not in backend.calls

    next(b for b in app.button if b.label == "Go to Library").click().run()
    assert not app.exception
    assert app.title[0].value == "📚 Library"


def test_closing_the_pop_up_leaves_the_conversation_to_read_with_the_help_lines_and_the_message_box_open():
    """The cross closes the pop-up (what its on_dismiss records); the conversation shows with where to get help, no
    suggested reply and no edit, and they can still write: MANI reads it for their safety (Lolly, 2026-12-04)."""
    app = _open(PausedBackend())
    app.session_state["pause_dismissed"] = crisis_pause.dismissal(app.session_state["pause"])
    app.run()
    assert not app.exception

    shown = _shown(app)
    assert "I hear you" in shown and "Chat is paused. You can read your conversation until it resumes." in "".join(
        i.value for i in app.info)
    assert "chat is paused for" not in shown, "the pop-up is closed"
    assert 'tel:988' in shown and 'tel:911' in shown, "the help lines stay above the conversation"
    assert not app.chat_input[0].disabled, "MANI reads what they send during a pause"
    assert not [b for b in app.button if b.label == "Tap me"], "a suggested reply would send a message"
    assert not [b for b in app.button if b.key == "edit_last"]


def test_the_pop_up_names_988_and_911_even_when_the_help_numbers_cannot_be_read():
    """muhammad, 2026-11-24: a crisis pop-up with no number to call is worse than a stale one."""

    class NoResources(PausedBackend):
        def _call(self, method, path, **kwargs):
            if path == "/v1/crisis/resources":
                raise mani.ApiError(503, {"error": {"code": "unavailable", "message": "down"}})
            return super()._call(method, path, **kwargs)

    shown = _shown(_open(NoResources()))
    assert 'tel:988' in shown and 'tel:911' in shown


def test_the_chat_opens_once_the_pause_has_run_out():
    backend = OpenThreadBackend({})
    backend.began, backend.until = NOW.isoformat(), (datetime.now(timezone.utc) + timedelta(minutes=5)).isoformat()
    app = _open(backend)
    assert not app.chat_input[0].disabled, "MANI reads what they send during a pause"

    # What the countdown's rerun at 0:00 finds: the stored pause has run out and the backend no longer has one.
    backend.began = backend.until = None
    app.session_state["pause"] = crisis_pause.Pause(NOW, datetime.now(timezone.utc) - timedelta(seconds=1))
    app.run()

    assert not app.exception
    assert not app.chat_input[0].disabled
    assert "chat is paused" not in _shown(app)


def test_a_turn_that_pauses_the_chat_shows_the_pop_up_on_the_next_run():
    now = datetime.now(timezone.utc)
    turn = {"id": "m", "content": "I'm pausing our chat.", "prompts": [], "trace": None, "title": None,
            "crisis_detected": True, "paused_from": now.isoformat(),
            "paused_until": (now + timedelta(minutes=10)).isoformat(), "follow_up_pending": False}
    app = _open(OpenThreadBackend(turn))
    app.chat_input[0].set_value("I don't want help").run()

    assert not app.exception
    assert not app.chat_input[0].disabled, "MANI reads what they send during a pause"
    assert "For your safety, chat is paused for 10 minutes." in _shown(app)


def test_a_reply_that_shows_help_without_a_pause_opens_the_support_pop_up_and_leaves_the_chat_open():
    """V2, Part Two 10: danger that does not restrict still shows the resources, and the pop-up says so truthfully."""
    turn = {"id": "m", "content": "I'm glad you told me. You can call or text 988 for support right now.",
            "prompts": [], "trace": None, "title": None, "crisis_detected": False, "paused_from": None,
            "paused_until": None, "safety_screen": "support", "safety_lead": "988", "follow_up_pending": False}
    app = _open(OpenThreadBackend(turn))
    app.chat_input[0].set_value("i keep thinking about ending it").run()

    assert not app.exception
    shown = _shown(app)
    assert 'tel:988' in shown and "chat is paused" not in shown
    assert not app.chat_input[0].disabled
    assert [b.label for b in app.button if b.label == "Go to Library"] == ["Go to Library"]


def test_a_reply_during_a_pause_that_leads_with_911_shows_the_pop_up_again_even_after_it_was_closed():
    """Lolly, 2026-12-04: a new emergency told during a restriction displays the corresponding emergency pop-up."""
    now = datetime.now(timezone.utc)
    turn = {"id": "m", "content": "What you have described requires immediate medical attention.", "prompts": [],
            "trace": None, "title": None, "crisis_detected": True, "paused_from": now.isoformat(),
            "paused_until": (now + timedelta(seconds=30)).isoformat(), "safety_screen": "restricted",
            "safety_lead": "911", "follow_up_pending": False}
    backend = OpenThreadBackend(turn)
    backend.began, backend.until = turn["paused_from"], turn["paused_until"]
    app = _open(backend)
    app.session_state["pause_dismissed"] = crisis_pause.dismissal(app.session_state["pause"])
    app.run()
    assert "chat is paused for" not in _shown(app), "closed"
    app.chat_input[0].set_value("i took the pills").run()
    assert not app.exception
    shown = _shown(app)
    assert "chat is paused for" in shown and shown.index("911") < shown.index("988"), "open again, 911 first"


def test_a_send_refused_because_the_chat_is_paused_shows_the_pop_up_and_queues_no_error():
    now = datetime.now(timezone.utc)
    details = {"paused_from": now.isoformat(), "paused_until": (now + timedelta(minutes=20)).isoformat()}
    refusal = mani.ApiError(423, {"error": {"code": "chat_paused", "category": "chat_paused",
                                            "message": "paused", "details": details}})
    app = _open(OpenThreadBackend(refusal))
    app.chat_input[0].set_value("hello").run()

    assert not app.exception
    assert not app.chat_input[0].disabled, "MANI reads what they send during a pause"
    assert "For your safety, chat is paused for 20 minutes." in _shown(app)
    assert "send_error" not in app.session_state
    assert "notice" not in app.session_state
    assert app.session_state.composer_draft == "hello"
