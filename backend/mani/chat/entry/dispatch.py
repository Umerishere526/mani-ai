# ABOUTME: One user message's arrival: the locks, the context, the style button's fixed opener, and then the conversation's
# ABOUTME: own style takes the turn, safety, offers and reply included.

from __future__ import annotations

import uuid
from zoneinfo import ZoneInfo

import asyncpg

from mani.auth.jwt import Claims
from mani.chat import styles
from mani.chat.entry import fixed
from mani.chat.entry.after_reply import follow_up_due
from mani.chat.entry.arrival import arrival
from mani.chat.entry.context import Ask, Incoming
from mani.chat.entry.result import Turn
from mani.chat.framework import taps
from mani.chat.styles.directive import turn as directive_turn
from mani.chat.styles.reflective import turn as reflective_turn
from mani.chat.styles.supportive import turn as supportive_turn
from mani.chat.thread import rewind
from mani.config import get_settings
from mani.db import messages as messages_db
from mani.db import threads
from mani.errors import ErrorCategory, ServiceError
from mani.prompts import cache

# Each style's own turn, the last thing a message that needs the model reaches.
STYLE_TURNS = {
    "directive": directive_turn.reply,
    "supportive": supportive_turn.reply,
    "reflective": reflective_turn.reply,
}


async def send(
    conn: asyncpg.Connection, claims: Claims, thread_id: uuid.UUID | str, content: str,
    client_message_id: uuid.UUID | str | None = None, *, ask: Ask, config: cache.Config, answer_failure: bool,
    zone: ZoneInfo | None = None, reading: bool = True,
) -> Turn:
    """Run one turn in the caller's transaction, and leave the summary for after the reply when it is due.
    `answer_failure`: a reply the model left empty gets the fixed words; otherwise it fails the turn and nothing is
    written (an edit), as runner.run does for a model that never answered. `reading`: the pass before the model is
    called, the only one that checks the paid-reply limits (runner.Model.reading)."""
    turn = await _turn(conn, claims, thread_id, content, client_message_id, ask=ask, config=config,
                       answer_failure=answer_failure, zone=zone, reading=reading)
    if not turn.was_duplicate:
        await threads.set_pending_follow_up(conn, thread_id, claims.user_id, follow_up_due(turn))
    return turn


async def _turn(
    conn: asyncpg.Connection, claims: Claims, thread_id, content: str, client_message_id, *, ask: Ask,
    config: cache.Config, answer_failure: bool, zone: ZoneInfo | None, reading: bool,
) -> Turn:
    settings = get_settings()
    if (duplicate := await arrival(conn, claims, thread_id, client_message_id)) is not None:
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
    if (chosen := taps.chosen_style(history, content)) is not None:
        return await fixed.open_in_style(conn, ctx, content, chosen, client_message_id)

    style = styles.resolve(
        ctx.thread.conversation_style.value if ctx.thread.conversation_style else None,
        ctx.profile.support_style.value if ctx.profile and ctx.profile.support_style else None,
    )
    return await STYLE_TURNS[style.value](Incoming(
        conn=conn, claims=claims, ctx=ctx, content=content, client_message_id=client_message_id, config=config,
        settings=settings, ask=ask, answer_failure=answer_failure, history=history, window=window,
        zone=zone, reading=reading))
