# ABOUTME: The work after a reply: the summary when it is due, and the trace and call link written once the reply's
# ABOUTME: message is committed.

from __future__ import annotations

import asyncio
import logging
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

import asyncpg

from mani import summarize
from mani.auth.jwt import Claims
from mani.chat.entry.result import Turn
from mani.db import llm_calls, pool, threads, turn_traces
from mani.errors import ServiceError

logger = logging.getLogger(__name__)

# The trace and the call link are written once the turn's message is committed, which happens after the response.
LINK_RETRY_ATTEMPTS = 5
LINK_RETRY_DELAY_SECONDS = 0.05
# The summary stops here, well inside its claim (threads.FOLLOW_UP_CLAIM_SECONDS), so no second request takes the work
# while it still runs.
FOLLOW_UP_DEADLINE_SECONDS = 90


def follow_up_due(turn: Turn) -> dict | None:
    """What the turn leaves for after its reply, as threads.pending_follow_up holds it: the summary, or nothing."""
    if turn.message_id is None or not turn.needs_summary:
        return None
    return summary_waiting(turn.message_id)


def summary_waiting(message_id: uuid.UUID | str) -> dict:
    """The summary left waiting for after Mani's reply `message_id`, as threads.pending_follow_up holds it."""
    return {"message_id": str(message_id), "summary": True}


@dataclass(frozen=True)
class FollowedUp:
    """What the work after a reply did: whether the summary was brought up to date, and whether it failed and still
    waits for the next request."""

    summarized: bool = False
    pending: bool = False


async def follow_up(claims: Claims, thread_id: uuid.UUID | str, message_id: uuid.UUID | str) -> FollowedUp | None:
    """Bring the summary up to date for Mani's reply `message_id`, when the app or the schedule asks once the reply is
    shown. None when nothing waits for that reply, or another request is running it. A request of its own, since on
    Vercel nothing runs after a response; claimed and settled in short transactions, and a failure stays waiting."""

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
    left = summary_waiting(message_id) if failed else None
    async with pool.as_user(claims) as conn:
        await threads.settle_pending_follow_up(conn, thread_id, claims.user_id, message_id, left)
    return FollowedUp(summarized=summarized, pending=failed)


async def record_trace(turn: Turn, thread_id: uuid.UUID | str) -> None:
    """Store the turn's trace once its message is committed. A trace that cannot be stored costs a review, never a
    reply."""

    await _once_committed(lambda conn: turn_traces.record(
        conn, thread_id=thread_id, message_id=turn.message_id, llm_call_id=turn.llm_call_id, trace=turn.trace,
        raw_reply=turn.raw_reply), f"the trace for message {turn.message_id}")


async def link_call(call_id: uuid.UUID, message_id: uuid.UUID) -> None:
    """Point a recorded model call at the message it produced, once that message is committed."""
    await _once_committed(lambda conn: llm_calls.attach_message(conn, call_id, message_id),
                          f"the link from llm call {call_id} to message {message_id}")


async def _once_committed(write: Callable[[asyncpg.Connection], Awaitable[None]], what: str) -> None:
    """An admin write that needs the turn's message committed, retried while the commit lands or the pool is full.
    One that never succeeds is logged and swallowed: the turn is stored by now, so it must not come back as an error."""

    for attempt in range(1, LINK_RETRY_ATTEMPTS + 1):
        try:
            async with pool.as_admin() as conn:
                await write(conn)
            return
        except (asyncpg.PostgresError, ServiceError):
            if attempt == LINK_RETRY_ATTEMPTS:
                logger.warning("could not store %s after %d attempts", what, LINK_RETRY_ATTEMPTS, exc_info=True)
                return
            await asyncio.sleep(LINK_RETRY_DELAY_SECONDS * attempt)
