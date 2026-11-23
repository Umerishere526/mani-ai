# ABOUTME: Helpers for whole-turn tests: a scripted model that serves the turn's reply and counts its calls, the test
# ABOUTME: person, and the reads a test makes of what a turn stored. Pytest fixtures live in conftest.py beside it.

from __future__ import annotations

import uuid

import asyncpg

from mani.auth.jwt import Claims
from mani.chat import runner
import re
from dataclasses import dataclass

from mani.chat.plan import OfferCheck, Plan, Safety, Said, SetMove, Summary, Writing
from mani.config import get_settings
from mani.db import llm_calls, profiles, threads
from mani.llm import client

ALICE = uuid.UUID("a0000000-0000-4000-8000-0000000000d1")


def claims_for(user_id: uuid.UUID) -> Claims:
    return Claims.acting_as(user_id)


@dataclass(frozen=True)
class Scripted:
    """One scripted turn: the plan the planner gives and the text the writer gives, or an exception either raises.
    `grounded`: an offer cites the person's last message as its goal and belief, so the real offer check passes."""

    plan: Plan | Exception
    text: str | Exception | None
    grounded: bool = False


def said(text: str | Exception | None, *, level: str = "none", notes: str = "", grounded: bool = True,
         **fields) -> Scripted:
    """A turn as the two models would fill it; `safety` may be passed whole instead of `level`; `action`,
    `framework`, `stage` and `stages_answered` are the plan's set move. `notes` is no longer part of a plan."""
    safety = fields.pop("safety", None) or Safety(level=level)
    fields.pop("route", None)
    move = SetMove(action=fields.pop("action", "none"), framework=fields.pop("framework", None),
                   stage=fields.pop("stage", None), stages_answered=fields.pop("stages_answered", []))
    step = fields.pop("step", "offer" if move.action == "offer" else "stage" if move.stage else "listen")
    plan = Plan(safety=safety, step=step, set=move, **fields)
    return Scripted(plan=plan, text=text, grounded=grounded and move.action == "offer" and plan.offer_check is None)


_THEIR_MESSAGE = re.compile(r"^\[their message (\d+)\] (.*)$", re.S)
_NEXT_ID = re.compile(r"New said entries you add this turn get ids from (\d+) on")


def _grounded(plan: Plan, messages: list[dict]) -> Plan:
    """The plan's offer, citing the person's last message as evidence the way a planner would."""
    number, text = next(_THEIR_MESSAGE.match(m["content"]).groups() for m in reversed(messages)
                        if m["role"] == "user" and _THEIR_MESSAGE.match(m["content"]))
    first = int(_NEXT_ID.search(messages[-1]["content"]).group(1))
    evidence = Summary(summary=text, said=[first])
    return plan.model_copy(update={"said": [*plan.said, Said(message=int(number), text=text, restates=None)],
                                   "goal": evidence, "offer_check": OfferCheck(heard="they said so", belief=evidence)})


class ScriptedModel:
    """A model that answers from a script, in order: each planner call takes the next scripted turn, and the writer
    call after it gives that turn's text. A scripted exception is raised, as a failed call would. `calls` counts turns
    (planner calls); `provider_calls` counts every call."""

    def __init__(self, *replies: Scripted | Exception) -> None:
        self._replies = list(replies)
        self._current: Scripted | None = None
        self.calls = 0
        self.provider_calls = 0
        self.sent: list[list[dict]] = []
        self.planner_sent: list[list[dict]] = []
        self.writer_sent: list[list[dict]] = []
        self.kwargs: dict = {}

    @property
    def last_messages(self) -> list[dict] | None:
        return self.planner_sent[-1] if self.planner_sent else None

    async def __call__(self, messages, schema, **kwargs):
        self.provider_calls += 1
        self.sent.append(messages)
        self.kwargs = kwargs
        if schema is Writing:
            self.writer_sent.append(messages)
            text = self._current.text if self._current else None
            if isinstance(text, Exception):
                raise text
            return self._call(Writing(text=text or ""))
        self.calls += 1
        self.planner_sent.append(messages)
        reply = self._replies[min(self.calls - 1, len(self._replies) - 1)]
        if isinstance(reply, Exception):
            raise reply
        self._current = reply
        if isinstance(reply.plan, Exception):
            raise reply.plan
        plan = _grounded(reply.plan, messages) if reply.grounded else reply.plan
        return self._call(schema.model_validate(plan.model_dump()))

    @staticmethod
    def _call(value):
        return client.Call(value=value, model="test/model", usage=llm_calls.Usage(input_tokens=100, output_tokens=20),
                           latency_ms=1, call_id=uuid.uuid4())


async def reachable() -> bool:
    try:
        conn = await asyncpg.connect(get_settings().database_url, timeout=3)
    except (OSError, asyncpg.PostgresError):
        return False
    await conn.close()
    return True


async def start(claims: Claims, style: str | None = "Supportive"):
    """A conversation opened, with its style chosen by a tap when `style` is given, as the app does."""
    from mani.chat import turn
    from mani.db import pool

    async with pool.as_user(claims) as conn:
        await profiles.upsert(conn, ALICE, nickname="Al")
        thread = await turn.start_thread(conn, claims)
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
