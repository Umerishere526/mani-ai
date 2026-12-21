# ABOUTME: Signup through account deletion, over real HTTP, as one system rather than parts.
# ABOUTME: The trigger, deletion, and auth enforcement each have narrower tests elsewhere -
# ABOUTME: this is the only place that proves they work together against a real signup.

from __future__ import annotations

import asyncio
import os
import uuid
from pathlib import Path

import asyncpg
import httpx
import jwt
import pytest
from dotenv import dotenv_values
from fastapi.testclient import TestClient

from main import create_app
from mani.config import get_settings
from mani.llm import client
from tests.integration.fixtures import said

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"

# Deliberately a sync test, not async. TestClient runs the ASGI app on its own internal
# event loop via a background portal - an async test calling into the same shared
# mani.db.pool from a different loop hit `InterfaceError: cannot perform operation:
# another operation is in progress`, because asyncpg pools and connections are bound to
# the loop that created them. Sync test + TestClient used the way it's designed to be
# used, and each DB check below opens its own short-lived connection on whatever loop
# asyncio.run() gives it, independent of TestClient's internal one.


def _gotrue_reachable() -> bool:
    try:
        response = httpx.get(f"{get_settings().supabase_url}/auth/v1/health", timeout=2.0)
        return response.status_code == 200
    except httpx.HTTPError:
        return False


@pytest.fixture
def gotrue() -> str:
    """The project's anon key, which the backend itself never holds: only this test needs it, to call GoTrue's
    public signup/signin endpoints the way a real client would. Read from the environment or backend/.env;
    `supabase status` prints it, and it's not a secret for local dev."""
    if not _gotrue_reachable():
        pytest.skip("no local Supabase Auth reachable; run `supabase start`")
    anon_key = os.environ.get("SUPABASE_ANON_KEY") or dotenv_values(ENV_FILE).get("SUPABASE_ANON_KEY")
    if not anon_key:
        pytest.skip("SUPABASE_ANON_KEY not set; run `supabase status` and add it to .env")
    return anon_key


@pytest.fixture
def model(monkeypatch):
    """Same fake test_turn.py uses, installed the same way - a plain module-attribute
    patch, so it applies whether the call originates from a turn run directly or,
    as here, from a request routed through TestClient's in-process ASGI transport."""
    scripted_calls = {"count": 0}

    async def scripted(messages, schema, **kwargs):
        from mani.db import llm_calls
        from mani.llm import client as client_module

        # The person waits on the chat reply alone; the reading of them after it is a call of its own.
        if kwargs.get("purpose") is llm_calls.Purpose.CHAT:
            scripted_calls["count"] += 1
        return client_module.Call(
            # In the shape the turn asked for, as the real call parses it.
            value=schema.model_validate(said("How can I support you with that today?").model_dump()),
            usage=llm_calls.Usage(input_tokens=100, output_tokens=20),
            latency_ms=1,
            call_id=uuid.uuid4(),
        )

    monkeypatch.setattr(client, "complete", scripted)
    return scripted_calls


def _row_count(database_url: str, table: str, user_id: uuid.UUID) -> int:
    async def query() -> int:
        conn = await asyncpg.connect(database_url, timeout=5)
        try:
            return await conn.fetchval(
                f"select count(*) from {table} where user_id = $1", user_id
            )
        finally:
            await conn.close()

    return asyncio.run(query())


def _plant(database_url: str, statement: str, *args) -> None:
    """Writes a row the API gives no way to write, on a connection of its own."""
    async def insert() -> None:
        conn = await asyncpg.connect(database_url, timeout=5)
        try:
            await conn.execute(statement, *args)
        finally:
            await conn.close()

    asyncio.run(insert())


