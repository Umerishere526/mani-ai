# ABOUTME: Proves an admin route asks the database, on every request, whether the caller's session still exists and
# ABOUTME: the account is still an admin: a token outlives a sign-out or a removed grant until it expires.

import uuid

import httpx
import pytest

from main import create_app
from mani.auth.deps import current_user
from mani.auth.jwt import Claims
from mani.db import pool
from tests.integration.cleanup import remove_test_users
from tests.integration.fixtures import reachable

ADMIN = uuid.UUID("a0000000-0000-4000-8000-0000000000e1")
SESSION = uuid.UUID("a0000000-0000-4000-8000-0000000000e2")


@pytest.fixture
async def admin_api():
    """The app's routes as an admin whose token was verified: signed in, with the grant on the account."""
    if not await reachable():
        pytest.skip("no database reachable; run `supabase start`")
    await pool.open_pool()
    async with pool.as_admin() as conn:
        await remove_test_users(conn, ADMIN)
        await conn.execute(
            "insert into auth.users (id, email, raw_app_meta_data) "
            "values ($1, 'admin-e1@t.test', '{\"admin_role\": \"admin\"}'::jsonb)", ADMIN)
        await conn.execute("insert into auth.sessions (id, user_id) values ($1, $2)", SESSION, ADMIN)
    token = {"sub": str(ADMIN), "role": "authenticated", "session_id": str(SESSION),
             "app_metadata": {"admin_role": "admin"}}
    app = create_app()
    app.dependency_overrides[current_user] = lambda: Claims(sub=str(ADMIN), app_metadata=token["app_metadata"], raw=token)
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            yield client
    finally:
        async with pool.as_admin() as conn:
            await remove_test_users(conn, ADMIN)
        await pool.close_pool()


async def test_a_token_that_says_admin_stops_working_once_the_grant_or_the_session_is_gone(admin_api):
    assert (await admin_api.get("/v1/admin/prompts")).status_code == 200

    async with pool.as_admin() as conn:
        await conn.execute("update auth.users set raw_app_meta_data = '{}'::jsonb where id = $1", ADMIN)
    demoted = await admin_api.get("/v1/admin/prompts")
    assert demoted.status_code == 403 and demoted.json()["error"]["category"] == "forbidden"

    async with pool.as_admin() as conn:
        await conn.execute(
            "update auth.users set raw_app_meta_data = '{\"admin_role\": \"admin\"}'::jsonb where id = $1", ADMIN)
        await conn.execute("delete from auth.sessions where id = $1", SESSION)
    signed_out = await admin_api.get("/v1/admin/prompts")
    assert signed_out.status_code == 401 and signed_out.json()["error"]["category"] == "unauthenticated"


@pytest.mark.parametrize("locked_out", ["banned_until = now() + interval '1 day'", "deleted_at = now()"])
async def test_an_admin_who_is_banned_or_deleted_reads_nothing_though_the_session_row_remains(admin_api, locked_out):
    """The audit of 2026-12-18: the check read the grant and the session and not whether the account still stands."""
    async with pool.as_admin() as conn:
        await conn.execute(f"update auth.users set {locked_out} where id = $1", ADMIN)

    refused = await admin_api.get("/v1/admin/prompts")

    assert refused.status_code == 403 and refused.json()["error"]["category"] == "forbidden"


async def test_an_admin_whose_ban_has_run_out_reads_again(admin_api):
    async with pool.as_admin() as conn:
        await conn.execute("update auth.users set banned_until = now() - interval '1 minute' where id = $1", ADMIN)

    assert (await admin_api.get("/v1/admin/prompts")).status_code == 200
