# ABOUTME: A conversation in the Supportive style from the model-facing part of a message to the stored reply: what holds
# ABOUTME: the turn for safety, the fixed replies, the one model call in this style, and the reply's write.

from __future__ import annotations

import datetime as dt

from mani.chat.entry.context import Incoming
from mani.chat.entry.result import Turn
from mani.chat.framework.techniques import OFFERING, STEPS
from mani.chat.safety import facts as safety_facts
from mani.chat.safety import turn as safe
from mani.chat.styles.supportive import facts, fixed, offers, taps
from mani.chat.styles.supportive.apply import apply
from mani.chat.styles.supportive.composer import model_settings
from mani.chat.styles.supportive.context import (
    TurnInput,
    conversation,
    person_messages,
    summary_due,
    typed_words,
)
from mani.chat.styles.supportive.fields import TurnReply
from mani.chat.styles.supportive.framework import example_text
from mani.chat.styles.supportive.limits import within_limits
from mani.chat.styles.supportive.repairs import start_buttons
from mani.chat.styles.supportive.style import STYLE
from mani.chat.thread import record as rec
from mani.db import llm_calls
from mani.llm import client
from mani.models.rows import MessageRole, TechniqueOutcome
from mani.text import copies_last_reply

# A title is asked for once the thread has a real exchange behind it.
TITLE_AFTER_MESSAGES = 3


async def reply(incoming: Incoming) -> Turn:
    conn, ctx, content, config = incoming.conn, incoming.ctx, incoming.content, incoming.config
    history = incoming.history
    record = dict(ctx.thread.understanding or {})
    technique = ctx.technique
    running = technique if (technique is not None and technique.outcome is TechniqueOutcome.ACCEPTED
                            and technique.phase not in (None, OFFERING)) else None
    # An offer is open while its row stands at the lead-in or the five steps: one they moved past is retired (phase null).
    open_offer = technique if (technique is not None and technique.outcome is TechniqueOutcome.OFFERED
                               and technique.phase in (OFFERING, STEPS)) else None
    tapped = taps.find_tapped_prompt(history, content)
    tap = taps.tap_event(tapped, config.registry, open_offer)
    held = safe.hold(ctx)
    check, answering, stood, holding = held.check, held.answering, held.stood, held.holding
    if tap.explain is not None and not holding:
        return await fixed.explained(conn, ctx, content, tap.explain, STYLE.value, tapped, incoming.client_message_id)
    if tap.example is not None and not holding:
        return await fixed.fixed_step(conn, ctx, content, example_text(tap.example),
                                      start_buttons(tap.example, with_example=False), tapped,
                                      incoming.client_message_id)
    last_reply = next((m.content for m in reversed(history) if m.role is MessageRole.MANI), None)
    if tapped is None and not holding and copies_last_reply(content, last_reply):
        return await fixed.copied_back(conn, ctx, content, incoming.client_message_id)
    if not holding:
        await within_limits(conn, incoming.claims.user_id, incoming.settings)

    end_check_asked = rec.end_check(record) == rec.END_CHECK_ASKED
    inp = TurnInput(
        conn=conn, claims=incoming.claims, ctx=ctx, content=content, client_message_id=incoming.client_message_id,
        config=config, settings=incoming.settings, ask=incoming.ask, answer_failure=incoming.answer_failure,
        style=STYLE, history=history, window=incoming.window, record=record, running=running, open_offer=open_offer,
        tapped=tapped, tap=tap, check=check, answering=answering, stood=stood, holding=holding,
        # The question after a framework's last stage holds the turn too, but its answer may close the set.
        held=holding and not end_check_asked,
        wants_title=ctx.thread.message_count >= TITLE_AFTER_MESSAGES and not ctx.thread.title,
        person_messages=person_messages([*incoming.window.left_out, *history]),
        end_check_asked=end_check_asked, zone=incoming.zone)
    call = await _ask(inp)
    if call is None:
        return await fixed.unanswered(
            conn, ctx, content, safe.fallback_text(holding), before=stood.state,
            tapped=tapped, client_message_id=inp.client_message_id, needs_summary=summary_due(ctx, inp.window))
    return await apply(inp, call)


async def _ask(inp: TurnInput) -> client.Call | None:
    """The model's reply in this style: its prompt, the transcript, their message, then the facts."""
    ctx = inp.ctx
    now = dt.datetime.now(inp.zone or dt.UTC)
    told = facts.facts(
        ctx, inp.config, record=inp.record, style=STYLE,
        running=inp.running if inp.held or not inp.tap.starting else None,
        open_offer=inp.open_offer if inp.open_offer is None or offers.offer_current(
            inp.open_offer, ctx.thread.message_count) else None,
        event=safety_facts.HELD_START if inp.held and inp.tap.starting else inp.tap.fact, wants_title=inp.wants_title,
        return_check=inp.check, answering_return=inp.answering, end_check_asked=inp.end_check_asked,
        holding=inp.held, state=inp.stood.state, person_messages=inp.person_messages,
        answer_words=typed_words(inp.history, inp.content, inp.tapped),
        since_last_reply=now - ctx.thread.last_message_at, now=now, zone_known=inp.zone is not None,
        # How a set goes is told while one runs, when a tap starts one, and once its five steps show, when a typed yes
        # may start it; never on a turn held for safety.
        in_set=not inp.held and (inp.running is not None or inp.tap.starting is not None
                                 or (inp.open_offer is not None and inp.open_offer.phase == STEPS)),
    )
    model, parameters, routing = model_settings(inp.config, "mani")
    system = facts.system_prompt(inp.config, ctx, STYLE, summary_due=bool(inp.window.dropped))
    return await inp.ask(
        [{"role": "system", "content": system}] + conversation(inp.history)
        + [{"role": "user", "content": inp.content}, {"role": "system", "content": told}],
        TurnReply, model=model, purpose=llm_calls.Purpose.CHAT,
        temperature=parameters.get("temperature", client.DEFAULT_TEMPERATURE),
        max_tokens=parameters.get("maxTokens", client.DEFAULT_MAX_TOKENS),
        reasoning_effort=parameters.get("reasoning_effort"), routing=routing, user_id=inp.claims.user_id,
        thread_id=ctx.thread.id,
    )
