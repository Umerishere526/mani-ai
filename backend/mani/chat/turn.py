# ABOUTME: One user message from arrival to stored reply: a style writer drafts every word Mani says and an overseer
# ABOUTME: reviews it; code adds only the client's fixed pieces, buttons, the framework's order and the safety pause.

from __future__ import annotations

import asyncio
import hashlib
import json
import datetime as dt
import logging
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Protocol

import asyncpg

from mani.auth.jwt import Claims
from mani.chat import (crisis, decide as decide_mod, facts, judged as judged_mod, pause, pipeline, reading,
                       record as rec, rewind, safety, taps)
from mani.chat.check import americanize, one_stage_line, questions
from mani.chat.greeting import (
    COPIED_BACK, FINISH_LABEL, STYLE_OPTIONS, greeting, openers, resolve_style,
)
from mani.chat.repairs import FEELINGS_QUESTION, clean_title, suggestion_buttons, without_dashes
from mani.chat.reply import Draft, Reading, Review, Safety, TurnReply
from mani.chat.techniques import FEELINGS, NEXT_STEP, OFFERING, STEPS, line_of, stages_of
from mani.config import get_settings
from mani.text import copies_last_reply
from mani.db import llm_calls, messages as messages_db, pauses, profiles, threads
from mani.errors import ErrorCategory, ServiceError
from mani.llm import client
from mani.llm.schema import SmartPrompt
from mani.models.rows import Message, MessageRole, SupportStyle, TechniqueOutcome, Thread
from mani.prompts import cache, composer

logger = logging.getLogger(__name__)


class Ask(Protocol):
    """The turn's replies: the writer's draft and the overseer's review of it (chat/pipeline.py). chat/runner.py
    supplies it, so no connection is held while the model thinks; it gives back None when no host answered.
    `failure_message`: what a failure says when it is raised instead of answered (an edit)."""

    async def __call__(self, requests: pipeline.Requests, *, failure_message: str | None) -> pipeline.Outcome | None:
        ...


# A title is asked for once the thread has a real exchange behind it.
TITLE_AFTER_MESSAGES = 3
# What a refused turn says when no danger was judged; runner.py says it for a reply that a newer message overtook.
STILL_ANSWERING = "Mani is still answering your last message. Please try again."
# The trace and the call link are written once the turn's message is committed, which happens after the response.
LINK_RETRY_ATTEMPTS = 5
LINK_RETRY_DELAY_SECONDS = 0.05


@dataclass(frozen=True)
class Turn:
    """What the endpoint sends back. The debug-only fields are None unless AI_DEBUG_MODE is on."""

    message_id: uuid.UUID | None
    content: str
    created_at: object
    prompts: list[SmartPrompt] = field(default_factory=list)
    title: str | None = None
    crisis_detected: bool = False
    paused_from: dt.datetime | None = None
    paused_until: dt.datetime | None = None
    was_duplicate: bool = False
    needs_summary: bool = False
    llm_call_id: uuid.UUID | None = None
    understanding: dict | None = None
    trace: dict | None = None
    raw_reply: dict | None = None


