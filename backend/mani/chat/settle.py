# ABOUTME: The guarantees code applies to the planner's plan before any words exist, and the record after the turn.
# ABOUTME: Pure and deterministic: the think phase builds the writer's brief from it, the write pass repeats it to check.

from __future__ import annotations

import dataclasses
import enum
import hashlib
import json
import uuid
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel

from mani.chat import crisis, decide as decide_mod, judged as judged_mod, record as rec, safety
from mani.chat.pause import ReturnCheck
from mani.chat.plan import ChallengeMove, Plan
from mani.chat.taps import TapEvent
from mani.chat.techniques import FEELINGS, Registry
from mani.models.rows import Framework, TechniqueOutcome, TechniqueState


@dataclass(frozen=True)
class Turnstate:
    """Every input settle and the writer's brief read, and nothing else: built the same way in the read and the write
    pass, so a change to any of them while the models think refuses the write."""

    record: dict
    theirs: list[str]
    running: TechniqueState | None
    open_offer: TechniqueState | None
    tap: TapEvent
    check: ReturnCheck | None
    answering: str | None
    before: safety.State
    holding: bool
    end_check_asked: bool
    count_after: int
    person_messages: int
    style: str
    thread_id: uuid.UUID
    pause_minutes: int

    def fingerprint(self) -> str:
        return _fingerprint(self)


@dataclass(frozen=True)
class Settled:
    """What the plan became once code applied its guarantees: what the writer is told and what the turn stores."""

    judgment: judged_mod.Judged
    guarded: bool
    decision: decide_mod.Decision
    step: str
    adds: str | None
    question: str | None
    challenge: dict | None
    fixed_text: str | None
    record_after: dict

    def fingerprint(self) -> str:
        return _fingerprint(self)


def settle(plan: Plan, state: Turnstate, registry: Registry) -> Settled:
    """The plan held to code's guarantees: the safety judgment, the set's decision, evidence checked against their
    messages, the offer check, the challenge's ground, answered stages skipped, and the record after the turn."""
    judgment = judged_mod.judge(state.before, plan.safety, state.record, return_check=state.check,
                                answering_return=state.answering)
    # A worry open on the thread or found in this message comes before anything the plan asks for, except the answer
    # that settles the safety question after a framework's last stage: that one carries the close.
    settles_end_check = state.end_check_asked and judgment.state_after is safety.State.CLEAR
    guarded = (state.holding or judgment.state_after is not safety.State.CLEAR) and not settles_end_check
    new, remap = rec.citations(state.record, plan, state.theirs)
    with_said = {rec.SAID: rec.said(state.record) + new}
    goal_ok = bool(remap(plan.goal.said)) if plan.goal is not None else rec.goal(state.record) is not None
    offer_ok = goal_ok and plan.offer_check is not None and bool(remap(plan.offer_check.belief.said))
    answered = frozenset(rec.stages(state.record)) | {
        answer.stage for answer in plan.set.stages_answered if answer.said and len(remap(answer.said)) == len(answer.said)}
    decision = decide_mod.decide(
        plan.set, registry, thread_id=state.thread_id, running=state.running, open_offer=state.open_offer,
        tap=state.tap, record=state.record, guarded=guarded, count_after=state.count_after,
        end_check_due=bool(state.record.get(rec.DANGER_REACHED)) and rec.end_check(state.record) != rec.END_CHECK_DONE,
        end_check_asked=state.end_check_asked, person_messages=state.person_messages, offer_ok=offer_ok,
        answered=answered,
    )
    challenge = _challenge(plan.challenge, remap, with_said, state.record)
    step, adds, question = plan.step, plan.adds, plan.question
    technique = decision.technique
    offer_made = technique is not None and technique.outcome is TechniqueOutcome.OFFERED
    challenge_refused = plan.challenge.move in ("raise", "reword", "hold") and challenge is None
    closed_by_code = (technique is not None and technique.phase == FEELINGS and plan.step != "close"
                      and (state.running is None or state.running.phase != FEELINGS))
    # When code changed the plan, what the planner wrote for the refused step no longer fits it, whatever step it named.
    if closed_by_code:
        step, adds, question = "close", None, None
    elif (decision.refused == "offer" and plan.set.action == "offer") or (step == "offer" and not offer_made):
        step, adds, question = "explore", None, None
    elif challenge_refused or (step == "challenge" and challenge is None):
        step, adds, question = "explore", None, None
    elif _stage_moved(plan, decision):
        step, adds, question = "stage", None, None
    fixed_text = (crisis.pause_reply(judgment.about, state.pause_minutes) if judgment.pausing
                  else crisis.END_CHECK if decision.end_check else None)
    kept_challenge = (_planned(plan.challenge) if challenge is not None or plan.challenge.move == "drop" else None)
    after = rec.with_turn(state.record, plan, state.theirs, declined=decision.declined, finished=decision.finished,
                          step=step, adds=adds, question=question, challenge=kept_challenge)
    after = judged_mod.safety_record(after, return_check=state.check, answering_return=state.answering,
                                     judged=judgment, read_about=plan.safety.about)
    if decision.end_check:
        after[rec.SAFETY_END_CHECK] = rec.END_CHECK_ASKED
    elif state.end_check_asked and decision.technique is not None and decision.technique.phase == FEELINGS:
        after[rec.SAFETY_END_CHECK] = rec.END_CHECK_DONE
    elif judgment.settled_now and rec.end_check(after) == rec.END_CHECK_DONE:
        after.pop(rec.SAFETY_END_CHECK)
    return Settled(judgment=judgment, guarded=guarded, decision=decision, step=step, adds=adds, question=question,
                   challenge=challenge, fixed_text=fixed_text, record_after=after)


def _challenge(move: ChallengeMove, remap, with_said: dict, record: dict) -> dict | None:
    """The challenge that stands: on kept evidence of theirs, and, raised again, on evidence it has not used, counting a
    restatement as the evidence it restates. A dropped point is never raised again."""
    if move.move not in ("raise", "reword", "hold"):
        return None
    grounded = remap(move.grounded_in)
    if not grounded:
        return None
    if move.move in ("reword", "hold"):
        index = rec.open_challenge(record)
        if index is None:
            return None
        roots = {rec.same_evidence(with_said, said_id) for said_id in grounded}
        if not roots - set(rec.challenges(record)[index]["used"]):
            return None
    return {"move": move.move, "point": move.point, "grounded_in": grounded,
            "evidence": rec.said(with_said)[grounded[0]]["text"]}


def _planned(move: ChallengeMove) -> dict:
    return {"move": move.move, "point": move.point, "grounded_in": list(move.grounded_in)}


def _stage_moved(plan: Plan, decision: decide_mod.Decision) -> bool:
    """Code put the set, starting or running, on another stage than the one the plan asks."""
    technique = decision.technique
    return (plan.set.stage is not None and technique is not None and technique.outcome is TechniqueOutcome.ACCEPTED
            and technique.phase not in (plan.set.stage, FEELINGS))


def _fingerprint(value: Any) -> str:
    return hashlib.sha256(json.dumps(_plain(value), sort_keys=True, default=str).encode()).hexdigest()


def _plain(value: Any) -> Any:
    """A value as plain JSON-able data, the same every time: a framework by its id."""
    if isinstance(value, Framework):
        return value.id
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json")
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return {f.name: _plain(getattr(value, f.name)) for f in dataclasses.fields(value)}
    if isinstance(value, enum.Enum):
        return value.value
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        items = [_plain(v) for v in value]
        return sorted(items, key=str) if isinstance(value, (set, frozenset)) else items
    return value
