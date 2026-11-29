# ABOUTME: The opening is read-only and a person's first message creates their conversation, over HTTP.
# ABOUTME: Against a live database with a scripted model: what each route writes, and what a failed or retried start leaves.

import asyncio
import datetime as dt
import uuid

import httpx
import pytest

from main import create_app
from mani.auth.deps import current_user
from mani.chat import entry
from mani.chat.greeting import greeting
from mani.chat.safety import crisis
from mani.config import get_settings
from mani.db import messages as messages_db
from mani.db import pool, profiles
from mani.errors import ErrorCategory, ServiceError
from mani.llm import client
from tests.integration.fixtures import ALICE, ScriptedModel, claims_for, said

OPENING = "Hi Al. It's MANI. How would you like me to speak with you today?"


@pytest.fixture
async def api(alice):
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


async def test_the_opening_says_again_once_they_have_written_in_an_earlier_chat(api, model):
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


async def test_the_first_message_creates_the_thread_with_its_opening(api, model):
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


async def test_the_first_message_without_a_style_writes_no_tap(api, model):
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
    assert response.json()["turn"]["content"] == crisis.TROUBLE_REPLY


async def test_a_retried_first_message_returns_the_same_thread(api, model):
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
            "insert into public.chat_pauses (user_id, thread_id, ends_at, reason) "
            "values ($1, $2, now() + interval '15 minutes', 'why')",
            ALICE, thread_id,
        )


def _length(start: str, end: str) -> dt.timedelta:
    """How long a pause runs, from the two times a response gives."""
    return dt.datetime.fromisoformat(end) - dt.datetime.fromisoformat(start)


async def _a_thread() -> uuid.UUID:
    async with pool.as_user(claims_for(ALICE)) as conn:
        return (await entry.start_thread(conn, claims_for(ALICE))).id


async def test_the_opening_asks_about_a_pause_that_ran_out_until_they_have_answered(api):
    """muhammad, 2026-11-16: back after a pause, a new conversation opens with the question about the pause in every
    style, in place of the style's opener, until they have said they are all right. Reading the opening writes
    nothing."""
    from mani.chat.greeting import RETURN_OPENER, openers

    thread_id = await _a_thread()
    async with pool.as_admin() as conn:
        await conn.execute(
            "insert into public.chat_pauses (user_id, thread_id, started_at, ends_at, reason) "
            "values ($1, $2, now() - interval '20 minutes', now() - interval '5 minutes', 'why')",
            ALICE, thread_id,
        )

    opening = (await api.get("/v1/threads/opening")).json()
    assert opening["openers"] == openers(return_check_owed=True)
    assert set(opening["openers"].values()) == {RETURN_OPENER}
    assert opening["chat_paused_until"] is None

    async with pool.as_admin() as conn:
        await conn.execute("update public.chat_pauses set checked_at = now() where user_id = $1", ALICE)
    assert (await api.get("/v1/threads/opening")).json()["openers"] == openers(return_check_owed=False)


async def test_every_chat_route_refuses_while_paused(api, model):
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


async def test_the_library_and_profile_stay_open_while_paused(api, monkeypatch):
    async def unsigned(path):
        return None

    # The library's route is under test, not Supabase Storage.
    monkeypatch.setattr("mani.routers.exercises.signed_audio_url", unsigned)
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


async def test_the_messages_of_a_conversation_that_is_not_theirs_are_not_found(api):
    """Reading a thread they cannot see answered 200 with no messages, where reading the thread itself answers 404."""
    response = await api.get(f"/v1/threads/{uuid.uuid4()}/messages")
    assert (response.status_code, response.json()["error"]["category"]) == (404, "not_found")


async def test_the_time_zone_sent_with_a_message_gives_the_date_where_they_are(api, model):
    """Thanksgiving was on Thursday and Mani asked what the day was like: the facts now say what day it is for them."""
    import datetime as dt
    from zoneinfo import ZoneInfo

    scripted = model(said("Go on."))
    await api.post("/v1/threads", json={"content": "thanksgiving is on thursday and i'll be alone"},
                   headers={"X-Time-Zone": "Pacific/Kiritimati"})
    there = dt.datetime.now(ZoneInfo("Pacific/Kiritimati"))
    told = scripted.last_messages[-1]["content"]
    assert f"Today is {there:%A, %B} {there.day}, {there:%Y}, where they are." in told