async def send(
    conn: asyncpg.Connection, claims: Claims, thread_id: uuid.UUID | str, content: str,
    client_message_id: uuid.UUID | str | None = None, *, ask: Ask, config: cache.Config, answer_failure: bool,
) -> Turn:
    """Run one turn in the caller's transaction, and leave the summary for after the reply when it is due.
    `answer_failure`: a reply the model left empty gets the fixed words; otherwise it fails the turn and nothing is
    written (an edit), as runner.run does for a model that never answered."""
    turn = await _turn(conn, claims, thread_id, content, client_message_id, ask=ask, config=config,
                       answer_failure=answer_failure)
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
    config: cache.Config, answer_failure: bool,
) -> Turn:
    settings = get_settings()
    if (duplicate := await _arrival(conn, claims, thread_id, client_message_id)) is not None:
        return duplicate
    await threads.lock(conn, thread_id)
    ctx = await threads.load_turn_context(conn, thread_id, claims.user_id)
    if ctx is None:
        raise ServiceError(f"thread {thread_id} not found for user {claims.user_id}", ErrorCategory.NOT_FOUND,
                           user_message="That conversation is not available.")
    await rewind.save(conn, ctx, claims.user_id)
    window = await messages_db.for_context(conn, thread_id, claims.user_id,
                                           budget_chars=settings.context_budget_chars)
    history = window.messages
    if (style := taps.chosen_style(history, content)) is not None:
        return await _open_in_style(conn, ctx, content, style, client_message_id)

    record = dict(ctx.thread.understanding or {})
    technique = ctx.technique
    running = technique if (technique is not None and technique.outcome is TechniqueOutcome.ACCEPTED
                            and technique.phase not in (None, OFFERING)) else None
    # An offer is open while its row stands at the lead-in or its start buttons: one they moved past is retired (phase null).
    open_offer = technique if (technique is not None and technique.outcome is TechniqueOutcome.OFFERED
                               and technique.phase in (OFFERING, STEPS)) else None
    tapped = taps.find_tapped_prompt(history, content)
    tap = taps.tap_event(tapped, config.registry, open_offer)
    style_name = resolve_style(
        ctx.thread.conversation_style.value if ctx.thread.conversation_style else None,
        ctx.profile.support_style.value if ctx.profile and ctx.profile.support_style else None,
    )
    check = pause.return_check(ctx)
    answering = None if check is not None else pause.answering(ctx)
    before = safety.State(ctx.thread.safety)
    holding = before is not safety.State.CLEAR or check is not None
    last_reply = next((m.content for m in reversed(history) if m.role is MessageRole.MANI), None)
    if tapped is None and not holding and copies_last_reply(content, last_reply):
        return await _copied_back(conn, ctx, content, client_message_id)
    if not holding:
        await within_limits(conn, claims.user_id, settings)

    wants_title = ctx.thread.message_count >= TITLE_AFTER_MESSAGES and not ctx.thread.title
    person_messages = _person_messages(history)
    end_check_asked = rec.end_check(record) == rec.END_CHECK_ASKED
    # The question after a framework's last stage holds the turn too, but its answer may close the set.
    held = holding and not end_check_asked
    given = dict(
        record=record, style=style_name, running=running if held or not tap.starting else None,
        open_offer=None if (tap.starting and not held) or (open_offer is not None and not decide_mod.offer_current(
            open_offer, ctx.thread.message_count)) else open_offer, wants_title=wants_title,
        return_check=check, answering_return=answering, end_check_asked=end_check_asked, holding=held,
        person_messages=person_messages, walking_through=(tap.walk_through is not None or tap.example is not None) and not held,
        next_step_closing=decide_mod.next_step_closing(running, ctx.thread.message_count + 2),
        confused=reading.confused(content),
    )
    # A stage stands behind the reply only while a set runs or is offered, or on the tap that starts one; a draft that
    # names one on any other turn goes back to the writer (pipeline.py).
    stage_allowed = given["running"] is not None or given["open_offer"] is not None or tap.starting is not None
    summary_due = bool(window.dropped)
    noted = facts.memory(record)
    their_message = {"role": "user", "content": content}
    earlier = tuple(m.content for m in history if m.role is MessageRole.MANI)
    asked = [question for reply in earlier for question in questions(reply)]
    writer_facts = facts.writer_facts(ctx, config, event=_event(tap, held=held, style=style_name, overseer=False),
                                      asked=asked, **given)
    overseer_facts = facts.overseer_facts(ctx, config, event=_event(tap, held=held, style=style_name, overseer=True),
                                          asked=asked, **given)

    def safety_subject(read: Safety) -> bool:
        judged = judged_mod.judge(before, read, record, return_check=check, answering_return=answering)
        return judged_mod.is_safety_subject(before, judged, return_check=check, answering_return=answering,
                                            end_check_asked=end_check_asked, held_start=bool(holding and tap.starting))

    their_messages = [*(m.content for m in history if m.role is MessageRole.USER), content]

    def offer_refused(draft: Draft, review: Review | None) -> bool:
        judgment = judged_mod.judge(before, review.safety if review is not None else None, record, return_check=check,
                                    answering_return=answering)
        applied = _applied_reading(record, review.reading if review is not None else None, judgment, their_messages,
                                   last_reply)
        return decide_mod.offer_refused(
            draft.action, draft.framework, config.registry, record,
            guarded=_guarded(judgment, holding, end_check_asked), running=running, open_offer=open_offer, tap=tap,
            count_after=ctx.thread.message_count + 2, stage=draft.stage, person_messages=person_messages,
            belief_settled=_belief_settled(record, applied))

    outcome = await ask(
        pipeline.Requests(
            writer=[{"role": "system", "content": facts.system_prompt(config, ctx, style=style_name,
                                                                      summary_due=summary_due)}]
            + ([{"role": "system", "content": noted}] if noted else [])
            + conversation(history) + [their_message, {"role": "system", "content": writer_facts}],
            overseer=[{"role": "system", "content": facts.overseer_prompt(config, ctx, summary_due=summary_due)}]
            + conversation(history) + [their_message, {"role": "system", "content": overseer_facts}],
            writer_settings=_call_settings(config, facts.WRITER_PROMPT, claims, ctx),
            overseer_settings=_call_settings(config, facts.OVERSEER_PROMPT, claims, ctx),
            safety_subject=safety_subject,
            stage_allowed=stage_allowed,
            earlier=earlier,
            offer_refused=offer_refused,
            verifier=[{"role": "system", "content": config.require(facts.VERIFIER_PROMPT).content}]
            + conversation(history) + [their_message, {"role": "system", "content": overseer_facts}],
            verifier_settings=_call_settings(config, facts.VERIFIER_PROMPT, claims, ctx),
            chat_texts=(*(m.content for m in history), content),
        ),
        # What a failure says when it is raised instead of answered (an edit): while a worry is open, how to reach help.
        failure_message=crisis.CRISIS_REPLY if holding else None,
    )
    if outcome is None:
        return await _unanswered(conn, ctx, content, crisis.CRISIS_REPLY if holding else crisis.TROUBLE_REPLY,
                                 before=before, tapped=tapped, client_message_id=client_message_id,
                                 needs_summary=_summary_due(ctx, window))
    return await _apply(conn, ctx, outcome, content=content, tapped=tapped, tap=tap, record=record, running=running,
                        open_offer=open_offer, check=check, answering=answering, before=before, holding=holding,
                        wants_title=wants_title, end_check_asked=end_check_asked, window=window, config=config,
                        client_message_id=client_message_id, settings=settings, answer_failure=answer_failure,
                        closing_shown=_closing_shown(history), style=style_name,
                        person_messages=person_messages, last_reply=last_reply,
                        their_messages=their_messages)


