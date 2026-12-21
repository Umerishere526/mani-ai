# ABOUTME: Counts the paid requests a person makes (a reply asked of the model, a recording transcribed) and holds
# ABOUTME: them to a limit a minute and a day, reserving each one before the provider is asked.

from __future__ import annotations

import uuid
from enum import StrEnum

import asyncpg


class Kind(StrEnum):
    CHAT = "chat"
    TRANSCRIPTION = "transcription"


class Reached(StrEnum):
    """Which limit refused a request."""

    DAY = "day"
    MINUTE = "minute"


async def reserve(
    conn: asyncpg.Connection, user_id: uuid.UUID | str, kind: Kind, *, minute_limit: int, daily_limit: int
) -> Reached | None:
    """Count one more request of this kind for the person, or say which limit it has reached and count nothing. A
    limit of 0 is off. Their requests take this one at a time, so several sent at once cannot all pass on the same
    count; the row is in place before the provider is asked, so the count holds whatever becomes of the request.
    Served by idx_paid_attempts_user."""
    await conn.execute("select pg_advisory_xact_lock(hashtextextended($1, 0))", f"paid_attempts:{user_id}")
    # Nothing counts an attempt older than the longest window.
    await conn.execute(
        "delete from public.paid_attempts where user_id = $1 and attempted_at < now() - interval '24 hours'", user_id)
    row = await conn.fetchrow(
        "select count(*) as day, count(*) filter (where attempted_at > now() - interval '1 minute') as minute "
        "from public.paid_attempts where user_id = $1 and kind = $2",
        user_id, kind.value,
    )
    if daily_limit and row["day"] >= daily_limit:
        return Reached.DAY
    if minute_limit and row["minute"] >= minute_limit:
        return Reached.MINUTE
    await conn.execute("insert into public.paid_attempts (user_id, kind) values ($1, $2)", user_id, kind.value)
    return None
