# ABOUTME: What a turn hands back to the endpoint: the reply, its buttons and the safety and pause state it set.
# ABOUTME: The debug-only fields are None unless AI_DEBUG_MODE is on.

from __future__ import annotations

import datetime as dt
import uuid
from dataclasses import dataclass, field

from mani.llm.schema import SmartPrompt


@dataclass(frozen=True)
class Turn:
    """What the endpoint sends back. The debug-only fields are None unless AI_DEBUG_MODE is on."""

    message_id: uuid.UUID | None
    content: str
    created_at: object
    prompts: list[SmartPrompt] = field(default_factory=list)
    title: str | None = None
    crisis_detected: bool = False
    paused_from: dt.datetime | None = None
    paused_until: dt.datetime | None = None
    was_duplicate: bool = False
    needs_summary: bool = False
    llm_call_id: uuid.UUID | None = None
    understanding: dict | None = None
    trace: dict | None = None
    raw_reply: dict | None = None