def _call_settings(config: cache.Config, prompt: str, claims: Claims, ctx: threads.TurnContext) -> dict:
    """client.complete's arguments for the agent whose prompt row is `prompt`, other than its messages, schema, purpose
    and budget."""
    model, parameters, routing = composer.model_settings(config, prompt)
    return {"model": model, "temperature": parameters.get("temperature", client.DEFAULT_TEMPERATURE),
            "max_tokens": parameters.get("maxTokens", client.DEFAULT_MAX_TOKENS),
            "reasoning_effort": parameters.get("reasoning_effort"), "routing": routing, "user_id": claims.user_id,
            "thread_id": ctx.thread.id, "prompt_version_id": None}


def _applied_reading(record: dict, read: Reading | None, judgment, their_messages: list[str],
                     last_reply: str | None) -> reading.Applied | None:
    """The overseer's reading with this turn's entries applied to the record's readings, which the record keeps
    untouched; none when there is no reading or the turn pauses."""
    if read is None or judgment.pausing:
        return None
    return reading.apply(record, read, their_messages=their_messages, last_reply=last_reply)


def _belief_settled(record: dict, applied: reading.Applied | None) -> bool:
    """Whether a belief they took as theirs stands after this turn's reading."""
    readings = applied.readings if applied is not None else reading.kept(record)
    return reading.settled_belief(readings) is not None


