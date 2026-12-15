# ABOUTME: The conversation's phase, owned by code: which phase a turn is in, and where each reply moves it, with
# ABOUTME: practical steps held until the offer was made or the framework is barred. The model never sets the phase.

from __future__ import annotations

from mani.chat import record as rec, techniques
from mani.chat.reply import Signals
from mani.models.rows import TechniqueState

# The phases kept on the record, her names, and the conversation going on once the conclusion was given.
UNDERSTAND = "understand"
PRACTICAL = "practical"
# The steps are agreed and Mani asked what feels most helpful; the reply to their answer asks how they feel.
TAKEAWAY = "takeaway"
EFFECTIVENESS = "effectiveness"
CONCLUSION = "conclusion"
AFTER = "after"
RECORD_PHASES = (UNDERSTAND, PRACTICAL, TAKEAWAY, EFFECTIVENESS, CONCLUSION, AFTER)
# The phases read from the framework row, never kept on the record.
OFFER = "offer"
EXPLAIN = "explain"
FRAMEWORK = "framework"
FEELINGS = "feelings"


def current(record: dict, running: TechniqueState | None, open_offer: TechniqueState | None) -> str:
    """The phase this turn is in: a running set's or an open offer's first, else the one kept on the record. A stored
    value that is not one of RECORD_PHASES is read as understand."""
    if running is not None:
        return FEELINGS if running.phase == techniques.FEELINGS else FRAMEWORK
    if open_offer is not None and open_offer.phase in (techniques.OFFERING, techniques.STEPS):
        return OFFER if open_offer.phase == techniques.OFFERING else EXPLAIN
    stored = rec.phase(record)
    return stored if stored in RECORD_PHASES else UNDERSTAND


def worked_through(record: dict, now: str) -> bool:
    """Whether something was worked through with them and no conclusion was given yet: a framework ended or reached
    its feelings check, or the conversation reached its practical options or what follows them. A goodbye there
    recommends a Library exercise."""
    return not rec.concluded(record) and (
        bool(rec.finished(record)) or now in (FEELINGS, PRACTICAL, TAKEAWAY, EFFECTIVENESS))


def turning_back(record: dict, now: str) -> bool:
    """Whether the conversation stepped back after a set and is finding what is still unresolved: each reply then
    asks the one question that turns back to it."""
    return now == UNDERSTAND and rec.stepped_back(record) and rec.finished(record)


def _offer_settled(record: dict, signals: Signals, none_active: bool) -> bool:
    """The offer was made, or the framework is barred, on the record or by this reply, or no framework is active so
    none can ever be offered: understand may move on. A reply that says the framework would not help them now settles
    nothing: Mani stays with them, and practical help comes when they ask (muhammad, 2026-12-08)."""
    return rec.offer_made(record) or rec.offer_barred(record) or signals.framework_barred or none_active


def help_begins(record: dict, signals: Signals, none_active: bool = False) -> bool:
    """Whether help they ask for outright in understand begins the practical possibilities on this reply: once the
    offer is settled, or when this reply says the framework would not help them now, so no offer is coming. With the
    offer still ahead the help is given and the phase holds, so the framework is offered afterwards when it fits
    (Manasa, 2026-12-13: the invitation is not a prerequisite for help)."""
    return signals.asks_for_help and (_offer_settled(record, signals, none_active) or bool(signals.framework_unfit))


def steps_refused(record: dict, now: str, signals: Signals, *, gathers: bool = False,
                  none_active: bool = False) -> bool:
    """Whether this reply, in understand, asks to move on to practical steps or gathers a plan (`gathers`) before the
    offer was made and with the framework not barred: the phase holds, and the trace records the refusal. Help they
    asked for outright is not refused: it is given, with the phase held while the offer is still ahead; a plan
    gathered there is."""
    return (now == UNDERSTAND and (gathers or (signals.ready_for_steps and not signals.asks_for_help))
            and not help_begins(record, signals, none_active) and not _offer_settled(record, signals, none_active))


def felt_better(now: str, signals: Signals, said_better: bool) -> bool:
    """Whether their answer to the framework's own feelings check says they feel better: Feel better tapped or typed
    (`said_better`), or their words show they are settled, and never when it has not helped."""
    return now == FEELINGS and not signals.not_helped and (said_better or signals.ready_to_conclude)


