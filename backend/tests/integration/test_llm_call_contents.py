# ABOUTME: Checks the prompt log against a live database: a call's prompt and reply are read back beside its cost,
# ABOUTME: are cleared once past their time, and go with the conversation while the cost row stays.
from __future__ import annotations

import datetime as dt

from mani import catch_up
from mani.db import llm_call_contents, llm_calls, pool, turn_traces
from mani.llm import client
from tests.integration.fixtures import ALICE, start

REQUEST = {"messages": [{"role": "user", "content": "i'm sad"}], "reasoning_effort": "high"}


async def _recorded(thread_id, purpose=llm_calls.Purpose.CHAT, reply=None):
    return await client._record(
        purpose=purpose, model="test/model", outcome=llm_calls.Outcome.OK,
        usage=llm_calls.Usage(input_tokens=100, output_tokens=20, cost_usd=0.02), latency_ms=1200, user_id=ALICE,
        thread_id=thread_id, prompt_version_id=None, error_message=None, request=REQUEST,
        reply=reply or {"text": "I'm sorry you're feeling sad."})


async def test_a_conversations_calls_are_read_in_order_each_with_its_prompt_reply_and_cost(alice):
    thread = await start(alice, style=None)
    await _recorded(thread.id)
    await _recorded(thread.id, llm_calls.Purpose.REPLY_CHECK, {"text": "I'm sorry.", "ask": ""})

    async with pool.as_admin() as conn:
        calls = await llm_call_contents.calls_for_thread(conn, thread.id)

    assert [c["purpose"] for c in calls] == ["chat", "reply_check"]
    assert calls[0]["request"] == REQUEST and calls[0]["reply"] == {"text": "I'm sorry you're feeling sad."}
    assert calls[0]["cost_usd"] == 0.02 and calls[0]["latency_ms"] == 1200 and calls[0]["outcome"] == "ok"
    assert calls[1]["reply"] == {"text": "I'm sorry.", "ask": ""}


async def test_a_prompt_past_its_time_is_cleared_by_the_next_call_and_its_cost_row_stays(alice):
    thread = await start(alice, style=None)
    await _recorded(thread.id)
    async with pool.as_admin() as conn:
        await conn.execute("update admin.llm_call_contents set expires_at = $2 where thread_id = $1", thread.id,
                           dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=1))
    await _recorded(thread.id)

    async with pool.as_admin() as conn:
        calls = await llm_call_contents.calls_for_thread(conn, thread.id)

    assert ["request" in c for c in calls] == [False, True]


async def test_words_past_their_time_are_never_read_and_the_schedule_removes_them_with_no_call_to_wait_for(alice):
    """While no account under test review is chatting no call is recorded, so nothing else would ever remove them."""
    thread = await start(alice, style=None)
    call_id = await _recorded(thread.id)
    past = dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=1)
    async with pool.as_admin() as conn:
        message_id = await conn.fetchval("select id from public.messages where thread_id = $1 limit 1", thread.id)
        await turn_traces.record(conn, thread_id=thread.id, message_id=message_id, llm_call_id=call_id,
                                 trace={"phase": "understand"}, raw_reply={"text": "I'm sorry you're feeling sad."})
        await conn.execute("update admin.llm_call_contents set expires_at = $2 where thread_id = $1", thread.id, past)
        await conn.execute("update admin.turn_traces set raw_expires_at = $2 where thread_id = $1", thread.id, past)

        assert ["request" in c for c in await llm_call_contents.calls_for_thread(conn, thread.id)] == [False]
        assert (await turn_traces.for_thread(conn, thread.id))[str(message_id)] == {"trace": {"phase": "understand"}}

    assert await catch_up.expired_words() >= 2
    async with pool.as_admin() as conn:
        assert await conn.fetchval("select count(*) from admin.llm_call_contents where thread_id = $1", thread.id) == 0
        assert await conn.fetchval(
            "select count(*) from admin.turn_traces where thread_id = $1 and raw_reply is not null", thread.id) == 0


async def test_deleting_the_conversation_removes_its_prompts_and_keeps_what_the_calls_cost(alice):
    thread = await start(alice, style=None)
    call_id = await _recorded(thread.id)

    async with pool.as_admin() as conn:
        await conn.execute("delete from public.threads where id = $1", thread.id)
        kept = await conn.fetchval("select count(*) from admin.llm_call_contents where llm_call_id = $1", call_id)
        cost = await conn.fetchval("select cost_usd from admin.llm_calls where id = $1", call_id)

    assert kept == 0 and float(cost) == 0.02
