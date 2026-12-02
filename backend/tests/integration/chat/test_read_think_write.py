# ABOUTME: A turn reads, calls the model holding no database connection, then writes (chat/runner.py).
# ABOUTME: Against a live database with a scripted model: what holds while the model thinks, and after.

import asyncio
import uuid

import pytest

from mani.chat import entry, runner
from mani.config import get_settings
from mani.db import pool
from mani.errors import ErrorCategory, ServiceError
from mani.llm import client
from mani.prompts import cache
from tests.integration.fixtures import (
    STYLE_LABEL,
    ScriptedModel,
    TurnReply,
    said,
    send,
    start,
)
from tests.integration.fixtures import (
    last_user_message_id as _last_user_message_id,
)
from tests.integration.fixtures import (
    thread_row as _thread_row,
)
from tests.integration.fixtures import (
    user_messages as _user_messages,
)


def _checked_out() -> int:
    """Connections in this process's pool that someone holds right now."""
    held = pool.get_pool()
    return held.get_size() - held.get_idle_size()


class _HoldsNothing(ScriptedModel):
    """A model that notes, each time it is asked, how many pool connections are held while it thinks."""

    def __init__(self, *replies: TurnReply) -> None:
        super().__init__(*replies)
        self.held_while_thinking: list[int] = []

    async def __call__(self, messages, schema, **kwargs):
        self.held_while_thinking.append(_checked_out())
        return await super().__call__(messages, schema, **kwargs)


async def _mani_messages(thread_id) -> list[str]:
    async with pool.as_admin() as conn:
        rows = await conn.fetch(
            "select content from public.messages where thread_id = $1 and role = 'mani' order by created_at", thread_id
        )
    return [r["content"] for r in rows]


async def test_no_connection_is_held_while_the_model_thinks_on_a_send_or_an_edit(alice, monkeypatch):
    """A turn held its transaction across the model call (6 to 30 s), so ten turns in flight emptied the
    pool and hung the instance (2026-11-05). The read commits or rolls back before the model is asked."""
    thinking = _HoldsNothing(said("What has been the hardest part?"), said("What changed?"))
    monkeypatch.setattr(client, "complete", thinking)
    thread = await start(alice)

    await runner.send(alice, thread.id, "work has been hard lately")
    await runner.edit(alice, thread.id, await _last_user_message_id(thread.id), "work has been hard this year")

    # Each reply is asked once and read once by the judge, and the judge holds nothing either.
    assert thinking.calls == 2
    assert thinking.held_while_thinking == [0, 0, 0, 0]
    assert await _user_messages(thread.id) == [STYLE_LABEL, "work has been hard this year"]


async def test_the_same_message_on_two_instances_at_once_stores_one_turn(alice, monkeypatch):
    """Two instances do not share the in-process wait on a message id, so both read before either writes and
    both pay. The second write finds the first's turn under the thread lock and returns it."""
    slow = ScriptedModel(said("What has been the hardest part?"))
    real = slow.__call__

    async def thinking(*args, **kwargs):
        await asyncio.sleep(0.3)
        return await real(*args, **kwargs)

    monkeypatch.setattr(client, "complete", thinking)
    thread = await start(alice, style=None)
    client_message_id = uuid.uuid4()

    config = await cache.load()

    def on_its_own_instance():
        async def steps(conn, ask):
            return await entry.send(
                conn, alice, thread.id, "work was hard", client_message_id, ask=ask, config=config,
                answer_failure=True,
            )
        return runner.run(alice, thread.id, steps, answer_failure=True)

    first, second = await asyncio.gather(on_its_own_instance(), on_its_own_instance())

    assert slow.calls == 2
    assert first.message_id == second.message_id
    assert {first.was_duplicate, second.was_duplicate} == {False, True}
    assert await _user_messages(thread.id) == ["work was hard"]


@pytest.mark.parametrize("fails", ["while_thinking", "at_the_write"])
async def test_a_failed_edit_leaves_the_original_exchange_in_place(alice, monkeypatch, fails):
    """The edit's promise: the original message and Mani's reply stay unless the new turn is written."""
    first = ScriptedModel(said("What has been the hardest part?"))
    monkeypatch.setattr(client, "complete", first)
    thread = await start(alice)
    await send(alice, thread.id, "work has been hard lately")
    before = await _thread_row(alice, thread.id)
    replies_before = await _mani_messages(thread.id)

    async def timed_out(messages, schema, **kwargs):
        raise ServiceError("provider timed out", ErrorCategory.LLM_TIMEOUT, retryable=True)

    # Only dashes and spaces: empty once the dashes go, so the write refuses it.
    empty = ScriptedModel(said(" — "))
    monkeypatch.setattr(client, "complete", timed_out if fails == "while_thinking" else empty)
    with pytest.raises(ServiceError):
        await runner.edit(alice, thread.id, await _last_user_message_id(thread.id), "it's more that I'm tired")

    assert await _user_messages(thread.id) == [STYLE_LABEL, "work has been hard lately"]
    assert await _mani_messages(thread.id) == replies_before
    after = await _thread_row(alice, thread.id)
    assert (after.message_count, after.understanding) == (before.message_count, before.understanding)


async def test_past_the_minute_limit_a_turn_is_refused_with_where_to_get_help(alice, model, monkeypatch):
    scripted = model(said("What has been the hardest part?"))
    monkeypatch.setattr(get_settings(), "minute_message_limit", 2)
    thread = await start(alice, style=None)
    await send(alice, thread.id, "work has been hard lately")
    await send(alice, thread.id, "and it's getting worse")

    with pytest.raises(ServiceError) as refused:
        await send(alice, thread.id, "I am going to kill myself")
    assert refused.value.category is ErrorCategory.RATE_LIMITED and refused.value.status_code == 429
    assert refused.value.retryable
    assert "call 911 now, or call or text 988" in refused.value.user_message
    assert scripted.calls == 2


async def test_editing_the_same_message_counts_against_the_minute_limit(alice, model, monkeypatch):
    """An edit takes the earlier exchange back before the count, so counting their messages let edits buy unlimited
    paid replies. Each paid reply is counted, whatever became of its message; the style tap costs none."""
    scripted = model(said("Go on."), said("Tell me more."), said("And then?"), said("A fourth paid reply."))
    monkeypatch.setattr(get_settings(), "minute_message_limit", 3)
    thread = await start(alice)
    await send(alice, thread.id, "work has been hard lately")
    for words in ("work has been awful lately", "work has been grim lately"):
        await runner.edit(alice, thread.id, await _last_user_message_id(thread.id), words)

    with pytest.raises(ServiceError) as refused:
        await runner.edit(alice, thread.id, await _last_user_message_id(thread.id), "work has been unbearable")
    assert refused.value.category is ErrorCategory.RATE_LIMITED and scripted.calls == 3


async def test_an_empty_pool_refuses_quickly_as_busy_instead_of_hanging(alice, monkeypatch):
    monkeypatch.setattr(get_settings(), "db_acquire_timeout_seconds", 0.1)
    size = pool.get_pool().get_max_size()
    holders = [await pool.get_pool().acquire() for _ in range(size)]
    try:
        with pytest.raises(ServiceError) as refused:
            async with pool.as_user(alice):
                pass
    finally:
        for conn in holders:
            await pool.get_pool().release(conn)

    assert refused.value.category is ErrorCategory.BUSY and refused.value.status_code == 503
    assert refused.value.retryable
    assert refused.value.user_message == "Mani is busy right now. Please try again in a moment."
