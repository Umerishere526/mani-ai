# ABOUTME: What this style's turn carries once it has read the conversation: the state its guarantees read, and the
# ABOUTME: transcript as the model reads it.

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any
from zoneinfo import ZoneInfo

import asyncpg

from mani.auth.jwt import Claims
from mani.chat.entry.context import Ask
from mani.chat.safety.pause import ReturnCheck
from mani.chat.safety.worry import Standing
from mani.chat.styles.supportive.style import Style
from mani.db import messages as messages_db
from mani.db import threads
from mani.models.rows import Message, MessageRole, TechniqueState
from mani.prompts import cache


@dataclass(frozen=True)
class TurnInput:
    """Everything a style's turn has worked out before the model is asked and the reply is written: the conversation
    as it stands, and the safety and framework state its guarantees read."""

    conn: asyncpg.Connection
    claims: Claims
    ctx: threads.TurnContext
    content: str
    client_message_id: uuid.UUID | str | None
    config: cache.Config
    settings: Any
    ask: Ask
    answer_failure: bool
    style: Style
    history: list[Message]
    window: messages_db.History
    record: dict
    running: TechniqueState | None
    open_offer: TechniqueState | None
    tapped: Any
    tap: Any
    check: ReturnCheck | None
    answering: str | None
    stood: Standing
    holding: bool
    # `holding`, except while the question after a framework's last stage waits, whose answer may close the set.
    held: bool
    wants_title: bool
    person_messages: int
    end_check_asked: bool
    # Their time zone as their app sent it, or None: the facts then give the date in UTC.
    zone: ZoneInfo | None = None


def person_messages(history: list[Message]) -> int:
    """How many messages the person has sent in this conversation, this one included. The tap that chose the style
    answers the greeting's style buttons and is not one of theirs."""
    count, styles_shown = 1, False
    for message in history:
        if message.role is MessageRole.MANI:
            styles_shown = any(option.get("style") for option in message.prompt_options or [])
        elif not styles_shown:
            count += 1
    return count


# How many of their latest typed messages the facts give the length of.
WORDS_SHOWN = 3


def typed_words(history: list[Message], content: str, tapped) -> list[int]:
    """How many words each of their latest typed messages had, oldest first, this one included unless it is a tap. A
    tap on a button (the style they chose included) is not something they wrote, so it is left out."""
    typed = [m.content for m in history if m.role is MessageRole.USER and m.selected_prompt is None]
    if tapped is None:
        typed.append(content)
    return [len(text.split()) for text in typed[-WORDS_SHOWN:]]


def summary_due(ctx, window) -> bool:
    """Messages have left the window that the summary does not cover yet."""
    return window.dropped > (ctx.summary.summarized_message_count if ctx.summary else 0)


def conversation(history: list[Message]) -> list[dict[str, str]]:
    return [{"role": "user" if m.role is MessageRole.USER else "assistant", "content": m.content} for m in history]
