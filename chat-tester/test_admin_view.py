# ABOUTME: Checks the admin's read-only viewer: an admin reaches no composer, sees every message with its timing,
# ABOUTME: and cannot have their password reset from the page. Fakes the backend; needs no services.

from __future__ import annotations

import base64
import json

import client as mani
import pytest
from admin_view import gap
from streamlit.testing.v1 import AppTest


def _token(app_metadata: dict) -> str:
    def part(data: dict) -> str:
        return base64.urlsafe_b64encode(json.dumps(data).encode()).rstrip(b"=").decode()

    return f"{part({'alg': 'HS256'})}.{part({'sub': 'u', 'app_metadata': app_metadata})}.sig"


ADMIN = mani.Session("admin-id", _token({"admin_role": "admin"}), "refresh")
TESTER = mani.Session("tester-id", _token({}), "refresh")

THREAD = {
    "id": "t1", "user_id": "u1", "user_email": "beta@test.dev", "user_nickname": "Sam",
    "title": "Work stress", "message_count": 3, "crisis_detected": False, "conversation_style": "directive",
    "created_at": "2026-10-26T10:00:00Z", "last_message_at": "2026-10-26T10:05:10Z",
}
OLDER = THREAD | {"id": "t0", "title": "Sleep", "conversation_style": None,
                  "last_message_at": "2026-10-25T09:00:00Z"}
OTHER = THREAD | {"id": "t2", "user_id": "u2", "user_email": "other@test.dev", "user_nickname": None,
                  "title": "Exams", "crisis_detected": True, "last_message_at": "2026-10-26T09:00:00Z"}
MESSAGES = [
    {"role": "mani", "content": "Hi Sam, what's on your mind?", "created_at": "2026-10-26T10:00:00Z"},
    {"role": "user", "content": "My boss again.", "created_at": "2026-10-26T10:02:00Z",
     "selected_prompt": None},
    {"role": "mani", "content": "What happened this time?", "created_at": "2026-10-26T10:02:09Z"},
]


RATINGS = [
    {"user_id": "u2", "user_email": "other@test.dev", "exercise_id": "e2", "exercise_title": "The Night Drive",
     "exercise_type": "Story", "category": "Anxiety", "rating": "down", "reason": "too long",
     "updated_at": "2026-11-14T09:30:00Z"},
    {"user_id": "u1", "user_email": "beta@test.dev", "exercise_id": "e1", "exercise_title": "Bee Breathing",
     "exercise_type": "Breathing", "category": "Anxiety", "rating": "up", "reason": None,
     "updated_at": "2026-11-14T09:00:00Z"},
]


class FakeBackend(mani.ManiClient):
    """Answers the admin endpoints from memory, and fails loudly on anything that would chat."""

    def admin_threads(self, search="", limit=200):
        return {"threads": [THREAD, OTHER, OLDER], "next_cursor": None}

    def admin_transcript(self, thread_id):
        return {"thread": THREAD, "messages": MESSAGES}

    def admin_exercise_feedback(self, search=""):
        self.searched = search
        return [r for r in RATINGS if search.lower() in r["user_email"]]

    def _call(self, method, path, **kwargs):
        raise AssertionError(f"the admin view called {method} {path}")


def _app(session: mani.Session, **state) -> AppTest:
    app = AppTest.from_file("app.py", default_timeout=30)
    app.session_state["client"] = FakeBackend(session=session)
    app.session_state["email"] = "someone@test.dev"
    app.session_state["user_id"] = session.user_id
    for key, value in state.items():
        app.session_state[key] = value
    return app.run()


def test_the_token_decides_who_is_an_admin():
    assert mani.is_admin(ADMIN)
    assert not mani.is_admin(TESTER)


