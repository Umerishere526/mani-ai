# ABOUTME: What code does with the turn's reply: the guarantees the model cannot be trusted with alone. Which offer is
# ABOUTME: made, how far a framework moves, when it starts, finishes or is declined, and which buttons are shown.

from __future__ import annotations

import dataclasses
import uuid
from dataclasses import dataclass, field

from mani.chat import phase, record as rec
from mani.chat.questions import WANTS_TO_STOP
from mani.chat.greeting import CONTINUE_CHATTING_LABEL, GO_TO_LIBRARY_LABEL
from mani.chat.repairs import feelings_buttons, offer_buttons, start_buttons
from mani.chat.reply import GATHER, TurnReply
from mani.chat.taps import TapEvent
from mani.chat.techniques import FEELINGS, OFFERING, STEPS, Registry, stages_of
from mani.llm.schema import LIBRARY_HOME, LibrarySection, SmartPrompt
from mani.models.rows import Framework, TechniqueOutcome, TechniqueState


# The person's message an offer may come with at the earliest, counted over the whole thread; the style tap is not one
# of theirs. No offer comes in the reply to their first message (Lolly, 2026-10-12, R1); no other count decides it
# (Lolly, 2026-11-20, R162; Manasa, 2026-12-14).
OFFER_FROM_MESSAGE = 2


@dataclass(frozen=True)
class Decision:
    """What this reply changes: the buttons under it, the framework row, and the record's outcomes."""

    prompts: list[SmartPrompt] = field(default_factory=list)
    technique: TechniqueState | None = None
    retire_technique: bool = False
    declined: list[str] = field(default_factory=list)
    finished: list[str] = field(default_factory=list)
    # The finished frameworks whose set ended because it was not helping (rec.UNHELPED).
    unhelped: list[str] = field(default_factory=list)
    # The frameworks an ask for practical help ended before the last stage, with the stage each stopped at
    # (rec.STOPPED_AT).
    stopped_at: dict[str, str] = field(default_factory=dict)
    # This reply ended a running set: by its feelings answer, or by saying it was not helping.
    ended_set: bool = False
    # This reply agrees the plan: code asks what feels most helpful in place of its question.
    asks_what_helped: bool = False
    # What code refused of the reply, each traced: "resource" (a Library title not in the list), "offer", "steps",
    # "finish" (a feelings check beside a question that is not about how they feel).
    refused: list[str] = field(default_factory=list)
    # The library section the conversation is closest to, or None while none is known; Go to Library opens it.
    library: str | None = None
    # The Library exercise the reply recommends, by its exact title, or None when it named none that exists.
    resource: str | None = None
    # With an offer made: what the reply said ABCDE would help them with. None when no offer was made.
    offer_purpose: str | None = None
    # An open offer they moved past without starting it.
    set_aside: bool = False
    # They chose to keep talking or said no to the offer: the framework is skipped and the practical possibilities
    # come next (muhammad, 2026-12-08).
    skips_framework: bool = False
    # An open offer answered with neither one of her labels nor a clear no, kept open once with its buttons again.
    kept_open: bool = False
    # The phase keys this reply moves on the record (phase.after_turn); empty while the phase holds.
    phased: dict = field(default_factory=dict)

    @classmethod
    def kept(cls, record: dict) -> Decision:
        """A decision that changes nothing: the record's frameworks declined, finished and ended as not helping."""
        return cls(declined=rec.declined(record), finished=rec.finished(record), unhelped=rec.unhelped(record),
                   stopped_at=rec.stopped_at(record))

    @property
    def concludes(self) -> bool:
        """This reply is the conclusion: it asks nothing, and the closing buttons follow it unless they were shown."""
        return self.phased.get(rec.PHASE) == phase.CONCLUSION


def stage_of(framework: Framework, reported: str | None, current: str | None) -> str | None:
    """The stage the reply reports, held to one step past where the framework stood. The starting turn opens the first
    stage only: the client's sequence asks every letter on its own reply. A stage of another framework is None."""
    stages = stages_of(framework)
    if reported not in stages:
        return None
    furthest = stages.index(current) + 1 if current in stages else 0
    return stages[min(stages.index(reported), furthest, len(stages) - 1)]


def offer_live(open_offer: TechniqueState, message_count: int) -> bool:
    """Whether the offer's buttons are under Mani's last reply, the reply that brought the thread to `message_count`:
    the only meaning of an open offer, for the facts and for code. After a reply with none (a safety exchange), the
    offer is no longer open (the final review, 2026-11-18)."""
    return open_offer.at_message_count == message_count


