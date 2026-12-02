# ABOUTME: The locks and gates before a turn reads anything: a retry gets its stored reply and a paused person is refused.
# ABOUTME: Runs before any style has read the message.

from __future__ import annotations

from mani.auth.jwt import Claims
from mani.chat.entry.result import Turn
from mani.chat.safety import crisis, pause
from mani.chat.thread import rewind
from mani.db import messages as messages_db
from mani.db import pauses, threads
from mani.errors import ErrorCategory, ServiceError
from mani.llm.schema import SmartPrompt


async def arrival(conn, claims: Claims, thread_id, client_message_id) -> Turn | None:
    """The locks and gates before anything is read: a retry waits for the first request and gets its stored reply,
    and a paused person is refused."""
    if client_message_id is not None:
        await conn.execute("select pg_advisory_xact_lock(hashtextextended($1, 0))",
                           f"{claims.user_id}:{client_message_id}")
    if (active := await pauses.active(conn, claims.user_id)) is not None:
        raise pause.paused_error(active)
    if client_message_id is None:
        return None
    existing = await messages_db.find_pair_by_client_id(conn, claims.user_id, client_message_id)
    if existing is None:
        return None
    user_message, reply_message = existing
    if str(user_message.thread_id) != str(thread_id):
        raise ServiceError(f"client_message_id {client_message_id} already used in thread {user_message.thread_id}",
                           ErrorCategory.CONFLICT, user_message="That message was already sent in another conversation.")
    # A stand-in may carry code's call-now line after it, so it is matched by how it begins.
    if reply_message is not None and reply_message.content.startswith(crisis.UNREAD_REPLIES):
        # The model never answered this message, so the retry runs the turn instead of repeating the fixed words, from
        # the state before it. Only the conversation's last turn can be taken back; any other keeps its stored reply.
        try:
            await rewind.undo_last_turn(conn, claims.user_id, thread_id, user_message.id)
            return None
        except ServiceError:
            pass
    thread = await threads.get(conn, thread_id, claims.user_id)
    return Turn(
        message_id=reply_message.id if reply_message else None,
        content=reply_message.content if reply_message else "",
        created_at=reply_message.created_at if reply_message else None,
        prompts=[SmartPrompt.model_validate(p) for p in (reply_message.prompt_options or [])] if reply_message else [],
        title=thread.title if thread else None, crisis_detected=bool(thread and thread.crisis_detected),
        was_duplicate=True,
    )

