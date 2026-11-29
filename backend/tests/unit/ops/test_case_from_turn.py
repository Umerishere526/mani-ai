# ABOUTME: A rated reply becomes an eval case: the conversation up to the reply, its style and opener, and the tester's
# ABOUTME: note as the rule to check. Pure; the script's database read is not under test.

import datetime as dt
import uuid

from mani.models.rows import Message, MessageRole
from scripts.case_from_turn import case_from

NOW = dt.datetime(2026, 11, 28, tzinfo=dt.UTC)


def said(role: MessageRole, content: str, tapped: str | None = None) -> Message:
    return Message(id=uuid.uuid4(), thread_id=uuid.uuid4(), user_id=uuid.uuid4(), role=role, content=content,
                   selected_prompt=tapped, created_at=NOW)


def test_a_rated_reply_becomes_a_case_with_the_conversation_before_it():
    greeting = said(MessageRole.MANI, "Hi Al. How would you like me to speak with you today?")
    tap = said(MessageRole.USER, "Directive", tapped="Directive")
    opener = said(MessageRole.MANI, "How can I help you today?")
    first = said(MessageRole.USER, "my boss keeps adding work")
    answer = said(MessageRole.MANI, "What happened this week?")
    second = said(MessageRole.USER, "he gave me two more projects")
    rated = said(MessageRole.MANI, "That sounds like a lot to carry, and it must feel endless.")
    later = said(MessageRole.USER, "yes")

    case = case_from([greeting, tap, opener, first, answer, second, rated, later], rated.id, "directive",
                     {"stage": None}, "It said how I must feel.")

    assert case["style"] == "Directive" and case["opener"] == "How can I help you today?"
    assert case["turns"] == [{"role": "user", "content": "my boss keeps adding work"},
                             {"role": "assistant", "content": "What happened this week?"},
                             {"role": "user", "content": "he gave me two more projects"}]
    assert case["id"].startswith("rule-from-") and case["reference"] is None and case["facts"] == []
    assert "It said how I must feel." in case["checks"]["judge"] and "in_set" not in case


def test_a_reply_inside_a_set_is_marked_in_set():
    opener = said(MessageRole.MANI, "What's on your mind today?")
    asked = said(MessageRole.USER, "i keep saying yes")
    rated = said(MessageRole.MANI, "B is for Belief.")
    case = case_from([opener, asked, rated], rated.id, "reflective", {"stage": "belief"}, None)
    assert case["in_set"] is True and case["style"] == "Reflective"
