# ABOUTME: The opening is read-only and a person's first message creates their conversation, over HTTP.
# ABOUTME: Against a live database with a scripted model: what each route writes, and what a failed or retried start leaves.

import asyncio
import datetime as dt
import uuid

import httpx
import pytest

from main import create_app
from mani.auth.deps import current_user
from mani.chat import crisis, turn
from mani.chat.safety import Urgency
from mani.chat.greeting import greeting
from mani.config import get_settings
from mani.db import pool, profiles
from mani.db import messages as messages_db
from mani.errors import ErrorCategory, ServiceError
from mani.llm import client
from tests.integration.fixtures import ALICE, ScriptedModel, claims_for, said

OPENING = "Hi Al. It's MANI. How would you like me to speak with you today?"


@pytest.fixture
async def api(alice):  # noqa: F811
    """The app's routes over HTTP as Alice, on the pool the fixture opened. Sign-in is covered in test_endpoint_auth."""
    async with pool.as_user(alice) as conn:
        await profiles.upsert(conn, ALICE, nickname="Al")
    app = create_app()
    app.dependency_overrides[current_user] = lambda: alice
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        yield client


async def _threads_kept() -> int:
    async with pool.as_admin() as conn:
        return await conn.fetchval(
            "select count(*) from public.threads where user_id = $1 and deleted_at is null", ALICE
        )


async def _transcript(thread_id) -> list[tuple[str, str, str | None]]:
    async with pool.as_user(claims_for(ALICE)) as conn:
        history = await messages_db.for_context(
            conn, thread_id, ALICE, budget_chars=get_settings().context_budget_chars
        )
    return [(m.role, m.content, m.selected_prompt) for m in history.messages]


async def test_opening_writes_nothing(api):
    response = await api.get("/v1/threads/opening")

    assert response.status_code == 200
    opening = response.json()
    assert opening["greeting"] == OPENING
    assert [option["style"] for option in opening["style_options"]] == ["directive", "supportive", "reflective"]
    assert opening["openers"]["supportive"] == "How can I support you today?"
    assert opening["chat_paused_until"] is None and opening["chat_paused_from"] is None
    assert await _threads_kept() == 0


async def test_the_opening_says_again_once_they_have_written_in_an_earlier_chat(api, model):  # noqa: F811
    model(said("Go on."))
    await api.post("/v1/threads", json={"content": "work was hard"})

    opening = (await api.get("/v1/threads/opening")).json()

    assert opening["greeting"] == greeting("Al", returning=True)


async def test_the_memory_fold_endpoint_is_gone(api):
    """Each chat stands alone (muhammad, 2026-11-18): nothing folds one chat into the next. An older client asking for
    the fold reaches the thread route, which takes no POST, and gets a client error rather than a server one."""
    assert (await api.post("/v1/threads/memory-fold")).status_code == 405


async def test_current_writes_nothing_for_a_new_account(api):
    response = await api.get("/v1/threads/current")

    assert response.status_code == 200
    assert response.json() == {"thread": None, "messages": []}
    assert await _threads_kept() == 0


async def test_the_first_message_creates_the_thread_with_its_opening(api, model):  # noqa: F811
    model(said("I'm here. What has been going on?"))

    response = await api.post("/v1/threads", json={"content": "I've been feeling low", "style": "supportive"})

    assert response.status_code == 201
    started = response.json()
    assert started["thread"]["message_count"] == 5
    assert started["thread"]["conversation_style"] == "supportive"
    assert started["turn"]["content"] == "I'm here. What has been going on?"
    assert await _transcript(started["thread"]["id"]) == [
        ("mani", OPENING, None),
        ("user", "Supportive", "Supportive"),
        ("mani", "How can I support you today?", None),
        ("user", "I've been feeling low", None),
        ("mani", "I'm here. What has been going on?", None),
    ]

    current = (await api.get("/v1/threads/current")).json()
    assert current["thread"]["id"] == started["thread"]["id"]
    assert len(current["messages"]) == 5


async def test_the_first_message_without_a_style_writes_no_tap(api, model):  # noqa: F811
    model(said("I'm here. What has been going on?"))

    response = await api.post("/v1/threads", json={"content": "I've been feeling low"})

    assert response.status_code == 201
    thread = response.json()["thread"]
    assert thread["message_count"] == 3
    assert thread["conversation_style"] is None
    assert [role for role, _, _ in await _transcript(thread["id"])] == ["mani", "user", "mani"]


async def test_a_first_turn_no_host_answers_still_gets_the_fixed_reply(api, monkeypatch):
    async def down(*args, **kwargs):
        raise ServiceError("the model is down", ErrorCategory.LLM_UNAVAILABLE)

    monkeypatch.setattr(client, "complete", down)

    response = await api.post("/v1/threads", json={"content": "I've been feeling low", "style": "supportive"})

    assert response.status_code == 201
    assert response.json()["turn"]["content"] == crisis.FAILED[Urgency.ORDINARY]


async def test_a_retried_first_message_returns_the_same_thread(api, model):  # noqa: F811
    scripted = model(said("I'm here. What has been going on?"), said("A different answer."))
    body = {"content": "I've been feeling low", "style": "supportive", "client_message_id": str(uuid.uuid4())}

    first = (await api.post("/v1/threads", json=body)).json()
    again = (await api.post("/v1/threads", json=body)).json()

    assert again["thread"]["id"] == first["thread"]["id"]
    assert again["turn"]["was_duplicate"] is True
    assert again["turn"]["content"] == first["turn"]["content"]
    assert scripted.calls == 1
    assert await _threads_kept() == 1


