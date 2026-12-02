# ABOUTME: What code does with the turn's reply: the guarantees the model cannot be trusted with alone. Which offer is
# ABOUTME: made, how far a framework moves, when it starts, finishes or is declined, and which buttons are shown.

from __future__ import annotations

import dataclasses
import uuid
from dataclasses import dataclass, field

from mani.chat.framework.techniques import OFFERING, STEPS, Registry
from mani.chat.styles.reflective.fields import TurnReply
from mani.chat.styles.reflective.framework import stages_of
from mani.chat.styles.reflective.labels import (
    CONTINUE_CHATTING_LABEL,
    GO_TO_LIBRARY_LABEL,
)
from mani.chat.styles.reflective.questions import WANTS_TO_STOP
from mani.chat.styles.reflective.repairs import (
    feelings_buttons,
    lead_in_buttons,
    start_buttons,
)
from mani.chat.styles.reflective.taps import TapEvent
from mani.chat.thread import record as rec
from mani.llm.schema import LibrarySection, SmartPrompt
from mani.models.rows import Exercise, Framework, TechniqueOutcome, TechniqueState

# The person's message an offer may come with at the earliest; the style tap is not one of theirs. The same opening
# offered on the 2nd message in one run and the 3rd in the next (muhammad, 2026-11-18). Reflective mirrors and explores
# first, so its offer waits a message longer than Directive's (muhammad, 2026-11-24; the client's build-up, R123).
OFFER_FROM_MESSAGE = 4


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
    # The five steps code adds after the reply: a typed answer to the lead-in gets the reply, then the steps.
    show_steps: Framework | None = None
    # Where the close after a framework moves to (record.CLOSE), or None when it stays.
    close: str | None = None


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


def closing_buttons(section: str = LibrarySection.HOME.value) -> list[SmartPrompt]:
    """The final buttons, once, after the conclusion; Go to Library opens the section of the resource it recommended."""
    return [SmartPrompt(label=CONTINUE_CHATTING_LABEL), SmartPrompt(label=GO_TO_LIBRARY_LABEL, library=section)]


def section_of(named: str | None, library: tuple[Exercise, ...]) -> str:
    """The library section a conclusion points to: the section of the resource it names, or the section it names (her
    Workplace chats recommend "the Boundaries section"), else the library's front page."""
    key = "".join((named or "").lower().split())
    category = next((item.category for item in library
                     if key in ("".join(item.title.lower().split()), item.category.lower())), None)
    return category if category in set(LibrarySection) else LibrarySection.HOME.value


def decide(
    reply: TurnReply, registry: Registry, *, thread_id: uuid.UUID, running: TechniqueState | None,
    open_offer: TechniqueState | None, tap: TapEvent, record: dict, guarded: bool, count_after: int,
    end_check_due: bool, end_check_asked: bool, person_messages: int, library: tuple[Exercise, ...] = (),
) -> Decision:
    """The spec's guarantees, in order: a start, a running framework's move, an open offer's answer, the close after a
    finished framework, a new offer, and the library. A guarded turn (a safety worry open or found) changes no
    framework state, makes no offer and moves no close."""
    base = Decision(declined=rec.declined(record), finished=rec.finished(record))
    if guarded:
        return dataclasses.replace(base, refused="offer" if reply.action == "offer" else None)
    if tap.starting is not None:
        decision = _started(base, reply, tap.starting, thread_id, count_after)
    elif (open_offer is not None and open_offer.phase in (OFFERING, STEPS) and not tap.set_aside
          and offer_current(open_offer, count_after - 2) and (offered := registry.get(open_offer.framework_id))
          and stage_of(offered, reply.stage, None) and reply.action != "stop" and not _wants_to_stop(reply)):
        decision = _started(base, reply, offered, thread_id, count_after)
    elif running is not None and (framework := registry.get(running.framework_id)):
        decision = _moved(base, reply, framework, running, end_check_due, end_check_asked, count_after)
    elif open_offer is not None:
        offered = registry.get(open_offer.framework_id) if offer_current(open_offer, count_after - 2) else None
        decision = _answered_offer(base, open_offer, offered, tap, reply)
    elif base.finished:
        decision = _closing(base, reply, rec.close(record), library)
    else:
        # How they feel and the conclusion come only after a finished framework.
        decision = dataclasses.replace(base, refused=reply.action) if reply.action in ("check", "conclude") else base
    # An offer is refused while a set runs or is offered, and before their earliest message: each is said in the facts first.
    # A lead-in that has lapsed is no longer open, as the facts said before the call.
    still_open = open_offer is not None and offer_current(open_offer, count_after - 2)
    decision = _offer(decision, reply, registry, thread_id, count_after,
                      blocked=(running is not None or still_open or tap.starting is not None
                               or person_messages < OFFER_FROM_MESSAGE))
    if reply.action == "library" and not decision.prompts:
        decision = dataclasses.replace(decision, prompts=[
            SmartPrompt(label=GO_TO_LIBRARY_LABEL, library=LibrarySection.HOME.value)])
    return decision


