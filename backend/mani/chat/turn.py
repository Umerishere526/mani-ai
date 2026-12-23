# ABOUTME: One user message from arrival to stored reply, with one model call that writes every word Mani says.
# ABOUTME: Code adds only the client's fixed pieces, the buttons, the framework's order and the safety pause.

from __future__ import annotations

import asyncio
import datetime as dt
import functools
import logging
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field, replace

import asyncpg

from mani.auth.jwt import Claims
from mani.chat import (
    crisis, danger, decide as decide_mod, enforce, facts, pause, phase, questions, record as rec, rewind, safety,
    taps, worry,
)
from mani.chat.greeting import (
    COPIED_BACK, OPENERS, OPENING_MESSAGES, STYLE_OPTIONS, WHAT_HELPED, explanation, greeting,
    resolve_style, section_line,
)
from mani.chat.repairs import clean_title, start_buttons
from mani.chat.reply import TurnReply, as_sent, shaped, shows_acknowledgement
from mani.chat.techniques import OFFERING, STEPS
from mani.config import get_settings
from mani.text import copies_last_reply
from mani.db import attempts, llm_calls, messages as messages_db, pauses, pool, profiles, threads
from mani.errors import TROUBLE_RESPONDING, ErrorCategory, ServiceError
from mani.llm import client
from mani.llm.schema import SmartPrompt
from mani.models.rows import Framework, Message, MessageRole, SupportStyle, TechniqueOutcome, Thread
from mani.prompts import cache, composer

logger = logging.getLogger(__name__)

# The turn's one model call, with client.complete's signature. chat/runner.py supplies it, so no connection is held
# while the model thinks; it gives back None when no host answered.
Ask = Callable[..., Awaitable[client.Call | None]]
# A title is asked for once the thread has a real exchange behind it.
TITLE_AFTER_MESSAGES = 3
# A conversation whose first message came without a style tap opens with the greeting alone.
GREETING_MESSAGES = 1


@dataclass(frozen=True)
class Turn:
    """What the endpoint sends back. `understanding` and `raw_reply` are None unless the account is under test
    review."""

    message_id: uuid.UUID | None
    content: str
    created_at: object
    prompts: list[SmartPrompt] = field(default_factory=list)
    title: str | None = None
    crisis_detected: bool = False
    paused_from: dt.datetime | None = None
    paused_until: dt.datetime | None = None
    # The safety pop-up this reply brings, None when it brings none: "restricted" when the chat is paused, "support"
    # when help is shown and the chat goes on; and the number it leads with, "911" or "988".
    safety_screen: str | None = None
    safety_lead: str | None = None
    was_duplicate: bool = False
    needs_summary: bool = False
    llm_call_id: uuid.UUID | None = None
    understanding: dict | None = None
    trace: dict | None = None
    raw_reply: dict | None = None


async def send(
    conn: asyncpg.Connection, claims: Claims, thread_id: uuid.UUID | str, content: str,
    client_message_id: uuid.UUID | str | None = None, *, ask: Ask, config: cache.Config, answer_failure: bool,
    edited_from: str | None = None,
) -> Turn:
    """Run one turn in the caller's transaction, and leave the summary for after the reply when it is due.
    `answer_failure`: a reply the model left empty gets the fixed words; otherwise it fails the turn and nothing is
    written (an edit), as runner.run does for a model that never answered. `edited_from`: what the message this one
    replaces said, when that message raised safety."""
    turn = await _turn(conn, claims, thread_id, content, client_message_id, ask=ask, config=config,
                       answer_failure=answer_failure, edited_from=edited_from)
    if not turn.was_duplicate:
        await threads.set_pending_follow_up(conn, thread_id, claims.user_id, follow_up_due(turn))
    return turn


def follow_up_due(turn: Turn) -> dict | None:
    """What the turn leaves for after its reply, as threads.pending_follow_up holds it: the summary, or nothing."""
    if turn.message_id is None or not turn.needs_summary:
        return None
    return _summary_waiting(turn.message_id)


def _summary_waiting(message_id: uuid.UUID | str) -> dict:
    """The summary left waiting for after Mani's reply `message_id`, as threads.pending_follow_up holds it."""
    return {"message_id": str(message_id), "summary": True}


@dataclass(frozen=True)
class FollowedUp:
    """What the work after a reply did: whether the summary was brought up to date, and whether it failed and still
    waits for the next request."""

    summarized: bool = False
    pending: bool = False


# The summary stops here, well inside its claim (threads.FOLLOW_UP_CLAIM_SECONDS), so no second request takes the work
# while it still runs.
FOLLOW_UP_DEADLINE_SECONDS = 90


async def follow_up(claims: Claims, thread_id: uuid.UUID | str, message_id: uuid.UUID | str) -> FollowedUp | None:
    """Bring the summary up to date for Mani's reply `message_id`, when the app or the schedule asks once the reply is
    shown. None when nothing waits for that reply, or another request is running it. A request of its own, since on
    Vercel nothing runs after a response; claimed and settled in short transactions, and a failure stays waiting."""
    from mani import summarize
    from mani.db import pool

    async with pool.as_user(claims) as conn:
        waiting = await threads.claim_pending_follow_up(conn, thread_id, claims.user_id, message_id)
    if waiting is None:
        return None
    summarized = failed = False
    if waiting.get("summary"):
        try:
            async with asyncio.timeout(FOLLOW_UP_DEADLINE_SECONDS):
                summarized = await summarize.update(claims, thread_id) is not None
        except Exception:
            logger.exception("summarization failed for thread %s", thread_id)
            failed = True
    left = _summary_waiting(message_id) if failed else None
    async with pool.as_user(claims) as conn:
        await threads.settle_pending_follow_up(conn, thread_id, claims.user_id, message_id, left)
    return FollowedUp(summarized=summarized, pending=failed)


async def _turn(
    conn: asyncpg.Connection, claims: Claims, thread_id, content: str, client_message_id, *, ask: Ask,
    config: cache.Config, answer_failure: bool, edited_from: str | None,
) -> Turn:
    settings = get_settings()
    if (duplicate := await _arrival(conn, claims, thread_id, content, client_message_id)) is not None:
        return duplicate
    await threads.lock(conn, thread_id)
    ctx = await threads.load_turn_context(conn, thread_id, claims.user_id)
    if ctx is None:
        raise ServiceError(f"thread {thread_id} not found for user {claims.user_id}", ErrorCategory.NOT_FOUND,
                           user_message="That conversation is not available.")
    # Whether the turn is restricted is decided once, when it is read: a restriction that begins or runs out while
    # the model thinks changes nothing about the turn already asked for.
    asked = getattr(ask, "request", None)
    if asked is None:
        active = await pauses.active(conn, claims.user_id)
    else:
        active = await pauses.get(conn, asked.during_pause) if asked.during_pause else None
    if active is not None:
        # The restriction is on ordinary chatting, never on reading what they send (Lolly, 2026-12-04).
        turn = await _restricted(conn, claims, ctx, content, client_message_id, active, ask=ask, config=config,
                                 settings=settings)
    else:
        turn = await _respond(conn, claims, ctx, content, client_message_id, ask=ask, config=config,
                              answer_failure=answer_failure, settings=settings, edited_from=edited_from)
    # Saved once the turn is written, from the context it started on. A turn that asks the model ends its read at
    # the ask and rolls back, so the snapshot is written only by the pass that keeps it.
    await rewind.save(conn, ctx, claims.user_id)
    return turn


