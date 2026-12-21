# ABOUTME: Marks an existing account as an internal testing account: what its model calls were sent and answered is
# ABOUTME: kept 14 days and the chat-tester shows its trace. Usage: python scripts/grant_test_review.py someone@example.com [--revoke]

from __future__ import annotations

import argparse
import asyncio
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from mani import auth_admin, supabase_service  # noqa: E402
from mani.db import pool  # noqa: E402
from scripts.grant_admin import account_to_change  # noqa: E402


async def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("email", help="the account's email; it must already exist, with the email confirmed")
    parser.add_argument("--revoke", action="store_true", help="remove the mark instead of setting it")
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
        await auth_admin.set_test_review(str(user_id), granted=not args.revoke)
    finally:
        await supabase_service.close()
    if args.revoke:
        print(f"{args.email} is no longer under test review. Copies already kept go after their 14 days.")
    else:
        print(f"{args.email} is now under test review. It takes effect the next time they sign in.")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
