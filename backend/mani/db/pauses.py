# ABOUTME: Starts, finds and marks the pauses on a person's chat after a crisis.
# ABOUTME: Every write runs as mani_service; RLS scopes it to the caller's own rows.

from __future__ import annotations

import uuid

import asyncpg

from mani.models.rows import Pause

# The reason is the model's own words (safety.why) and is read back while the pause is checked, so it is bounded.
REASON_LONGEST = 200


async def start(
    conn: asyncpg.Connection,
    user_id: uuid.UUID | str,
    thread_id: uuid.UUID | str,
    seconds: int,
    reason: str | None,
) -> Pause:
    record = await conn.fetchrow(
        "insert into public.chat_pauses (user_id, thread_id, ends_at, reason) "
        "values ($1, $2, now() + make_interval(secs => $3), $4) returning *",
        user_id, thread_id, seconds, reason[:REASON_LONGEST] if reason else reason,
    )
    return Pause.model_validate(dict(record))


async def active(conn: asyncpg.Connection, user_id: uuid.UUID | str) -> Pause | None:
    return Pause.from_record(await conn.fetchrow(
        # No reason: a turn reads it from its own context once the pause has ended, in any of their conversations
        # (threads.load_turn_context).
        "select id, user_id, thread_id, started_at, ends_at, checked_at from public.chat_pauses "
        "where user_id = $1 and ends_at > now() "
        "order by started_at desc limit 1",
        user_id,
    ))


async def owed(conn: asyncpg.Connection, user_id: uuid.UUID | str, recent_days: int) -> Pause | None:
    """The person's latest pause that has run out, when it still owes the question how things are now: it ended within
    `recent_days` and they have not said they are all right. What a new conversation opens with reads it."""
    pause = Pause.from_record(await conn.fetchrow(
        "select id, user_id, thread_id, started_at, ends_at, checked_at from public.chat_pauses "
        "where user_id = $1 and ends_at <= now() and ends_at > now() - make_interval(days => $2) "
        "order by started_at desc limit 1",
        user_id, recent_days,
    ))
    return pause if pause is not None and pause.checked_at is None else None


async def mark_checked(conn: asyncpg.Connection, pause_id: uuid.UUID | str, user_id: uuid.UUID | str) -> None:
    await conn.execute(
        "update public.chat_pauses set checked_at = now() where id = $1 and user_id = $2", pause_id, user_id
    )
