# ABOUTME: Reads the reply a turn's model call gave against Mani's own rules before it is sent, and has it written again
# ABOUTME: once, told what to fix, when it clearly breaks one. Any failure or delay sends the reply as it was.

from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import replace
from typing import Any

from pydantic import BaseModel, Field

from mani.config import Settings
from mani.db import llm_calls
from mani.llm import client
from mani.prompts import cache

logger = logging.getLogger(__name__)

PROMPT = "mani_judge"
# A turn this close to its budget sends the reply it has: a rewrite could not finish in time.
MIN_SECONDS_TO_REWRITE = 15.0


class Verdict(BaseModel):
    passes: bool = Field(description="True when the reply breaks none of the rules in the checklist.")
    problems: list[str] = Field(default_factory=list, description=(
        "Empty when it passes. Otherwise at most three, most serious first: the rule broken in a few words, then what "
        "to do instead."))


def as_read(reply: BaseModel) -> str:
    """The reply as the person reads it: its text, then its one question on a line of its own."""
    ask = getattr(getattr(reply, "question", None), "ask", "") or ""
    return f"{reply.text}\n\n{ask}" if ask else reply.text


def draft_of(reply: BaseModel) -> str:
    """The draft the judge reads: the reply as read, and the plan and notes behind it."""
    fields = {key: getattr(reply, key) for key in ("action", "stage", "point", "notes", "where") if getattr(reply, key, None)}
    if (question := getattr(reply, "question", None)) is not None:
        fields["question"] = question.model_dump(exclude={"ask"})
    if (safety := getattr(reply, "safety", None)) is not None:
        fields["safety"] = safety.model_dump(exclude_none=True)
    return f"The draft reply, as the person will read it:\n\n{as_read(reply)}\n\nThe fields it filled in:\n{fields}"


def judge_messages(instructions: str, request_messages: list[dict[str, str]], reply: BaseModel) -> list[dict[str, str]]:
    """What the judge reads: exactly what Mani was sent (its rules, the conversation, their message and the facts), so
    Mani's rules have one home and the same prefix is served from the cache, then the checklist and the draft."""
    return [*request_messages, {"role": "user", "content": f"{instructions}\n\n{draft_of(reply)}"}]


def rewrite_messages(request_messages: list[dict[str, str]], reply: BaseModel, problems: list[str]) -> list[dict[str, str]]:
    """The turn's own messages, then what the reviewer found in the draft, for the same reply written again."""
    found = "\n".join(f"- {problem}" for problem in problems)
    return [*request_messages, {"role": "system", "content": (
        "A reviewer read your reply before it was sent and found a break of your rules.\n\n"
        f"Your reply was:\n{as_read(reply)}\n\nWhat to fix:\n{found}\n\n"
        "Write the reply again, filling in every field as before. Keep what was right and change only what fixes this. "
        "Never mention the reviewer.")}]


async def review(request, call: client.Call, *, config: cache.Config, settings: Settings,
                 began: float) -> client.Call:
    """The reply the person is sent: `call` when the judge passes it, finds nothing to say or cannot answer in time,
    and one written again with the judge's findings when it clearly breaks a rule. `request` is what the turn asked;
    `began` is when the turn's model call started, on the monotonic clock. The rewrite is not judged again."""
    row = config.prompt(PROMPT)
    if row is None or not settings.judge_enabled:
        return call
    left = settings.judge_turn_budget_seconds - (time.monotonic() - began)
    if left < settings.judge_deadline_seconds + MIN_SECONDS_TO_REWRITE:
        return replace(call, judged={"skipped": "late"})
    try:
        verdict = await _judge(row, request, call, settings)
    except Exception:  # a judge that fails or runs out of time must never cost the person their reply
        logger.warning("the judge could not read a reply; it is sent as it was", exc_info=True)
        return replace(call, judged={"skipped": "failed"})
    if verdict.passes or not verdict.problems:
        return replace(call, judged={"passed": True})
    left = settings.judge_turn_budget_seconds - (time.monotonic() - began)
    if left < MIN_SECONDS_TO_REWRITE:
        return replace(call, judged={"passed": False, "rewritten": False, "problems": verdict.problems})
    try:
        again = await client.complete(
            rewrite_messages(request.messages, call.value, verdict.problems), request.schema,
            **{**request.kwargs, "settings": settings.model_copy(update={
                "chat_deadline_seconds": left, "chat_budget_seconds": left})})
    except Exception:  # the draft is still a reply the person can be sent
        logger.warning("the rewrite after the judge failed; the first reply is sent", exc_info=True)
        return replace(call, judged={"passed": False, "rewritten": False, "problems": verdict.problems})
    return replace(again, judged={"passed": False, "rewritten": True, "problems": verdict.problems})


async def _judge(row, request, call: client.Call, settings: Settings) -> Verdict:
    parameters: dict[str, Any] = row.model_parameters
    asked = await asyncio.wait_for(client.complete(
        judge_messages(row.content, request.messages, call.value), Verdict,
        model=row.model_id or settings.default_chat_model, purpose=llm_calls.Purpose.JUDGE,
        temperature=parameters.get("temperature", 0),
        max_tokens=parameters.get("maxTokens", client.DEFAULT_MAX_TOKENS),
        reasoning_effort=parameters.get("reasoning_effort"), routing=row.routing,
        user_id=request.kwargs.get("user_id"), thread_id=request.kwargs.get("thread_id")), settings.judge_deadline_seconds)
    return asked.value
