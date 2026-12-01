# ABOUTME: What code does with the turn's reply: the guarantees the model cannot be trusted with alone. Which offer is
# ABOUTME: made, how far a framework moves, when it starts, finishes or is declined, and which buttons are shown.

from __future__ import annotations

import dataclasses
import uuid
from dataclasses import dataclass, field

from mani.chat import phase, record as rec
from mani.chat.questions import WANTS_TO_STOP
from mani.chat.greeting import CONTINUE_CHATTING_LABEL, GO_TO_LIBRARY_LABEL
from mani.chat.repairs import feelings_buttons, offer_buttons
from mani.chat.reply import TurnReply
from mani.chat.taps import TapEvent
from mani.chat.techniques import FEELINGS, OFFERING, Registry, stages_of
from mani.llm.schema import LIBRARY_HOME, LibrarySection, SmartPrompt
from mani.models.rows import Framework, TechniqueOutcome, TechniqueState


# The person's message an offer may come with at the earliest; the style tap is not one of theirs. The same opening
# offered on the 2nd message in one run and the 3rd in the next (muhammad, 2026-11-18). Kept as a floor against
# premature offers, the client's most repeated complaint, though her spec sets no fixed number of exchanges
# (PORT-STATUS, Decisions in force, provisional decision P3 of 2026-11-25).
OFFER_FROM_MESSAGE = 3


@dataclass(frozen=True)
class Decision:
    """What this reply changes: the buttons under it, the framework row, and the record's outcomes."""

    prompts: list[SmartPrompt] = field(default_factory=list)
    technique: TechniqueState | None = None
    retire_technique: bool = False
    declined: list[str] = field(default_factory=list)
    finished: list[str] = field(default_factory=list)
    end_check: bool = False
    refused: str | None = None
    # The library section the conversation is closest to, or None while none is known; Go to Library opens it.
    library: str | None = None
    # With an offer made: what the reply said ABCDE would help them with. None when no offer was made.
    offer_purpose: str | None = None
    # An open offer they moved past without starting it.
    set_aside: bool = False
    # The phase keys this reply moves on the record (phase.after_turn); empty while the phase holds.
    phased: dict = field(default_factory=dict)

    @property
    def concludes(self) -> bool:
        """This reply is the conclusion: the closing buttons follow it and it asks nothing."""
        return self.phased.get(rec.PHASE) == phase.CONCLUSION


def stage_of(framework: Framework, reported: str | None, current: str | None) -> str | None:
    """The stage the reply reports, held to one step past where the framework stood. The starting turn opens the first
    stage only: the client's sequence asks every letter on its own reply. A stage of another framework is None."""
    stages = stages_of(framework)
    if reported not in stages:
        return None
    furthest = stages.index(current) + 1 if current in stages else 0
    return stages[min(stages.index(reported), furthest, len(stages) - 1)]


def offer_current(open_offer: TechniqueState, message_count: int) -> bool:
    """Whether the open offer is still what they are answering: at its lead-in, only while the lead-in is Mani's last
    reply. After a turn about something else (a safety exchange), the lead-in has passed and the offer lapses rather
    than pushing the five steps onto their next message (the final review, 2026-11-18)."""
    return open_offer.phase != OFFERING or open_offer.at_message_count == message_count


def library_section(named: str | None, record: dict, *, recommended: str | None = None) -> str | None:
    """The library section the conversation is closest to: the one the recommended exercise sits in, else the one this
    reply names, else the one the record kept, each only when it is one of the library's real sections; else None."""
    return next((section for section in (recommended, named, rec.library(record)) if section in set(LibrarySection)),
                None)


def library_button(section: str | None) -> SmartPrompt:
    """Go to Library, opening the section that fits the conversation, or the library's front page when none does."""
    return SmartPrompt(label=GO_TO_LIBRARY_LABEL, library=section or LIBRARY_HOME)


def closing_buttons(section: str | None) -> list[SmartPrompt]:
    """The close: Continue chatting and Go to Library."""
    return [SmartPrompt(label=CONTINUE_CHATTING_LABEL), library_button(section)]


def decide(
    reply: TurnReply, registry: Registry, *, thread_id: uuid.UUID, running: TechniqueState | None,
    open_offer: TechniqueState | None, tap: TapEvent, record: dict, guarded: bool, count_after: int,
    end_check_due: bool, end_check_asked: bool, person_messages: int, resources: dict[str, str],
) -> Decision:
    """The spec's guarantees, in order: a start, a running framework's move, an open offer's answer, a new offer, the
    library, and the phase the reply moves to. A recommended exercise not in `resources` is refused. A guarded turn (a safety worry open or found) changes no framework state,
    makes no offer and moves no phase. When they want to stop, a running or offered set stops too, and the close follows
    a reply that asks nothing (R95), unless the conclusion already gave it."""
    recommended = resources.get(reply.resource) if reply.resource else None
    base = Decision(declined=rec.declined(record), finished=rec.finished(record),
                    library=library_section(reply.library, record, recommended=recommended),
                    refused="resource" if reply.resource and recommended is None else None)
    now = phase.current(record, running, open_offer)
    if guarded:
        decision = dataclasses.replace(base, refused="offer" if reply.action == "offer" else base.refused)
        return _phased(decision, reply, record, now=now, guarded=True)
    stopping = reply.question.latest.strip().lower() == WANTS_TO_STOP
    if stopping:
        reply = reply.model_copy(update={"action": "stop", "stage": None})
    if tap.starting is not None:
        decision = _started(base, reply, tap.starting, thread_id, count_after)
    elif (open_offer is not None and not tap.set_aside and (offered := registry.get(open_offer.framework_id))
          and reply.stage == stages_of(offered)[0]):
        # A typed yes to an open offer starts it only when the reply opens its first stage.
        decision = _started(base, reply, offered, thread_id, count_after)
    elif running is not None and (framework := registry.get(running.framework_id)):
        decision = _moved(base, reply, framework, running, end_check_due, end_check_asked)
    elif open_offer is not None:
        decision = _answered_offer(base, open_offer, reply)
    else:
        decision = base
    # An offer is refused while a set runs or is offered, and before their 3rd message: each is said in the facts first.
    decision = _offer(decision, reply, registry, thread_id, count_after, record=record, person_messages=person_messages,
                      blocked=(running is not None or open_offer is not None or tap.starting is not None
                               or person_messages < OFFER_FROM_MESSAGE))
    if reply.action == "library" and not decision.prompts:
        decision = dataclasses.replace(decision, prompts=[library_button(decision.library)])
    decision = _phased(decision, reply, record, now=now, guarded=False)
    if stopping and rec.concluded(record):
        decision = dataclasses.replace(decision, prompts=[])
    elif stopping:
        # The close given here is the conversation's one close: a later conclusion shows no buttons.
        decision = dataclasses.replace(decision, prompts=closing_buttons(decision.library),
                                       phased={**decision.phased, rec.CONCLUDED: True})
    return decision