def set_aside_offer(record: dict, technique: TechniqueState | None, registry: Registry, *,
                    person_messages: int) -> TechniqueState | None:
    """The thread's framework row when it is an offer moved past (set aside, declined, or a set ended as not helping)
    that one of her labels typed now takes up again: never after a set worked through to its feelings check, and only
    where the record permits an offer (offer_permitted). None otherwise."""
    if (technique is None or technique.framework_id not in registry or not rec.on_ask_only(record)
            or rec.completed(record) or not offer_permitted(record, person_messages)):
        return None
    return technique


def offer_permitted(record: dict, person_messages: int) -> bool:
    """Whether the record lets an offer come with their `person_messages`-th message: from their OFFER_FROM_MESSAGE-th,
    and never where the framework is barred, the conversation is in the safety track, or a safety worry raised in it
    is still unresolved (the client's V2 safety protocol, Decision 2: no count of calm messages reopens it)."""
    return (person_messages >= OFFER_FROM_MESSAGE and not rec.offer_barred(record) and not rec.in_safety_track(record)
            and not rec.safety_unresolved(record))


def offer_due(record: dict, person_messages: int) -> bool:
    """Whether the offer is due on the reply to their `person_messages`-th message: Mani's last reply recorded a belief
    or troubling thought in their own words and did not say the framework would not help them now, the record permits
    an offer (offer_permitted), and none was made, set aside, declined or worked through. With no belief recorded it
    is never due (Lolly's four chats and the rerun of 2026-12-13: allowed to offer, Mani kept asking questions)."""
    return (bool(rec.belief_shown(record)) and not rec.unfit_last(record) and offer_permitted(record, person_messages)
            and not (rec.offer_made(record) or rec.on_ask_only(record) or rec.completed(record)))


# The areas Mani understands before a framework, beside the belief (reply.Understood), in the order they are named.
AREAS = ("happened", "tried", "at_stake", "affects", "wants")


def unknown_areas(reply: TurnReply) -> list[str]:
    """The areas this reply reports it does not know yet: those it left empty."""
    return [area for area in AREAS if not getattr(reply.signals.understood, area).strip()]


def offer_considers(record: dict, person_messages: int) -> bool:
    """Whether the reply a due offer comes on is first told what Mani does not know yet: its last reply reported an
    area unknown, and fewer than rec.OFFER_CONSIDERED_MOST replies have considered one."""
    return (offer_due(record, person_messages) and bool(rec.areas_unknown(record))
            and rec.offer_considered(record) < rec.OFFER_CONSIDERED_MOST)


def _with(ids: list[str], framework_id: str) -> list[str]:
    """`ids` with `framework_id` added once."""
    return ids if framework_id in ids else [*ids, framework_id]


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
    person_messages: int, resources: dict[str, str],
) -> Decision:
    """The spec's guarantees, in order: a start, a running framework's move, an open offer's answer, a new offer, the
    library, and the phase the reply moves to. `open_offer` is the offer whose buttons are under Mani's last reply
    (offer_live). A recommended exercise not in `resources` (matched in any case) is refused. A guarded turn (a safety
    worry open or found) changes no framework state, makes no offer and moves no phase. When they want to stop, a
    running or offered set stops too, and the close follows a reply that asks nothing (R95), unless the closing buttons
    were already shown."""
    # A conversation in the safety track is held on every turn to its end (muhammad, 2026-12-01).
    guarded = guarded or rec.in_safety_track(record)
    # Read before a wish to stop takes the reply's action: a plan gathered with a goodbye still waits for their return.
    gathers = reply.action == GATHER
    title = _resource_title(reply.resource, resources)
    recommended = resources.get(title) if title else None
    base = dataclasses.replace(Decision.kept(record), resource=title,
                               library=library_section(reply.library, record, recommended=recommended),
                               refused=["resource"] if reply.resource and title is None else [])
    now = phase.current(record, running, open_offer)
    better = phase.felt_better(now, reply.signals, tap.felt_better)
    if guarded:
        decision = _refused(base, "offer") if reply.action == "offer" else base
        return _phased(decision, reply, record, now=now, guarded=True, stopping=False, gathers=gathers,
                       felt_better=better, none_active=not registry.ids)
    stopping = reply.question.latest.strip().lower() == WANTS_TO_STOP
    if stopping:
        reply = reply.model_copy(update={"action": "stop", "stage": None})
    if tap.starting is not None:
        decision = _started(base, reply, tap.starting, thread_id, count_after)
    elif (open_offer is not None and not tap.set_aside and reply.action != "stop"
          and (offered := registry.get(open_offer.framework_id)) and reply.stage == stages_of(offered)[0]):
        # A typed yes to the open offer starts it only when the reply opens its first stage.
        decision = _started(base, reply, offered, thread_id, count_after)
    elif running is not None and (framework := registry.get(running.framework_id)):
        decision = _moved(base, reply, framework, running)
    elif open_offer is not None:
        decision = _answered_offer(base, open_offer, reply, registry, record=record, tapped_aside=tap.set_aside,
                                   count_after=count_after)
    else:
        decision = base
    # An offer is refused while a set runs or is offered, and where the record does not permit one: each is said in the
    # facts first.
    decision = _offer(decision, reply, registry, thread_id, count_after, record=record, person_messages=person_messages,
                      blocked=running is not None or open_offer is not None or tap.starting is not None)
    if reply.action == "library" and not decision.prompts:
        decision = dataclasses.replace(decision, prompts=[library_button(decision.library)])
    decision = _phased(decision, reply, record, now=now, guarded=False, stopping=stopping, gathers=gathers,
                       felt_better=better, none_active=not registry.ids)
    if stopping and rec.close_shown(record):
        decision = dataclasses.replace(decision, prompts=[])
    elif stopping:
        # The closing buttons show once in a conversation; the conclusion still comes if they carry on.
        closed = {**decision.phased, rec.CLOSE_SHOWN: True}
        if decision.resource and phase.worked_through(record, now):
            # A goodbye that recommends an exercise once something was worked through is the conclusion given.
            closed = {**closed, rec.CONCLUDED: True, rec.PHASE: phase.AFTER}
        decision = dataclasses.replace(decision, prompts=closing_buttons(decision.library), phased=closed)
    return decision


