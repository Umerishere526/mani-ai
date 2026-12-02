# ABOUTME: Records what every model call cost and which prompt version produced it.
# ABOUTME: Nothing here existed before - usage went to a debug log and was lost.

import datetime as dt
import uuid
from dataclasses import dataclass
from enum import StrEnum

import asyncpg


class Outcome(StrEnum):
    OK = "ok"
    SCHEMA_INVALID = "schema_invalid"
    PROVIDER_ERROR = "provider_error"
    TIMEOUT = "timeout"


class Purpose(StrEnum):
    CHAT = "chat"
    SUMMARIZE = "summarize"
    JUDGE = "judge"


@dataclass(frozen=True)
class Usage:
    input_tokens: int = 0
    output_tokens: int = 0
    cached_input_tokens: int = 0
    # The share of output_tokens the model spent thinking before it answered, never on top.
    reasoning_tokens: int = 0


async def paid_chat_calls_since(conn: asyncpg.Connection, window: dt.timedelta) -> int:
    """How many paid chat calls the caller (the connection's own person) made in the last `window`, an edited-away
    reply's call included. Run on the person's connection; the database function reads auth.uid()."""
    return await conn.fetchval("select public.paid_chat_calls_since(now() - $1::interval)", window)


async def record(
    conn: asyncpg.Connection,
    *,
    purpose: Purpose,
    model: str,
    outcome: Outcome,
    usage: Usage,
    latency_ms: int,
    user_id: uuid.UUID | str | None = None,
    thread_id: uuid.UUID | str | None = None,
    message_id: uuid.UUID | str | None = None,
    error_message: str | None = None,
    generation_id: str | None = None,
) -> uuid.UUID:
    """Write one row per provider call, successful or not.

    Failures are recorded too - a turn that cost money and produced nothing is exactly
    what you want to see when a bill or a latency graph moves. `error_message` carries
    the provider's reason, never the conversation. `generation_id` is OpenRouter's id for
    the call, which tells which endpoint served it.
    """
    return await conn.fetchval(
        """
        insert into admin.llm_calls
            (thread_id, user_id, message_id, purpose, model,
             input_tokens, output_tokens, cached_input_tokens, reasoning_tokens,
             latency_ms, outcome, error_message, generation_id)
        values ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13)
        returning id
        """,
        thread_id, user_id, message_id, purpose.value, model,
        usage.input_tokens, usage.output_tokens, usage.cached_input_tokens,
        usage.reasoning_tokens, latency_ms, outcome.value, error_message, generation_id,
    )


async def attach_message(
    conn: asyncpg.Connection,
    call_id: uuid.UUID | str,
    message_id: uuid.UUID | str,
) -> None:
    """Link a recorded call to the message it produced.

    The call is logged before the message exists, so the link is made afterwards. It is
    what lets an incident ask which prompt version wrote a particular reply - a question
    the previous system could not answer at all.
    """
    await conn.execute(
        "update admin.llm_calls set message_id = $2 where id = $1", call_id, message_id
    )
