# ABOUTME: Makes an existing account an admin, who can read every person's conversations and chat in none.
# ABOUTME: Usage: python scripts/grant_admin.py someone@example.com [--revoke]

from __future__ import annotations

import argparse
import asyncio
import pathlib
import sys
import uuid

import asyncpg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from mani import auth_admin, supabase_service  # noqa: E402
from mani.db import pool  # noqa: E402


async def account_to_change(conn: asyncpg.Connection, email: str, *, granting: bool) -> tuple[uuid.UUID | None, str]:
    """The account with this email, or None and why not. Admin is granted only to an account whose email is confirmed:
    anyone can sign up with an address that is not theirs, and until it is confirmed the account may be someone
    else's. Removing admin needs no confirmation."""
    row = await conn.fetchrow(
        "select id, email_confirmed_at is not null as confirmed from auth.users where lower(email) = lower($1)",
        email.strip(),
    )
    if row is None:
        return None, f"No account with the email {email}. Sign up first, then run this again."
    if granting and not row["confirmed"]:
        return None, (f"The account with the email {email} has not confirmed that address, so it may not belong to "
                      "its owner. Confirm the email first, then run this again.")
    return row["id"], ""


async def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("email", help="the account's email; it must already exist, with the email confirmed")
    parser.add_argument("--revoke", action="store_true", help="remove admin instead of granting it")
    args = parser.parse_args()

    await pool.open_pool()
    try:
        async with pool.as_admin() as conn:
            user_id, refusal = await account_to_change(conn, args.email, granting=not args.revoke)
    finally:
        await pool.close_pool()
    if user_id is None:
        print(refusal)
        return 1

    try:
        await auth_admin.set_admin(str(user_id), granted=not args.revoke)
    finally:
        await supabase_service.close()
    if args.revoke:
        print(f"{args.email} is no longer an admin. The backend refuses them from their next request.")
    else:
        print(f"{args.email} is now an admin. It takes effect the next time they sign in.")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
