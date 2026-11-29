# ABOUTME: A suite conversation the evaluation drives is stored as a real one is: each reply keeps its trace, so a
# ABOUTME: failed suite check can be read back with scripts/trace.py. Live database, scripted model.

import pytest

from evals import drive
from mani.db import pool
from tests.integration.cleanup import remove_test_users
from tests.integration.fixtures import reachable, said


@pytest.fixture
async def opened():
    if not await reachable():
        pytest.skip("no database reachable; run `supabase start`")
    await pool.open_pool()
    try:
        yield
    finally:
        async with pool.as_admin() as conn:
            made = [r["id"] for r in await conn.fetch("select id from auth.users where email like 'drive.%@evals.check'")]
            await remove_test_users(conn, *made)
        await pool.close_pool()


async def test_a_suite_conversation_keeps_a_trace_for_each_reply(opened, model):
    """Suite turns ran without the route's writes, so a failed check had no trace to explain it."""
    model(said("Go on."))
    conversation = await drive.converse("supportive", 1, "", first="work has been hard")
    assert conversation.error is None and len(conversation.exchanges) == 1
    async with pool.as_admin() as conn:
        traced = await conn.fetchval(
            "select count(*) from admin.turn_traces t join public.threads th on th.id = t.thread_id "
            "join auth.users u on u.id = th.user_id where u.email like 'drive.%@evals.check'")
    assert traced >= 1