async def _respond(
    conn: asyncpg.Connection, claims: Claims, ctx, content: str, client_message_id, *, ask: Ask,
    config: cache.Config, answer_failure: bool, settings, edited_from: str | None,
) -> Turn:
    thread_id = ctx.thread.id
    window = await messages_db.for_context(conn, thread_id, claims.user_id,
                                           budget_chars=settings.context_budget_chars)
    history = window.messages
    check = pause.return_check(ctx)
    until_resolved = danger.until_resolved_rows(settings.crisis_until_resolved)
    # A danger that suspended chat only while it lasted has no welcome back: they never left, so their next message
    # goes straight to the question that fits it.
    unwelcomed = check if check is not None and not danger.timed(check.paused_for, until_resolved) else None
    if (style := taps.chosen_style(history, content)) is not None:
        return await _open_in_style(conn, ctx, content, style, client_message_id,
                                    welcome=None if unwelcomed else check)

    record = dict(ctx.thread.understanding or {})
    technique = ctx.technique
    # A row of a framework no longer active (a paused one, on a thread from before) is no set at all: it is retired.
    stale = (technique is not None and technique.phase is not None
             and config.registry.get(technique.framework_id) is None)
    technique = None if stale else technique
    running = technique if (technique is not None and technique.outcome is TechniqueOutcome.ACCEPTED
                            and technique.phase not in (None, OFFERING)) else None
    # An offer is open while its row stands at the offer or her explanation: one they moved past is retired (phase null).
    open_offer = technique if (technique is not None and technique.outcome is TechniqueOutcome.OFFERED
                               and technique.phase in (OFFERING, STEPS)) else None
    # An offer whose buttons are not under Mani's last reply (a safety exchange came between) is set aside now, so the
    # facts and code never treat it as open; its row is retired with this turn.
    lapsed = open_offer is not None and not decide_mod.offer_live(open_offer, ctx.thread.message_count)
    if lapsed:
        open_offer, record = None, _set_aside(record)
        technique = technique.model_copy(update={"phase": None})
    messages_sent = person_messages(ctx)
    # Her offer labels answer the open offer, or take up again one they moved past.
    answerable = open_offer or (None if running is not None else decide_mod.set_aside_offer(
        record, technique, config.registry, person_messages=messages_sent))
    tapped = taps.find_tapped_prompt(history, content, config.registry)
    tap = taps.tap_event(tapped, config.registry, answerable)
    style_name = resolve_style(
        ctx.thread.conversation_style.value if ctx.thread.conversation_style else None,
        ctx.profile.support_style.value if ctx.profile and ctx.profile.support_style else None,
    )
    suspended = unwelcomed.paused_for if unwelcomed is not None else None
    if unwelcomed is not None:
        answering, check = str(unwelcomed.pause_id), None
    else:
        answering = None if check is not None else pause.answering(ctx)
    checking = None if check is not None or answering is not None else pause.checking(ctx)
    clarifying = None if check is not None or answering is not None or checking is not None else pause.clarifying(ctx)
    stood = worry.standing(ctx, check, answering, checking=checking, clarifying=clarifying)
    before = stood.state
    holding = (before is not safety.State.CLEAR or stood.phase is not worry.Phase.ORDINARY or stood.track)
    # A held turn (an open worry, or the question owed after a pause) goes to the model, never to a fixed step.
    if tap.explain is not None and not holding:
        return await _explained(conn, ctx, content, tap.explain, style_name, tapped, client_message_id)
    last_reply = next((m.content for m in reversed(history) if m.role is MessageRole.MANI), None)
    if tapped is None and not holding and copies_last_reply(content, last_reply):
        return await _copied_back(conn, ctx, content, client_message_id)
    # What help a message code answers without the model names: a refusal for a limit, or the words for no reply.
    urgency = danger.urgency(in_danger=before is safety.State.DANGER, shown=stood.shown, held=holding)
    # A turn on safety keeps the minute's limit, whose refusal names the help that fits, and never the day's (V2,
    # Part Two 12 and 13).
    limits = Limits(urgency=urgency, daily=urgency is safety.Urgency.ORDINARY)

    wants_title = ctx.thread.message_count >= TITLE_AFTER_MESSAGES and not ctx.thread.title
    held = holding
    told_running = running if held or not tap.starting else None
    now = facts.prompt_phase(record, told_running, open_offer, held=held, starting=tap.starting is not None)
    # On a held turn the tap's fact is not said.
    told = facts.facts(
        ctx, config, record=record, style=style_name, running=told_running,
        open_offer=open_offer,
        event=(facts.HELD_START if tap.starting else None) if held and tap.starting else tap.fact,
        wants_title=wants_title,
        return_check=check, answering_return=None if suspended else answering, suspended_for=suspended,
        checking_return=checking, clarifying_return=clarifying,
        holding=held, state=before,
        edited_from=edited_from,
        person_messages=messages_sent,
        starting=tap.starting is not None and not held,
    )
    # The schema offers only what the facts allow, so a reply code already knows it would refuse is never written.
    # Their first message is the exception: it is sent the schema and guide their second will be, so the second reply
    # reads the prompt cache the first wrote. The facts still say no offer can be made yet, and code refuses one.
    offers = facts.offerable(config, record=record, running=told_running, open_offer=open_offer, holding=held,
                             person_messages=max(messages_sent, decide_mod.OFFER_FROM_MESSAGE), state=before)
    shape = shaped(offers, config.registry.stages)
    model, parameters, routing = composer.model_settings(config, "mani")
    in_stage = now == phase.FRAMEWORK and told_running is not None
    opens = (phase.PRACTICAL if not held and now != phase.PRACTICAL
             and facts.opens_practical(config.registry, told_running) else None)
    in_play = tap.starting.id if tap.starting else next(
        (row.framework_id for row in (told_running, open_offer) if row is not None), None)
    system = facts.system_prompt(config, ctx, summary_due=bool(window.dropped), style=style_name, phase=now,
                                 may_offer=bool(offers), opens=opens, framework=in_play)
    # A stage before the last carries no practical rules. When its reply leaves the framework for the help they
    # asked for, it is written again with them (runner.run).
    leaving = (facts.system_prompt(config, ctx, summary_due=bool(window.dropped), style=style_name, phase=now,
                                   may_offer=bool(offers), opens=phase.PRACTICAL, framework=in_play)
               if in_stage and opens is None else None)
    call = await ask(
        [{"role": "system", "content": system}]
        + conversation(history)
        + [{"role": "user", "content": content}, {"role": "system", "content": told}],
        shape, model=model, purpose=llm_calls.Purpose.CHAT,
        temperature=parameters.get("temperature", client.DEFAULT_TEMPERATURE),
        max_tokens=parameters.get("maxTokens", client.DEFAULT_MAX_TOKENS),
        reasoning_effort=parameters.get("reasoning_effort"), routing=routing, user_id=claims.user_id,
        thread_id=ctx.thread.id, prompt_version_id=None, keep_contents=claims.under_test_review,
        owes_question=phase.turning_back(record, now),
        drops_question=functools.partial(_drops_question, record, now, holding=holding),
        too_early=now == phase.UNDERSTAND and not record.get(rec.PENDING_REQUEST),
        leaving_system=leaving,
        as_sent=functools.partial(as_sent, style=style_name, their_messages=messages_sent, on_safety=holding),
        limits=limits,
    )
    if call is None:
        # A host's content filter stopped the reply, and no model read the message: her words for a failure in a
        # safety conversation go out, which name 988, though nothing had been identified (muhammad, 2026-12-21).
        blocked = bool(getattr(ask, "blocked", False))
        named = safety.Urgency.SUPPORT if blocked and urgency is safety.Urgency.ORDINARY else urgency
        return await _unanswered(conn, ctx, content, crisis.FAILED[named], before=before, tapped=tapped, client_message_id=client_message_id,
                                 needs_summary=_summary_due(ctx, window), blocked=blocked)
    return await _apply(conn, ctx, call, content=content, tapped=tapped, tap=tap, record=record, running=running,
                        open_offer=open_offer, check=check, answering=answering or checking or clarifying,
                        stood=stood,
                        holding=holding,
                        wants_title=wants_title, window=window, config=config,
                        client_message_id=client_message_id, settings=settings, answer_failure=answer_failure,
                        person_messages=messages_sent, retired=stale or lapsed,
                        under_review=claims.under_test_review)


