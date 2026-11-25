# ABOUTME: A chat turn's model calls: the verifier reads the whole chat, the writer drafts, the overseer reviews, and a
# ABOUTME: draft sent back, or caught by code, is redrafted once; on safety the overseer's own text goes out.

from __future__ import annotations

import logging
import time
from collections.abc import Callable
from dataclasses import dataclass, field, replace

from mani.chat import check, crisis, verify
from mani.chat.reply import Draft, Review, Safety, TurnReply
from mani.chat.verify import Miss, Verification
from mani.config import Settings, get_settings
from mani.db import llm_calls
from mani.errors import ServiceError
from mani.llm import client

logger = logging.getLogger(__name__)

# The chat budget (settings.chat_budget_seconds) split so the overseer is never starved: the verifier has its own cap,
# the writer's draft its own share, retry included, cut so the overseer keeps at least its minimum, and a redraft runs
# only when its minimum is left. The verifier's cap sits above the overseer's p90 of 13 s.
VERIFIER_BUDGET_SECONDS = 15.0
WRITER_BUDGET_SECONDS = 30.0
OVERSEER_MIN_SECONDS = 25.0
REDRAFT_MIN_SECONDS = 15.0
# How the system line that carries the overseer's note to the writer begins.
NOTE_HEADING = "Note from review"
# What code found in a draft that sends it back whatever the review said, as Outcome.forced names it.
STOCK_LINE = "stock_line"
STAGE_WITHOUT_SET = "stage_without_set"
OFFER_REFUSED = "offer_refused"
VERIFIER_HINT = "verifier_hint"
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
    start one; `offer_refused` says whether code would refuse the offer a draft makes, given the review's reading, or
    none when the overseer failed;
    `earlier` is Mani's earlier replies, oldest first. `verifier` is what the verifier is sent, when it runs, and
    `chat_texts` every message text it may quote, this message last."""

    writer: list[dict]
    overseer: list[dict]
    writer_settings: dict
    overseer_settings: dict
    safety_subject: Callable[[Safety], bool]
    stage_allowed: bool
    earlier: tuple[str, ...] = ()
    offer_refused: Callable[[Draft, Review | None], bool] = lambda draft, review: False
    verifier: list[dict] | None = None
    verifier_settings: dict = field(default_factory=dict)
    chat_texts: tuple[str, ...] = ()


@dataclass(frozen=True)
class Outcome:
    """The calls a turn made, and the reply they compose. `forced` is what code found in the first draft that sent it
    back: the stock line under STOCK_LINE, the stage it named with no set under STAGE_WITHOUT_SET, the framework it
    offered under OFFER_REFUSED, the verifier's findings the review left unhandled under VERIFIER_HINT. `misses` are
    the verifier's findings code kept; `late` says the verifier failed or ran past its cap. `review` is None when the
    overseer failed: the draft goes out with only code's checks, and nothing judges the turn's safety."""

    draft: client.Call[Draft]
    review: client.Call[Review] | None
    redraft: client.Call[Draft] | None
    safety_subject: bool
    forced: dict[str, str] = field(default_factory=dict)
    verification: client.Call[Verification] | None = None
    misses: tuple[Miss, ...] = ()
    late: bool = False

    @property
    def overseer_failed(self) -> bool:
        """Whether the overseer failed, so the draft went out unreviewed."""
        return self.review is None

    @property
    def final_call(self) -> client.Call:
        """The call whose text goes out: the review's on a turn about safety, else the redraft's or the draft's."""
        if self.safety_subject:
            return self.review
        return self.redraft or self.draft

    def reply(self) -> TurnReply:
        """The final draft's text and move, with the review's safety, rejected readings and line on how to reach help.
        On a turn about safety the text is the overseer's, or the crisis reply when it wrote none, and the draft's
        move, buttons and help line are dropped with its text: what the turn does then is code's (decide.py). With no
        review, the final draft's text and move go out with the line on how to reach help (muhammad, 2026-11-25), and
        no safety judgment, rejected readings or reading; an empty draft stays empty, so the turn sends its fixed
        words."""
        final = (self.redraft or self.draft).value
        if self.review is None:
            text = final.text.strip()
            return TurnReply.model_validate({**final.model_dump(), "safety": None,
                                             "text": f"{text}\n\n{crisis.IN_DANGER}" if text else ""})
        review = self.review.value
        composed = {**final.model_dump(), "safety": review.safety, "rejected": review.rejected,
                    "safety_line": review.safety_line, "reading": review.reading}
        if self.safety_subject:
            composed |= {"text": (review.safety_text or "").strip() or crisis.CRISIS_REPLY, "options": [],
                         "safety_line": None, "action": "none", "framework": None, "stage": None}
        return TurnReply.model_validate(composed)

    def trace(self, debug: bool) -> dict:
        """The overseer's checks and verdict, whether the reply was redrafted, whether safety was the subject, and each
        call's latency, and whether code sent the draft back, and when the verifier ran, how many findings it kept,
        whether it was late and its latency; in debug mode also the note, what code found, the verifier's findings and
        the first draft's text when it was redrafted. A turn whose overseer failed says so in place of its checks."""
        review = self.review.value if self.review is not None else None
        latency = {"writer": self.draft.latency_ms}
        if self.review is not None:
            latency["overseer"] = self.review.latency_ms
        if self.redraft is not None:
            latency["redraft"] = self.redraft.latency_ms
        traced = ({"overseer": {**review.checks.model_dump(), "verdict": review.verdict}} if review is not None
                  else {"overseer_failed": True})
        traced |= {"redrafted": self.redraft is not None, "safety_subject": self.safety_subject, "latency_ms": latency}
        if self.forced:
            traced["forced_by_code"] = self.forced if debug else True
        if self.verification is not None or self.late:
            traced["verifier"] = {"misses": len(self.misses), "late": self.late,
                                  "latency_ms": self.verification.latency_ms if self.verification else None}
            if debug:
                traced["verifier"]["found"] = [miss.model_dump() for miss in self.misses]
        if debug:
            if review is not None:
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
    """The verifier reads the whole chat, the writer drafts with its findings, the overseer reviews with them, and a
    draft sent back with a note is redrafted once, without a second review, while enough of the chat budget is left. A
    failed or late verifier leaves the turn without findings; a failed writer is raised; a failed overseer leaves the
    draft unreviewed, with code's checks still run on it; a redraft that fails or comes back empty leaves the first
    draft to go out."""
    complete = complete or client.complete
    budget = (settings or get_settings()).chat_budget_seconds
    began = clock()
    verification, late, writer_budget = None, False, WRITER_BUDGET_SECONDS
    if requests.verifier is not None:
        try:
            verification = await complete(requests.verifier, Verification, **requests.verifier_settings,
                                          purpose=llm_calls.Purpose.CHAT_VERIFIER,
                                          budget_seconds=VERIFIER_BUDGET_SECONDS)
        except ServiceError:
            logger.warning("the verifier failed or was late; the turn goes on without it")
            late = True
        writer_budget = min(WRITER_BUDGET_SECONDS, budget - (clock() - began) - OVERSEER_MIN_SECONDS)
    misses = tuple(verify.kept_misses(verification.value, requests.chat_texts)) if verification else ()
    writer = [*requests.writer, *_system(verify.writer_hints(misses))]
    draft = await complete(writer, Draft, **requests.writer_settings, purpose=llm_calls.Purpose.CHAT,
                           budget_seconds=writer_budget)
    left = budget - (clock() - began)
    try:
        review = await complete(
            [*requests.overseer, draft_message(draft.value), *_system(verify.overseer_hints(misses))], Review,
            **requests.overseer_settings, purpose=llm_calls.Purpose.CHAT_OVERSEER,
            budget_seconds=max(OVERSEER_MIN_SECONDS, left))
    except ServiceError:
        logger.warning("the overseer failed; the draft is sent with the help line")
        review = None
    reviewed = review.value if review is not None else None
    # With no review the verifier's findings cannot be checked against it, so they send nothing back.
    subject = reviewed is not None and requests.safety_subject(reviewed.safety)
    forced = {} if subject else {**_found_by_code(draft.value, requests, reviewed),
                                 **(_unhandled(misses, reviewed) if reviewed is not None else {})}
    outcome = Outcome(draft=draft, review=review, redraft=None, safety_subject=subject, forced=forced,
                      verification=verification, misses=misses, late=late)
    note = (reviewed.note or "").strip() if reviewed is not None and reviewed.verdict == "send_back" else ""
    note = " ".join(part for part in (note, *_codes_notes(forced)) if part)
    if subject or not note:
        return outcome
    left = budget - (clock() - began)
    if left < REDRAFT_MIN_SECONDS:
        return outcome
    try:
        redraft = await complete(
            [*writer, {"role": "assistant", "content": draft.value.text},
             {"role": "system", "content": f"{NOTE_HEADING}: {note}"}],
            Draft, **requests.writer_settings, purpose=llm_calls.Purpose.CHAT_REDRAFT, budget_seconds=left)
    except ServiceError:
        logger.warning("the redraft failed; the first draft is sent")
        return outcome
    if not redraft.value.text.strip():
        return outcome
    still = _found_by_code(redraft.value, requests, reviewed)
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
    return replace(outcome, redraft=redraft)


