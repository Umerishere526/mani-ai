# ABOUTME: Reads and writes messages. Every read carries its own ownership predicate.
# ABOUTME: Writes go through security-definer functions so Mani's turns cannot be forged.

import datetime as dt
import uuid
from dataclasses import dataclass
from typing import Any

import asyncpg

from mani.models.rows import Message

COLUMNS = (
    "id, thread_id, user_id, role, content, prompt_options, "
    "selected_prompt, client_message_id, created_at"
)

DEFAULT_PAGE = 50
# Past the budget, the oldest messages leave the model's view this many at a time, so what it is
# shown stays the same, and its cached prefix with it, until the next block leaves.
CONTEXT_DROP_BLOCK = 20
# A bound on what one turn reads, far past any thread the budget would show whole.
CONTEXT_MAX_ROWS = 1_000


@dataclass(frozen=True)
class Page:
    messages: list[Message]
    next_cursor: str | None


async def list_for_thread(
    conn: asyncpg.Connection,
    thread_id: uuid.UUID | str,
    user_id: uuid.UUID | str,
    limit: int = DEFAULT_PAGE,
    cursor: dt.datetime | None = None,
) -> Page:
    """A page of a thread's messages, newest first.

    `user_id` is not optional. The equivalent in the previous system filtered on
    thread_id alone and ran on a connection that bypassed RLS, which is how one user
    read another's transcript. RLS would now stop that on its own; the predicate is
    here as well because a single control is not a control.
    """
    rows = await conn.fetch(
        f"""
        select {COLUMNS} from public.messages
         where thread_id = $1
           and user_id = $2
           and ($3::timestamptz is null or created_at < $3)
         order by created_at desc
         limit $4
        """,
        thread_id, user_id, cursor, limit + 1,
    )

    has_more = len(rows) > limit
    page = Message.from_records(rows[:limit])
    next_cursor = page[-1].created_at.isoformat() if has_more and page else None
    return Page(messages=page, next_cursor=next_cursor)


@dataclass(frozen=True)
class History:
    # What the model is shown, oldest first.
    messages: list[Message]
    # How many of the thread's oldest messages were left out to fit the budget.
    dropped: int


async def for_context(
    conn: asyncpg.Connection,
    thread_id: uuid.UUID | str,
    user_id: uuid.UUID | str,
    *,
    budget_chars: int,
) -> History:
    """The thread for the model's view of the conversation: all of it while it fits the budget,
    then without its oldest messages, dropped CONTEXT_DROP_BLOCK at a time.

    Bounded unconditionally by CONTEXT_MAX_ROWS. The previous implementation dropped its limit
    once a summary existed, so a thread with a stale checkpoint resent every message after it on
    every turn.
    """
    rows = await conn.fetch(
        f"""
        select * from (
            select {COLUMNS} from public.messages
             where thread_id = $1 and user_id = $2
             order by created_at desc
             limit $3
        ) recent order by created_at
        """,
        thread_id, user_id, CONTEXT_MAX_ROWS,
    )
    messages = Message.from_records(rows)
    unread = 0
    if len(messages) == CONTEXT_MAX_ROWS:
        total = await conn.fetchval(
            "select count(*) from public.messages where thread_id = $1 and user_id = $2",
            thread_id, user_id,
        )
        unread = total - len(messages)
    size = sum(len(m.content) for m in messages)
    dropped = 0
    while size > budget_chars and dropped < len(messages):
        block = messages[dropped:dropped + CONTEXT_DROP_BLOCK]
        size -= sum(len(m.content) for m in block)
        dropped += len(block)
    return History(messages[dropped:], unread + dropped)


async def latest_mani_id(
    conn: asyncpg.Connection, thread_id: uuid.UUID | str, user_id: uuid.UUID | str
) -> uuid.UUID | None:
    """The newest message from Mani in a thread.

    Its buttons are the only live ones. Knowing which message that is has to come from
    the thread rather than from whatever page is being rendered, or page two would
    present its own newest reply as though its offer were still open.
    """
    return await conn.fetchval(
        "select id from public.messages "
        "where thread_id = $1 and user_id = $2 and role = 'mani' "
        "order by created_at desc limit 1",
        thread_id, user_id,
    )