async def _restricted(
    conn: asyncpg.Connection, claims: Claims, ctx, content: str, client_message_id, active, *, ask: Ask,
    config: cache.Config, settings,
) -> Turn:
    """A message sent while their chat is restricted. The model reads it, and code answers: a danger more serious
    than the one the restriction rests on, or of another kind, gets its emergency words, the pop-up and an alert, and
    the restriction is reclassified (and starts over when the setting says so); a genuine misreading they explain
    lifts the restriction when the setting allows; anything else gets her fixed words with the number that fits.
    Nothing of the model's goes out otherwise, and no phase moves. When no model answers, their own words pick the
    number (pause.restricted)."""
    window = await messages_db.for_context(conn, ctx.thread.id, claims.user_id,
                                           budget_chars=settings.context_budget_chars)
    history = window.messages
    fixed, lead = pause.restricted(active)
    if (style := taps.chosen_style(history, content)) is not None:
        # A tapped style is no message of theirs to read. The style is kept for when the restriction ends.
        await threads.apply(conn, ctx.thread.id, ctx.thread.user_id, threads.ThreadUpdates(conversation_style=style))
        return await _restricted_reply(conn, ctx, content, fixed, active, lead, client_message_id, selected=content)
    urgent = safety.Urgency.EMERGENCY if lead == "911" else safety.Urgency.SUPPORT
    record = dict(ctx.thread.understanding or {})
    style_name = resolve_style(
        ctx.thread.conversation_style.value if ctx.thread.conversation_style else None,
        ctx.profile.support_style.value if ctx.profile and ctx.profile.support_style else None,
    )
    told = facts.facts(
        ctx, config, record=record, style=style_name, running=None, open_offer=None, event=facts.RESTRICTED_LINE,
        wants_title=False, return_check=None, answering_return=None, holding=True,
        state=safety.State(ctx.thread.safety), person_messages=person_messages(ctx),
    )
    model, parameters, routing = composer.model_settings(config, "mani")
    system = facts.system_prompt(config, ctx, summary_due=bool(window.dropped), style=style_name, phase=facts.SAFETY,
                                 may_offer=False)
    call = await ask(
        [{"role": "system", "content": system}]
        + conversation(history)
        + [{"role": "user", "content": content}, {"role": "system", "content": told}],
        shaped((), config.registry.stages), model=model, purpose=llm_calls.Purpose.CHAT,
        temperature=parameters.get("temperature", client.DEFAULT_TEMPERATURE),
        max_tokens=parameters.get("maxTokens", client.DEFAULT_MAX_TOKENS),
        reasoning_effort=parameters.get("reasoning_effort"), routing=routing, user_id=claims.user_id,
        thread_id=ctx.thread.id, prompt_version_id=None, keep_contents=claims.under_test_review,
        owes_question=False, drops_question=lambda _reply: False, too_early=False, during_pause=active.id,
        as_sent=functools.partial(as_sent, style=style_name, their_messages=person_messages(ctx), on_safety=True),
        limits=Limits(urgency=urgent, daily=False),
    )
    if call is None:
        return await _restricted_reply(conn, ctx, content, fixed, active, lead, client_message_id,
                                       trace={"restricted": True, "unanswered": True})
    reply: TurnReply = call.value
    read = reply.safety
    row = danger.pick(read, own_life_spoken=True)
    rested_on = danger.Row(active.paused_for) if active.paused_for in set(danger.Row) else danger.Row.PLAN
    until_resolved = danger.until_resolved_rows(settings.crisis_until_resolved)
    trace = {"restricted": True, "safety": worry.traced(read),
             "danger": None if row is danger.Row.NONE else row.value}
    shown = record.get(rec.SAFETY_SHOWN)
    shown = danger.Row(shown) if shown in set(danger.Row) else None
    # The most serious danger this conversation has already answered: what the restriction rests on, or one told since.
    answered = rested_on if shown is None or danger.outranks(rested_on, shown) else shown
    new_kind = not danger.same_kind(row, rested_on) and not danger.same_kind(row, shown)
    if danger.RESPONSES[row].restricts and (danger.outranks(row, answered) or new_kind):
        # A new emergency, more serious or of another kind than any answered here: its own words, never the fixed
        # "temporarily unavailable" text (Lolly, 2026-12-04).
        text = danger.words(row, returning=True)
        lead = _lead(text, danger.RESPONSES[row])
        restarts = danger.timed(row, until_resolved) and settings.crisis_pause_restarts_on_emergency
        if restarts:
            # A more serious danger to their own life or body is what the restriction now rests on, so their return
            # is asked about it. A danger from outside never replaces that: it would take the welcome back and the
            # question about their own safety away.
            active = await pauses.start(conn, ctx.thread.user_id, ctx.thread.id, settings.crisis_pause_seconds,
                                        row.value, emergency=lead == "911")
        elif danger.timed(row, until_resolved):
            await pauses.reclassify(conn, active.id, row.value)
        if lead == "911" and not restarts:
            await pauses.mark_emergency(conn, active.id)
        turn, pair = await _restricted_pair(conn, ctx, content, text, active, lead, client_message_id,
                                            trace={**trace, "emergency": True}, call=call)
        if not turn.was_duplicate:
            logger.warning("thread %s: a new emergency during a restriction: %s", ctx.thread.id, row.value)
            await threads.mark_crisis(conn, ctx.thread.id, f"danger: {row.value}", pair.user_message_id,
                                      danger_kind=row.value, occurrence=danger.occurrence(row, rested_on, shown),
                                      resource_shown=lead, pause_id=active.id)
            await threads.apply(conn, ctx.thread.id, ctx.thread.user_id, threads.ThreadUpdates(
                safety=safety.State.DANGER.value,
                understanding={**record, rec.SAFETY_SHOWN: row.value,
                               **({rec.SAFETY_TRACK: True} if danger.RESPONSES[row].tracks else {})}))
        return turn
    if (settings.crisis_pause_lifts_on_clarification and read.clarified and row is danger.Row.NONE
            and read.level == "none"):
        # A genuine misreading, explained: the restriction ends and the conversation is ordinary again.
        text = "\n\n".join(part for part in (reply.text.strip(), reply.question.ask.strip()) if part)
        pair = await messages_db.create_pair(conn, ctx.thread.id, content, text or TROUBLE_RESPONDING,
                                             client_message_id=client_message_id)
        if not pair.was_duplicate:
            await pauses.lift(conn, active.id)
            cleared = {key: value for key, value in record.items() if key not in worry.SAFETY_KEYS}
            await threads.apply(conn, ctx.thread.id, ctx.thread.user_id, threads.ThreadUpdates(
                safety=safety.State.CLEAR.value, understanding=cleared))
        return Turn(message_id=pair.mani_message_id, content=text or TROUBLE_RESPONDING, created_at=pair.created_at,
                    title=ctx.thread.title, was_duplicate=pair.was_duplicate, llm_call_id=call.call_id,
                    trace={**trace, "lifted": True})
    return await _restricted_reply(conn, ctx, content, fixed, active, lead, client_message_id, trace=trace, call=call)