def _resource_title(named: str | None, resources: dict[str, str]) -> str | None:
    """The exact title of the Library exercise the reply named, matched in any case, or None when none matches."""
    folded = (named or "").strip().casefold()
    return next((title for title in resources if folded and title.casefold() == folded), None)


def _refused(decision: Decision, what: str) -> Decision:
    """The decision with `what` refused, alongside anything refused before it."""
    return dataclasses.replace(decision, refused=[*decision.refused, what])


def _phased(decision: Decision, reply: TurnReply, record: dict, *, now: str, guarded: bool, stopping: bool,
            gathers: bool, felt_better: bool, none_active: bool) -> Decision:
    """The decision with the phase keys this reply moves, and her buttons for the phase it enters: how they feel about
    the plan the reply gathered (`gathers`), or the close under the conclusion unless the closing buttons were already shown. A wish to stop
    (`stopping`) never enters effectiveness, since the close goes out in place of its buttons, and a set offered or
    started on this reply leaves a waiting plan waiting: their ask wins. Practical steps asked
    for in understand before the offer are refused, and the phase holds; with no framework active (`none_active`) the
    offer counts as barred."""
    after = phase.after_turn(record, now=now, signals=reply.signals, guarded=guarded, finished_set=decision.ended_set,
                             gathers=gathers, felt_better=felt_better, none_active=none_active, stopping=stopping,
                             offers_or_starts=decision.technique is not None)
    phased = {key: value for key, value in after.items() if record.get(key) != value}
    refused = not guarded and phase.steps_refused(record, now, reply.signals, gathers=gathers, none_active=none_active)
    if refused:
        decision = _refused(decision, "steps")
    if refused != rec.steps_refused(record) and not guarded:
        phased[rec.STEPS_REFUSED] = refused
    entered = phased.get(rec.PHASE)
    if entered == phase.TAKEAWAY:
        return dataclasses.replace(decision, phased=phased, asks_what_helped=True)
    if entered == phase.EFFECTIVENESS and phased.get(rec.FELT_BETTER):
        # They already said they feel better: her question on what helped, and no feelings buttons a second time.
        return dataclasses.replace(decision, phased=phased, asks_what_helped=True)
    if entered == phase.EFFECTIVENESS:
        return dataclasses.replace(decision, phased=phased, prompts=feelings_buttons())
    if entered == phase.CONCLUSION and not rec.close_shown(record):
        return dataclasses.replace(decision, phased=phased, prompts=closing_buttons(decision.library))
    return dataclasses.replace(decision, phased=phased)


def _started(base: Decision, reply: TurnReply, framework: Framework, thread_id, count_after: int) -> Decision:
    first = stage_of(framework, reply.stage, None) or stages_of(framework)[0]
    return dataclasses.replace(base, technique=TechniqueState(
        thread_id=thread_id, framework_id=framework.id, outcome=TechniqueOutcome.ACCEPTED, phase=first,
        at_message_count=count_after))


