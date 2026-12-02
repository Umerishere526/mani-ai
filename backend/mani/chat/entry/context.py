# ABOUTME: What the entry hands to a style: who and what, and the conversation as it stands, with the one model call
# ABOUTME: the turn may make.

from __future__ import annotations

import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any
from zoneinfo import ZoneInfo

import asyncpg

from mani.auth.jwt import Claims
from mani.db import messages as messages_db
from mani.db import threads
from mani.llm import client
from mani.models.rows import Message
from mani.prompts import cache

# The turn's one model call, with client.complete's signature. chat/runner.py supplies it, so no connection is held
# while the model thinks; it gives back None when no host answered.
Ask = Callable[..., Awaitable[client.Call | None]]


@dataclass(frozen=True)
class Incoming:
    """What the shared entry has read when it hands a message to its conversation's style: who and what, and the
    conversation as it stands. Everything after this, the safety and framework state included, is the style's own."""

    conn: asyncpg.Connection
    claims: Claims
    ctx: threads.TurnContext
    content: str
    client_message_id: uuid.UUID | str | None
    config: cache.Config
    settings: Any
    ask: Ask
    answer_failure: bool
    history: list[Message]
    window: messages_db.History
    # Their time zone as their app sent it with the message (mani/clock.py), or None.
    zone: ZoneInfo | None = None
    # The read, before the model is called: the only pass that checks the paid-reply limits.
    reading: bool = True
