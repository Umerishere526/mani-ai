# ABOUTME: Reads Supabase Auth's own record of a sign-in: whether a session still exists, and whether its account
# ABOUTME: is an admin now. A token says what was true when it was issued; this says what is true at the request.

from __future__ import annotations

import uuid

import asyncpg


async def admin_standing(conn: asyncpg.Connection, user_id: str, session_id: str | None) -> tuple[bool, str | None]:
    """Whether the session is still signed in, and the account's admin role as it stands. Sign-out and account
    deletion remove the session row; a grant or its removal changes the account at once, and the token only at the
    next refresh. An account that is banned or marked deleted has no role, whatever its session row says."""
    try:
        session = uuid.UUID(str(session_id))
    except ValueError:
        return False, None
    row = await conn.fetchrow(
        "select exists(select 1 from auth.sessions s "
        "               where s.id = $1 and s.user_id = $2 and (s.not_after is null or s.not_after > now())) as live, "
        "       (select u.raw_app_meta_data->>'admin_role' from auth.users u "
        "         where u.id = $2 and u.deleted_at is null "
        "           and (u.banned_until is null or u.banned_until <= now())) as role",
        session, uuid.UUID(user_id),
    )
    return row["live"], row["role"]