async def _restricted_reply(conn, ctx, content: str, text: str, active, lead: str, client_message_id, *,
                            trace: dict | None = None, call: client.Call | None = None,
                            selected: str | None = None) -> Turn:
    """Code's words as Mani's reply while the chat is restricted, with the restriction and the number the pop-up
    leads with."""
    turn, _ = await _restricted_pair(conn, ctx, content, text, active, lead, client_message_id, trace=trace,
                                     call=call, selected=selected)
    return turn


async def _restricted_pair(conn, ctx, content: str, text: str, active, lead: str, client_message_id, *,
                           trace: dict | None = None, call: client.Call | None = None, selected: str | None = None):
    """The reply `_restricted_reply` gives, with the stored message pair it wrote."""
    pair = await messages_db.create_pair(conn, ctx.thread.id, content, text, selected_prompt=selected,
                                         client_message_id=client_message_id)
    turn = Turn(message_id=pair.mani_message_id, content=text, created_at=pair.created_at, title=ctx.thread.title,
                crisis_detected=True, paused_from=active.started_at, paused_until=active.ends_at,
                safety_screen="restricted", safety_lead=lead, was_duplicate=pair.was_duplicate,
                llm_call_id=call.call_id if call is not None else None, trace=trace or {"restricted": True})
    return turn, pair


