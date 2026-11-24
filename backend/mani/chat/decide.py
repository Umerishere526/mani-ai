# ABOUTME: What code does with the turn's reply: the guarantees the model cannot be trusted with alone. Which offer is
# ABOUTME: made, how far a framework moves, when it starts, finishes or is declined, and which buttons are shown.

from __future__ import annotations

import dataclasses
import uuid
from dataclasses import dataclass, field

from mani.chat import record as rec
from mani.chat.greeting import CLOSING_KEEP_CHATTING_LABEL, DEFAULT_STYLE, FINISH_LABEL, GO_TO_LIBRARY_LABEL
from mani.chat.repairs import feelings_buttons, lead_in_buttons, start_buttons, yes_no_buttons
from mani.chat.styles import Flow, flow_of
from mani.chat.reply import TurnReply
from mani.chat.taps import TapEvent
from mani.chat.techniques import FEELINGS, NEXT_STEP, OFFERING, PRACTICAL, STEPS, Registry, stages_of
from mani.llm.schema import LibrarySection, SmartPrompt
from mani.models.rows import Framework, TechniqueOutcome, TechniqueState


# The person's message an offer may come with at the earliest; the style tap is not one of theirs. The same opening
# offered on the 2nd message in one run and the 3rd in the next (muhammad, 2026-11-18).
OFFER_FROM_MESSAGE = 3
# After this many of their messages in the next step, code moves on to how they feel even when no reply finished it: a guarantee
# resting only on a field the model declares is not made (2026-11-23).
NEXT_STEP_MESSAGES = 4


@dataclass(frozen=True)
class Decision:
    """What this reply changes: the buttons under it, the framework row, and the record's outcomes."""

    prompts: list[SmartPrompt] = field(default_factory=list)
    technique: TechniqueState | None = None
    retire_technique: bool = False
    declined: list[str] = field(default_factory=list)
    finished: list[str] = field(default_factory=list)
    left: list[str] = field(default_factory=list)
    feelings_asked: bool = False
    end_check: bool = False
    refused: str | None = None


def stage_of(framework: Framework, reported: str | None, current: str | None) -> str | None:
    """The stage the reply reports, held to one step past where the framework stood; the starting turn opens the first
    stage only. No stage is ever skipped (muhammad, 2026-11-23). A stage of another framework is None."""
    stages = stages_of(framework)
    if reported not in stages:
        return None
    furthest = stages.index(current) + 1 if current in stages else 0
    return stages[min(stages.index(reported), furthest, len(stages) - 1)]


def next_step_closing(running: TechniqueState | None, count_after: int) -> bool:
    """Whether this turn is their NEXT_STEP_MESSAGES-th message in the next step, when code ends it whatever the reply
    says. Each exchange adds their message and Mani's reply."""
    return (running is not None and running.phase == NEXT_STEP
            and count_after - running.at_message_count >= 2 * NEXT_STEP_MESSAGES)


def offer_current(open_offer: TechniqueState, message_count: int) -> bool:
    """Whether the open offer is still what they are answering: at its lead-in, only while the lead-in is Mani's last
    reply. After a turn about something else (a safety exchange), the lead-in has passed and the offer lapses (the final
    review, 2026-11-18)."""
    return open_offer.phase != OFFERING or open_offer.at_message_count == message_count


def closing_due(reply: TurnReply, tap: TapEvent, closing_shown: bool) -> bool:
    """Whether a finishing reply may carry the closing buttons: never under a question, never on the goodbye after
    Finish for Now, and never twice running (the replay of 2026-11-23)."""
    return not (reply.text.rstrip().endswith("?") or tap.finishing or closing_shown)


def closing_buttons() -> list[SmartPrompt]:
    return [SmartPrompt(label=CLOSING_KEEP_CHATTING_LABEL),
            SmartPrompt(label=GO_TO_LIBRARY_LABEL, library=LibrarySection.HOME.value),
            SmartPrompt(label=FINISH_LABEL)]