def _phased(decision: Decision, reply: TurnReply, record: dict, *, now: str, guarded: bool) -> Decision:
    """The decision with the phase keys this reply moves, and her buttons for the phase it enters: how they feel about
    the agreed plan, or the close under the conclusion. A set closed by this reply is one its feelings answer, or a
    reply saying it was not helping, finished."""
    after = phase.after_turn(record, now=now, signals=reply.signals, guarded=guarded,
                             finished_set=len(decision.finished) > len(rec.finished(record)))
    phased = {key: value for key, value in after.items() if record.get(key) != value}
    entered = phased.get(rec.PHASE)
    if entered == phase.EFFECTIVENESS:
        return dataclasses.replace(decision, phased=phased, prompts=feelings_buttons())
    if entered == phase.CONCLUSION:
        return dataclasses.replace(decision, phased=phased, prompts=closing_buttons(decision.library))
    return dataclasses.replace(decision, phased=phased)


def _started(base: Decision, reply: TurnReply, framework: Framework, thread_id, count_after: int) -> Decision:
    first = stage_of(framework, reply.stage, None) or stages_of(framework)[0]
    return dataclasses.replace(base, technique=TechniqueState(
        thread_id=thread_id, framework_id=framework.id, outcome=TechniqueOutcome.ACCEPTED, phase=first,
        at_message_count=count_after))


def _moved(base: Decision, reply: TurnReply, framework: Framework, running: TechniqueState, end_check_due: bool,
           end_check_asked: bool) -> Decision:
    if running.phase == FEELINGS:
        # Their answer to how they feel, tapped or typed, closes the set; the practical phase follows, not the close.
        return dataclasses.replace(base, finished=[*base.finished, framework.id], retire_technique=True)
    if reply.action == "stop":
        return dataclasses.replace(base, declined=[*base.declined, framework.id], technique=running.model_copy(
            update={"outcome": TechniqueOutcome.DECLINED, "phase": None}))
    if reply.signals.not_helped:
        # Not helping, said inside the set, ends it: it is not offered again, and the conversation steps back.
        return dataclasses.replace(base, finished=[*base.finished, framework.id], retire_technique=True)
    # A finish on any stage opens the feelings check: they may have what they came for before the last one. A turn that
    # reaches decide after the safety question was asked is one whose answer settled it: it closes the set.
    if reply.action == "finish" or end_check_asked:
        if end_check_due and not end_check_asked:
            return dataclasses.replace(base, end_check=True)
        return dataclasses.replace(base, technique=running.model_copy(update={"phase": FEELINGS}),
                                   prompts=feelings_buttons())
    stage = stage_of(framework, reply.stage, running.phase)
    if stage is not None and stage != running.phase:
        return dataclasses.replace(base, technique=running.model_copy(update={"phase": stage}))
    return base


def _answered_offer(base: Decision, open_offer: TechniqueState, reply: TurnReply) -> Decision:
    """An offer answered without starting it: a clear no declines it, any other answer (Keep chatting among them)
    retires it with no buttons. Either way it is set aside, so no offer comes again unless they ask."""
    if reply.action == "stop":
        return dataclasses.replace(base, set_aside=True, declined=[*base.declined, open_offer.framework_id],
                                   technique=open_offer.model_copy(
                                       update={"outcome": TechniqueOutcome.DECLINED, "phase": None}))
    return dataclasses.replace(base, set_aside=True, retire_technique=True)


def _offer(decision: Decision, reply: TurnReply, registry: Registry, thread_id, count_after: int, *, record: dict,
           person_messages: int, blocked: bool) -> Decision:
    """An offer is made once they have said what the problem is, what it costs them and that they want it to change
    (or the ceiling made it due), and after one was set aside only when they ask for the framework."""
    if reply.action != "offer":
        return decision
    welcome = not rec.set_aside(record) or reply.signals.asks_for_framework
    allowed = (not blocked and welcome and phase.ready_to_offer(record, reply.signals, person_messages)
               and reply.framework in registry and reply.framework not in decision.declined and not decision.finished)
    if not allowed:
        return dataclasses.replace(decision, refused="offer")
    return dataclasses.replace(
        decision, prompts=offer_buttons(), retire_technique=False, offer_purpose=reply.signals.offer_purpose.strip(),
        technique=TechniqueState(thread_id=thread_id, framework_id=reply.framework, outcome=TechniqueOutcome.OFFERED,
                                 phase=OFFERING, at_message_count=count_after))
