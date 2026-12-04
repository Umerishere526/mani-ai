# ABOUTME: Saves the thread state a turn is about to overwrite, and puts it back when that turn's message is edited,
# ABOUTME: keeping the safety the conversation established. One turn back only: the snapshot is cleared once used.

from __future__ import annotations

import uuid

import asyncpg

from mani.chat import record as rec
from mani.chat.greeting import OPENING_MESSAGES
from mani.chat.safety import State
from mani.db import threads
from mani.db.threads import TurnContext, load_turn_context
from mani.errors import ErrorCategory, ServiceError
from mani.models.rows import TechniqueState

_REFUSALS = {
    "not_found": (ErrorCategory.NOT_FOUND, "That message is not available."),
    "tapped": (ErrorCategory.CONFLICT, "A message sent by tapping an option cannot be edited."),
    "not_last": (ErrorCategory.CONFLICT, "Only your last message can be edited."),
}


# The record keys an edit never takes back (muhammad, 2026-12-01: editing a message must not erase previously
# established safety information). Her plan question is not one: the edit deletes the reply that asked it, so it
# stands as asked only when a reply before that one asked it.
_SAFETY_KEYS = (rec.SAFETY_TRACK,)
_RANK = {State.CLEAR.value: 0, State.UNSURE.value: 1, State.DANGER.value: 2}


def kept_safety(before: dict, now: dict) -> tuple[dict, str]:
    """The record and safety state an edit restores: the record from `before` the turn, with the safety keys `now`
    holds kept, and the more serious of the two safety states."""
    restored = {**(before.get("understanding") or {})}
    current = now.get("understanding") or {}
    restored.update({key: current[key] for key in _SAFETY_KEYS if key in current})
    # Her plan question was asked or owed in the turn the edit takes back: with the reply that asked it gone, it is
    # owed again unless an earlier reply asked it.
    if (current.get(rec.PLAN_ASKED) or current.get(rec.PLAN_OWED)) and not restored.get(rec.PLAN_ASKED):
        restored[rec.PLAN_OWED] = True
    then, later = before.get("safety") or State.CLEAR.value, now.get("safety") or State.CLEAR.value
    return restored, later if _RANK[later] > _RANK[then] else then


def snapshot_of(ctx: TurnContext) -> dict:
    """What the turn about to run will overwrite, as JSON."""
    return {
        "title": ctx.thread.title,
        "understanding": ctx.thread.understanding,
        "safety": ctx.thread.safety,
        "technique": ctx.technique.model_dump(mode="json") if ctx.technique else None,
    }


async def save(conn: asyncpg.Connection, ctx: TurnContext, user_id: uuid.UUID | str) -> None:
    await conn.execute(
        "update public.threads set rewind_snapshot = $1::jsonb where id = $2 and user_id = $3",
        snapshot_of(ctx), ctx.thread.id, user_id,
    )


def _refuse(category: ErrorCategory, user_message: str) -> ServiceError:
    return ServiceError(user_message, category, user_message=user_message)


async def undo_last_turn(
    conn: asyncpg.Connection, user_id: uuid.UUID | str, thread_id: uuid.UUID | str, message_id: uuid.UUID | str
) -> None:
    """Delete the person's last message and Mani's reply, and restore the state from before that turn.
    Raises a ServiceError, changing nothing, when the turn cannot be undone safely."""
    await threads.lock(conn, thread_id)
    ctx = await load_turn_context(conn, thread_id, user_id)
    if ctx is None:
        raise _refuse(ErrorCategory.NOT_FOUND, "That conversation is not available.")
    thread = ctx.thread
    if thread.message_count <= OPENING_MESSAGES:
        raise _refuse(ErrorCategory.CONFLICT, "The style you chose cannot be edited.")
    if ctx.summary and ctx.summary.summarized_message_count >= thread.message_count - 1:
        raise _refuse(ErrorCategory.CONFLICT, "That message is already part of this conversation's summary.")
    snapshot = await conn.fetchval(
        "select rewind_snapshot from public.threads where id = $1 and user_id = $2", thread_id, user_id
    )
    if snapshot is None:
        raise _refuse(ErrorCategory.CONFLICT, "That message cannot be edited.")

    outcome = await conn.fetchval("select public.delete_last_message_pair($1, $2)", thread_id, message_id)
    if outcome != "deleted":
        category, message = _REFUSALS[outcome]
        raise _refuse(category, message)

    understanding, safety = kept_safety(snapshot, {"understanding": thread.understanding, "safety": thread.safety})
    await _restore(conn, user_id, thread_id, {**snapshot, "understanding": understanding, "safety": safety})


async def _restore(conn: asyncpg.Connection, user_id, thread_id, snapshot: dict) -> None:
    await conn.execute(
        "update public.threads set title = $1 where id = $2 and user_id = $3",
        snapshot["title"], thread_id, user_id,
    )
    await conn.execute(
        "update public.threads set understanding = $1::jsonb, rewind_snapshot = null where id = $2 and user_id = $3",
        snapshot["understanding"], thread_id, user_id,
    )
    await threads.set_safety(conn, thread_id, user_id, snapshot.get("safety") or "clear")
    if snapshot["technique"] is None:
        await conn.execute("delete from public.thread_technique_state where thread_id = $1", thread_id)
    else:
        t = TechniqueState.model_validate(snapshot["technique"])
        await conn.execute(
            """
            insert into public.thread_technique_state
                (thread_id, user_id, framework_id, outcome, phase, at_message_count)
            values ($1, $2, $3, $4, $5, $6)
            on conflict (thread_id) do update set
                framework_id     = excluded.framework_id,
                outcome          = excluded.outcome,
                phase            = excluded.phase,
                at_message_count = excluded.at_message_count
            """,
            thread_id, user_id, t.framework_id, t.outcome.value, t.phase, t.at_message_count,
        )
