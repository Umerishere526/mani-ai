# ABOUTME: Supplies configuration the app needs at import time, before collection, deferring to backend/.env, and
# ABOUTME: fails the run when an asyncio task fails with nobody reading the failure.

import asyncio
import gc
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


# A task that fails with nobody reading the failure is only logged by asyncio, so the run passed with it. Each one is
# collected here and fails the run, except LangChain's own: RunnableParallel._atransform stops at the first branch that
# raises and never reads a sibling that finished in the same wait (the empty-reply retry test, about one run in five).
# ponytail: workaround until langchain-core cancels and gathers leftover tasks (its closed PR #39851); delete it then.
LANGCHAIN_SIBLING = "RunnableParallel._atransform.<locals>.get_next_chunk"
unread: list[str] = []
_report = asyncio.base_events.BaseEventLoop.call_exception_handler


def is_langchain_sibling(context: dict) -> bool:
    coro = getattr(context.get("future"), "get_coro", lambda: None)()
    return isinstance(context.get("exception"), StopAsyncIteration) and getattr(coro, "__qualname__", None) == LANGCHAIN_SIBLING


def _reported(loop: asyncio.AbstractEventLoop, context: dict) -> None:
    if "never retrieved" in str(context.get("message")):
        if is_langchain_sibling(context):
            return
        unread.append(f"{context.get('future')!r}: {context.get('exception')!r}")
    _report(loop, context)


asyncio.base_events.BaseEventLoop.call_exception_handler = _reported


def pytest_sessionfinish(session, exitstatus) -> None:
    gc.collect()
    if unread:
        reporter = session.config.pluginmanager.get_plugin("terminalreporter")
        for line in ("A task failed with nobody reading the failure:", *unread):
            reporter.write_line(line, red=True)
        session.exitstatus = 1
