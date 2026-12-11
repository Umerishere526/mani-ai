# ABOUTME: A turn reads, calls the model holding no database connection, then writes (chat/runner.py).
# ABOUTME: Against a live database with a scripted model: what holds while the model thinks, and after.

import asyncio
import uuid
from dataclasses import replace

import pytest

from mani.chat import crisis, runner, turn
from mani.chat.safety import Urgency
from mani.chat.reply import TurnReply
from mani.config import get_settings
from mani.db import pool, turn_traces
from mani.errors import ErrorCategory, ServiceError
from mani.llm import client
from mani.prompts import cache
from tests.integration.fixtures import (
    ScriptedModel,
    last_user_message_id as _last_user_message_id,
    said,
    send,
    start,
    thread_row as _thread_row,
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

    assert thinking.calls == 2
    assert thinking.held_while_thinking == [0, 0]
    assert await _user_messages(thread.id) == ["Supportive", "work has been hard this year"]


async def test_a_turns_recorded_trace_carries_how_long_each_stage_took(alice, model):
    """Only the model's time was traced, so a slow turn could not say whether the database passes or the model
    made it slow. The trace keeps each pass, the first chunk's wait and the whole turn, in milliseconds."""
    model(said("What has been the hardest part?"))
    thread = await start(alice)

    sent = await runner.send(alice, thread.id, "work has been hard lately")
    # The scripted model's call has no admin.llm_calls row to link to.
    await turn.record_trace(replace(sent, llm_call_id=None), thread.id)

    async with pool.as_admin() as conn:
        recorded = (await turn_traces.for_thread(conn, thread.id))[str(sent.message_id)]["trace"]
    timings = {key: recorded[key] for key in ("read_ms", "write_ms", "total_ms", "first_token_ms", "latency_ms")}
    assert all(isinstance(ms, int) and ms >= 0 for ms in timings.values()), timings
    assert timings["total_ms"] >= timings["read_ms"] + timings["write_ms"]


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
            return await turn.send(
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

    assert await _user_messages(thread.id) == ["Supportive", "work has been hard lately"]
    assert await _mani_messages(thread.id) == replies_before
    after = await _thread_row(alice, thread.id)
    assert (after.message_count, after.understanding) == (before.message_count, before.understanding)


async def test_a_turn_that_never_asks_the_model_can_still_be_edited_back_to_its_own_starting_state(alice, model):
    """The state an edit puts back is saved by the pass that keeps the turn: the write for a turn that asks the model,
    the only pass for one that does not (here, Mani's reply copied back). The title the turn before set survives."""
    asked = "Tell me more about what happens on the days it gets to be too much for you."
    scripted = model(said("Go on."), said(asked, title="Work pressure"), said("What about them?"))
    thread = await start(alice)
    await send(alice, thread.id, "work is a lot")
    await send(alice, thread.id, "my boss")
    await send(alice, thread.id, asked)
    assert scripted.calls == 2, "the copied reply never reached the model"

    await runner.edit(alice, thread.id, await _last_user_message_id(thread.id), "the deadlines")

    assert (await _thread_row(alice, thread.id)).title == "Work pressure"
    assert (await _mani_messages(thread.id))[-1] == "What about them?"


async def test_past_the_minute_limit_a_turn_is_refused_unread_and_its_words_pick_no_number(alice, model, monkeypatch):
    scripted = model(said("What has been the hardest part?"))
    monkeypatch.setattr(get_settings(), "minute_message_limit", 2)
    thread = await start(alice, style=None)
    await send(alice, thread.id, "work has been hard lately")
    await send(alice, thread.id, "and it's getting worse")

    with pytest.raises(ServiceError) as refused:
        await send(alice, thread.id, "I am going to kill myself")
    assert refused.value.category is ErrorCategory.RATE_LIMITED and refused.value.status_code == 429
    assert refused.value.retryable
    assert refused.value.user_message == crisis.TOO_FAST[Urgency.ORDINARY], "nothing was identified before it"
    assert scripted.calls == 2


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


async def test_the_acknowledgement_reaches_the_person_in_the_first_two_replies_only(alice, model):
    """Lolly, 2026-12-11: the summaries repeated her on every reply, and after the first or second exchange they are
    to go. In Directive the third reply is sent without its acknowledgement, and the trace keeps what Mani wrote and
    that it was not shown."""
    heard = ("That has been wearing on you.", "The tasks keep coming with no say from you.", "Months of this is a lot.")
    model(*(said(f"Here is what stands out, {n}.", acknowledgement=line, question={"ask": f"What happened, {n}?"})
            for n, line in zip(("one", "two", "three"), heard)))
    thread = await start(alice, style="Directive")

    for message in ("work has been hard lately", "my manager keeps adding tasks", "since the spring"):
        sent = await runner.send(alice, thread.id, message)

    first, second, third = (await _mani_messages(thread.id))[-3:]
    assert first.startswith(heard[0]) and second.startswith(heard[1])
    assert third == "Here is what stands out, three.\n\nWhat happened, three?"
    assert sent.trace["acknowledgement"] == {"text": heard[2], "shown": False}
