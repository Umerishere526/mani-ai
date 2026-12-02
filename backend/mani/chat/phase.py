# ABOUTME: The conversation's phase, owned by code: which phase a turn is in, and where each reply moves it, with
# ABOUTME: practical steps held until the offer was made or the framework is barred. The model never sets the phase.

from __future__ import annotations

from mani.chat import record as rec, techniques
from mani.chat.reply import Signals
from mani.models.rows import TechniqueState

# The phases kept on the record, her names, and the conversation going on once the conclusion was given.
UNDERSTAND = "understand"
PRACTICAL = "practical"
EFFECTIVENESS = "effectiveness"
# Between the effectiveness check that settled them and the conclusion: her question of what felt most helpful was
# asked, and their answer gets the conclusion (Lolly, 2026-12-02, R225).
HELPFUL = "helpful"
CONCLUSION = "conclusion"
AFTER = "after"
RECORD_PHASES = (UNDERSTAND, PRACTICAL, EFFECTIVENESS, HELPFUL, CONCLUSION, AFTER)
# The phases read from the framework row, never kept on the record.
OFFER = "offer"
EXPLAIN = "explain"
ABCDE = "abcde"
FEELINGS = "feelings"


def current(record: dict, running: TechniqueState | None, open_offer: TechniqueState | None) -> str:
    """The phase this turn is in: a running set's or an open offer's first, else the one kept on the record. A stored
    value that is not one of RECORD_PHASES is read as understand."""
    if running is not None:
        return FEELINGS if running.phase == techniques.FEELINGS else ABCDE
    if open_offer is not None and open_offer.phase in (techniques.OFFERING, techniques.STEPS):
        return OFFER if open_offer.phase == techniques.OFFERING else EXPLAIN
    stored = rec.phase(record)
    return stored if stored in RECORD_PHASES else UNDERSTAND


def _offer_settled(record: dict, signals: Signals, none_active: bool) -> bool:
    """The offer was made, or the framework is barred, on the record or by this reply, or this reply says it would not
    help them (kept for this reply only, so it can still be offered if a belief comes up), or no framework is active
    so none can ever be offered: understand may move on."""
    return (rec.offer_made(record) or rec.offer_barred(record) or signals.framework_barred or signals.framework_unfit
            or none_active)


def steps_refused(record: dict, now: str, signals: Signals, *, none_active: bool = False) -> bool:
    """Whether this reply, in understand, asks to move on to practical steps or agrees a plan before the offer was made
    and with the framework not barred: the phase holds, and the trace records the refusal."""
    return (now == UNDERSTAND and (signals.ready_for_steps or signals.plan_agreed)
            and not _offer_settled(record, signals, none_active))


def after_turn(record: dict, *, now: str, signals: Signals, finished_set: bool, guarded: bool,
               none_active: bool = False, stopping: bool = False, offers_or_starts: bool = False) -> dict:
    """The record with the phase this reply moves the conversation to from `now`. A turn held for safety moves nothing.
    A barred framework is kept. After a set (`finished_set`: this reply ended it, by its feelings answer or by saying it
    was not helping), practical options come; once the offer was made or the framework is barred (`none_active`: no
    framework is active, so none can be offered), understand moves on to practical when they want to move on, or
    straight to how they feel when a plan is agreed, settled or not, so the check is never skipped; then how they feel
    about the plan, then her question of what felt most helpful, then, with their answer, the conclusion, given once.
    A reply that says it has not helped steps back; an answer that
    neither settles them nor says it has not helped (Feel the same, I'm not sure yet) goes back to practical. A wish to
    stop (`stopping`) shows the close in place of the feelings buttons, so a plan agreed with it waits for their next
    reply, and in effectiveness it is no answer. A reply that offers or starts a set (`offers_or_starts`, as they asked)
    leaves a waiting plan waiting. A conversation in the safety track moves nothing."""
    if guarded or rec.in_safety_track(record):
        return record
    if signals.framework_barred and not rec.offer_barred(record):
        record = {**record, rec.OFFER_BARRED: True}
    if finished_set or (now in (UNDERSTAND, AFTER) and signals.not_helped and rec.finished(record)):
        return _stepped_back(record) if signals.not_helped else {**record, rec.PHASE: PRACTICAL}
    agreed = signals.plan_agreed or (rec.plan_agreed(record) and not offers_or_starts)
    if now == UNDERSTAND and _offer_settled(record, signals, none_active):
        if agreed:
            return _asked_how_they_feel(record, stopping)
        if signals.ready_for_steps:
            return {**record, rec.PHASE: PRACTICAL}
    if now == PRACTICAL and agreed:
        return _asked_how_they_feel(record, stopping)
    if now == EFFECTIVENESS and signals.not_helped:
        return _stepped_back(record)
    if now == EFFECTIVENESS and signals.ready_to_conclude:
        return {**record, rec.PHASE: AFTER, rec.CONCLUDED: True} if rec.concluded(record) else {**record,
                                                                                             rec.PHASE: HELPFUL}
    if now == HELPFUL and signals.not_helped:
        return _stepped_back(record)
    if now == HELPFUL:
        return {**record, rec.PHASE: CONCLUSION, rec.CONCLUDED: True}
    if now == EFFECTIVENESS and not stopping:
        return {**record, rec.PHASE: PRACTICAL, rec.UNSETTLED: True}
    if now == CONCLUSION:
        return {**record, rec.PHASE: AFTER, rec.CONCLUDED: True}
    return record


def _asked_how_they_feel(record: dict, stopping: bool) -> dict:
    """Into effectiveness, where how they feel about the agreed plan is asked with her three buttons; when they want to
    stop, the close goes out in their place (PR 65 review), so the plan waits for their next reply."""
    if stopping:
        return {**record, rec.PLAN_AGREED: True}
    return {**_cleared(record, rec.PLAN_AGREED, rec.UNSETTLED), rec.PHASE: EFFECTIVENESS}


def _cleared(record: dict, *keys: str) -> dict:
    """The record with each of `keys` that is set written False."""
    return {**record, **{key: False for key in keys if record.get(key)}}


def concludes(record: dict, now: str, signals: Signals) -> bool:
    """Whether a reply with `signals`, written in phase `now`, is the conclusion: the one that moves the conversation
    into it."""
    after = after_turn(record, now=now, signals=signals, finished_set=False, guarded=False)
    return after.get(rec.PHASE) == CONCLUSION and rec.phase(record) != CONCLUSION


def asks_most_helpful(record: dict, now: str, signals: Signals) -> bool:
    """Whether a reply with `signals`, written in phase `now`, is the one that asks her question of what felt most
    helpful: the one that moves the conversation into HELPFUL."""
    after = after_turn(record, now=now, signals=signals, finished_set=False, guarded=False)
    return after.get(rec.PHASE) == HELPFUL and rec.phase(record) != HELPFUL


def _stepped_back(record: dict) -> dict:
    """Not helped: back to understand the first time in the conversation (her Personal conversation), to practical
    after, so it never loops. A plan waiting for how they feel about it waits no more."""
    record = _cleared(record, rec.PLAN_AGREED)
    if rec.stepped_back(record):
        return {**record, rec.PHASE: PRACTICAL}
    return {**record, rec.PHASE: UNDERSTAND, rec.STEPPED_BACK: True}
