# ABOUTME: Supplies configuration the app needs at import time, before collection.
# ABOUTME: Defers to backend/.env when it exists so tests hit the same database you do.

import os
import pathlib

ENV_FILE = pathlib.Path(__file__).resolve().parent.parent / ".env"

# Debug mode adds a layer to the prompt and fields to a turn. A developer turns it on in .env to
# watch a conversation, which must not change what the tests expect, and the environment wins over
# .env, so it is pinned off here.
os.environ["AI_DEBUG_MODE"] = "false"
# A scripted turn takes milliseconds, so a test walking a long conversation sends more in a minute than
# anyone can. The tests about the limit turn it on themselves.
os.environ["MINUTE_MESSAGE_LIMIT"] = "0"
# A developer lowers the reasoning effort in .env to try the app; the tests assume the default (effort high).
os.environ["REASONING_EFFORT"] = "high"
# The pause tests expect the default length, whatever a developer sets in .env.
os.environ["CRISIS_PAUSE_SECONDS"] = "30"
# A scripted model answers each call in turn, so the reply check (a second call per turn) is off unless a test turns
# it on; tests/integration/test_reply_check.py does.
os.environ["REPLY_CHECK_ENABLED"] = "false"
# The judge is a call before the reply, which a developer turns on in .env to try it; off here unless a test turns it
# on, as tests/integration/test_judge.py does.
os.environ["JUDGE_ENABLED"] = "false"
# The app opens one database connection at start (DB_POOL_MIN_SIZE 1, for the first turn after a cold start). Unit
# tests start the app with no database (CI has none), so they open the pool empty; integration tests connect as they
# need to.
os.environ["DB_POOL_MIN_SIZE"] = "0"

if not ENV_FILE.exists():
    # Only a fallback, for a machine with no .env - enough for the unit suite to import
    # the app. Guarded on ENV_FILE, not just os.environ.setdefault, because setdefault
    # alone shadows a real .env whenever pytest runs: these values enter os.environ at
    # conftest import time, and pydantic-settings prefers os.environ over the .env file -
    # so a real key on a machine that HAS a .env was being silently replaced by this
    # placeholder, which is only supposed to stand in when there is nothing else to read.
    # It deliberately does not name a database: hardcoding one here once pointed the whole
    # integration suite at a different project's schema, where the tests passed against
    # tables that were not the ones under test.
    FALLBACK = {
        "ENVIRONMENT": "test",
        "SUPABASE_URL": "http://127.0.0.1:54341",
        "SUPABASE_SERVICE_ROLE_KEY": "test-service-role-key",
        "SENTRY_DSN": "",
        "OPENROUTER_API_KEY": "test-openrouter-key",
        "DATABASE_URL": "postgresql://postgres:postgres@127.0.0.1:54322/postgres",
    }
    for key, value in FALLBACK.items():
        os.environ.setdefault(key, value)
