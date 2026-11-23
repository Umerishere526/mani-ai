# ABOUTME: What passes between a turn's think phase and its write pass: the writer's call, what follows a plan, and what
# ABOUTME: the two models said, with the fingerprints the write pass checks against its own before storing anything.

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from mani.llm import client


@dataclass(frozen=True)
class WriterAsk:
    """The writer's call: its messages, built from the settled plan, and its model settings."""

    messages: list[dict[str, str]]
    kwargs: dict[str, Any]


@dataclass(frozen=True)
class Next:
    """What the turn does once the planner answered: the fingerprint of the settled plan the brief was built from,
    whether the plan or that settle judged danger, and the writer's call, or None when code's fixed words go out."""

    fingerprint: str
    danger: bool
    writer: WriterAsk | None


@dataclass(frozen=True)
class Thought:
    """What the think phase hands the write pass: the plan, the writer's text or None, the fingerprints the write pass
    checks against its own, and whether danger was judged."""

    plan: client.Call | None
    text: str | None
    fingerprint: str | None
    turnstate: str | None
    danger: bool
    writer_calls: int
