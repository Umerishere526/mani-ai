# ABOUTME: The record of which version of each legal document a person accepted and when.
# ABOUTME: Rows are only ever added: an earlier version's acceptance stays when a later one is recorded.

from __future__ import annotations

import datetime as dt
import uuid

import asyncpg


async def record(conn: asyncpg.Connection, user_id: uuid.UUID | str, document: str, version: str) -> None:
    """Record that they accepted this version of this document, once: accepting it again keeps the first date."""
    await conn.execute(
        "insert into public.document_acceptances (user_id, document, version) values ($1, $2, $3) "
        "on conflict (user_id, document, version) do nothing",
        user_id, document, version,
    )


async def accepted(conn: asyncpg.Connection, user_id: uuid.UUID | str) -> dict[tuple[str, str], dt.datetime]:
    """When they accepted each (document, version) they have accepted."""
    rows = await conn.fetch(
        "select document, version, accepted_at from public.document_acceptances where user_id = $1", user_id)
    return {(r["document"], r["version"]): r["accepted_at"] for r in rows}