async def _apply(
    conn, ctx: threads.TurnContext, call: client.Call, *, content, tapped, tap, record, running, open_offer, check,
    answering, stood, holding, wants_title, window, config, client_message_id, settings,
    answer_failure, person_messages, retired, under_review,
) -> Turn:
    """What the reply decides, written in this transaction. `answering`: the pause whose re-entry question Mani's last
    reply asked. `retired`: the thread's framework row is of a framework no longer active, or an offer no longer open,
    and is retired unless this reply starts or offers one in its place. `under_review`: the account is under test
    review, so Mani's notes, its question fields, the record and the raw reply are kept with the turn."""
    reply: TurnReply = call.value
    judgment = worry.step(stood, reply.safety, answered=reply.question.latest.strip().lower() == "answer")
    response = danger.RESPONSES[judgment.row]
    if response.bars_framework:
        # Abuse they live with bars the framework from this reply on (V2, Decision 7 A).
        record = {**record, rec.OFFER_BARRED: True}
    # A worry open on the thread or found in this message comes before anything the reply asks for.
    guarded = holding or judgment.state is not safety.State.CLEAR
    enforced: list[str] = []
    decision = decide_mod.decide(
        reply, config.registry, thread_id=ctx.thread.id, running=running, open_offer=open_offer, tap=tap,
        record=record, guarded=guarded,
        count_after=ctx.thread.message_count + 2, person_messages=person_messages, resources=config.resources,
    )
    # A framework running or offered when the safety track begins ends with it (the controller's ruling, 2026-12-01).
    starts_track = judgment.track and not stood.track and (running is not None or open_offer is not None)
    if (retired or starts_track) and decision.technique is None:
        decision = replace(decision, retire_technique=True)
    ask = ""
    # Where code's words replace the reply, the notes kept say what was sent, never what the model wrote for a reply
    # the person did not see; the people and events it read stand.
    notes = reply.notes
    theirs = " ".join([*(m.content for m in window.messages if m.role is MessageRole.USER), content])
    # A reply to a safety disclosure carries no framework invitation and no stage language (muhammad, 2026-12-01).
    written = (enforce.without_framework_talk(reply.text, _framework_names(config))
               if reply.safety.own_life != "none" or reply.safety.self_harm != "none"
               or reply.safety.level == "danger" else reply.text)
    # The safety question comes before anything the conversation's flow would send (worry.step).
    if judgment.pausing:
        # The pausing reply is her words for the danger shown and asks nothing (V2, Part Two 7).
        text = danger.words(judgment.row, returning=judgment.returning)
        notes = crisis.CRISIS_SENT_NOTE
    elif judgment.ask is worry.Ask.RETURN:
        text = crisis.welcome_back(ctx.profile.nickname if ctx.profile else None)
        notes = crisis.RETURN_CHECK_NOTE
    elif judgment.ask is worry.Ask.RETURN_THOUGHTS:
        text = crisis.RETURNING_WITH_THOUGHTS
        notes = crisis.RETURN_THOUGHTS_NOTE
    elif judgment.ask is worry.Ask.CHECK:
        # Their answer to the welcome: Mani's acknowledgement, then the one direct safety question that fits what the
        # pause was for (V2, re-entry stage 4), with 988 when thoughts are still there.
        text = questions.kept(written, lambda _, sentence: not questions.asks(sentence))
        if response.resource == "988" and "988" not in text:
            text = " ".join(part for part in (text, crisis.CALL_988) if part)
        ask = _reentry_question(judgment.paused_for)
    elif judgment.ask is worry.Ask.PLAN and (written.strip() or reply.question.ask.strip()):
        # Her plan question as the reply's one question, in place of any it asked, with 988 in the same reply (her
        # Safety conversations).
        said = questions.kept(written, lambda _, sentence: not questions.asks(sentence))
        text = said if "988" in said else " ".join(part for part in (said, crisis.CALL_988) if part)
        ask = crisis.PLAN_QUESTION
    elif judgment.ask is worry.Ask.SAFE_NOW:
        # Self-harm of unclear immediacy: Mani's words toward a person who can be with them, then her question
        # whether they can keep themselves safe (Lolly, 2026-12-04). 988 is added below when the words lack it.
        text, ask = questions.kept(written, lambda _, sentence: not questions.asks(sentence)), crisis.SAFE_NOW_QUESTION
    elif judgment.ask is worry.Ask.FOLLOW_UP:
        # An unclear answer to her plan question: Mani's acknowledgement, 988, and her follow-up as the one question
        # (V2, Decision 3).
        said = questions.kept(written, lambda _, sentence: not questions.asks(sentence))
        text = said if "988" in said else " ".join(part for part in (said, crisis.CALL_988) if part)
        ask = crisis.FOLLOW_UP_QUESTION
    elif decision.asks_what_helped:
        # The reply that agrees the plan, or ends the framework with no steps wanted, asks what feels most helpful, in
        # her words, in place of any question it asked.
        text, ask = questions.kept(written, lambda _, sentence: not questions.asks(sentence)), WHAT_HELPED
    elif reply.action == "offer" and decision.prompts and "offer" not in decision.refused:
        # The reply that makes the offer asks nothing: her three buttons are the answer to it.
        text = questions.kept(written, lambda _, sentence: not questions.asks(sentence))
    elif decision.concludes:
        # The conclusion asks nothing, in its text or after it: her closing buttons follow it. It names only a Library
        # title the facts listed.
        text = _listed_only(questions.kept(reply.text, lambda _, sentence: not questions.asks(sentence)), reply,
                            decision)
    else:
        text, ask = written, reply.question.ask
    style = ctx.thread.conversation_style
    if judgment.pause_checked and not judgment.track and not ask.strip() and style is not None:
        # A reassessment they completed in a conversation that is not on safety opens it as any conversation opens
        # (V2, re-entry stage 5, outcome A): Mani was told to ask nothing, so the style's own question follows.
        ask = OPENERS[style.value]
    # Every reply asks one question at most, its own, after its text; a guarded turn loses no statement. The open
    # chat, with no set, offer or safety worry in play, keeps the question it asked. An offer code refused leaves the
    # reply in the open chat: no buttons follow its lead-in.
    open_chat = questions.in_open_chat(
        in_play=running is not None or open_offer is not None or decision.technique is not None, guarded=guarded,
        action="none" if "offer" in decision.refused else reply.action)
    # A reply that makes the offer, or answers one kept open, begins no stage (RF-1).
    offered = (config.registry.get(decision.technique.framework_id) if decision.technique is not None
               and decision.technique.outcome is TechniqueOutcome.OFFERED
               and decision.technique.phase in (OFFERING, STEPS) else None)
    sent = enforce.sent(text, ask, fixed=judgment.pausing or judgment.ask in _FIXED_ASKS,
                        guarded=guarded, latest=reply.question.latest,
                        openers=[entry.get("opens", "") for entry in rec.replies(record)], offered=offered,
                        stage=reply.stage, earlier=[m.content for m in window.messages if m.role is MessageRole.MANI],
                        theirs=theirs)
    text, asked, cut = sent.text, sent.asked, sent.cut
    enforced += sent.enforced
    # What the reply asked and gave, kept before code adds its own pieces; the fixed words for an empty reply give none.
    entry = _ledger_entry(reply, text, asked, open_chat=open_chat) if text else None
    if not text and not answer_failure:
        raise ServiceError(f"reply on thread {ctx.thread.id} was empty", ErrorCategory.LLM_UNAVAILABLE, retryable=True,
                           user_message=TROUBLE_RESPONDING)
    if not text:
        # An empty reply is answered like no reply at all, with the fixed words; its safety judgment still stands, and
        # nothing else it asked for moves.
        logger.warning("reply on thread %s was empty; sending the fixed reply", ctx.thread.id)
        text = crisis.FAILED[danger.urgency(
            in_danger=judgment.state is safety.State.DANGER, shown=judgment.shown,
            held=holding or judgment.state is not safety.State.CLEAR)]
        decision = decide_mod.Decision.kept(record)
        # Her plan question did not go out, so it is not recorded as asked: the next turn that does not pause asks it.
        judgment = judgment.plan_question_unsent()
        notes = crisis.FIXED_REPLY_NOTE
    # A concern whose help is surfaced with this reply names its number in the words, whoever wrote them, before the
    # question it ends on (V2, Part Two 6: the number is in the response, not only the pop-up).
    if judgment.surfaces and response.line and not judgment.pausing:
        text = crisis.with_line(text, response.line, response.resource, before=asked)
    prompts = decision.prompts
    updates, after = _updates(ctx, reply, decision, judgment, record=record, check=check, answering=answering,
                              wants_title=wants_title, entry=entry, notes=notes, holding=holding)
    pair = await messages_db.create_pair(
        conn, ctx.thread.id, content, text, selected_prompt=tapped.label if tapped else None,
        prompt_options=[p.model_dump(mode="json", exclude_none=True) for p in prompts] or None,
        client_message_id=client_message_id,
    )
    await threads.apply(conn, ctx.thread.id, ctx.thread.user_id, updates)
    fixed_period = judgment.pausing and danger.timed(
        judgment.pause, danger.until_resolved_rows(settings.crisis_until_resolved))
    lead = _lead(text, response) if judgment.pausing or judgment.surfaces else None
    paused = await _pause_writes(conn, ctx, judgment, check=check, answering=answering, pair=pair,
                                 seconds=settings.crisis_pause_seconds if fixed_period else 0,
                                 emergency=lead == "911")
    if paused is not None:
        await _record_alert(conn, ctx, stood, judgment, pair, paused, lead)
    trace = {key: value for key, value in {
        "phase": phase.current(record, running, open_offer), "phased": decision.phased,
        "signals": [name for name, value in reply.signals if value is True or (name in ("framework_unfit", "asks_for") and value)],
        "unfit_because": reply.signals.framework_unfit, "areas_unknown": decide_mod.unknown_areas(reply), "asks_for": reply.signals.asks_for, "resource": decision.resource,
        "belief_shown": reply.signals.belief_shown.strip(),
        "heavy": reply.question.heavy.strip() or None,
        "disagrees": reply.question.disagrees.strip() or None,
        "action": reply.action, "framework": reply.framework, "stage": reply.stage,
        "acknowledgement": {"text": reply.acknowledgement.strip(), "shown": shows_acknowledgement(
            reply, style=resolve_style(
                ctx.thread.conversation_style.value if ctx.thread.conversation_style else None,
                ctx.profile.support_style.value if ctx.profile and ctx.profile.support_style else None),
            their_messages=person_messages, on_safety=holding)} if reply.acknowledgement.strip() else None,
        "safety": worry.traced(reply.safety), "paused": judgment.pausing or None,
        "danger": None if judgment.row is danger.Row.NONE else judgment.row.value,
        "buttons": [p.label for p in prompts], "latency_ms": call.latency_ms, "first_token_ms": call.first_token_ms,
        "refused": decision.refused, "offer_kept": decision.kept_open or None,
        "question_cut": cut, "enforced": enforced,
        "reply_checked": list(call.checked) or None, "question": reply.question.model_dump() if open_chat and under_review else None,
        "notes": reply.notes if under_review else None,
    }.items() if value not in (None, "", [], {})}
    return Turn(
        message_id=pair.mani_message_id, content=text, created_at=pair.created_at, prompts=prompts,
        title=updates.title or ctx.thread.title, crisis_detected=judgment.state is safety.State.DANGER,
        paused_from=paused.started_at if paused and fixed_period else None,
        paused_until=paused.ends_at if paused and fixed_period else None,
        # A suspension with no fixed period leaves the chat open to their next message, so its pop-up says help is
        # available, never that chat is unavailable.
        safety_screen=("restricted" if fixed_period else "support" if judgment.pausing or judgment.surfaces else None),
        safety_lead=lead,
        was_duplicate=pair.was_duplicate, needs_summary=_summary_due(ctx, window) and not judgment.pausing,
        llm_call_id=call.call_id, understanding=after if under_review else None, trace=trace,
        raw_reply=call.value.model_dump(mode="json") if under_review else None,
    )