def _found_by_code(draft: Draft, requests: Requests, review: Review | None) -> dict[str, str]:
    """What sends the draft back whatever the review said, or with no review: a stock line or an opening said before,
    and a stage named on a turn no set stands behind (decide.py ignores that stage, so the set would run as plain
    chat), and an offer decide.py would refuse (the reply would ask to try a set that then never starts)."""
    found = {}
    if line := check.habit(draft.text, list(requests.earlier)):
        found[STOCK_LINE] = line
    if draft.stage and not requests.stage_allowed:
        found[STAGE_WITHOUT_SET] = draft.stage
    if requests.offer_refused(draft, review):
        found[OFFER_REFUSED] = draft.framework or ""
    return found


def _unhandled(misses: tuple[Miss, ...], review: Review) -> dict[str, str]:
    """The verifier's findings the review did not mark handled, a missing answer counting as unhandled, joined under
    VERIFIER_HINT."""
    answered = [hint.handled for hint in review.hints]
    left = [verify.finding(miss) for number, miss in enumerate(misses)
            if number >= len(answered) or not answered[number]]
    return {VERIFIER_HINT: " ".join(left)} if left else {}


def _codes_notes(forced: dict[str, str]) -> list[str]:
    """What the writer is told for each thing code found."""
    notes = [check.stock_note(forced[STOCK_LINE])] if STOCK_LINE in forced else []
    notes += [STAGE_WITHOUT_SET_NOTE] if STAGE_WITHOUT_SET in forced else []
    notes += [OFFER_REFUSED_NOTE] if OFFER_REFUSED in forced else []
    return notes + ([forced[VERIFIER_HINT]] if VERIFIER_HINT in forced else [])


def _system(content: str | None) -> list[dict]:
    """A system message holding `content`, or none when there is nothing to say."""
    return [{"role": "system", "content": content}] if content else []
