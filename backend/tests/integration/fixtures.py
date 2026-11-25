# ABOUTME: Helpers for whole-turn tests: a scripted verifier, writer and overseer that answer each call of the turn in
# ABOUTME: order and keep what each was sent, the test person, and the reads a test makes of what a turn stored.

from __future__ import annotations

import uuid
from itertools import chain

import asyncpg

from mani.auth.jwt import Claims
from mani.chat import runner
from mani.chat.reply import Checks, Draft, Reading, Review, Safety, Underneath
from mani.chat.verify import Verification
from mani.config import get_settings
from mani.db import llm_calls, profiles, threads
from mani.llm import client
from tests.routes import ROUTE

ALICE = uuid.UUID("a0000000-0000-4000-8000-0000000000d1")


def claims_for(user_id: uuid.UUID) -> Claims:
    return Claims.acting_as(user_id)


CHECKS = Checks(progress="moving", insight="not_due", style="fits", move="approved", faithful="kept", plain="plain")
# The review's own fields, which `said` hands to the review rather than the draft.
_REVIEW_ONLY = set(Review.model_fields) - set(Draft.model_fields)


def said(text: str, *, level: str = "none", notes: str = "", **fields) -> tuple[Draft, Review]:
    """A turn as the writer and the overseer would fill it: the draft, and a review that passes it with that safety
    level, whose `safety_text` is `text` when the level is not none. `safety` may be passed whole instead of `level`;
    the review's own fields (`safety_text`, `safety_line`, `rejected`, `reading`, `verdict`, `note`) go to the review."""
    safety = fields.pop("safety", None) or Safety(level=level)
    reviewed = {name: fields.pop(name) for name in _REVIEW_ONLY & set(fields)}
    route = fields.pop("route", None) or ROUTE
    draft = Draft(route=route, text=text, notes=notes, **fields)
    review = Review(**{"safety": safety, "safety_text": text if safety.level != "none" else None, "checks": CHECKS,
                       "reading": Reading(said=""), "verdict": "pass", "rejected": [], **reviewed})
    return draft, review


def belief_in_their_words(quote: str, text: str | None = None) -> Reading:
    """A reading of one belief their own words state, so it fits at once; `text` is the quote unless given."""
    return Reading(said="", underneath=[Underneath(kind="belief", text=quote if text is None else text, quote=quote,
                                                   in_their_words=True)])


class ScriptedModel:
    """A writer and an overseer that answer from one script, in order, each step in the shape its call asked for, and
    keep what each call was sent under its purpose and what it answered. A tuple of steps is a turn's steps; a scripted
    exception is raised, as a failed call would. The verifier that runs first on each turn finds nothing unless the
    script's next step is a Verification; its calls are kept in `sent` but not counted in `calls` or `answers`."""

    def __init__(self, *steps) -> None:
        self._steps = list(chain.from_iterable(step if isinstance(step, tuple) else (step,) for step in steps))
        self.calls = 0
        self.sent: list[tuple[llm_calls.Purpose, list[dict]]] = []
        self.answers: list[client.Call] = []

    def sent_to(self, purpose: llm_calls.Purpose) -> list[list[dict]]:
        """The messages of each call made for `purpose`, in order."""
        return [messages for asked_for, messages in self.sent if asked_for is purpose]

    @property
    def drafts(self) -> int:
        """How many first drafts the writer was asked for: one for each turn that reached the model."""
        return len(self.sent_to(llm_calls.Purpose.CHAT))

    @property
    def writer_messages(self) -> list[dict]:
        """What the writer was sent for the latest draft."""
        return self.sent_to(llm_calls.Purpose.CHAT)[-1]

    @property
    def overseer_messages(self) -> list[dict]:
        """What the overseer was sent for the latest review."""
        return self.sent_to(llm_calls.Purpose.CHAT_OVERSEER)[-1]

    async def __call__(self, messages, schema, **kwargs):
        if schema is Verification:
            return self._verify(messages, kwargs.get("purpose"))
        assert self.calls < len(self._steps), f"the script ran out at call {self.calls + 1} ({schema.__name__})"
        step = self._steps[self.calls]
        self.calls += 1
        self.sent.append((kwargs.get("purpose"), messages))
        if isinstance(step, Exception):
            raise step
        assert isinstance(step, schema), f"call {self.calls} asked for {schema.__name__}, the script has {step!r}"
        answer = client.Call(value=step, model="test/model", usage=llm_calls.Usage(input_tokens=100, output_tokens=20),
                             latency_ms=1, call_id=uuid.uuid4())
        self.answers.append(answer)
        return answer

    def _verify(self, messages, purpose) -> client.Call[Verification]:
        self.sent.append((purpose, messages))
        scripted = self.calls < len(self._steps) and isinstance(self._steps[self.calls], Verification)
        found = self._steps.pop(self.calls) if scripted else Verification()
        return client.Call(value=found, model="test/model", usage=llm_calls.Usage(input_tokens=100, output_tokens=20),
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
