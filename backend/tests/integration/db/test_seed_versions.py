# ABOUTME: Seeding a prompt file keeps its history: a changed file is a new version with the old one kept, an unchanged
# ABOUTME: one is left as it is. Against a live database, inside a transaction that is rolled back.

import asyncpg
import pytest

from mani.config import get_settings
from mani.db import pool
from scripts.seed import seed_prompt

PROMPT = {"id": None, "name": "zz_test_seed_versions", "description": "", "content": "First words.",
          "model_id": None, "model_parameters": {"temperature": 0.3}, "routing": {}}


@pytest.fixture
async def conn():
    try:
        probe = await asyncpg.connect(get_settings().database_url, timeout=3)
    except (OSError, asyncpg.PostgresError):
        pytest.skip("no database reachable; run `supabase start`")
    await probe.close()
    await pool.open_pool()
    try:
        async with pool.as_admin() as c:
            transaction = c.transaction()
            await transaction.start()
            yield c
            await transaction.rollback()
    finally:
        await pool.close_pool()


async def _versions(conn) -> tuple[int, list[int]]:
    current = await conn.fetchval("select version from admin.prompts where name = $1", PROMPT["name"])
    kept = await conn.fetch(
        "select v.version from admin.prompt_versions v join admin.prompts p on p.id = v.prompt_id where p.name = $1 "
        "order by v.version", PROMPT["name"])
    return current, [row["version"] for row in kept]


async def test_a_changed_prompt_file_is_a_new_version_and_an_unchanged_one_is_not(conn):
    """A reseed overwrote the prompt in place, so no reply could be traced to the words that wrote it."""
    await seed_prompt(conn, PROMPT, "test.md")
    await seed_prompt(conn, PROMPT, "test.md")
    assert await _versions(conn) == (1, [])

    await seed_prompt(conn, {**PROMPT, "content": "Second words."}, "test.md")
    assert await _versions(conn) == (2, [1])
    assert await conn.fetchval("select content from admin.prompts where name = $1", PROMPT["name"]) == "Second words."