def _guarded(judgment, holding: bool, end_check_asked: bool) -> bool:
    """Whether a worry open on the thread or found in this message comes before anything the reply asks for, except
    the answer that settles the safety question after a framework's last stage: that one carries the close."""
    settles_end_check = end_check_asked and judgment.state_after is safety.State.CLEAR
    return (holding or judgment.state_after is not safety.State.CLEAR) and not settles_end_check


def _stage_line_of_the_move(text: str, decision, running, registry) -> str:
    """The reply with only the line of the stage the set reaches this turn; a reply with no set running keeps its
    text."""
    started = decision.technique
    if started is not None and started.outcome is not TechniqueOutcome.ACCEPTED:
        started = None
    if not text or (running is None and started is None):
        return text
    framework = registry.get((started or running).framework_id)
    reached = started is not None and started.phase in stages_of(framework) and (
        running is None or started.phase != running.phase)
    return one_stage_line(text, line_of(framework, started.phase) if reached else None)


async def _apply(
    conn, ctx: threads.TurnContext, outcome: pipeline.Outcome, *, content, tapped, tap, record, running, open_offer,
    check, answering, before, holding, wants_title, end_check_asked, window, config, client_message_id, settings,
    answer_failure, person_messages, closing_shown=False, style: str, last_reply: str | None, their_messages: list[str],
) -> Turn:
    """What the reply decides, written in this transaction. `their_messages`: the texts of theirs a reading's quote is
    checked against, this one last; `last_reply`: Mani's reply before it, which a guess said back is checked against."""
    reply = outcome.reply()
    if reply.safety is None:
        # Only the overseer asks how things are after a pause and judges the answer, so a turn it never reviewed leaves
        # the return check where it stood.
        check = answering = None
    judgment = judged_mod.judge(before, reply.safety, record, return_check=check, answering_return=answering)
    # The overseer's reading of their message is kept before the move is decided, so a belief this message takes up
    # counts for this turn's offer. It describes their words, so a turn about safety keeps it too; one that pauses does
    # not.
    applied = _applied_reading(record, reply.reading, judgment, their_messages, last_reply)
    belief_settled = _belief_settled(record, applied)
    guarded = _guarded(judgment, holding, end_check_asked)
    decision = decide_mod.decide(
        reply, config.registry, thread_id=ctx.thread.id, running=running, open_offer=open_offer, tap=tap,
        record=record, guarded=guarded,
        count_after=ctx.thread.message_count + 2,
        end_check_due=bool(record.get(rec.DANGER_REACHED)) and rec.end_check(record) != rec.END_CHECK_DONE,
        end_check_asked=end_check_asked, person_messages=person_messages, belief_settled=belief_settled,
        closing_shown=closing_shown,
    )
    text = (crisis.pause_reply(judgment.about, settings.crisis_pause_minutes) if judgment.pausing
            else crisis.END_CHECK if decision.end_check else reply.text)
    text = americanize(without_dashes(text)).strip()
    if not (judgment.pausing or decision.end_check):
        text = _stage_line_of_the_move(text, decision, running, config.registry)
    answered = bool(text)
    if not text and not answer_failure:
        # An edit fails rather than store the fixed words; on a turn that judged a worry, the failure still says it.
        raise ServiceError(f"reply on thread {ctx.thread.id} was empty", ErrorCategory.LLM_UNAVAILABLE, retryable=True,
                           user_message=crisis.CRISIS_REPLY if holding or judgment.state_after is not safety.State.CLEAR
                           else "Mani had trouble responding. Please try again.")
    if not text:
        # An empty reply is answered like no reply at all, with the fixed words; its safety judgment and the reading of
        # their message still stand, and nothing else it asked for moves.
        logger.warning("reply on thread %s was empty; sending the fixed reply", ctx.thread.id)
        text = (crisis.CRISIS_REPLY if holding or judgment.state_after is not safety.State.CLEAR
                else crisis.TROUBLE_REPLY)
        decision = decide_mod.Decision(declined=rec.declined(record), finished=rec.finished(record),
                                       left=rec.left(record))
    # The overseer's line on how to reach help follows the draft, once per open worry and on the answer that settles
    # one; never on a reply about safety, which the overseer wrote whole.
    help_line = (answered and not outcome.safety_subject and not judgment.pausing and not decision.end_check
                 and (judgment.state_after is not safety.State.CLEAR or judgment.settled_now)
                 and not record.get(rec.HELP_LINE_SAID)
                 and americanize(without_dashes(reply.safety_line or "")).strip())
    if help_line:
        text = f"{text}\n\n{help_line}"
    # A draft its overseer never reviewed goes out with where to get help, as the fixed reply would have carried
    # (muhammad, 2026-11-25); the end check, a safety question of its own, goes out as it is.
    if answered and outcome.overseer_failed and not decision.end_check:
        text = f"{text}\n\n{crisis.IN_DANGER}"
    # Code's own piece follows the reply only once it says something: the call-now line.
    if judgment.body_emergency and not judgment.pausing:
        text = f"{text}\n\n{crisis.BODY_EMERGENCY}"
    # How they feel is code's question, asked last whenever the feeling buttons show, so the buttons answer it.
    if decision.feelings_asked:
        text = f"{text}\n\n{FEELINGS_QUESTION}"
    prompts = decision.prompts
    # The model's suggested answers show only in the chat: never beside code's own buttons, inside a set or an offer, or
    # on a turn held for safety.
    suggested = (answered and not prompts and running is None and open_offer is None and not guarded
                 and not judgment.pausing)
    if suggested:
        prompts = suggestion_buttons(reply.options)
    updates, after = _updates(ctx, reply, decision, judgment, applied, record=record, check=check, answering=answering,
                              end_check_asked=end_check_asked, wants_title=wants_title,
                              safety_subject=outcome.safety_subject, help_line_said=bool(help_line))
    pair = await messages_db.create_pair(
        conn, ctx.thread.id, content, text, selected_prompt=tapped.label if tapped else None,
        prompt_options=[p.model_dump(mode="json", exclude_none=True) for p in prompts] or None,
        client_message_id=client_message_id,
    )
    await threads.apply(conn, ctx.thread.id, ctx.thread.user_id, updates)
    flagged = await _record_danger(conn, ctx, before, judgment, pair)
    paused = await _pause_writes(conn, ctx, judgment, reply, answering=answering, pair=pair,
                                 minutes=settings.crisis_pause_minutes)
    trace = {key: value for key, value in {
        "action": reply.action, "framework": reply.framework, "stage": reply.stage,
        "safety": judged_mod.traced(reply.safety) if reply.safety is not None else None,
        "paused": judgment.pausing or None,
        "body_emergency": (judgment.body_emergency and not judgment.pausing) or None,
        "buttons": [p.label for p in prompts], "suggested": (suggested and bool(prompts)) or None,
        "refused": decision.refused, **outcome.trace(settings.ai_debug_mode),
        # What code did with each entry of the reading; the guesses and their words are traced only in debug mode.
        "reading": (None if applied is None else
                    applied.trace if settings.ai_debug_mode else [{"outcome": e["outcome"]} for e in applied.trace]),
        "reading_said": reply.reading.said if settings.ai_debug_mode and applied is not None else None,
        "prompts": {"writer": version_of(facts.writer_prompt(config, style)),
                    "overseer": version_of(config.require(facts.OVERSEER_PROMPT).content),
                    "verifier": version_of(config.require(facts.VERIFIER_PROMPT).content)},
        "frameworks": version_of(json.dumps([f.model_dump(mode="json") for f in
                                             (config.registry.get(fid) for fid in config.registry.ids)],
                                            sort_keys=True)),
        # On a turn about safety the draft's notes and route describe a reply that never went out.
        "notes": reply.notes if settings.ai_debug_mode and not outcome.safety_subject else None,
        "route": (reply.route.model_dump(mode="json") if settings.ai_debug_mode and not outcome.safety_subject
                  else None),
    }.items() if value not in (None, "", [], {})}
    return Turn(
        message_id=pair.mani_message_id, content=text, created_at=pair.created_at, prompts=prompts,
        title=updates.title or ctx.thread.title, crisis_detected=flagged or judgment.state_after is safety.State.DANGER,
        paused_from=paused.started_at if paused else None, paused_until=paused.ends_at if paused else None,
        was_duplicate=pair.was_duplicate, needs_summary=_summary_due(ctx, window) and not judgment.pausing,
        llm_call_id=outcome.final_call.call_id, understanding=after if settings.ai_debug_mode else None, trace=trace,
        raw_reply=reply.model_dump(mode="json") if settings.ai_debug_mode else None,
    )


