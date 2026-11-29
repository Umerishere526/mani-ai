# ABOUTME: Reads and writes a tester's 👍/👎 on Mani's replies (public.reply_feedback), one per reply, with a note.
# ABOUTME: Only one of Mani's own replies in the person's own conversation can be rated.

from __future__ import annotations

import uuid

import asyncpg

from mani.models.api import FeedbackOut, FeedbackRating


async def rate(
    conn: asyncpg.Connection,
    user_id: uuid.UUID | str,
    thread_id: uuid.UUID,
    message_id: uuid.UUID,
    rating: FeedbackRating,
    reason: str | None,
) -> FeedbackOut | None:
    """Sets or replaces the rating. None when the message is not one of Mani's replies in their conversation."""
    row = await conn.fetchrow(
        """
        insert into public.reply_feedback (user_id, message_id, rating, reason)
        select $1, m.id, $4, $5
          from public.messages m
         where m.id = $3 and m.thread_id = $2 and m.user_id = $1 and m.role = 'mani'
        on conflict (user_id, message_id) do update
           set rating = excluded.rating, reason = excluded.reason, updated_at = now()
        returning rating, reason, updated_at
        """,
        user_id, thread_id, message_id, rating, reason,
    )
    return FeedbackOut.model_validate(dict(row)) if row else None


async def clear(conn: asyncpg.Connection, user_id: uuid.UUID | str, message_id: uuid.UUID) -> None:
    """Removes the rating, if there is one. Clearing an unrated reply is not an error: it stays unrated."""
    await conn.execute(
        "delete from public.reply_feedback where user_id = $1 and message_id = $2", user_id, message_id
    )


async def for_thread(
    conn: asyncpg.Connection, thread_id: uuid.UUID | str, user_id: uuid.UUID | str | None = None
) -> dict[str, FeedbackOut]:
    """Every rating on a conversation's replies by message id: the person's own, or, with no `user_id`, every one,
    which only an admin connection reads."""
    rows = await conn.fetch(
        """
        select f.message_id, f.rating, f.reason, f.updated_at
          from public.reply_feedback f
          join public.messages m on m.id = f.message_id
         where m.thread_id = $1 and ($2::uuid is null or f.user_id = $2)
        """,
        thread_id, user_id,
    )
    return {str(row["message_id"]): FeedbackOut.model_validate(dict(row)) for row in rows}
