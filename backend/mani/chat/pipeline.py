# ABOUTME: A chat turn's model calls: the person's style writer drafts, the overseer reviews the draft, and a draft sent
# ABOUTME: back, or holding a stock line, is redrafted once; on a turn about safety the overseer's own text goes out.

from __future__ import annotations

import logging
import time
from collections.abc import Callable
from dataclasses import dataclass

from mani.chat import check, crisis
from mani.chat.reply import Draft, Review, Safety, TurnReply
from mani.config import Settings, get_settings
from mani.db import llm_calls
from mani.errors import ServiceError
from mani.llm import client

logger = logging.getLogger(__name__)

# The chat budget (settings.chat_budget_seconds) split so the overseer is never starved: the writer's draft has its own
# share, retry included, the overseer at least its minimum, and a redraft runs only when its minimum is left.
WRITER_BUDGET_SECONDS = 30.0
OVERSEER_MIN_SECONDS = 25.0
REDRAFT_MIN_SECONDS = 15.0
# How the system line that carries the overseer's note to the writer begins.
NOTE_HEADING = "Note from review"


@dataclass(frozen=True)
class Requests:
    """What the turn asks of each agent. The settings are client.complete's arguments other than the messages, the
    schema, the purpose and the budget; `safety_subject` says from the review's safety whether this turn is about it;
    `earlier` is Mani's earlier replies, oldest first."""

    writer: list[dict]
    overseer: list[dict]
    writer_settings: dict
    overseer_settings: dict
    safety_subject: Callable[[Safety], bool]
    earlier: tuple[str, ...] = ()


@dataclass(frozen=True)
class Outcome:
    """The calls a turn made, and the reply they compose."""

    draft: client.Call[Draft]
    review: client.Call[Review]
    redraft: client.Call[Draft] | None
    safety_subject: bool
    forced: str | None = None

    @property
    def final_call(self) -> client.Call:
        """The call whose text goes out: the review's on a turn about safety, else the redraft's or the draft's."""
        if self.safety_subject:
            return self.review
        return self.redraft or self.draft

    def reply(self) -> TurnReply:
        """The final draft's text and move, with the review's safety, rejected readings and line on how to reach help.
        On a turn about safety the text is the overseer's, or the crisis reply when it wrote none, and the draft's
        move, buttons and help line are dropped with its text: what the turn does then is code's (decide.py)."""
        final = (self.redraft or self.draft).value
        review = self.review.value
        composed = {**final.model_dump(), "safety": review.safety, "rejected": review.rejected,
                    "safety_line": review.safety_line, "reading": review.reading}
        if self.safety_subject:
            composed |= {"text": (review.safety_text or "").strip() or crisis.CRISIS_REPLY, "options": [],
                         "safety_line": None, "action": "none", "framework": None, "stage": None}
        return TurnReply.model_validate(composed)

    def trace(self, debug: bool) -> dict:
        """The overseer's checks and verdict, whether the reply was redrafted, whether safety was the subject, and each
        call's latency, and whether code found a stock line in the draft; in debug mode also the note, the line and
        the first draft's text when it was redrafted."""
        review = self.review.value
        latency = {"writer": self.draft.latency_ms, "overseer": self.review.latency_ms}
        if self.redraft is not None:
            latency["redraft"] = self.redraft.latency_ms
        traced = {"overseer": {**review.checks.model_dump(), "verdict": review.verdict},
                  "redrafted": self.redraft is not None, "safety_subject": self.safety_subject, "latency_ms": latency}
        if self.forced is not None:
            traced["forced_by_code"] = self.forced if debug else True
        if debug:
            traced["note"] = review.note
            if self.redraft is not None:
                traced["first_draft"] = self.draft.value.text
        return traced


def draft_message(draft: Draft) -> dict:
    """The draft as the overseer reads it: its text and the move it proposes."""
    buttons = "; ".join(f'"{option}"' for option in draft.options) or "none"
    return {"role": "system", "content": (
        f"The writer's draft:\n{draft.text}\n\n"
        f"Its proposed move: action {draft.action}, framework {draft.framework or 'none'}, stage "
        f"{draft.stage or 'none'}.\nIts buttons: {buttons}.")}


async def run(
    requests: Requests, *, complete=None, clock: Callable[[], float] = time.perf_counter,
    settings: Settings | None = None,
) -> Outcome:
    """The writer drafts, the overseer reviews, and a draft sent back with a note is redrafted once, without a second
    review, while enough of the chat budget is left. A failed writer or overseer is raised; a redraft that fails or
    comes back empty leaves the first draft, already judged, to go out."""
    complete = complete or client.complete
    budget = (settings or get_settings()).chat_budget_seconds
    began = clock()
    draft = await complete(requests.writer, Draft, **requests.writer_settings, purpose=llm_calls.Purpose.CHAT,
                           budget_seconds=WRITER_BUDGET_SECONDS)
    left = budget - (clock() - began)
    review = await complete([*requests.overseer, draft_message(draft.value)], Review, **requests.overseer_settings,
                            purpose=llm_calls.Purpose.CHAT_OVERSEER, budget_seconds=max(OVERSEER_MIN_SECONDS, left))
    subject = requests.safety_subject(review.value.safety)
    line = None if subject else check.habit(draft.value.text, list(requests.earlier))
    outcome = Outcome(draft=draft, review=review, redraft=None, safety_subject=subject, forced=line)
    note = (review.value.note or "").strip() if review.value.verdict == "send_back" else ""
    if line:
        note = f"{note} {check.stock_note(line)}".strip()
    if subject or not note:
        return outcome
    left = budget - (clock() - began)
    if left < REDRAFT_MIN_SECONDS:
        return outcome
    try:
        redraft = await complete(
            [*requests.writer, {"role": "assistant", "content": draft.value.text},
             {"role": "system", "content": f"{NOTE_HEADING}: {note}"}],
            Draft, **requests.writer_settings, purpose=llm_calls.Purpose.CHAT_REDRAFT, budget_seconds=left)
    except ServiceError:
        logger.warning("the redraft failed; the first draft is sent")
        return outcome
    if not redraft.value.text.strip():
        return outcome
    if check.habit(redraft.value.text, list(requests.earlier)):
        logger.warning("the redraft still holds a stock line; it is sent")
    return Outcome(draft=draft, review=review, redraft=redraft, safety_subject=subject, forced=line)