def test_an_admin_gets_the_viewer_with_no_way_to_send_anything():
    app = _app(ADMIN)

    assert not app.exception
    assert not app.chat_input
    assert app.title[0].value == "🧠 Beta conversations"
    assert [e.label for e in app.sidebar.expander] == [
        "Sam · beta@test.dev · 2 conversations", "🚨 other@test.dev · 1 conversation",
    ]
    assert [b.label for b in app.sidebar.button] == [
        "Sign out", "Work stress (Directive)", "Sleep", "🚨 Exams (Directive)",
    ]


def test_an_open_transcript_shows_every_message_with_the_time_since_the_one_before():
    app = _app(ADMIN, admin_thread="t1")

    assert not app.exception
    assert not app.chat_input
    captions = [c.value for c in app.caption]
    assert any(c.endswith("+2m") for c in captions)
    assert any(c.endswith("+9s") for c in captions)
    assert [m.markdown[0].value for m in app.chat_message] == [m["content"] for m in MESSAGES]


@pytest.mark.parametrize(
    ("seconds", "shown"),
    [(9, "+9s"), (120, "+2m"), (3600, "+1h"), (7500, "+2h 5m"), (86400, "+1d"), (100800, "+1d 4h")],
)
def test_the_gap_between_messages_reads_at_a_glance(seconds, shown):
    assert gap(seconds) == shown


def test_an_admin_accounts_password_is_never_reset(monkeypatch):
    monkeypatch.setattr(mani, "_require_keys", lambda: None)
    monkeypatch.setattr(
        mani, "_account_for", lambda email: {"id": "a", "app_metadata": {"admin_role": "admin"}}
    )
    monkeypatch.setattr(mani.requests, "put", lambda *a, **k: pytest.fail("reset an admin's password"))

    with pytest.raises(RuntimeError, match="cannot be reset here"):
        mani.reset_password("admin@test.dev", "newpass1")


def test_an_admin_reviews_who_rated_which_exercise_and_filters_by_email():
    app = _app(ADMIN)
    app.sidebar.radio(key="admin_screen").set_value("Library feedback").run()

    assert not app.exception
    assert app.title[0].value == "📚 Library feedback"
    assert not app.sidebar.expander, "the conversation list gives way to the ratings"
    rows = app.dataframe[0].value
    assert list(rows["Person"]) == ["other@test.dev", "beta@test.dev"]
    assert list(rows["Rating"]) == ["👎", "👍"] and list(rows["Reason"]) == ["too long", ""]

    app.text_input(key="admin_library_search").set_value("beta").run()
    assert app.session_state["client"].searched == "beta"
    assert list(app.dataframe[0].value["Exercise"]) == ["Bee Breathing"]
    assert app.caption[0].value.startswith("1 rating from 1 person")


def test_an_admin_sees_a_testers_rating_of_a_reply_with_the_developer_details(monkeypatch):
    """Ratings are for review, like the trace: a client reading the conversation does not see them."""
    rated = [{**m, "id": f"m{i}"} for i, m in enumerate(MESSAGES)]
    monkeypatch.setattr(FakeBackend, "admin_transcript", lambda self, thread_id: {
        "thread": THREAD, "messages": rated, "feedback": {"m2": {"rating": "down", "reason": "Too vague."}}})
    app = _app(ADMIN, admin_thread="t1")
    assert not any("Too vague." in c.value for c in app.caption)

    app.toggle(key="admin_why").set_value(True).run()

    assert not app.exception
    assert any(c.value == "Tester rating: 👎 · Too vague." for c in app.caption)


def test_an_image_someone_wrote_is_shown_as_text_to_the_admin(monkeypatch):
    """Their words render as Markdown, so an image in a message would load in the admin's browser when it opens."""
    planted = [*MESSAGES[:1], {**MESSAGES[1], "content": "look ![x](https://attacker.test/p.png)"}, *MESSAGES[2:]]
    monkeypatch.setattr(FakeBackend, "admin_transcript", lambda self, thread_id: {
        "thread": THREAD, "messages": planted, "feedback": {}})
    app = _app(ADMIN, admin_thread="t1")
    assert not app.exception
    assert any(m.value == r"look !\[x\](https://attacker.test/p.png)" for m in app.markdown)