def _started(base: Decision, reply: TurnReply, framework: Framework, thread_id, count_after: int) -> Decision:
    phase = stage_of(framework, reply.stage, None) or stages_of(framework)[0]
    return dataclasses.replace(base, technique=TechniqueState(
        thread_id=thread_id, framework_id=framework.id, outcome=TechniqueOutcome.ACCEPTED, phase=phase,
        at_message_count=count_after))


def _moved(base: Decision, reply: TurnReply, framework: Framework, running: TechniqueState, end_check_due: bool,
           end_check_asked: bool, count_after: int) -> Decision:
    if reply.action == "stop" or _wants_to_stop(reply):
        return dataclasses.replace(base, declined=[*base.declined, framework.id], technique=running.model_copy(
            update={"outcome": TechniqueOutcome.DECLINED, "phase": None}))
    on_last = running.phase == stages_of(framework)[-1]
    # A turn that reaches decide after the safety question was asked is one whose answer settled it: it closes the set.
    if on_last and (reply.action in ("finish", "check") or end_check_asked):
        if end_check_due and not end_check_asked:
            return dataclasses.replace(base, end_check=True)
        # The set ends at its last stage; what they can do now, how they feel and the conclusion come after it.
        done = dataclasses.replace(base, finished=[*base.finished, framework.id], retire_technique=True)
        if reply.action == "check":
            return dataclasses.replace(done, prompts=feelings_buttons(), close=rec.CHECK_ASKED)
        return done
    stage = stage_of(framework, reply.stage, running.phase)
    if stage is not None and stage != running.phase:
        # A stage records the message count it began at, so the facts can say how long it has run.
        return dataclasses.replace(base, technique=running.model_copy(
            update={"phase": stage, "at_message_count": count_after}))
    return base


def _answered_offer(base: Decision, open_offer: TechniqueState, offered: Framework | None, tap: TapEvent,
                    reply: TurnReply) -> Decision:
    """A clear no declines the offer. Keep chatting sets it aside for now, and a wish to stop lets it lapse (muhammad,
    2026-11-29). Tell me more, or a typed answer to the lead-in, gets the reply and then the five steps; any other
    answer after the steps lets the offer lapse."""
    if reply.action == "stop":
        return dataclasses.replace(base, declined=[*base.declined, open_offer.framework_id], technique=open_offer.model_copy(
            update={"outcome": TechniqueOutcome.DECLINED, "phase": None}))
    if offered is not None and open_offer.phase == OFFERING and not tap.set_aside and not _wants_to_stop(reply):
        return dataclasses.replace(base, show_steps=offered, prompts=start_buttons(offered),
                                   technique=open_offer.model_copy(update={"phase": STEPS}))
    return dataclasses.replace(base, retire_technique=True)


def _closing(base: Decision, reply: TurnReply, close: str | None, library: tuple[Exercise, ...]) -> Decision:
    """After a finished framework: asking how they feel shows the client's three answers, a message after that question
    answers it, and the conclusion comes only once that question has been asked, once, with the final buttons
    (the Master Threshold Conversation Appendix, 2026-12-01)."""
    if reply.action == "check" and close != rec.CONCLUDED:
        return dataclasses.replace(base, prompts=feelings_buttons(), close=rec.CHECK_ASKED)
    if reply.action == "conclude" and close in (rec.CHECK_ASKED, rec.CHECK_ANSWERED):
        return dataclasses.replace(base, prompts=closing_buttons(section_of(reply.resource, library)),
                                   close=rec.CONCLUDED)
    answered = dataclasses.replace(base, close=rec.CHECK_ANSWERED) if close == rec.CHECK_ASKED else base
    return dataclasses.replace(answered, refused=reply.action) if reply.action in ("check", "conclude") else answered


def _wants_to_stop(reply: TurnReply) -> bool:
    """Their message, as the reply read it, says they want to stop: it ends a running set as a stop does."""
    return reply.question.latest.strip().lower() == WANTS_TO_STOP


def _offer(decision: Decision, reply: TurnReply, registry: Registry, thread_id, count_after: int, *,
           blocked: bool) -> Decision:
    if reply.action != "offer":
        return decision
    allowed = (not blocked and reply.framework in registry and reply.framework not in decision.declined
               and not decision.finished)
    if not allowed:
        return dataclasses.replace(decision, refused="offer")
    return dataclasses.replace(
        decision, prompts=lead_in_buttons(registry.get(reply.framework)), retire_technique=False,
        technique=TechniqueState(thread_id=thread_id, framework_id=reply.framework, outcome=TechniqueOutcome.OFFERED,
                                 phase=OFFERING, at_message_count=count_after))