def decide(
    reply: TurnReply, registry: Registry, *, thread_id: uuid.UUID, running: TechniqueState | None,
    open_offer: TechniqueState | None, tap: TapEvent, record: dict, guarded: bool, count_after: int,
    end_check_due: bool, end_check_asked: bool, person_messages: int, belief_settled: bool,
    closing_shown: bool = False, style: str = DEFAULT_STYLE,
) -> Decision:
    """The spec's guarantees, in order: a start, a running framework's move, an open offer's answer, a new offer, and
    the library. A guarded turn (a safety worry open or found) changes no framework state and makes no offer.
    `belief_settled`: a belief they took as theirs stands after this turn's reading, which any set's offer waits for."""
    base = Decision(declined=rec.declined(record), finished=rec.finished(record), left=rec.left(record))
    if guarded:
        return dataclasses.replace(base, refused="offer" if reply.action == "offer" else None)
    if tap.starting is not None:
        decision = _started(base, reply, tap.starting, thread_id, count_after)
    elif (open_offer is not None and tap.walk_through is None and tap.explain is None and tap.example is None
          and (offered := registry.get(open_offer.framework_id))
          and (open_offer.phase == STEPS or offer_current(open_offer, count_after - 2))
          and stage_of(offered, reply.stage, None)):
        decision = _started(base, reply, offered, thread_id, count_after)
    elif running is not None and (framework := registry.get(running.framework_id)):
        decision = _moved(base, reply, framework, running, end_check_due, end_check_asked, count_after, flow_of(style),
                          tap)
    elif open_offer is not None:
        offered = registry.get(open_offer.framework_id) if offer_current(open_offer, count_after - 2) else None
        decision = _answered_offer(base, open_offer, offered, tap, reply, count_after)
    elif reply.action == "feelings":
        decision = dataclasses.replace(base, prompts=feelings_buttons(flow_of(style).feelings), feelings_asked=True)
    elif reply.action == "finish" and closing_due(reply, tap, closing_shown):
        # The reply that ends a conversation brings the closing buttons, with or without a set (muhammad, 2026-11-23).
        decision = dataclasses.replace(base, prompts=closing_buttons())
    else:
        decision = base
    # An offer is refused while a set runs or is offered, and before their 3rd message: each is said in the facts first.
    # It is refused too until a belief fits, which the overseer judges in this same turn, so the facts cannot say it.
    # A re-offer that kept the open lead-in is that lead-in's answer, not a new offer.
    if not _kept_open(decision, open_offer):
        decision = _offer(decision, reply, registry, thread_id, count_after,
                          blocked=(running is not None or open_offer is not None or tap.starting is not None
                                   or person_messages < OFFER_FROM_MESSAGE or not belief_settled))
    if reply.action == "library" and not decision.prompts:
        decision = dataclasses.replace(decision, prompts=[
            SmartPrompt(label=GO_TO_LIBRARY_LABEL, library=LibrarySection.HOME.value)])
    return decision


def _started(base: Decision, reply: TurnReply, framework: Framework, thread_id, count_after: int) -> Decision:
    # The set always opens at its first stage; no stage is skipped (muhammad, 2026-11-23).
    phase = stages_of(framework)[0]
    return dataclasses.replace(base, technique=TechniqueState(
        thread_id=thread_id, framework_id=framework.id, outcome=TechniqueOutcome.ACCEPTED, phase=phase,
        at_message_count=count_after))