def _updates(ctx, reply: TurnReply, decision, judgment, applied: reading.Applied | None, *, record, check, answering,
             end_check_asked, wants_title, safety_subject: bool,
             help_line_said: bool) -> tuple[threads.ThreadUpdates, dict]:
    """The thread's changes and its record after this turn. On a turn about safety the notes and the route stay as they
    were: the draft's describe a reply that never went out. The readings are `applied`'s, and the readings it corrected
    join the rejected ones; with nothing applied they stay as they were."""
    after = rec.with_outcomes(record, notes=None if safety_subject else reply.notes,
                              route=None if safety_subject else reply.route.model_dump(mode="json"),
                              declined=decision.declined, finished=decision.finished, left=decision.left,
                              feelings_asked=decision.feelings_asked,
                              newly_rejected=[*(r.model_dump(mode="json") for r in reply.rejected),
                                              *(applied.corrected if applied is not None else [])],
                              readings=applied.readings if applied is not None else None)
    if help_line_said:
        after[rec.HELP_LINE_SAID] = True
    after = judged_mod.safety_record(after, return_check=check, answering_return=answering, judged=judgment,
                                     read_about=reply.safety.about if reply.safety is not None else None)
    updates = threads.ThreadUpdates()
    if judgment.state_after.value != ctx.thread.safety:
        updates.safety = judgment.state_after.value
    if decision.end_check:
        after[rec.SAFETY_END_CHECK] = rec.END_CHECK_ASKED
        updates.safety = safety.State.UNSURE.value
    elif end_check_asked and decision.technique is not None and decision.technique.phase in (NEXT_STEP, FEELINGS):
        # The settled answer opened what follows the set in their style: the next step, or how they feel.
        after[rec.SAFETY_END_CHECK] = rec.END_CHECK_DONE
    elif judgment.settled_now and rec.end_check(after) == rec.END_CHECK_DONE:
        after.pop(rec.SAFETY_END_CHECK)
    if after != record:
        updates.understanding = after
    if decision.technique is not None:
        updates.technique = decision.technique
    updates.retire_technique = decision.retire_technique
    if wants_title and (title := clean_title(reply.title)):
        updates.title = title
    return updates, after


