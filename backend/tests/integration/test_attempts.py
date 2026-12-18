# ABOUTME: Proves the count of paid requests holds a person to a limit a minute and a day, each kind on its own,
# ABOUTME: and that requests sent at the same moment cannot all pass on one count.

import asyncio

from mani.db import attempts, pool
from tests.integration.fixtures import ALICE


async def _reserve(alice, kind=attempts.Kind.CHAT, *, minute=0, daily=0):
    async with pool.as_user(alice) as conn:
        return await attempts.reserve(conn, ALICE, kind, minute_limit=minute, daily_limit=daily)


async def test_a_request_is_counted_until_the_minutes_or_the_days_limit_and_a_limit_of_zero_is_off(alice):
    assert await _reserve(alice, minute=2) is None
    assert await _reserve(alice, minute=2) is None
    assert await _reserve(alice, minute=2) is attempts.Reached.MINUTE
    assert await _reserve(alice, minute=5, daily=2) is attempts.Reached.DAY
    assert await _reserve(alice) is None, "a limit of 0 is off"


async def test_voice_and_chat_are_counted_apart(alice):
    assert await _reserve(alice, minute=1) is None
    assert await _reserve(alice, attempts.Kind.TRANSCRIPTION, minute=1) is None
    assert await _reserve(alice, attempts.Kind.TRANSCRIPTION, minute=1) is attempts.Reached.MINUTE


async def test_an_attempt_from_before_the_day_is_neither_counted_nor_kept(alice):
    async with pool.as_admin() as conn:
        await conn.execute(
            "insert into public.paid_attempts (user_id, kind, attempted_at) "
            "values ($1, 'chat', now() - interval '25 hours')", ALICE)
    assert await _reserve(alice, daily=1) is None
    async with pool.as_admin() as conn:
        assert await conn.fetchval("select count(*) from public.paid_attempts where user_id = $1", ALICE) == 1


async def test_requests_sent_at_the_same_moment_cannot_all_pass_on_one_count(alice):
    outcomes = await asyncio.gather(*(_reserve(alice, minute=2) for _ in range(6)))
    assert outcomes.count(None) == 2