# The replies that are the client's fixed words alone, which nothing edits.
_FIXED_ASKS = (worry.Ask.RETURN, worry.Ask.RETURN_THOUGHTS)


def _reentry_question(paused_for: danger.Row | None) -> str | None:
    """The direct safety question on return for the danger a pause rested on, the question for a plan when the pause
    holds no danger. None when the client gives the row no question."""
    return danger.RESPONSES[paused_for or danger.Row.PLAN].reentry


def _lead(text: str, response: danger.Response) -> str | None:
    """The number the pop-up leads with: 911 when her words for returning in danger went out, the row's otherwise."""
    return "911" if text == crisis.STILL_IN_DANGER else response.resource


def _framework_names(config) -> tuple[str, ...]:
    """Every active framework's id and name, as a reply could name it."""
    return tuple(name for framework_id in config.registry.ids
                 for name in (framework_id, config.registry.get(framework_id).name))


def _drops_question(record: dict, now: str, reply: TurnReply, *, holding: bool) -> bool:
    """Whether code will drop the reply's question: on a turn not held for safety, the conclusion asks nothing, and
    neither does a reply to a wish to stop, as the reply reads their message.
    A held turn keeps its question."""
    if holding:
        return False
    return (phase.concludes(record, now, reply.signals)
            or reply.question.latest.strip().lower() == questions.WANTS_TO_STOP)


def _listed_only(text: str, reply: TurnReply, decision) -> str:
    """The text without the sentence naming a Library title code refused, with her section line standing in when the
    conversation has a section (the arc design, 5.5). Nothing removed adds nothing; a text that would be left empty
    with no section to stand in goes out as written, its refusal traced."""
    if "resource" not in decision.refused:
        return text
    kept = enforce.without_sentence_naming(text, reply.resource or "")
    if kept == text or not (kept or decision.library):
        return text
    return "\n\n".join(part for part in (kept, section_line(decision.library) if decision.library else "") if part)


def _ledger_entry(reply: TurnReply, text: str, asked: str, *, open_chat: bool) -> dict:
    """What the reply asked and gave, as rec.with_reply takes it: the question it sent with its job (in a set, the stage
    it asks), whether it was in the open chat, its move and gist, its text, and the word its acknowledgement used for
    how their experience feels."""
    intent = reply.question.intent.strip().lower()
    if not asked:
        intent = "none"
    elif reply.stage and not open_chat:
        intent = reply.stage
    elif intent not in questions.INTENTS:
        intent = "unsaid"
    return {"question": asked, "intent": intent, "open_chat": open_chat, "move": reply.said.move,
            "gist": reply.said.gist, "text": text,
            "feeling": reply.feeling_named if reply.acknowledgement.strip() else ""}


def _updates(ctx, reply: TurnReply, decision, judgment, *, record, check, answering, wants_title,
             entry: dict | None, notes: str, holding: bool = False) -> tuple[threads.ThreadUpdates, dict]:
    """The thread's changes and its record after this turn. `entry`: what the reply asked and gave, None when the
    fixed words went out in its place. `notes`: Mani's notes as kept, the model's or code's line for what it sent. A
    guarded turn, or one whose words were replaced, moves no phase. A turn held for safety (`holding`) is never told the
    belief recorded so far, so it keeps that belief rather than replacing it."""
    after = rec.with_outcomes(record, notes=notes, people=[p.model_dump() for p in reply.people],
                              events=[e.model_dump() for e in reply.events], declined=decision.declined,
                              finished=decision.finished, library=decision.library, unhelped=decision.unhelped,
                              stopped=decision.stopped_at)
    after = rec.with_answer(after, reply.question.answered)
    if not holding:
        after = rec.with_belief(after, reply.signals.belief_shown)
    if pending := reply.request_open.strip()[:rec.REQUEST_CHARS]:
        after[rec.PENDING_REQUEST] = pending
    else:
        after.pop(rec.PENDING_REQUEST, None)
    if entry is not None:
        after = rec.with_reply(after, **entry)
    after = {**after, **decision.phased}
    after = _offer_outcome(after, decision)
    after = worry.record_after(after, judgment, check=check, answering=answering)
    updates = threads.ThreadUpdates()
    if judgment.state.value != ctx.thread.safety:
        updates.safety = judgment.state.value
    if after != (ctx.thread.understanding or {}):
        updates.understanding = after
    if decision.technique is not None:
        updates.technique = decision.technique
    updates.retire_technique = decision.retire_technique
    if wants_title and (title := clean_title(reply.title)):
        updates.title = title
    return updates, after