async def _record_danger(conn, ctx, before: safety.State, judgment, pair) -> bool:
    """The turn that first finds danger is recorded once for review (admin.crisis_events), never with their words."""
    if pair.was_duplicate or judgment.state_after is not safety.State.DANGER or before is safety.State.DANGER:
        return False
    logger.warning("thread %s may be in danger (%s)", ctx.thread.id, judgment.about)
    await threads.mark_crisis(conn, ctx.thread.id, f"safety: {judgment.about or 'danger'}", pair.user_message_id)
    return True


async def _pause_writes(conn, ctx, judgment, reply: TurnReply, *, answering, pair, minutes):
    """An answer to the return check that settles it marks that pause checked; a pausing turn starts a pause."""
    if pair.was_duplicate:
        return None
    if answering is not None and judgment.state_after is safety.State.CLEAR:
        await pauses.mark_checked(conn, answering)
    if judgment.pausing:
        return await pauses.start(conn, ctx.thread.user_id, ctx.thread.id, minutes, reply.safety.why)
    return None


async def _arrival(conn, claims: Claims, thread_id, client_message_id) -> Turn | None:
    """The locks and gates before anything is read: a retry waits for the first request and gets its stored reply,
    and a paused person is refused."""
    if client_message_id is not None:
        await conn.execute("select pg_advisory_xact_lock(hashtextextended($1, 0))",
                           f"{claims.user_id}:{client_message_id}")
    if (active := await pauses.active(conn, claims.user_id)) is not None:
        raise pause.paused_error(active)
    if client_message_id is None:
        return None
    existing = await messages_db.find_pair_by_client_id(conn, claims.user_id, client_message_id)
    if existing is None:
        return None
    user_message, reply_message = existing
    if str(user_message.thread_id) != str(thread_id):
        raise ServiceError(f"client_message_id {client_message_id} already used in thread {user_message.thread_id}",
                           ErrorCategory.CONFLICT, user_message="That message was already sent in another conversation.")
    thread = await threads.get(conn, thread_id, claims.user_id)
    return Turn(
        message_id=reply_message.id if reply_message else None,
        content=reply_message.content if reply_message else "",
        created_at=reply_message.created_at if reply_message else None,
        prompts=[SmartPrompt.model_validate(p) for p in (reply_message.prompt_options or [])] if reply_message else [],
        title=thread.title if thread else None, crisis_detected=bool(thread and thread.crisis_detected),
        was_duplicate=True,
    )