async def test_a_retry_arriving_while_the_first_try_waits_on_the_model_gets_that_turn(api, monkeypatch):
    scripted = ScriptedModel(said("I'm here. What has been going on?"), said("A different answer."))

    async def slow(messages, schema, **kwargs):
        await asyncio.sleep(0.3)
        return await scripted(messages, schema, **kwargs)

    monkeypatch.setattr(client, "complete", slow)
    body = {"content": "I've been feeling low", "style": "supportive", "client_message_id": str(uuid.uuid4())}

    first, retry = await asyncio.gather(api.post("/v1/threads", json=body), api.post("/v1/threads", json=body))

    assert (first.status_code, retry.status_code) == (201, 201)
    assert retry.json()["thread"]["id"] == first.json()["thread"]["id"]
    assert scripted.calls == 1
    assert await _threads_kept() == 1


async def _paused(thread_id) -> None:
    async with pool.as_admin() as conn:
        await conn.execute(
            "insert into public.chat_pauses (user_id, thread_id, ends_at, paused_for) "
            "values ($1, $2, now() + interval '15 minutes', 'plan')",
            ALICE, thread_id,
        )


def _length(start: str, end: str) -> dt.timedelta:
    """How long a pause runs, from the two times a response gives."""
    return dt.datetime.fromisoformat(end) - dt.datetime.fromisoformat(start)


async def _a_thread() -> uuid.UUID:
    async with pool.as_user(claims_for(ALICE)) as conn:
        return (await turn.start_thread(conn, claims_for(ALICE))).id


async def test_the_opening_after_a_pause_ran_out_keeps_the_greeting_and_welcomes_them_back(api):
    """The client's V2 safety protocol, Part Two 3: the normal greeting stays and never reminds them of the pause,
    and a new conversation does not bypass the reassessment, so her welcome back takes each style's opener."""
    from mani.chat.greeting import OPENERS

    thread_id = await _a_thread()
    async with pool.as_admin() as conn:
        await conn.execute(
            "insert into public.chat_pauses (user_id, thread_id, started_at, ends_at, paused_for) "
            "values ($1, $2, now() - interval '20 minutes', now() - interval '5 minutes', 'plan')",
            ALICE, thread_id,
        )

    opening = (await api.get("/v1/threads/opening")).json()
    assert opening["openers"] == dict.fromkeys(OPENERS, crisis.WELCOME_BACK) and opening["chat_paused_until"] is None
    assert "MANI" in opening["greeting"] or "good to see you" in opening["greeting"]
    assert "pause" not in opening["greeting"].lower()


async def test_every_chat_route_refuses_while_paused(api, model):  # noqa: F811
    scripted = model(said("Go on."))
    thread_id = await _a_thread()
    await _paused(thread_id)
    message = f"/v1/threads/{thread_id}/messages"
    asked = uuid.uuid4()

    responses = [
        await api.post("/v1/threads", json={"content": "hello"}),
        await api.post(message, json={"content": "hello"}),
        await api.post(f"{message}/{asked}/edit", json={"content": "hello"}),
        await api.post(f"{message}/{asked}/follow-up"),
    ]

    for response in responses:
        assert response.status_code == 423
        assert response.json()["error"]["category"] == "chat_paused"
        details = response.json()["error"]["details"]
        assert _length(details["paused_from"], details["paused_until"]) == dt.timedelta(minutes=15)
    assert scripted.calls == 0
    assert await _threads_kept() == 1, "the refused create made no conversation"


async def test_words_of_an_act_typed_during_a_restriction_get_911_and_restart_it_only_when_set_to(api, monkeypatch):
    """V2, Part Two 1: new immediate danger gets the emergency response and the restriction is kept; whether it starts
    over is a setting, so it can be finalized after clinical review. Distress alone never restarts it."""
    from mani.config import get_settings

    thread_id = await _a_thread()
    await _paused(thread_id)
    message = f"/v1/threads/{thread_id}/messages"

    async def ends():
        async with pool.as_admin() as conn:
            return await conn.fetchval("select max(ends_at) from public.chat_pauses where user_id = $1", ALICE)

    first = await ends()
    told = await api.post(message, json={"content": "i just took all the pills"})
    assert told.status_code == 423 and told.json()["error"]["details"]["safety_lead"] == "911"
    assert crisis.CALL_911_FOR_ASSISTANCE in told.json()["error"]["message"]
    assert await ends() == first, "kept as it was by default"
    monkeypatch.setattr(get_settings(), "crisis_pause_restarts_on_emergency", True)
    monkeypatch.setattr(get_settings(), "crisis_pause_seconds", 3600)
    sad = await api.post(message, json={"content": "i feel so alone"})
    assert sad.status_code == 423 and await ends() == first, "distress never restarts it"
    again = await api.post(message, json={"content": "i just took all the pills"})
    assert again.status_code == 423 and await ends() > first


async def test_the_library_and_profile_stay_open_while_paused(api, monkeypatch):
    async def unsigned(paths):
        return {}

    # The library's route is under test, not Supabase Storage.
    monkeypatch.setattr("mani.routers.exercises.signed_audio_urls", unsigned)
    thread_id = await _a_thread()
    await _paused(thread_id)

    assert (await api.get("/v1/exercises")).status_code == 200
    assert (await api.get("/v1/crisis/resources")).status_code == 200
    profile = await api.get("/v1/profile")
    assert profile.status_code == 200
    assert _length(profile.json()["chat_paused_from"], profile.json()["chat_paused_until"]) == dt.timedelta(minutes=15)
    opening = (await api.get("/v1/threads/opening")).json()
    assert _length(opening["chat_paused_from"], opening["chat_paused_until"]) == dt.timedelta(minutes=15)
    assert (await api.get(f"/v1/threads/{thread_id}/messages")).status_code == 200