async def test_a_reply_is_rated_with_a_note_shown_with_its_messages_and_cleared(api, model):
    """A bad reply could not be marked, so it could not become an eval case. The rating is the tester's own."""
    model(said("I'm here. What has been going on?"))
    started = (await api.post("/v1/threads", json={"content": "work was hard"})).json()
    thread_id, reply_id = started["thread"]["id"], started["turn"]["id"]
    rating = f"/v1/threads/{thread_id}/messages/{reply_id}/feedback"

    first = await api.put(rating, json={"rating": "down", "reason": "  It ignored what I said.  "})
    assert (first.status_code, first.json()["rating"], first.json()["reason"]) == (200, "down", "It ignored what I said.")
    await api.put(rating, json={"rating": "up"})
    listed = (await api.get(f"/v1/threads/{thread_id}/messages")).json()
    assert listed["feedback"][reply_id]["rating"] == "up" and listed["feedback"][reply_id]["reason"] is None

    assert (await api.delete(rating)).status_code == 204
    assert (await api.get(f"/v1/threads/{thread_id}/messages")).json()["feedback"] == {}


async def test_only_one_of_manis_replies_in_their_own_conversation_can_be_rated(api, model):
    model(said("I'm here. What has been going on?"))
    started = (await api.post("/v1/threads", json={"content": "work was hard"})).json()
    thread_id = started["thread"]["id"]
    async with pool.as_admin() as conn:
        theirs = await conn.fetchval(
            "select id from public.messages where thread_id = $1 and role = 'user' limit 1", uuid.UUID(thread_id))
    for message_id in (theirs, uuid.uuid4()):
        refused = await api.put(f"/v1/threads/{thread_id}/messages/{message_id}/feedback", json={"rating": "down"})
        assert (refused.status_code, refused.json()["error"]["category"]) == (404, "not_found")


async def test_an_admin_reading_the_conversation_sees_each_replys_rating(api, alice, model):
    from mani.auth.deps import require_admin

    model(said("I'm here. What has been going on?"))
    started = (await api.post("/v1/threads", json={"content": "work was hard"})).json()
    thread_id, reply_id = started["thread"]["id"], started["turn"]["id"]
    await api.put(f"/v1/threads/{thread_id}/messages/{reply_id}/feedback", json={"rating": "down", "reason": "Too long."})
    app = create_app()
    app.dependency_overrides[require_admin] = lambda: alice
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as admin:
        read = (await admin.get(f"/v1/admin/threads/{thread_id}")).json()
    assert (read["feedback"][reply_id]["rating"], read["feedback"][reply_id]["reason"]) == ("down", "Too long.")


async def test_the_library_signs_its_links_holding_no_database_connection(api, monkeypatch):
    """Each link is a call to Storage; made while the request held its connection, a slow Storage held the pool. The
    real signing runs, with only Storage's reply scripted."""
    from mani import storage

    def answer(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"signedURL": "/object/sign/exercises/a.mp3?token=t"})

    monkeypatch.setattr(storage, "_http", lambda: httpx.AsyncClient(transport=httpx.MockTransport(answer)))
    async with pool.as_admin() as conn:
        exercise = await conn.fetchval(
            "insert into admin.exercises (title, category, audio_path, show_on_home_screen) "
            "values ('Zz signing test', 'Anxiety', 'a.mp3', true) returning id")
    try:
        for path in ("/v1/exercises", "/v1/exercises/home", f"/v1/exercises/{exercise}"):
            response = await api.get(path)
            assert response.status_code == 200, (path, response.text)
        assert "token=t" in response.json()["audio_url"]
    finally:
        async with pool.as_admin() as conn:
            await conn.execute("delete from admin.exercises where id = $1", exercise)
