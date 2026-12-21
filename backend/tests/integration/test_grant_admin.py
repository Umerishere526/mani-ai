# ABOUTME: Tests which account scripts/grant_admin.py agrees to change: admin goes only to an account whose
# ABOUTME: email is confirmed, since an unconfirmed address may have been signed up by someone else.

from mani.db import pool
from scripts.grant_admin import account_to_change
from tests.integration.fixtures import ALICE

EMAIL = "d1@t.test"


async def test_admin_is_granted_only_to_an_account_whose_email_is_confirmed(alice):
    async with pool.as_admin() as conn:
        refused, why = await account_to_change(conn, EMAIL, granting=True)
        assert refused is None and "has not confirmed" in why
        # Taking admin away never waits on a confirmation.
        assert (await account_to_change(conn, EMAIL, granting=False))[0] == ALICE

        await conn.execute("update auth.users set email_confirmed_at = now() where id = $1", ALICE)
        assert await account_to_change(conn, " D1@T.test ", granting=True) == (ALICE, "")

        missing, why = await account_to_change(conn, "nobody@t.test", granting=True)
        assert missing is None and "No account" in why
