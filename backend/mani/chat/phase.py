# ABOUTME: The conversation's phase, owned by code: which phase a turn is in, when the understand signals the model
# ABOUTME: returns let the offer come, and where each reply moves it after a set. The model never sets the phase.

from __future__ import annotations

from mani.chat import record as rec, techniques
from mani.chat.reply import Signals
from mani.models.rows import TechniqueState

# The phases kept on the record, her names.
UNDERSTAND = "understand"
PRACTICAL = "practical"
EFFECTIVENESS = "effectiveness"
CONCLUSION = "conclusion"
FREE = "free"
# The phases read from the framework row, never kept on the record.
OFFER = "offer"
EXPLAIN = "explain"
ABCDE = "abcde"
FEELINGS = "feelings"

# The three signals that end understand and let the offer come, in the order the facts name what still misses.
UNDERSTOOD = ("problem_clear", "cost_known", "wants_change")
# How many of their messages the problem and its cost may hold without a want before the offer is made anyway.
OFFER_CEILING = 3


def current(record: dict, running: TechniqueState | None, open_offer: TechniqueState | None) -> str:
    """The phase this turn is in: a running set's or an open offer's first, else the one kept on the record."""
    if running is not None:
        return FEELINGS if running.phase == techniques.FEELINGS else ABCDE
    if open_offer is not None and open_offer.phase in (techniques.OFFERING, techniques.STEPS):
        return OFFER if open_offer.phase == techniques.OFFERING else EXPLAIN
    return rec.phase(record) or UNDERSTAND


def kept(record: dict, signals: Signals, person_messages: int) -> dict:
    """The record with this reply's understand signals added to those that stuck, and the message at which the problem
    and its cost first both held."""
    held = [name for name in UNDERSTOOD if name in rec.signals(record) or getattr(signals, name)]
    if not held:
        return record
    after = {**record, rec.SIGNALS: held}
    if rec.clear_since(record) is None and {"problem_clear", "cost_known"} <= set(held):
        after[rec.CLEAR_SINCE] = person_messages
    return after


def missing(record: dict) -> list[str]:
    """The understand signals that have not held yet, in order."""
    return [name for name in UNDERSTOOD if name not in rec.signals(record)]


def offer_due(record: dict, person_messages: int) -> bool:
    """The problem and its cost have held for OFFER_CEILING of their messages without a want to change."""
    since = rec.clear_since(record)
    return (since is not None and "wants_change" not in rec.signals(record)
            and person_messages - since >= OFFER_CEILING)


def ready_to_offer(record: dict, signals: Signals, person_messages: int) -> bool:
    """The three understand signals hold, each from this reply or an earlier one, or the offer is due."""
    after = kept(record, signals, person_messages)
    return not missing(after) or offer_due(after, person_messages)


def after_turn(record: dict, *, now: str, signals: Signals, finished_set: bool, guarded: bool) -> dict:
    """The record with the phase this reply moves the conversation to from `now`. A turn held for safety moves nothing.
    After a set (`finished_set`: this reply ended it, by its feelings answer or by saying it was not helping), practical
    options come, then how they feel about the plan, then the conclusion, given once; a reply that says it has not
    helped steps back, and after the step back their want to change moves on to practical."""
    if guarded:
        return record
    if finished_set or (now in (UNDERSTAND, FREE) and signals.not_helped and rec.finished(record)):
        return _stepped_back(record) if signals.not_helped else {**record, rec.PHASE: PRACTICAL}
    if now == UNDERSTAND and signals.wants_change and rec.stepped_back(record) and rec.finished(record):
        return {**record, rec.PHASE: PRACTICAL}
    if now == PRACTICAL and signals.plan_agreed:
        return {**record, rec.PHASE: EFFECTIVENESS}
    if now == EFFECTIVENESS and signals.not_helped:
        return _stepped_back(record)
    if now == EFFECTIVENESS and signals.ready_to_conclude:
        return {**record, rec.PHASE: FREE if rec.concluded(record) else CONCLUSION, rec.CONCLUDED: True}
    if now == CONCLUSION:
        return {**record, rec.PHASE: FREE, rec.CONCLUDED: True}
    return record


def concludes(record: dict, now: str, signals: Signals) -> bool:
    """Whether a reply with `signals`, written in phase `now`, is the conclusion: the one that moves the conversation
    into it."""
    after = after_turn(record, now=now, signals=signals, finished_set=False, guarded=False)
    return after.get(rec.PHASE) == CONCLUSION and rec.phase(record) != CONCLUSION


def _stepped_back(record: dict) -> dict:
    """Not helped: back to understand the first time in the conversation (her Personal conversation), to practical
    after, so it never loops."""
    if rec.stepped_back(record):
        return {**record, rec.PHASE: PRACTICAL}
    return {**record, rec.PHASE: UNDERSTAND, rec.STEPPED_BACK: True}
