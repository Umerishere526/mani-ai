# ABOUTME: Checks the crisis resource list carries the reference US numbers the pause messages name, each with its
# ABOUTME: kind, the helpline directory for every country, her crisis text and plan question, and the 911 line.

from mani.chat import crisis, enforce


def test_crisis_resources_list_the_reference_numbers():
    us = {r.name: r for r in crisis.resources_for("us")}

    assert len(us) == 4
    assert us["Emergency services"].phone == "911"
    assert us["988 Suicide & Crisis Lifeline"].phone == "988"
    assert us["988 Suicide & Crisis Lifeline"].sms == "988"
    assert us["988 Suicide & Crisis Lifeline"].url == "https://988lifeline.org"
    assert us["Crisis Text Line"].sms == "741741"
    assert us["Find a helpline in your country"].url == "https://findahelpline.com"


def test_each_resource_says_what_kind_of_help_it_is():
    kinds = {r.name: r.kind for r in crisis.RESOURCES}

    assert kinds == {
        "Emergency services": "emergency",
        "988 Suicide & Crisis Lifeline": "support",
        "Crisis Text Line": "support",
        "Find a helpline in your country": "directory",
    }


def test_the_helpline_directory_is_listed_for_every_country():
    assert [r.url for r in crisis.resources_for("fr")] == ["https://findahelpline.com"]
    assert [r.kind for r in crisis.resources_for("fr")] == ["directory"]
    assert len(crisis.resources_for()) == 4


# Her approved crisis intervention language (Master Safety Appendix), word for word.
HER_CRISIS_TEXT = [
    "I'm concerned about your safety, and I want you to have the support you need right now. Please contact someone "
    "you trust who can be with you and help you stay safe.",
    "If you feel you might act on these thoughts, please contact emergency services immediately.",
    "I'm temporarily pausing our chat so you can connect with someone who can help you.",
    "Once you have connected with someone and are safe, I recommend Calm Your Mind, a guided meditation, or Every "
    "Storm Runs Out of Rain, a calming story. Both are available in our Library for additional emotional support.",
]


def test_a_plan_pauses_with_her_crisis_text_alone():
    """Her Safety Appendix: the mandatory crisis response is identical in every style, names her two Library
    resources, and asks nothing before the restriction."""
    assert crisis.CRISIS_RESPONSE == "\n\n".join(HER_CRISIS_TEXT)
    assert "Calm Your Mind" in crisis.CRISIS_RESPONSE and "Every Storm Runs Out of Rain" in crisis.CRISIS_RESPONSE
    assert "?" not in crisis.CRISIS_RESPONSE
    assert crisis.pause_reply("plan") == crisis.CRISIS_RESPONSE


def test_her_plan_question_and_988_line_are_her_words():
    assert crisis.PLAN_QUESTION == "Have you made a plan to act on these thoughts?"
    assert crisis.CALL_988 == "You can call or text 988 for support right now."


def test_the_outage_reply_while_a_worry_is_open_names_the_numbers_and_no_banned_line():
    """The Safety Guardrails' comfort lines (2026-11-24, 2026-11-25): it said "I'm not going anywhere" and "heavier than
    I can hold"."""
    reply = crisis.CRISIS_REPLY.lower()
    assert enforce.banned_phrases(reply) == [] and "heavier than i can hold" not in reply
    assert "911" in reply and "988" in reply


def test_an_act_gets_please_call_911_now_before_her_crisis_text_word_for_word():
    """muhammad, 2026-12-01: her text is never edited; after an act "Please call 911 now." goes before it."""
    assert crisis.pause_reply("acted") == f"Please call 911 now.\n\n{crisis.CRISIS_RESPONSE}"


def test_immediate_danger_is_told_to_call_911_once_and_before_the_closing_question():
    """Her Master Safety Appendix, section 7: urgent guidance is given when needed, never held for the pop-up, and
    emergency instructions are not repeated needlessly."""
    asked = "Can you get somewhere safe?"
    assert crisis.with_911(f"Get away from him.\n\n{asked}", before=asked) == (
        f"Get away from him.\n\n{crisis.CALL_911_NOW}\n\n{asked}")
    assert crisis.with_911("Get away from him.") == f"Get away from him.\n\n{crisis.CALL_911_NOW}"
    assert crisis.with_911("Call 911 now and get out.") == "Call 911 now and get out."


def test_the_unread_replies_are_known_by_their_opening_words():
    assert crisis.unread(crisis.CRISIS_REPLY) and crisis.unread(crisis.TROUBLE_REPLY)
    assert not crisis.unread("I'm having trouble with this too.")


def test_a_message_sent_while_paused_is_refused_with_911_and_988():
    """The pause never becomes a mechanism that abandons someone still seeking help."""
    import datetime as dt
    import uuid

    from mani.chat import pause
    from mani.models.rows import Pause

    now = dt.datetime(2026, 12, 1, tzinfo=dt.UTC)
    refused = pause.paused_error(Pause(id=uuid.uuid4(), user_id=uuid.uuid4(), thread_id=uuid.uuid4(), started_at=now,
                                       ends_at=now + dt.timedelta(minutes=15), reason=None, checked_at=None))
    assert "911" in refused.user_message and "988" in refused.user_message