def _moved(base: Decision, reply: TurnReply, framework: Framework, running: TechniqueState) -> Decision:
    if reply.signals.not_helped:
        # Not helping, said inside the set or as its feelings answer (with a wish to stop or without), ends it: it comes
        # back only if they ask, and the conversation steps back.
        return dataclasses.replace(base, finished=_with(base.finished, framework.id), retire_technique=True,
                                   unhelped=_with(base.unhelped, framework.id), ended_set=True)
    if running.phase == FEELINGS:
        # Their answer to how they feel, tapped or typed, closes the set as worked through; the practical phase follows,
        # not the close.
        return dataclasses.replace(base, finished=_with(base.finished, framework.id), retire_technique=True,
                                   unhelped=[fid for fid in base.unhelped if fid != framework.id], ended_set=True)
    if reply.action == "stop":
        return dataclasses.replace(base, declined=_with(base.declined, framework.id), technique=running.model_copy(
            update={"outcome": TechniqueOutcome.DECLINED, "phase": None}))
    # A finish with ready_for_steps ends the set for the practical options they agreed to explore (her Workplace
    # conversations); any other finish opens the feelings check, on any stage: they may have what they came for before
    # the last one.
    # Help they asked for outright ends the set on any stage, and it counts as done: no framework is offered again
    # (muhammad, 2026-12-08). Before the last stage, where it stopped is kept: when the belief comes back, Mani takes
    # it up in conversation from there (muhammad, 2026-12-09).
    if reply.action == "finish" and (reply.signals.ready_for_steps or reply.signals.asks_for_help):
        cut_short = reply.signals.asks_for_help and running.phase != stages_of(framework)[-1]
        stopped = {**base.stopped_at, framework.id: running.phase} if cut_short else base.stopped_at
        return dataclasses.replace(base, finished=_with(base.finished, framework.id), retire_technique=True,
                                   unhelped=[fid for fid in base.unhelped if fid != framework.id], ended_set=True,
                                   stopped_at=stopped)
    if reply.action == "finish" and reply.question.ask.strip() and reply.question.intent.strip() != "feeling":
        # Her three buttons answer how they feel. A reply that asks about anything else stays on its stage: Mani is
        # still with what they just said, and the feelings check waits for the reply that asks it.
        return _refused(base, "finish")
    if reply.action == "finish":
        return dataclasses.replace(base, technique=running.model_copy(update={"phase": FEELINGS}),
                                   prompts=feelings_buttons())
    stage = stage_of(framework, reply.stage, running.phase)
    if stage is not None and stage != running.phase:
        return dataclasses.replace(base, technique=running.model_copy(update={"phase": stage}))
    return base


def _answered_offer(base: Decision, open_offer: TechniqueState, reply: TurnReply, registry: Registry, *,
                    record: dict, tapped_aside: bool, count_after: int) -> Decision:
    """An open offer answered without starting it: a clear no declines it, and Keep chatting, tapped, typed or said in
    their own words (Lolly, 2026-12-02), or an outright ask for practical help, retires it with no buttons. Any other answer keeps it open once, at the same step with the same buttons under the reply that answers
    it; the next such answer retires it (spec 5.3). Declined or retired, it is set aside, so no offer comes again unless
    they ask."""
    if reply.action == "stop":
        return dataclasses.replace(base, set_aside=True, skips_framework=True,
                                   declined=_with(base.declined, open_offer.framework_id),
                                   technique=open_offer.model_copy(
                                       update={"outcome": TechniqueOutcome.DECLINED, "phase": None}))
    framework = registry.get(open_offer.framework_id)
    skips = tapped_aside or reply.signals.keeps_chatting or reply.signals.asks_for_help
    if skips or rec.offer_kept(record) or framework is None:
        return dataclasses.replace(base, set_aside=True, retire_technique=True, skips_framework=skips)
    return dataclasses.replace(
        base, kept_open=True, prompts=start_buttons(framework) if open_offer.phase == STEPS else offer_buttons(),
        technique=open_offer.model_copy(update={"at_message_count": count_after}))


def _offer(decision: Decision, reply: TurnReply, registry: Registry, thread_id, count_after: int, *, record: dict,
           person_messages: int, blocked: bool) -> Decision:
    """The offer the reply makes is accepted when nothing blocks it and the record permits it (offer_permitted); after
    one was set aside or declined, or a set ended as not helping, only when they ask for the framework; never after a
    set they worked through to its feelings check; and never in a reply that says it would not help them now."""
    if reply.action != "offer":
        return decision
    welcome = not rec.on_ask_only(record) or reply.signals.asks_for_framework
    allowed = (not blocked and welcome and offer_permitted(record, person_messages)
               and reply.framework in registry and not rec.completed(record) and not reply.signals.framework_unfit)
    if not allowed:
        return _refused(decision, "offer")
    return dataclasses.replace(
        decision, prompts=offer_buttons(), retire_technique=False, offer_purpose=reply.signals.offer_purpose.strip(),
        technique=TechniqueState(thread_id=thread_id, framework_id=reply.framework, outcome=TechniqueOutcome.OFFERED,
                                 phase=OFFERING, at_message_count=count_after))
