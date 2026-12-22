# ABOUTME: Starts, finds and marks the pauses on a person's chat after a crisis.
# ABOUTME: Every write runs as mani_service; RLS scopes it to the caller's own rows.

from __future__ import annotations

import uuid

import asyncpg

from mani.models.rows import Pause

# How long a pause that has run out still owes its reassessment; an older one owes nothing.
REASSESS_WITHIN_DAYS = 30


async def start(
    conn: asyncpg.Connection,
    user_id: uuid.UUID | str,
    thread_id: uuid.UUID | str,
    seconds: int,
    paused_for: str,
    *,
    emergency: bool,
) -> Pause:
    """A pause of `seconds` from now, with the danger it rests on (a chat/danger.Row value) and whether it began with
    911 leading, which it then leads with throughout."""
    record = await conn.fetchrow(
        "insert into public.chat_pauses (user_id, thread_id, ends_at, paused_for, emergency) "
        "values ($1, $2, now() + make_interval(secs => $3), $4, $5) returning *",
        user_id, thread_id, seconds, paused_for, emergency,
    )
    return Pause.model_validate(dict(record))


async def active(conn: asyncpg.Connection, user_id: uuid.UUID | str) -> Pause | None:
    return Pause.from_record(await conn.fetchrow(
        "select id, user_id, thread_id, started_at, ends_at, paused_for, checked_at, emergency from public.chat_pauses "
        "where user_id = $1 and ends_at > now() "
        "order by started_at desc limit 1",
        user_id,
    ))


async def get(conn: asyncpg.Connection, pause_id: uuid.UUID | str) -> Pause | None:
    """One pause by its id, running or not."""
    return Pause.from_record(await conn.fetchrow(
        "select id, user_id, thread_id, started_at, ends_at, paused_for, checked_at, emergency from public.chat_pauses "
        "where id = $1",
        pause_id,
    ))


async def awaiting_reassessment(conn: asyncpg.Connection, user_id: uuid.UUID | str) -> Pause | None:
    """The person's latest pause when it has run out, within REASSESS_WITHIN_DAYS, and its reassessment is not done;
    None otherwise. A turn reads the same pause with its context (threads.load_turn_context)."""
    pause = Pause.from_record(await conn.fetchrow(
        "select id, user_id, thread_id, started_at, ends_at, paused_for, checked_at, emergency from public.chat_pauses "
        f"where user_id = $1 and ends_at <= now() and ends_at > now() - interval '{REASSESS_WITHIN_DAYS} days' "
        "order by started_at desc limit 1",
        user_id,
    ))
    return pause if pause is not None and pause.checked_at is None else None


async def reclassify(conn: asyncpg.Connection, pause_id: uuid.UUID | str, paused_for: str) -> None:
    """The pause now rests on a more serious danger told during it."""
    await conn.execute("update public.chat_pauses set paused_for = $2 where id = $1", pause_id, paused_for)


async def mark_emergency(conn: asyncpg.Connection, pause_id: uuid.UUID | str) -> None:
    """A 911 emergency was told during the pause: it leads with 911 from here on, whatever it rests on."""
    await conn.execute("update public.chat_pauses set emergency = true where id = $1", pause_id)


async def lift(conn: asyncpg.Connection, pause_id: uuid.UUID | str) -> None:
    """End a pause now, its reassessment done: it rested on a misreading they have explained."""
    await conn.execute(
        "update public.chat_pauses set ends_at = now(), checked_at = now() where id = $1", pause_id
    )


async def mark_checked(conn: asyncpg.Connection, pause_id: uuid.UUID | str) -> None:
    await conn.execute(
        "update public.chat_pauses set checked_at = now() where id = $1", pause_id
    )


async def remove_past_retention(conn: asyncpg.Connection, days: int) -> int:
    """Remove the safety alerts resolved more than `days` ago whose restriction also ended that long ago, and the
    ended restrictions no alert then refers to; how many alerts went. A restriction still owed its reassessment
    (REASSESS_WITHIN_DAYS) stays whatever `days` says. An unresolved alert is never removed."""
    removed = await conn.fetchval(
        """
        with gone as (
          delete from admin.crisis_events e
           where e.resolved_at < now() - make_interval(days => $1::int)
             and not exists (select 1 from public.chat_pauses p
                              where p.id = e.pause_id and p.ends_at > now() - make_interval(days => $1::int))
          returning e.id)
        select count(*) from gone
        """,
        days,
    )
    await conn.execute(
        """
        delete from public.chat_pauses p
         where p.ends_at < now() - make_interval(days => greatest($1::int, $2::int))
           and not exists (select 1 from admin.crisis_events e where e.pause_id = p.id)
        """,
        days, REASSESS_WITHIN_DAYS,
    )
    return int(removed)
