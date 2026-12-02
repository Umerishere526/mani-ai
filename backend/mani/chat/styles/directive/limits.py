# ABOUTME: The per-day and per-minute limits on a paid reply, counted from the paid chat calls the person made.
# ABOUTME: Refused before the message is judged, so the refusal itself says where to get help.

from __future__ import annotations

import datetime as dt

import asyncpg

from mani.chat.safety import crisis
from mani.db import llm_calls
from mani.errors import ErrorCategory, ServiceError


async def within_limits(conn: asyncpg.Connection, user_id: str, settings) -> None:
    """Refuse a paid reply past the day's or the minute's limit, counted from their paid chat calls, so an edit that
    takes a reply back still counts it. Nothing judges the message before the refusal, so the refusal itself says where
    to get help."""
    for limit, window, user_message in (
        (settings.daily_message_limit, dt.timedelta(hours=24),
         "You've reached today's message limit. Please come back tomorrow. " + crisis.IN_DANGER),
        (settings.minute_message_limit, dt.timedelta(minutes=1),
         "You're sending messages faster than Mani can answer. Please wait a minute and try again. " + crisis.IN_DANGER),
    ):
        if limit and await llm_calls.paid_chat_calls_since(conn, window) >= limit:
            raise ServiceError(f"user {user_id} reached the limit of {limit} per {window}", ErrorCategory.RATE_LIMITED,
                               retryable=True, user_message=user_message)