def after_turn(record: dict, *, now: str, signals: Signals, finished_set: bool, guarded: bool, gathers: bool = False,
               none_active: bool = False, stopping: bool = False, offers_or_starts: bool = False,
               felt_better: bool = False) -> dict:
    """The record with the phase this reply moves the conversation to from `now`. A turn held for safety moves nothing.
    A barred framework is kept. After a set (`finished_set`: this reply ended it, by its feelings answer or by saying it
    was not helping), practical options come; once the offer was made or the framework is barred (`none_active`: no
    framework is active, so none can be offered), understand moves on to practical when they want to move on, or
    straight to what helped when this reply gathers the plan (`gathers`), so the check is never skipped; practical is
    left the same way, by the reply that gathers what was worked through, never by their choice of an option alone
    (R225); their answer to what
    helped brings how they feel about it, then the conclusion, given once. A reply that says it has not helped steps
    back, from practical too, where it means the options keep meeting the same objection, and only once: the signal
    stays true once said, so after the step back it moves nothing by itself, and the first reply after it stays in
    understand with their answer, whatever the signals say; an answer that
    neither settles them nor says it has not helped (Feel the same, I'm not sure yet) goes back to practical. A wish to
    stop (`stopping`) shows the close in place of the feelings buttons, so a plan agreed with it waits for their next
    reply, and in effectiveness it is no answer. A reply that offers or starts a set (`offers_or_starts`, as they asked)
    leaves a waiting plan waiting. A conversation in the safety track moves nothing."""
    if guarded or rec.in_safety_track(record):
        return record
    if signals.framework_barred and not rec.offer_barred(record):
        record = {**record, rec.OFFER_BARRED: True}
    # The signals say what their words show so far, so not_helped stays true once said: it steps the conversation back
    # once (her Personal conversation), and after that moves nothing by itself.
    not_helped = signals.not_helped and not rec.stepped_back(record)
    if finished_set or (now in (UNDERSTAND, AFTER) and not_helped and rec.finished(record)):
        if signals.not_helped:
            return _stepped_back(record)
        if felt_better and not stopping:
            # They feel better and wanted no practical options (`felt_better`): code asks what feels most helpful under
            # this reply, and their answer brings the conclusion. How they feel is not asked again (her appendix).
            return {**record, rec.PHASE: EFFECTIVENESS, rec.FELT_BETTER: True}
        return {**record, rec.PHASE: PRACTICAL}
    if now == UNDERSTAND and help_begins(record, signals, none_active):
        # Help they ask for outright begins the practical possibilities once the offer is settled, or where this reply
        # says the framework would not help them now. Before the offer it is given and the phase holds. With no offer
        # made, the framework is set aside, so it comes only if they ask for it and never among the practical options.
        moved = {**record, rec.PHASE: PRACTICAL}
        return moved if _offer_settled(record, signals, none_active) else {**moved, rec.SET_ASIDE: True}
    if turning_back(record, now) and not rec.unresolved_heard(record):
        return {**record, rec.UNRESOLVED_HEARD: True}
    agreed = gathers or (rec.plan_agreed(record) and not offers_or_starts)
    if now == UNDERSTAND and _offer_settled(record, signals, none_active):
        if agreed:
            return _asked_what_helped(record, stopping)
        if signals.ready_for_steps:
            return {**record, rec.PHASE: PRACTICAL}
    if now == PRACTICAL and not_helped:
        return _stepped_back(record)
    if now == PRACTICAL and agreed:
        return _asked_what_helped(record, stopping)
    if now == PRACTICAL and rec.unsettled(record) and signals.ready_to_conclude:
        # Asked how they feel, they were not settled, and now they add no step and leave nothing open ("it's too soon
        # to tell"): the conclusion, without asking how they feel a second time (manasa's test, 2026-12-04).
        return {**_cleared(record, rec.UNSETTLED), rec.PHASE: AFTER if rec.concluded(record) else CONCLUSION,
                rec.CONCLUDED: True}
    if now == TAKEAWAY and not_helped:
        return _stepped_back(record)
    if now == TAKEAWAY and not stopping:
        return {**record, rec.PHASE: EFFECTIVENESS}
    if now == EFFECTIVENESS and not_helped:
        return _stepped_back(record)
    if now == EFFECTIVENESS and signals.ready_to_conclude:
        return {**_cleared(record, rec.FELT_BETTER), rec.PHASE: AFTER if rec.concluded(record) else CONCLUSION,
                rec.CONCLUDED: True}
    if now == EFFECTIVENESS and not stopping:
        return {**_cleared(record, rec.FELT_BETTER), rec.PHASE: PRACTICAL, rec.UNSETTLED: True}
    if now == CONCLUSION:
        return {**record, rec.PHASE: AFTER, rec.CONCLUDED: True}
    return record


def _asked_what_helped(record: dict, stopping: bool) -> dict:
    """Into takeaway, where code asks what feels most helpful (her email of 2026-12-02); once they were asked how they
    feel and were not settled (`UNSETTLED`), it was already asked, so straight to effectiveness and her three buttons.
    When they want to stop, the close goes out in their place (PR 65 review), so the plan waits for their next reply."""
    if stopping:
        return {**record, rec.PLAN_AGREED: True}
    enters = EFFECTIVENESS if rec.unsettled(record) else TAKEAWAY
    return {**_cleared(record, rec.PLAN_AGREED, rec.UNSETTLED), rec.PHASE: enters}


def _cleared(record: dict, *keys: str) -> dict:
    """The record with each of `keys` that is set written False."""
    return {**record, **{key: False for key in keys if record.get(key)}}


def concludes(record: dict, now: str, signals: Signals) -> bool:
    """Whether a reply with `signals`, written in phase `now`, is the conclusion: the one that moves the conversation
    into it."""
    after = after_turn(record, now=now, signals=signals, finished_set=False, guarded=False)
    return after.get(rec.PHASE) == CONCLUSION and rec.phase(record) != CONCLUSION


def _stepped_back(record: dict) -> dict:
    """Not helped: back to understand the first time in the conversation (her Personal conversation), to practical
    after, so it never loops. A plan waiting for how they feel about it waits no more."""
    record = _cleared(record, rec.PLAN_AGREED)
    if rec.stepped_back(record):
        return {**record, rec.PHASE: PRACTICAL}
    return {**record, rec.PHASE: UNDERSTAND, rec.STEPPED_BACK: True}