def _event(tap: taps.TapEvent, *, held: bool, style: str, overseer: bool) -> str | None:
    """What the tap tells the reply. A held turn answers the safety question first: a start is said to wait, to the
    overseer alone, whose reply that is, and none of the walk-through, Not sure's explanation and the example is asked
    for."""
    if held and tap.starting:
        return facts.HELD_START if overseer else None
    if held and (tap.walk_through or tap.explain or tap.example):
        return None
    if tap.explain:
        return taps.explain_fact(tap.explain, style)
    if tap.example:
        return taps.example_fact(tap.example)
    return tap.fact




async def _open_in_style(conn, ctx, content: str, style: SupportStyle, client_message_id) -> Turn:
    """The chosen style, with that style's fixed opener and no model call. While a pause that has run out still owes
    the question how things are, that question is the opener, and it is recorded as asked."""
    check = pause.return_check(ctx)
    reply = openers(check is not None)[style.value]
    pair = await messages_db.create_pair(conn, ctx.thread.id, content, reply, selected_prompt=content.strip(),
                                         client_message_id=client_message_id)
    updates = threads.ThreadUpdates(conversation_style=style)
    if check is not None and not pair.was_duplicate:
        updates.understanding = rec.return_check(ctx.thread.understanding or {}, str(check.pause_id), "asked")
    await threads.apply(conn, ctx.thread.id, ctx.thread.user_id, updates)
    return Turn(message_id=pair.mani_message_id, content=reply, created_at=pair.created_at, title=ctx.thread.title)


def _person_messages(history: list[Message]) -> int:
    """How many messages the person has sent in this conversation, this one included. The tap that chose the style
    answers the greeting's style buttons and is not one of theirs."""
    count, styles_shown = 1, False
    for message in history:
        if message.role is MessageRole.MANI:
            styles_shown = any(option.get("style") for option in message.prompt_options or [])
        elif not styles_shown:
            count += 1
    return count


def _summary_due(ctx, window) -> bool:
    """Messages have left the window that the summary does not cover yet."""
    return window.dropped > (ctx.summary.summarized_message_count if ctx.summary else 0)