def test_signup_through_deletion_is_one_working_system(gotrue, model):
    anon_key = gotrue
    settings = get_settings()
    database_url = settings.database_url
    email = f"lifecycle-{uuid.uuid4().hex[:12]}@example.test"
    password = "a-genuinely-long-test-password"
    user_id: str | None = None

    try:
        with httpx.Client(timeout=10.0) as auth:
            # Real signup. Confirmed live against this project's GoTrue: with
            # enable_confirmations on, the response is the flat user object at the top
            # level - no "user" wrapper key, no session, no access_token. Don't
            # reintroduce a guessed nested path here.
            signup = auth.post(
                f"{settings.supabase_url}/auth/v1/signup",
                json={"email": email, "password": password},
                headers={"apikey": anon_key},
            )
            signup.raise_for_status()
            user_id = signup.json()["id"]
            assert "access_token" not in signup.json(), (
                "signup returned a session - enable_confirmations is not actually on; "
                "check supabase/config.toml and that Supabase Auth was restarted after "
                "editing it (config.toml is not hot-reloaded into the running container)"
            )

            # This backend doesn't own GoTrue's confirmation UX, only what happens once a
            # confirmed user exists - the Admin API is the correct tool to reach that
            # state directly rather than a bypass of anything this plan builds.
            confirm = auth.put(
                f"{settings.supabase_url}/auth/v1/admin/users/{user_id}",
                json={"email_confirm": True},
                headers={
                    "Authorization": f"Bearer {settings.supabase_service_role_key}",
                    "apikey": settings.supabase_service_role_key,
                },
            )
            confirm.raise_for_status()

            signin = auth.post(
                f"{settings.supabase_url}/auth/v1/token?grant_type=password",
                json={"email": email, "password": password},
                headers={"apikey": anon_key},
            )
            signin.raise_for_status()
            token = signin.json()["access_token"]

        # The admin routes look a token's session up by this claim (deps.require_admin): a real token carries it,
        # and Supabase Auth keeps the row it names where the backend can read it.
        assert jwt.decode(token, options={"verify_signature": False}).get("session_id")
        assert _row_count(database_url, "auth.sessions", uuid.UUID(user_id)) == 1

        # The signup trigger, proven against a real signup rather than a SQL fixture.
        assert _row_count(database_url, "public.profiles", uuid.UUID(user_id)) == 1, (
            "the signup trigger did not create a profile row"
        )

        headers = {"Authorization": f"Bearer {token}"}

        with TestClient(create_app()) as client:
            first_message = {"content": "I don't know why I keep thinking about it"}
            unauthenticated = client.post("/v1/threads", json=first_message, headers={})
            assert unauthenticated.status_code == 401

            start = client.post("/v1/threads", json=first_message, headers=headers)
            assert start.status_code == 201
            thread_id = start.json()["thread"]["id"]
            assert start.json()["turn"]["content"]
            assert model["count"] == 1

            turn = client.post(
                f"/v1/threads/{thread_id}/messages",
                json={"content": "It keeps coming back at night"},
                headers=headers,
            )
            assert turn.status_code == 201
            assert turn.json()["content"]
            assert model["count"] == 2

            refused = client.post(
                f"/v1/threads/{thread_id}/messages",
                json={"content": "trying without a token"},
            )
            assert refused.status_code == 401

            # Real GoTrue deletes as supabase_auth_admin, which RLS applies to - the one path
            # test_rls.sql cannot assume on real Supabase, so a pause, its alert and a counted request are checked here.
            # The pause and the alert keep a link to the conversation that is cleared when it goes first.
            _plant(
                database_url,
                "insert into public.chat_pauses (user_id, thread_id, ends_at, paused_for) "
                "values ($1, $2, now() + interval '15 minutes', 'plan')",
                uuid.UUID(user_id), uuid.UUID(thread_id),
            )
            _plant(
                database_url,
                "insert into admin.crisis_events (user_id, thread_id, reason) values ($1, $2, 'danger: plan')",
                uuid.UUID(user_id), uuid.UUID(thread_id),
            )
            _plant(database_url, "insert into public.paid_attempts (user_id, kind) values ($1, 'chat')", uuid.UUID(user_id))
            _plant(database_url, "insert into public.document_acceptances (user_id, document, version) "
                                 "values ($1, 'terms', '1')", uuid.UUID(user_id))

            deletion = client.delete("/v1/account", headers=headers)
            assert deletion.status_code == 204

        for table in (
            "public.profiles", "public.threads", "public.messages", "public.chat_pauses",
            "public.paid_attempts", "public.document_acceptances", "admin.crisis_events",
        ):
            remaining = _row_count(database_url, table, uuid.UUID(user_id))
            assert remaining == 0, f"{table} still has rows after account deletion"
    finally:
        # Best-effort: if an assertion above failed before deletion ran, don't leave a
        # real account behind for the next run.
        if user_id is not None:
            httpx.delete(
                f"{settings.supabase_url}/auth/v1/admin/users/{user_id}",
                headers={
                    "Authorization": f"Bearer {settings.supabase_service_role_key}",
                    "apikey": settings.supabase_service_role_key,
                },
                timeout=10.0,
            )
