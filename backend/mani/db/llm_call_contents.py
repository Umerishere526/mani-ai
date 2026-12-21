# ABOUTME: What each model call was sent and what it answered, kept under test review for a while beside the call's cost row.
# ABOUTME: Written with the cost row on an admin connection; read by the admin transcript and scripts/trace.py.

from __future__ import annotations

import datetime as dt
import uuid

import asyncpg

from mani.db.turn_traces import RAW_REPLY_DAYS


async def record(
    conn: asyncpg.Connection,
    *,
    call_id: uuid.UUID | str,
    thread_id: uuid.UUID | str,
    request: dict,
    reply: dict | None,
) -> None:
    """Store what one call was sent and what it answered, expiring as the turn's raw reply does. Both carry their
    words, so every write first removes the ones already past their time."""
    await expire(conn)
    expires = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=RAW_REPLY_DAYS)
    await conn.execute(
        "insert into admin.llm_call_contents (llm_call_id, thread_id, request, reply, expires_at) "
        "values ($1, $2, $3::jsonb, $4::jsonb, $5)",
        # The pool's jsonb codec encodes these (db/pool.py); both hold only JSON values.
        call_id, thread_id, request, reply, expires,
    )


async def expire(conn: asyncpg.Connection) -> int:
    """Remove what calls were sent and answered once past its time; how many went. The scheduled catch-up runs it
    too, so nothing waits on the next call being recorded: while no account under test review chats, none is."""
    return int((await conn.execute("delete from admin.llm_call_contents where expires_at < now()")).split()[-1])


async def calls_for_thread(conn: asyncpg.Connection, thread_id: uuid.UUID | str) -> list[dict]:
    """Every model call a conversation made, oldest first: what it was for, how it ended, what it cost, and what it
    was sent and answered while that is kept: one past its time is never read, removed yet or not."""
    rows = await conn.fetch(
        """
        select c.id, c.message_id, c.purpose::text as purpose, c.model, c.outcome::text as outcome, c.error_message,
               c.input_tokens, c.output_tokens, c.cached_input_tokens, c.reasoning_tokens, c.cost_usd, c.latency_ms,
               c.generation_id, c.created_at, k.request, k.reply
        from admin.llm_calls c
        left join admin.llm_call_contents k on k.llm_call_id = c.id and k.expires_at > now()
        where c.thread_id = $1
        order by c.created_at
        """,
        thread_id,
    )
    return [_call(dict(r)) for r in rows]


def _call(row: dict) -> dict:
    """A call as JSON holds it, without the parts it does not have."""
    row["id"] = str(row["id"])
    row["message_id"] = str(row["message_id"]) if row["message_id"] else None
    row["cost_usd"] = float(row["cost_usd"]) if row["cost_usd"] is not None else None
    return {key: value for key, value in row.items() if value is not None}


# Where a call no reply followed is shown: a turn that failed after its last request.
NO_REPLY = "no_reply"


def by_reply(calls: list[dict], replies: list[tuple[str, dt.datetime]]) -> dict[str, list[dict]]:
    """The calls under the id of the reply each served, given every reply's id and time, oldest first. A call linked
    to its message goes there; a summary follows the reply before it; any other (a failed attempt, a repair) came
    before the reply it served."""
    shown: dict[str, list[dict]] = {}
    for call in calls:
        at = call["created_at"]
        before = [reply_id for reply_id, sent in replies if sent <= at]
        after = [reply_id for reply_id, sent in replies if sent > at]
        if call.get("message_id"):
            served = call["message_id"]
        elif call["purpose"] == "summarize" and before:
            served = before[-1]
        else:
            served = after[0] if after else NO_REPLY
        shown.setdefault(served, []).append(call)
    return shown
