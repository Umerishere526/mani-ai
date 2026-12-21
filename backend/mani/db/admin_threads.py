# ABOUTME: Cross-user reads of conversations for admins: which an admin may open and why, and the log of each read.
# ABOUTME: Runs only on the admin connection; nothing here writes to a conversation.

from __future__ import annotations

import datetime as dt
import uuid
from dataclasses import dataclass
from enum import StrEnum

import asyncpg
from pydantic import BaseModel

from mani.db import messages as messages_db
from mani.db.threads import WRITTEN_IN
from mani.models.rows import Message, SupportStyle

DEFAULT_PAGE = 50
MAX_PAGE = 200
MAX_NOTE = 300


class ReadPurpose(StrEnum):
    """Why an admin may open a conversation (Manasa, 2026-12-21). No other reason opens one."""

    # The account is marked for test review: an internal testing account, read to judge response quality.
    TEST_REVIEW = "test_review"
    # The conversation has a safety alert.
    SAFETY_ALERT = "safety_alert"
    # The person asked for support and authorised the review; the admin's note says how. Nothing in the data
    # can confirm that, so the note is the record.
    SUPPORT_REQUEST = "support_request"


class NotOpen(Exception):
    """The conversation may not be opened for the purpose given."""


class AdminThread(BaseModel):
    """A conversation as an admin sees it in a list: whose it is and how far it has gone."""

    id: uuid.UUID
    user_id: uuid.UUID
    user_email: str | None = None
    user_nickname: str | None = None
    # Null when nothing in `open_for` lets an admin read the conversation: a title is taken from their words.
    title: str | None = None
    # The purposes the data itself supports. A support request is not among them: it rests on the admin's note.
    open_for: list[ReadPurpose] = []
    message_count: int = 0
    crisis_detected: bool = False
    # How Mani speaks in it: the conversation's own choice, else the person's onboarding default,
    # as a turn resolves it. Null when neither has been chosen yet.
    conversation_style: SupportStyle | None = None
    created_at: dt.datetime
    last_message_at: dt.datetime


@dataclass(frozen=True)
class Page:
    threads: list[AdminThread]
    next_cursor: str | None


_SELECT = """
    select t.id, t.user_id, u.email as user_email, p.nickname as user_nickname,
           t.title, t.message_count, t.crisis_detected, t.created_at, t.last_message_at,
           coalesce(t.conversation_style, p.support_style) as conversation_style,
           coalesce(u.raw_app_meta_data ->> 'test_review', '') = 'true' as under_test_review,
           exists (select 1 from admin.crisis_events e where e.thread_id = t.id) as has_alert
      from public.threads t
      join auth.users u on u.id = t.user_id
      left join public.profiles p on p.user_id = t.user_id
"""


def _thread(row: asyncpg.Record) -> AdminThread:
    fields = dict(row)
    open_for = [purpose for purpose, holds in ((ReadPurpose.TEST_REVIEW, fields.pop("under_test_review")),
                                               (ReadPurpose.SAFETY_ALERT, fields.pop("has_alert"))) if holds]
    return AdminThread.model_validate(fields | {"open_for": open_for, "title": fields["title"] if open_for else None})


async def list_all(
    conn: asyncpg.Connection,
    search: str | None = None,
    limit: int = DEFAULT_PAGE,
    cursor: dt.datetime | None = None,
) -> Page:
    """Every person's conversations, most recently active first.

    A thread the person deleted, or has not yet written in, stays out of view, as it does for them.
    `search` matches part of the owner's email, or their user id exactly.
    """
    term = (search or "").strip() or None
    rows = await conn.fetch(
        f"""
        {_SELECT}
         where t.deleted_at is null
           and {WRITTEN_IN}
           and ($1::text is null
                or u.email ilike '%' || $1 || '%'
                or t.user_id::text = lower($1))
           and ($2::timestamptz is null or t.last_message_at < $2)
         order by t.last_message_at desc
         limit $3
        """,
        term, cursor, limit + 1,
    )
    has_more = len(rows) > limit
    threads = [_thread(r) for r in rows[:limit]]
    next_cursor = threads[-1].last_message_at.isoformat() if has_more and threads else None
    return Page(threads=threads, next_cursor=next_cursor)


async def read_transcript(
    conn: asyncpg.Connection, thread_id: uuid.UUID, admin_id: uuid.UUID | str,
    purpose: ReadPurpose, note: str | None = None,
) -> tuple[AdminThread, list[Message]] | None:
    """One conversation and every message in it, oldest first, logged as read by `admin_id` for `purpose`.

    Raises NotOpen unless the purpose holds for this conversation: its account is under test review, it has a
    safety alert, or it is a support request with the admin's note of the person's authorisation. The log row is
    written in the same transaction as the read, so a transcript is never returned without its record. It keeps
    the admin's email, which stays when their account is deleted.
    """
    row = await conn.fetchrow(
        f"{_SELECT} where t.id = $1 and t.deleted_at is null", thread_id
    )
    if row is None:
        return None
    thread = _thread(row)
    note = (note or "").strip() or None
    if purpose is ReadPurpose.SUPPORT_REQUEST:
        if note is None:
            raise NotOpen("a support request needs a note of how the person authorised the review")
    elif purpose not in thread.open_for:
        raise NotOpen(f"thread {thread_id} is not open for {purpose.value}")
    messages = await conn.fetch(
        f"select {messages_db.COLUMNS} from public.messages "
        "where thread_id = $1 order by created_at",
        thread_id,
    )
    logged = await conn.fetchval(
        "insert into admin.thread_reads (admin_id, admin_email, thread_id, purpose, note) "
        "select u.id, u.email, $2, $3, $4 from auth.users u where u.id = $1 returning id",
        admin_id, thread_id, purpose.value, note,
    )
    if logged is None:
        raise RuntimeError(f"no account {admin_id} to log as the reader of thread {thread_id}")
    # The title shows once the read is allowed and logged, whatever opened it.
    return thread.model_copy(update={"title": row["title"]}), Message.from_records(messages)
