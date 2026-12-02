# ABOUTME: What a reply is allowed to do: the safety and offer guarantees code keeps, the question rule, the fixed pieces
# ABOUTME: that follow Mani's words, and the write. This style's own copy.

from __future__ import annotations

import logging

from mani.chat import manifest
from mani.chat.entry.result import Turn
from mani.chat.safety import turn as safe
from mani.chat.safety import worry, writes
from mani.chat.safety.state import State
from mani.chat.styles.reflective import offers as decide_mod
from mani.chat.styles.reflective import questions
from mani.chat.styles.reflective.context import TurnInput, summary_due
from mani.chat.styles.reflective.fields import TurnReply
from mani.chat.styles.reflective.framework import steps_text
from mani.chat.styles.reflective.repairs import without_dashes, without_stage_opening
from mani.chat.styles.reflective.style import STYLE
from mani.chat.styles.reflective.updates import thread_updates
from mani.chat.thread import record as rec
from mani.db import messages as messages_db
from mani.db import threads
from mani.errors import ErrorCategory, ServiceError
from mani.llm import client
from mani.models.rows import MessageRole
from mani.text import rests_on

logger = logging.getLogger(__name__)


# The prompt rows a turn in this style may send: the shared ones, then its own.
PROMPT_ROWS = ("mani", "mani_set", "mani_offer", "mani_after_set", "mani_distress", STYLE.prompt, STYLE.set_prompt,
               STYLE.offer_prompt, STYLE.after_prompt)

async def apply(inp: TurnInput, call: client.Call) -> Turn:
    """What the reply decides, written in this transaction."""
    conn, ctx, config, settings = inp.conn, inp.ctx, inp.config, inp.settings
    content, tapped, tap, record = inp.content, inp.tapped, inp.tap, inp.record
    running, open_offer, check, answering, stood = inp.running, inp.open_offer, inp.check, inp.answering, inp.stood
    holding, wants_title, end_check_asked = inp.holding, inp.wants_title, inp.end_check_asked
    person_messages = inp.person_messages
    reply: TurnReply = call.value
    judgment, guarded = safe.guard(stood, reply, holding=holding, end_check_asked=end_check_asked)
    decision = decide_mod.decide(
        reply, config.registry, thread_id=ctx.thread.id, running=running, open_offer=open_offer, tap=tap,
        record=record, guarded=guarded,
        count_after=ctx.thread.message_count + 2,
        end_check_due=bool(record.get(rec.DANGER_REACHED)) and rec.end_check(record) != rec.END_CHECK_DONE,
        end_check_asked=end_check_asked, person_messages=person_messages, library=config.library,
    )
    fixed = safe.fixed_text(judgment, reply, end_check=decision.end_check, check=check,
                            seconds=settings.crisis_pause_seconds)
    # The open chat, with no set, offer or safety worry in play: there code holds the reply to the one question it
    # chose, and none after frustration, and keeps that question. Elsewhere the question follows the text as written,
    # except after a wish to stop, which gets none unless the turn is held for safety.
    open_chat = (running is None and open_offer is None and decision.technique is None and not guarded
                 and reply.action in ("none", "library"))
    if fixed is not None:
        text, asked, cut = without_dashes(fixed).strip(), "", None
    else:
        text, asked, cut = questions.as_sent(reply, guarded=guarded, open_chat=open_chat)
    if not text and not inp.answer_failure:
        raise ServiceError(f"reply on thread {ctx.thread.id} was empty", ErrorCategory.LLM_UNAVAILABLE, retryable=True,
                           user_message="Mani had trouble responding. Please try again.")
    if not text:
        # An empty reply is answered like no reply at all, with the fixed words; its safety judgment still stands, and
        # nothing else it asked for moves.
        logger.warning("reply on thread %s was empty; sending the fixed reply", ctx.thread.id)
        text = safe.fallback_text(holding or judgment.state is not State.CLEAR)
        decision = decide_mod.Decision(declined=rec.declined(record), finished=rec.finished(record))
    # Code's own pieces follow the reply only once it says something: the call-now line, and the five steps.
    text = safe.with_body_emergency(text, judgment)
    if decision.show_steps is not None:
        text = f"{without_stage_opening(text, decision.show_steps)}\n\n{steps_text(decision.show_steps, inp.style.value)}"
    prompts = decision.prompts
    # A question that says it builds on words they never wrote is traced, and the next turn's facts say so.
    theirs = [m.content for m in inp.history if m.role is MessageRole.USER][-3:] + [content]
    off = open_chat and bool(asked) and not rests_on(reply.question.builds_on, theirs)
    updates, after = thread_updates(ctx, reply, decision, judgment, record=record, check=check, answering=answering,
                              end_check_asked=end_check_asked, wants_title=wants_title,
                              asked=asked if open_chat else None, off=off)
    pair = await messages_db.create_pair(
        conn, ctx.thread.id, content, text, selected_prompt=tapped.label if tapped else None,
        prompt_options=[p.model_dump(mode="json", exclude_none=True) for p in prompts] or None,
        client_message_id=inp.client_message_id,
    )
    await threads.apply(conn, ctx.thread.id, ctx.thread.user_id, updates)
    flagged = await writes.record_danger(conn, ctx, stood.state, judgment, pair)
    paused = await writes.pause_writes(conn, ctx, judgment, reply, answering=answering, pair=pair,
                                 seconds=settings.crisis_pause_seconds)
    judge_row = inp.config.prompt("mani_judge")
    # What reached the model, read back from the messages that were sent; a turn without a recorded request (a fake in a
    # test) has none.
    sent = getattr(inp.ask, "request", None)
    reached = manifest.sent_to_model(inp.config, sent.messages, (*PROMPT_ROWS, "mani_judge")) if sent else None
    absent = manifest.missing(reached, ("mani", inp.style.prompt)) if reached else []
    trace = {key: value for key, value in {
        "action": reply.action, "framework": reply.framework, "stage": reply.stage, "where": reply.where,
        "safety": worry.traced(reply.safety), "paused": judgment.pausing or None,
        "body_emergency": (judgment.body_emergency and not judgment.pausing) or None,
        "buttons": [p.label for p in prompts], "latency_ms": call.latency_ms, "refused": decision.refused,
        "judge": call.judged, "prompt_manifest": reached, "prompt_missing": absent, "question_off_topic": off or None, "question_cut": cut, "plan_mismatch": questions.plan_mismatch(reply.question, asked) if open_chat else None,
        "sentences": len(questions.sentences(text)), "question": reply.question.model_dump() if open_chat and settings.ai_debug_mode else None,
        "notes": reply.notes if settings.ai_debug_mode else None,
        # The version of every prompt row this style reads, so a reply can be traced to the words that wrote it.
        "prompts": {**{row: inp.config.require(row).version for row in PROMPT_ROWS},
                    **({"mani_judge": judge_row.version} if judge_row else {})},
    }.items() if value not in (None, "", [], {})}
    return Turn(
        message_id=pair.mani_message_id, content=text, created_at=pair.created_at, prompts=prompts,
        title=updates.title or ctx.thread.title, crisis_detected=flagged or judgment.state is State.DANGER,
        paused_from=paused.started_at if paused else None, paused_until=paused.ends_at if paused else None,
        was_duplicate=pair.was_duplicate, needs_summary=summary_due(ctx, inp.window) and not judgment.pausing,
        llm_call_id=call.call_id, understanding=after if settings.ai_debug_mode else None, trace=trace,
        raw_reply=reply.model_dump(mode="json") if settings.ai_debug_mode else None,
    )