async def find_by_client_id(
    conn: asyncpg.Connection,
    user_id: uuid.UUID | str,
    client_message_id: uuid.UUID | str,
) -> Message | None:
    """The idempotency lookup, scoped to the caller.

    The previous version looked this up globally, so a guessed or colliding id returned
    a stranger's message.
    """
    row = await conn.fetchrow(
        f"select {COLUMNS} from public.messages "
        "where user_id = $1 and client_message_id = $2",
        user_id, client_message_id,
    )
    return Message.from_record(row)


async def thread_of_client_message(
    conn: asyncpg.Connection,
    user_id: uuid.UUID | str,
    client_message_id: uuid.UUID | str,
) -> uuid.UUID | None:
    """The conversation a message with this client id was already sent in, if it was."""
    message = await find_by_client_id(conn, user_id, client_message_id)
    return message.thread_id if message else None


async def find_pair_by_client_id(
    conn: asyncpg.Connection,
    user_id: uuid.UUID | str,
    client_message_id: uuid.UUID | str,
) -> tuple[Message, Message | None] | None:
    """The turn a retried request already produced, if it produced one.

    Checked before the model is called rather than after it, which is where the previous
    implementation checked: a retry there had already paid for a second generation and
    then thrown it away.
    """
    user_message = await find_by_client_id(conn, user_id, client_message_id)
    if user_message is None:
        return None

    row = await conn.fetchrow(
        f"select {COLUMNS} from public.messages "
        "where thread_id = $1 and user_id = $2 and role = 'mani' and created_at >= $3 "
        "order by created_at limit 1",
        user_message.thread_id, user_id, user_message.created_at,
    )
    return user_message, Message.from_record(row)


@dataclass(frozen=True)
class Pair:
    user_message_id: uuid.UUID
    mani_message_id: uuid.UUID | None
    created_at: Any
    was_duplicate: bool


async def create_pair(
    conn: asyncpg.Connection,
    thread_id: uuid.UUID | str,
    user_content: str,
    mani_content: str,
    *,
    selected_prompt: str | None = None,
    prompt_options: list[dict[str, Any]] | None = None,
    client_message_id: uuid.UUID | str | None = None,
) -> Pair:
    """Write both sides of a turn in one statement.

    The user id comes from the verified session inside the function, never from here.
    """
    row = await conn.fetchrow(
        "select * from public.create_message_pair($1, $2, $3, $4, $5::jsonb, $6)",
        thread_id, user_content, mani_content, selected_prompt,
        prompt_options, client_message_id,
    )
    return Pair(
        user_message_id=row["user_message_id"],
        mani_message_id=row["mani_message_id"],
        created_at=row["created_at"],
        was_duplicate=row["was_duplicate"],
    )


async def create_greeting(
    conn: asyncpg.Connection,
    thread_id: uuid.UUID | str,
    content: str,
    *,
    prompt_options: list[dict] | None = None,
) -> uuid.UUID:
    """Mani's opening line, with its buttons. Refused once the thread has started."""
    return await conn.fetchval(
        "select public.create_greeting($1, $2, $3::jsonb)", thread_id, content, prompt_options
    )


async def count_from_user_since(
    conn: asyncpg.Connection, user_id: uuid.UUID | str, window: dt.timedelta
) -> int:
    """How many messages this person has sent in the last `window`, across every conversation, and how many times
    they edited one: an edit replaces the message it changes, so the messages alone never show it.

    Served by idx_messages_user (user_id, created_at desc) and idx_message_edits_user (user_id, edited_at desc).
    """
    return await conn.fetchval(
        "select (select count(*) from public.messages "
        "         where user_id = $1 and role = 'user' and created_at > now() - $2::interval) "
        "     + (select count(*) from public.message_edits "
        "         where user_id = $1 and edited_at > now() - $2::interval)",
        user_id, window,
    )


async def record_edit(conn: asyncpg.Connection, user_id: uuid.UUID | str) -> None:
    """Note that this person edited a message now, for the limits. Their edits from before the longest window the
    limits count go with it, since nothing reads them again."""
    await conn.execute(
        "delete from public.message_edits where user_id = $1 and edited_at < now() - interval '24 hours'", user_id)
    await conn.execute("insert into public.message_edits (user_id) values ($1)", user_id)
