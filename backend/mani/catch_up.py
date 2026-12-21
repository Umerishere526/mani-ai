# ABOUTME: Finishes on a schedule what a reply or a chat left behind and the app never asked for.
# ABOUTME: Each piece runs as the person it belongs to, so RLS scopes every write as it does their own requests.

from __future__ import annotations

import asyncio
import datetime as dt
import logging

from mani import summarize
from mani.auth.jwt import Claims
from mani.chat import turn as chat_turn
from mani.config import get_settings
from mani.db import llm_call_contents, pauses, pool, threads, turn_traces

logger = logging.getLogger(__name__)

# How long the app has to ask for a reply's follow-up itself before the schedule runs it.
QUIET_AFTER = dt.timedelta(minutes=5)
# Work still waiting this long after its reply is left alone, so one that always fails is not paid for every run.
GIVE_UP_AFTER = dt.timedelta(hours=1)
# Most items each job starts in one run; raise it if the logged counts show a backlog.
LIMIT = 10
# Every job stops here, inside a function's 300 s, so the run reports and its claims expire rather than being cut
# off by the platform; what it did not reach waits for the next run.
RUN_SECONDS = 240


async def follow_ups(limit: int = LIMIT) -> int:
    """Run the readings and summaries still waiting on replies gone quiet; how many finished. One the app or another
    run has claimed meanwhile is passed over, and one whose part failed stays waiting for the next run."""
    now = dt.datetime.now(dt.UTC)
    async with pool.as_admin() as conn:
        waiting = await threads.waiting_follow_ups(conn, now - QUIET_AFTER, now - GIVE_UP_AFTER, limit)
    ran = 0
    for row in waiting:
        done = await chat_turn.follow_up(Claims.acting_as(row["user_id"], test_review=row["test_review"]),
                                         row["thread_id"], row["message_id"])
        if done is not None and not done.pending:
            ran += 1
    return ran


async def expired_words() -> int:
    """Remove the prompts, replies and raw replies kept for a review once past their time; how many went. They carry
    people's words, and nothing else removes them while no call is being recorded."""
    async with pool.as_admin() as conn:
        return await llm_call_contents.expire(conn) + await turn_traces.expire(conn)


async def expired_safety_records() -> int:
    """Remove the resolved safety alerts and ended restrictions kept past the retention period; how many alerts
    went. Nothing goes while no period is set."""
    days = get_settings().safety_record_retention_days
    if not days:
        return 0
    async with pool.as_admin() as conn:
        return await pauses.remove_past_retention(conn, days)


async def run() -> dict[str, int | None]:
    """Every catch-up, side by side: summaries fallen behind, follow-ups never asked for, kept words past their
    time, and safety records past theirs. Each count is None for a job stopped at the run's budget."""
    summaries, ran, expired, safety_records = await asyncio.gather(
        _within_budget("summaries", summarize.reconcile_due(limit=LIMIT)),
        _within_budget("follow-ups", follow_ups()),
        _within_budget("expired words", expired_words()),
        _within_budget("safety records", expired_safety_records()),
    )
    return {"summaries": summaries, "follow_ups": ran, "expired": expired, "safety_records": safety_records}


async def _within_budget(job: str, work) -> int | None:
    try:
        return await asyncio.wait_for(work, RUN_SECONDS)
    except TimeoutError:
        logger.warning("catch-up %s stopped at the run's budget of %d s", job, RUN_SECONDS)
        return None
