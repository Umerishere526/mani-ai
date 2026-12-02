# ABOUTME: Helpers for whole-turn tests: a scripted model that serves the turn's reply and counts its calls, the test
# ABOUTME: person, and the reads a test makes of what a turn stored. Pytest fixtures live in conftest.py beside it.

from __future__ import annotations

import uuid

import asyncpg

from mani.auth.jwt import Claims
from mani.chat import runner
from mani.chat.safety.judgment import Safety
from mani.chat.styles import STYLES
from mani.config import get_settings
from mani.db import llm_calls, profiles, threads
from mani.llm import client
from mani.models.rows import TechniqueOutcome, TechniqueState
from tests.styled import STYLE, load

TurnReply = load("fields").TurnReply

# The style a conversation opens in: the one under test (MANI_TEST_STYLE), so whole turns run that style's own turn.
STYLE_LABEL = STYLES[STYLE].label

ALICE = uuid.UUID("a0000000-0000-4000-8000-0000000000d1")


def claims_for(user_id: uuid.UUID) -> Claims:
    return Claims.acting_as(user_id)


def said(text: str, *, level: str = "none", notes: str = "", **fields) -> TurnReply:
    """A reply as the model would fill it; `safety` may be passed whole instead of `level`."""
    safety = fields.pop("safety", None) or Safety(level=level)
    return TurnReply(text=text, safety=safety, notes=notes, **fields)


class ScriptedModel:
    """A model that answers from a script, in order, and keeps what each call was sent."""

    def __init__(self, *replies: TurnReply) -> None:
        self._replies = list(replies)
        self.calls = 0
        self.sent: list[list[dict]] = []
        self.kwargs: dict = {}
        # What the judge says to each reply it reads, in order: a list of problems, or none when it passes.
        self.findings: list[list[str]] = []
        self.judged = 0

    @property
    def last_messages(self) -> list[dict] | None:
        return self.sent[-1] if self.sent else None

    async def __call__(self, messages, schema, **kwargs):
        if kwargs.get("purpose") is llm_calls.Purpose.JUDGE:
            return await self._judged(schema, kwargs)
        self.calls += 1
        self.sent.append(messages)
        self.kwargs = kwargs
        reply = self._replies[min(self.calls - 1, len(self._replies) - 1)]
        usage = llm_calls.Usage(input_tokens=100, output_tokens=20)
        # Recorded as client.complete records every call, so the turn's trace and call link point at a real row.
        from mani.db import pool

        async with pool.as_admin() as conn:
            call_id = await llm_calls.record(
                conn, purpose=kwargs.get("purpose", llm_calls.Purpose.CHAT), model="test/model",
                outcome=llm_calls.Outcome.OK, usage=usage, latency_ms=1, user_id=kwargs.get("user_id"),
                thread_id=kwargs.get("thread_id"))
        return client.Call(value=schema.model_validate(reply.model_dump()), model="test/model", usage=usage,
                           latency_ms=1, call_id=call_id)


    async def _judged(self, schema, kwargs):
        """The judge's answer from the script: it passes every reply unless `findings` holds problems for it."""
        problems = self.findings[self.judged] if self.judged < len(self.findings) else []
        self.judged += 1
        usage = llm_calls.Usage(input_tokens=100, output_tokens=20)
        from mani.db import pool

        async with pool.as_admin() as conn:
            call_id = await llm_calls.record(
                conn, purpose=llm_calls.Purpose.JUDGE, model="test/judge", outcome=llm_calls.Outcome.OK, usage=usage,
                latency_ms=1, user_id=kwargs.get("user_id"), thread_id=kwargs.get("thread_id"))
        return client.Call(value=schema(passes=not problems, problems=problems), model="test/judge", usage=usage,
                           latency_ms=1, call_id=call_id)


async def reachable() -> bool:
    try:
        conn = await asyncpg.connect(get_settings().database_url, timeout=3)
    except (OSError, asyncpg.PostgresError):
        return False
    await conn.close()
    return True


async def start(claims: Claims, style: str | None = STYLE_LABEL):
    """A conversation opened, with its style chosen by a tap when `style` is given, as the app does."""
    from mani.chat import entry
    from mani.db import pool

    async with pool.as_user(claims) as conn:
        await profiles.upsert(conn, ALICE, nickname="Al")
        thread = await entry.start_thread(conn, claims)
    if style:
        await runner.send(claims, thread.id, style)
    return thread


async def send(claims: Claims, thread_id, content, **kwargs):
    return await runner.send(claims, thread_id, content, **kwargs)


async def thread_row(claims: Claims, thread_id):
    from mani.db import pool

    async with pool.as_user(claims) as conn:
        return (await threads.load_turn_context(conn, thread_id, ALICE)).thread


async def last_user_message_id(thread_id):
    from mani.db import pool

    async with pool.as_admin() as conn:
        return await conn.fetchval(
            "select id from public.messages where thread_id = $1 and role = 'user' order by created_at desc limit 1",
            thread_id,
        )


async def user_messages(thread_id) -> list[str]:
    from mani.db import pool

    async with pool.as_admin() as conn:
        rows = await conn.fetch(
            "select content from public.messages where thread_id = $1 and role = 'user' order by created_at", thread_id
        )
    return [r["content"] for r in rows]


def facts_of(scripted) -> str:
    return scripted.last_messages[-1]["content"]


async def put_technique(thread_id, framework_id: str, outcome: TechniqueOutcome, phase: str | None) -> None:
    from mani.db import pool

    async with pool.as_admin() as conn:
        await threads.apply(conn, thread_id, ALICE, threads.ThreadUpdates(technique=TechniqueState(
            thread_id=thread_id, framework_id=framework_id, outcome=outcome, phase=phase, at_message_count=4)))


async def put_record(thread_id, record: dict, safety_state: str = "clear") -> None:
    from mani.db import pool

    async with pool.as_admin() as conn:
        await conn.execute("update public.threads set understanding = $2::jsonb, safety = $3 where id = $1",
                           thread_id, record, safety_state)
