# ABOUTME: A chat turn's model calls: the writer drafts, the overseer reviews, and a draft sent back, holding a stock
# ABOUTME: line or naming a stage no set stands behind, is redrafted once; on safety the overseer's own text goes out.

from __future__ import annotations

import logging
import time
from collections.abc import Callable
from dataclasses import dataclass, field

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
# What code found in a draft that sends it back whatever the review said, as Outcome.forced names it.
STOCK_LINE = "stock_line"
STAGE_WITHOUT_SET = "stage_without_set"
OFFER_REFUSED = "offer_refused"
# What the writer is told when its draft names a stage on a turn no set stands behind: in the live chat of 2026-11-24
# the writer ran the whole set itself after an offer lapsed, untracked, and the overseer approved it.
STAGE_WITHOUT_SET_NOTE = (
    "No set of questions is running, so this reply names no stage and says no stage's line. If they asked for the "
    "questions and the facts allow an offer, offer them: set `action` to `offer` with the set's id; the app shows its "
    "three buttons. Otherwise answer them in the chat.")
# What the writer is told when its draft offers a set code would refuse: the reply would ask "would you like to try
# them?" and then no offer follows.
OFFER_REFUSED_NOTE = (
    "No set of questions can be offered in this reply. If what they said holds a thought or belief, say it back in a "
    "sentence and ask whether it fits; otherwise go on with the conversation. Never ask whether they would like to "
    "try one, and set action to none.")


@dataclass(frozen=True)
class Requests:
    """What the turn asks of each agent. The settings are client.complete's arguments other than the messages, the
    schema, the purpose and the budget; `safety_subject` says from the review's safety whether this turn is about it;
    `stage_allowed` says whether a stage may stand behind this reply: a set runs, an offer is open, or they tapped to
    start one; `offer_refused` says whether code would refuse the offer a draft makes, given the review's reading;
    `earlier` is Mani's earlier replies, oldest first."""

    writer: list[dict]
    overseer: list[dict]
    writer_settings: dict
    overseer_settings: dict
    safety_subject: Callable[[Safety], bool]
    stage_allowed: bool
    earlier: tuple[str, ...] = ()
    offer_refused: Callable[[Draft, Review], bool] = lambda draft, review: False


@dataclass(frozen=True)
class Outcome:
    """The calls a turn made, and the reply they compose. `forced` is what code found in the first draft that sent it
    back: the stock line under STOCK_LINE, the stage it named with no set under STAGE_WITHOUT_SET, the framework it
    offered under OFFER_REFUSED."""

    draft: client.Call[Draft]
    review: client.Call[Review]
    redraft: client.Call[Draft] | None
    safety_subject: bool
    forced: dict[str, str] = field(default_factory=dict)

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
        call's latency, and whether code sent the draft back; in debug mode also the note, what code found and the
        first draft's text when it was redrafted."""
        review = self.review.value
        latency = {"writer": self.draft.latency_ms, "overseer": self.review.latency_ms}
        if self.redraft is not None:
            latency["redraft"] = self.redraft.latency_ms
        traced = {"overseer": {**review.checks.model_dump(), "verdict": review.verdict},
                  "redrafted": self.redraft is not None, "safety_subject": self.safety_subject, "latency_ms": latency}
        if self.forced:
            traced["forced_by_code"] = self.forced if debug else True
        if debug:
            traced["note"] = review.note
            if self.redraft is not None:
                traced["first_draft"] = self.draft.value.text
        return traced


def draft_message(draft: Draft) -> dict:
    """The draft as the overseer reads it: its text and the move it proposes."""
    buttons = "; ".join(f'"{option}"' for option in draft.options) or "none"
    asked = "; ".join(f'"{question}"' for question in check.questions(draft.text))
    asks = f"This reply asks: {asked}." if asked else "This reply asks nothing."
    return {"role": "system", "content": (
        f"The writer's draft:\n{draft.text}\n\n"
        f"Its proposed move: action {draft.action}, framework {draft.framework or 'none'}, stage "
        f"{draft.stage or 'none'}.\nIts buttons: {buttons}.\n{asks}")}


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
    forced = {} if subject else _found_by_code(draft.value, requests, review.value)
    outcome = Outcome(draft=draft, review=review, redraft=None, safety_subject=subject, forced=forced)
    note = (review.value.note or "").strip() if review.value.verdict == "send_back" else ""
    note = " ".join(part for part in (note, *_codes_notes(forced)) if part)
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
    still = _found_by_code(redraft.value, requests, review.value)
    if STOCK_LINE in still:
        logger.warning("the redraft still holds a stock line; it is sent")
    if STAGE_WITHOUT_SET in still:
        logger.warning("the redraft still names a stage with no set running; it is sent")
    if OFFER_REFUSED in still:
        logger.warning("the redraft still offers a set code would refuse; it is sent")
    if check.repeated_question(redraft.value.text, requests.earlier):
        logger.warning("the redraft repeats a question; it is sent")
    if check.analysis_phrase(redraft.value.text):
        logger.warning("the redraft holds an analysis phrase; it is sent")
    return Outcome(draft=draft, review=review, redraft=redraft, safety_subject=subject, forced=forced)


def _found_by_code(draft: Draft, requests: Requests, review: Review) -> dict[str, str]:
    """What sends the draft back whatever the review said: a stock line or an opening said before, and a stage named
    on a turn no set stands behind (decide.py ignores that stage, so the set would run as plain chat), and an offer
    decide.py would refuse (the reply would ask to try a set that then never starts)."""
    found = {}
    if line := check.habit(draft.text, list(requests.earlier)):
        found[STOCK_LINE] = line
    if draft.stage and not requests.stage_allowed:
        found[STAGE_WITHOUT_SET] = draft.stage
    if requests.offer_refused(draft, review):
        found[OFFER_REFUSED] = draft.framework or ""
    return found


def _codes_notes(forced: dict[str, str]) -> list[str]:
    """What the writer is told for each thing code found."""
    notes = [check.stock_note(forced[STOCK_LINE])] if STOCK_LINE in forced else []
    notes += [STAGE_WITHOUT_SET_NOTE] if STAGE_WITHOUT_SET in forced else []
    return notes + ([OFFER_REFUSED_NOTE] if OFFER_REFUSED in forced else [])
