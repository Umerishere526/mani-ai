# ABOUTME: Checks which reply each of a conversation's model calls is shown under.
# ABOUTME: Pure logic, no database.
from __future__ import annotations

import datetime as dt

from mani.db import llm_call_contents


def _at(time: str) -> dt.datetime:
    return dt.datetime.fromisoformat(f"2026-12-03T{time}+00:00")


REPLIES = [("r1", _at("10:00:10")), ("r2", _at("10:01:10"))]


def _call(purpose: str, at: str, message_id: str | None = None) -> dict:
    return {"purpose": purpose, "created_at": _at(at), **({"message_id": message_id} if message_id else {})}


def test_each_call_is_shown_under_the_reply_it_served():
    """Only the answering chat call is linked to its message. A failed attempt and a repair came before the reply
    they served, and a summary is made after the reply it follows."""
    failed, chat, repair = _call("chat", "10:00:02"), _call("chat", "10:00:05", "r1"), _call("reply_check", "10:00:08")
    summary, second = _call("summarize", "10:00:12"), _call("chat", "10:01:05", "r2")

    shown = llm_call_contents.by_reply([failed, chat, repair, summary, second], REPLIES)

    assert shown == {"r1": [failed, chat, repair, summary], "r2": [second]}


def test_a_call_no_reply_followed_is_kept_apart():
    lost = _call("chat", "10:02:00")
    assert llm_call_contents.by_reply([lost], REPLIES) == {llm_call_contents.NO_REPLY: [lost]}
