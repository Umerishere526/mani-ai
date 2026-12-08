# ABOUTME: The judge: one short model call before the reply is written that decides whether the person asks outright
# ABOUTME: for practical help and whether the framework may be offered now, so the reply is written under the right rules.

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from mani.chat import facts, phase
from mani.chat.reply import Signals, TurnReply
from mani.config import Settings
from mani.db import llm_calls
from mani.llm import client
from mani.models.rows import TechniqueState
from mani.prompts import cache, composer

PROMPT = "judge"
# The phases whose replies depend on what the judge decides: later ones neither offer the framework nor wait for an
# ask before giving practical help.
JUDGED_PHASES = (phase.UNDERSTAND, phase.OFFER, phase.EXPLAIN, phase.ABCDE)
MAX_TOKENS = 600


def _said_of(signal: str) -> str:
    """What the reply's own signal of that name means, so the judge and the writer are told one definition."""
    return Signals.model_fields[signal].description


class Verdict(BaseModel):
    """What the judge decided about this message, each judged afresh from the whole conversation."""

    why: str = Field(default="", description="What in their own words decides it, in 25 words or fewer.")
    asks_for_help: bool = Field(default=False, description=_said_of("asks_for_help"))
    framework_barred: bool = Field(default=False, description=_said_of("framework_barred"))
    framework_unfit: bool = Field(default=False, description=_said_of("framework_unfit"))

    @property
    def no_offer(self) -> bool:
        """The framework is not to be offered in this reply."""
        return self.framework_barred or self.framework_unfit


def wanted(settings: Settings, config: cache.Config, ask: Any, *, now: str, tapped: bool) -> bool:
    """Whether this turn asks the judge first: the switch is on, its prompt is seeded, the turn can ask it, the phase
    is one it decides for, and they wrote their message (a button they tapped says what they chose)."""
    return (settings.judge_enabled and config.prompt(PROMPT) is not None and hasattr(ask, "judge")
            and now in JUDGED_PHASES and not tapped)


def messages(config: cache.Config, conversation: list[dict[str, str]], content: str, *, now: str,
             running: TechniqueState | None, offered: bool) -> list[dict[str, str]]:
    """What the judge reads: its instructions with when the framework fits and when it is never offered, the
    conversation, their latest message, and where the conversation stands."""
    system = f"{config.require(PROMPT).content}\n\n{facts.framework_guide(config.registry, stages=False)}"
    stands = [f"The conversation is in its {now} phase."]
    if running is not None:
        stands.append(f"The framework is running, on its `{running.phase}` stage.")
    if offered:
        stands.append("MANI's last reply offered the framework, and they have not started it.")
    return [{"role": "system", "content": system}, *conversation, {"role": "user", "content": content},
            {"role": "system", "content": "Where the conversation stands:\n" + "\n".join(f"- {s}" for s in stands)}]


def call_settings(config: cache.Config, *, user_id, thread_id) -> dict[str, Any]:
    """The model, effort and hosts the judge runs on, from its prompt row."""
    model, parameters, routing = composer.model_settings(config, PROMPT)
    return {"model": model, "purpose": llm_calls.Purpose.JUDGE,
            "temperature": parameters.get("temperature", client.DEFAULT_TEMPERATURE), "max_tokens": MAX_TOKENS,
            "reasoning_effort": parameters.get("reasoning_effort"), "routing": routing, "user_id": user_id,
            "thread_id": thread_id}


def ruled(reply: TurnReply, verdict: Verdict, *, in_stage: bool) -> TurnReply:
    """The reply with the judge's decisions in place of its own: whether they asked for help, and whether the
    framework may be offered. The judge's bar holds for this reply only, so it is never kept on the record. Help asked
    for inside a stage (`in_stage`) ends the framework in this reply."""
    signals = reply.signals.model_copy(update={
        "asks_for_help": verdict.asks_for_help, "framework_barred": False, "framework_unfit": verdict.no_offer})
    ended = {"action": "finish", "stage": None} if verdict.asks_for_help and in_stage else {}
    return reply.model_copy(update={"signals": signals, **ended})