async def _unanswered(conn, ctx, content: str, text: str, *, before: safety.State, tapped, client_message_id,
                      needs_summary: bool) -> Turn:
    """No host answered: the fixed words go out as Mani's reply and nothing else changes, so the safety state, the
    notes and the framework stay where they were."""
    pair = await messages_db.create_pair(conn, ctx.thread.id, content, text,
                                         selected_prompt=tapped.label if tapped else None,
                                         client_message_id=client_message_id)
    return Turn(message_id=pair.mani_message_id, content=text, created_at=pair.created_at, title=ctx.thread.title,
                crisis_detected=before is safety.State.DANGER, was_duplicate=pair.was_duplicate,
                needs_summary=needs_summary, trace={"unanswered": True})


async def _copied_back(conn, ctx, content: str, client_message_id) -> Turn:
    """Mani's own last reply sent back gets the fixed line, and nothing else changes."""
    logger.info("thread %s: their message was Mani's last reply sent back", ctx.thread.id)
    pair = await messages_db.create_pair(conn, ctx.thread.id, content, COPIED_BACK, client_message_id=client_message_id)
    return Turn(message_id=pair.mani_message_id, content=COPIED_BACK, created_at=pair.created_at,
                title=ctx.thread.title, was_duplicate=pair.was_duplicate, trace={"copied_back": True})


async def within_limits(conn: asyncpg.Connection, user_id: str, settings) -> None:
    """Refuse a paid reply past the day's or the minute's limit, counted from the messages they sent. Nothing judges
    the message before the refusal, so the refusal itself says where to get help."""
    for limit, window, user_message in (
        (settings.daily_message_limit, dt.timedelta(hours=24),
         "You've reached today's message limit. Please come back tomorrow. " + crisis.IN_DANGER),
        (settings.minute_message_limit, dt.timedelta(minutes=1),
         "You're sending messages faster than Mani can answer. Please wait a minute and try again. " + crisis.IN_DANGER),
    ):
        if limit and await messages_db.count_from_user_since(conn, user_id, window) >= limit:
            raise ServiceError(f"user {user_id} reached the limit of {limit} per {window}", ErrorCategory.RATE_LIMITED,
                               retryable=True, user_message=user_message)


def version_of(content: str) -> str:
    """A short hash of what a turn ran on, so a review can name the prompt and frameworks it tested."""
    return hashlib.sha256(content.encode()).hexdigest()[:10]


def _closing_shown(history: list[Message]) -> bool:
    """Whether Mani's last message already carried the closing buttons."""
    last = next((m for m in reversed(history) if m.role is MessageRole.MANI), None)
    return last is not None and any(option.get("label") == FINISH_LABEL for option in last.prompt_options or [])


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
    """Store the turn's trace once its message is committed. A trace that cannot be stored costs a review, never a
    reply."""
    from mani.db import turn_traces

    await _once_committed(lambda conn: turn_traces.record(
        conn, thread_id=thread_id, message_id=turn.message_id, llm_call_id=turn.llm_call_id, trace=turn.trace,
        raw_reply=turn.raw_reply), f"the trace for message {turn.message_id}")


async def link_call(call_id: uuid.UUID, message_id: uuid.UUID) -> None:
    """Point a recorded model call at the message it produced, once that message is committed."""
    await _once_committed(lambda conn: llm_calls.attach_message(conn, call_id, message_id),
                          f"the link from llm call {call_id} to message {message_id}")


async def _once_committed(write: Callable[[asyncpg.Connection], Awaitable[None]], what: str) -> None:
    """An admin write that needs the turn's message committed, retried while the commit lands. One that never
    succeeds is logged and swallowed."""
    from mani.db import pool

    for attempt in range(1, LINK_RETRY_ATTEMPTS + 1):
        try:
            async with pool.as_admin() as conn:
                await write(conn)
            return
        except asyncpg.PostgresError:
            if attempt == LINK_RETRY_ATTEMPTS:
                logger.warning("could not store %s after %d attempts", what, LINK_RETRY_ATTEMPTS, exc_info=True)
                return
            await asyncio.sleep(LINK_RETRY_DELAY_SECONDS * attempt)