def _moved(base: Decision, reply: TurnReply, framework: Framework, running: TechniqueState, end_check_due: bool,
           end_check_asked: bool, count_after: int, flow: Flow, tap: TapEvent) -> Decision:
    if running.phase == FEELINGS and not flow.next_step:
        # Their answer to how they feel, tapped or typed, finishes the set. A reply that asks whether they would like to
        # think about one practical thing shows Yes and No and waits for the answer; any other reply closes.
        finished = [*base.finished, framework.id]
        if reply.text.rstrip().endswith("?"):
            return dataclasses.replace(base, finished=finished, prompts=yes_no_buttons(),
                                       technique=running.model_copy(update={"phase": PRACTICAL}))
        return dataclasses.replace(base, finished=finished, retire_technique=True, prompts=closing_buttons())
    if running.phase == PRACTICAL:
        # Yes gives the idea in the chat. No, or a reply that finishes, closes with the closing buttons, never under a
        # question.
        closes = (tap.practical is not True and (tap.practical is False or reply.action == "finish")
                  and not reply.text.rstrip().endswith("?"))
        return dataclasses.replace(base, retire_technique=True, prompts=closing_buttons() if closes else [])
    if running.phase == FEELINGS:
        # Their answer to how they feel, tapped or typed, retires the set. The closing buttons follow only a reply that
        # finishes: an answer that says something is still hard is picked up instead (the client, 2026-11-23).
        closing = reply.action == "finish" and not reply.text.rstrip().endswith("?")
        return dataclasses.replace(base, retire_technique=True, prompts=closing_buttons() if closing else [])
    if running.phase == NEXT_STEP:
        if reply.action in ("finish", "stop", "feelings") or next_step_closing(running, count_after):
            return dataclasses.replace(base, technique=running.model_copy(update={"phase": FEELINGS}),
                                       prompts=feelings_buttons(flow.feelings), feelings_asked=True)
        return base
    if reply.action == "stop" and not flow.next_step:
        return dataclasses.replace(base, declined=[*base.declined, framework.id], technique=running.model_copy(
            update={"outcome": TechniqueOutcome.DECLINED, "phase": None}))
    if reply.action == "stop":
        # Leaving a set part-way goes on to the next step, as its last stage does; it is left, never declined.
        return dataclasses.replace(base, left=[*base.left, framework.id], technique=running.model_copy(
            update={"phase": NEXT_STEP, "at_message_count": count_after}))
    on_last = running.phase == stages_of(framework)[-1]
    # A turn that reaches decide after the safety question was asked is one whose answer settled it: it closes the set.
    if on_last and (reply.action == "finish" or end_check_asked):
        if end_check_due and not end_check_asked:
            return dataclasses.replace(base, end_check=True)
        if not flow.next_step:
            # As on main: how they feel now, with the style's buttons; their answer finishes the set.
            return dataclasses.replace(base, technique=running.model_copy(update={"phase": FEELINGS}),
                                       prompts=feelings_buttons(flow.feelings), feelings_asked=True)
        # The new belief finishes the set and opens the next step, with no buttons.
        return dataclasses.replace(base, finished=[*base.finished, framework.id], technique=running.model_copy(
            update={"phase": NEXT_STEP, "at_message_count": count_after}))
    stage = stage_of(framework, reply.stage, running.phase)
    if stage is not None and stage != running.phase:
        return dataclasses.replace(base, technique=running.model_copy(update={"phase": stage}))
    return base


def _answered_offer(base: Decision, open_offer: TechniqueState, offered: Framework | None, tap: TapEvent,
                    reply: TurnReply, count_after: int) -> Decision:
    """Show me how's walk-through, Not sure's explanation and the example are followed by the start buttons. A clear no declines the offer. A typed answer to the
    lead-in that offers the same set again (they asked about it or are still deciding) keeps the lead-in and its three
    buttons (the client, 2026-11-20); any other answer lets the offer lapse."""
    if (tap.walk_through is not None or tap.explain is not None) and offered is not None and open_offer.phase == OFFERING:
        return dataclasses.replace(base, prompts=start_buttons(offered, with_example=True),
                                   technique=open_offer.model_copy(update={"phase": STEPS}))
    if tap.example is not None and offered is not None:
        return dataclasses.replace(base, prompts=start_buttons(offered, with_example=False))
    if reply.action == "stop":
        return dataclasses.replace(base, declined=[*base.declined, open_offer.framework_id], technique=open_offer.model_copy(
            update={"outcome": TechniqueOutcome.DECLINED, "phase": None}))
    if (offered is not None and open_offer.phase == OFFERING and not tap.set_aside and reply.action == "offer"
            and reply.framework == offered.id):
        return dataclasses.replace(base, prompts=lead_in_buttons(),
                                   technique=open_offer.model_copy(update={"at_message_count": count_after}))
    return dataclasses.replace(base, retire_technique=True)


def _kept_open(decision: Decision, open_offer: TechniqueState | None) -> bool:
    """Whether this reply kept the open lead-in rather than making an offer of its own."""
    return (open_offer is not None and decision.technique is not None
            and decision.technique.outcome is TechniqueOutcome.OFFERED and decision.technique.phase == OFFERING)


def _offer(decision: Decision, reply: TurnReply, registry: Registry, thread_id, count_after: int, *,
           blocked: bool) -> Decision:
    if reply.action != "offer":
        return decision
    allowed = (not blocked and reply.framework in registry and reply.framework not in decision.declined
               and not decision.finished and not decision.left)
    if not allowed:
        return dataclasses.replace(decision, refused="offer")
    return dataclasses.replace(
        decision, prompts=lead_in_buttons(), retire_technique=False,
        technique=TechniqueState(thread_id=thread_id, framework_id=reply.framework, outcome=TechniqueOutcome.OFFERED,
                                 phase=OFFERING, at_message_count=count_after))