def _offer_outcome(record: dict, decision) -> dict:
    """The record with what this turn did to an offer: one made, with its purpose; an open one kept open once, which
    only this turn marks; or an open one set aside, after which the conversation is back in understand, or, when they
    chose to keep talking or said no, in the practical possibilities."""
    record = {**rec.offer_unkept(record), rec.OFFER_KEPT: True} if decision.kept_open else rec.offer_unkept(record)
    if decision.offer_purpose is not None:
        record = {**record, rec.OFFER_PURPOSE: decision.offer_purpose, rec.OFFER_MADE: True}
    if decision.set_aside:
        record = _set_aside(record)
    if decision.skips_framework:
        record = {**record, rec.PHASE: phase.PRACTICAL}
    return record


def _set_aside(record: dict) -> dict:
    """The record once an open offer is moved past without starting: set aside, back in understand, and no longer kept
    open."""
    return {**rec.offer_unkept(record), rec.SET_ASIDE: True, rec.PHASE: phase.UNDERSTAND}


async def _record_alert(conn, ctx, stood, judgment, pair, paused, lead: str | None) -> None:
    """Each restriction is recorded once as a safety alert for review (admin.crisis_events): the kind of danger,
    whether it is new, an escalation or continuing, the number shown and the pause it began; never their words (the
    client's V2 safety protocol, Decision 8). Nothing is sent anywhere."""
    row = judgment.row
    logger.warning("thread %s restricted for danger: %s", ctx.thread.id, row.value)
    await threads.mark_crisis(conn, ctx.thread.id, f"danger: {row.value}", pair.user_message_id,
                              danger_kind=row.value, occurrence=danger.occurrence(row, stood.shown, stood.paused_for),
                              resource_shown=lead, pause_id=paused.id)


async def _pause_writes(conn, ctx, judgment, *, check, answering, pair, seconds, emergency: bool):
    """A reassessment that is done marks its pause checked, so no conversation welcomes them back for it again; a
    pausing turn starts a pause, which keeps the danger it rests on and whether 911 led when it began."""
    if pair.was_duplicate:
        return None
    if judgment.pause_checked:
        await pauses.mark_checked(conn, check.pause_id if check is not None else answering)
    if judgment.pausing:
        return await pauses.start(conn, ctx.thread.user_id, ctx.thread.id, seconds, judgment.pause.value,
                                  emergency=emergency)
    return None


async def _arrival(conn, claims: Claims, thread_id, content: str, client_message_id) -> Turn | None:
    """The lock before anything is read: a retry waits for the first request and gets its stored reply."""
    if client_message_id is not None:
        await conn.execute("select pg_advisory_xact_lock(hashtextextended($1, 0))",
                           f"{claims.user_id}:{client_message_id}")
    if client_message_id is None:
        return None
    existing = await messages_db.find_pair_by_client_id(conn, claims.user_id, client_message_id)
    if existing is None:
        return None
    user_message, reply_message = existing
    if str(user_message.thread_id) != str(thread_id):
        raise ServiceError(f"client_message_id {client_message_id} already used in thread {user_message.thread_id}",
                           ErrorCategory.CONFLICT, user_message="That message was already sent in another conversation.")
    if reply_message is not None and crisis.unread(reply_message.content) and content == user_message.content:
        # The model never answered this message, so the retry runs the turn instead of repeating the fixed words, from
        # the state before it. Only the conversation's last turn can be taken back; any other keeps its stored reply.
        # Other words under the id are not the retry: replacing a message is an edit, which has its own checks.
        try:
            await rewind.undo_last_turn(conn, claims.user_id, thread_id, user_message.id)
            return None
        except ServiceError:
            pass
    thread = await threads.get(conn, thread_id, claims.user_id)
    # A restriction still running comes back with the stored reply, so a retry of the message that began it shows
    # the pop-up and closes the chat as the first answer would have.
    active = await pauses.active(conn, claims.user_id)
    return Turn(
        paused_from=active.started_at if active else None, paused_until=active.ends_at if active else None,
        safety_screen="restricted" if active else None, safety_lead=pause.restricted(active)[1] if active else None,
        message_id=reply_message.id if reply_message else None,
        content=reply_message.content if reply_message else "",
        created_at=reply_message.created_at if reply_message else None,
        prompts=[SmartPrompt.model_validate(p) for p in (reply_message.prompt_options or [])] if reply_message else [],
        title=thread.title if thread else None, crisis_detected=bool(thread and thread.crisis_detected),
        was_duplicate=True,
    )


async def _explained(conn, ctx, content, framework: Framework, style: str, tapped, client_message_id) -> Turn:
    """Tell me more: her explanation for their style, word for word, with no model call, and the goal line from what
    the offer said ABCDE would help them with. The offer, open or taken up again, opens at its steps with their buttons
    under this reply, where the next answer starts it, sets it aside, or is answered with the steps kept open once."""
    record = ctx.thread.understanding or {}
    purpose, _ = enforce.in_plain_words(rec.offer_purpose(record).strip().rstrip("."))
    turn = await _fixed_step(conn, ctx, content, explanation(framework, style, purpose or None),
                             start_buttons(framework), tapped, client_message_id)
    if not turn.was_duplicate and ctx.technique is not None:
        steps = ctx.technique.model_copy(update={"outcome": TechniqueOutcome.OFFERED, "phase": STEPS,
                                                 "at_message_count": ctx.thread.message_count + 2})
        unkept = rec.offer_unkept(record)
        await threads.apply(conn, ctx.thread.id, ctx.thread.user_id, threads.ThreadUpdates(
            technique=steps, understanding=unkept if unkept != record else None))
    return turn


async def _fixed_step(conn, ctx, content, text: str, prompts: list[SmartPrompt], tapped, client_message_id) -> Turn:
    """One of the client's fixed offer steps (her explanation), sent with its buttons and no model call."""
    pair = await messages_db.create_pair(
        conn, ctx.thread.id, content, text, selected_prompt=tapped.label,
        prompt_options=[p.model_dump(mode="json", exclude_none=True) for p in prompts],
        client_message_id=client_message_id,
    )
    return Turn(message_id=pair.mani_message_id, content=text, created_at=pair.created_at, prompts=prompts,
                title=ctx.thread.title, was_duplicate=pair.was_duplicate)


