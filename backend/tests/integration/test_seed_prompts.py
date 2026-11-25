# ABOUTME: Seeding the local database switches on every prompt that has a file and switches off the retired ones,
# ABOUTME: so a database that once retired a prompt gets it back from its file.

import asyncpg
import pytest

from mani.config import get_settings
from mani.prompts.cache import REQUIRED_PROMPTS
from scripts.seed import seed
from tests.integration.fixtures import reachable


async def _active(conn: asyncpg.Connection) -> set[str]:
    return {row["name"] for row in await conn.fetch("select name from admin.prompts where is_active")}


async def test_seeding_switches_on_every_prompt_with_a_file_and_retires_the_rows_no_turn_reads():
    if not await reachable():
        pytest.skip("the local database is not running")
    conn = await asyncpg.connect(get_settings().database_url)
    try:
        await conn.execute("update admin.prompts set is_active = false where name = 'mani'")
        for name in ("planner", "writer", "mani-directive", "mani-supportive", "mani-reflective"):
            await conn.execute("insert into admin.prompts (name, description, content, is_active) "
                               "values ($1, '', 'retired', true) on conflict (name) do update set is_active = true",
                               name)
        await seed()
        active = await _active(conn)
    finally:
        await conn.close()
    assert {"mani-chat", "voice-directive", "voice-supportive", "voice-reflective", "summarization"} <= active
    assert "mani" not in active
    assert not active & {"planner", "writer", "mani-directive", "mani-supportive", "mani-reflective"}


async def test_the_overseer_and_verifier_prompts_are_seeded_and_required():
    if not await reachable():
        pytest.skip("the local database is not running")
    conn = await asyncpg.connect(get_settings().database_url)
    try:
        await seed()
        active = await _active(conn)
    finally:
        await conn.close()
    for name in ("overseer", "verifier"):
        assert name in active and name in REQUIRED_PROMPTS, name