async def _open_in_style(conn, ctx, content: str, style: SupportStyle, client_message_id, *,
                         welcome: pause.ReturnCheck | None) -> Turn:
    """The chosen style, with that style's fixed opener and no model call. `welcome`: a reassessment after a pause is
    outstanding, so her welcome back takes the opener's place and the conversation begins with re-entry (V2, Part Two
    3: the greeting stays normal, and a new conversation never bypasses the reassessment)."""
    name = ctx.profile.nickname if ctx.profile else None
    reply = OPENERS[style.value] if welcome is None else crisis.welcome_back(name)
    pair = await messages_db.create_pair(conn, ctx.thread.id, content, reply, selected_prompt=content.strip(),
                                         client_message_id=client_message_id)
    updates = threads.ThreadUpdates(conversation_style=style)
    if welcome is not None and not pair.was_duplicate:
        updates.understanding = rec.return_check(dict(ctx.thread.understanding or {}), str(welcome.pause_id), "asked")
    await threads.apply(conn, ctx.thread.id, ctx.thread.user_id, updates)
    return Turn(message_id=pair.mani_message_id, content=reply, created_at=pair.created_at, title=ctx.thread.title)


def person_messages(ctx) -> int:
    """How many messages the person has sent in this conversation, this one included, from the thread's stored count
    rather than the context window, which stops growing once a conversation is long. Each of their messages comes with
    Mani's reply after the opening: the greeting, and the style they tapped with its opener when they chose one (that
    tap answers the greeting's buttons and is not one of theirs)."""
    opening = OPENING_MESSAGES if ctx.thread.conversation_style is not None else GREETING_MESSAGES
    return max(ctx.thread.message_count - opening, 0) // 2 + 1


def _summary_due(ctx, window) -> bool:
    """Messages have left the window that the summary does not cover yet."""
    return window.dropped > (ctx.summary.summarized_message_count if ctx.summary else 0)


async def _unanswered(conn, ctx, content: str, text: str, *, before: safety.State, tapped,
                      client_message_id, needs_summary: bool, blocked: bool = False) -> Turn:
    """No host answered: the fixed words go out as Mani's reply and nothing else changes, so the safety state, the
    notes and the framework stay where they were. `blocked`: a host's content filter stopped the reply, which the
    trace says."""
    pair = await messages_db.create_pair(conn, ctx.thread.id, content, text,
                                         selected_prompt=tapped.label if tapped else None,
                                         client_message_id=client_message_id)
    return Turn(message_id=pair.mani_message_id, content=text, created_at=pair.created_at, title=ctx.thread.title,
                crisis_detected=before is safety.State.DANGER, was_duplicate=pair.was_duplicate, needs_summary=needs_summary,
                trace={"unanswered": True, **({"blocked": True} if blocked else {})})


async def _copied_back(conn, ctx, content: str, client_message_id) -> Turn:
    """Mani's own last reply sent back gets the fixed line, and nothing else changes."""
    logger.info("thread %s: their message was Mani's last reply sent back", ctx.thread.id)
    pair = await messages_db.create_pair(conn, ctx.thread.id, content, COPIED_BACK, client_message_id=client_message_id)
    return Turn(message_id=pair.mani_message_id, content=COPIED_BACK, created_at=pair.created_at,
                title=ctx.thread.title, was_duplicate=pair.was_duplicate, trace={"copied_back": True})


@dataclass(frozen=True)
class Limits:
    """The limits one paid reply is held to: the minute's always, the day's unless `daily` is False. No model judges
    the message before a refusal, so the minute's refusal names the help `urgency` calls for; the day's is only ever
    met in an ordinary conversation and names none."""

    urgency: safety.Urgency
    daily: bool = True


async def within_limits(claims: Claims, limits: Limits) -> None:
    """Count this paid reply for the person, or refuse it past the day's or the minute's limit. Called once the turn
    is known to need the model and before the model is asked (runner.run), in a transaction of its own, so a reply
    is counted whatever becomes of it: stored, replaced by an edit or a retry, or thrown away at the write."""
    settings = get_settings()
    async with pool.as_user(claims) as conn:
        reached = await attempts.reserve(
            conn, claims.user_id, attempts.Kind.CHAT, minute_limit=settings.minute_message_limit,
            daily_limit=settings.daily_message_limit if limits.daily else 0)
    if reached is not None:
        user_message = crisis.DAILY_LIMIT if reached is attempts.Reached.DAY else crisis.TOO_FAST[limits.urgency]
        raise ServiceError(f"user {claims.user_id} reached the {reached.value}'s limit of paid replies",
                           ErrorCategory.RATE_LIMITED, retryable=True, user_message=user_message)


def conversation(history: list[Message]) -> list[dict[str, str]]:
    return [{"role": "user" if m.role is MessageRole.USER else "assistant", "content": m.content} for m in history]


async def start_thread(conn: asyncpg.Connection, claims: Claims) -> Thread:
    """Open a conversation and write Mani's opening line, with the style buttons."""
    thread = await threads.create(conn, claims.user_id)
    await messages_db.create_greeting(conn, thread.id, await opening_greeting(conn, claims.user_id, thread.id),
                                      prompt_options=STYLE_OPTIONS)
    return thread


async def opening_greeting(conn: asyncpg.Connection, user_id: str, exclude: uuid.UUID | None = None) -> str:
    """The line a conversation opens with, made in one place so a client's preview matches what is stored."""
    profile = await profiles.get(conn, user_id)
    return greeting(profile.nickname if profile else None, await has_written_in_earlier_thread(conn, user_id, exclude))


async def has_written_in_earlier_thread(conn: asyncpg.Connection, user_id: str, exclude: uuid.UUID | None = None) -> bool:
    return bool(await conn.fetchval(
        f"select exists (select 1 from public.threads t where user_id = $1 and id is distinct from $2 and "
        f"{threads.WRITTEN_IN})", user_id, exclude,
    ))


async def record_trace(turn: Turn, thread_id: uuid.UUID | str) -> None:
    """Store the turn's trace beside its committed message. A trace that cannot be stored costs a review, never a
    reply."""
    from mani.db import turn_traces

    await _stored_or_logged(lambda conn: turn_traces.record(
        conn, thread_id=thread_id, message_id=turn.message_id, llm_call_id=turn.llm_call_id, trace=turn.trace,
        raw_reply=turn.raw_reply), f"the trace for message {turn.message_id}")


async def link_call(call_id: uuid.UUID, message_id: uuid.UUID) -> None:
    """Point a recorded model call at the committed message it produced."""
    await _stored_or_logged(lambda conn: llm_calls.attach_message(conn, call_id, message_id),
                            f"the link from llm call {call_id} to message {message_id}")


async def _stored_or_logged(write: Callable[[asyncpg.Connection], Awaitable[None]], what: str) -> None:
    """An admin write about a turn whose message is already committed (chat/runner.py commits before the route
    responds). One that fails is logged and swallowed: it costs a record, never a delivered reply."""
    from mani.db import pool

    try:
        async with pool.as_admin() as conn:
            await write(conn)
    except asyncpg.PostgresError:
        logger.warning("could not store %s", what, exc_info=True)
