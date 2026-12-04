# ABOUTME: FastAPI dependencies that turn an Authorization header into a verified caller.
# ABOUTME: Endpoints take CurrentUser, Participant, ChatOpen or AdminUser; they never read an id from the request.

from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from mani.auth.jwt import Claims, verify_token
from mani.chat import danger
from mani.chat.pause import paused_error, tells_of_an_emergency
from mani.config import get_settings
from mani.db import pauses, pool
from mani.errors import ErrorCategory, ServiceError

# auto_error=False so a missing header raises our own error shape rather than FastAPI's.
_bearer = HTTPBearer(auto_error=False, description="Supabase access token")


def current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> Claims:
    if credentials is None:
        raise ServiceError(
            "request carried no bearer token",
            ErrorCategory.UNAUTHENTICATED,
            user_message="Please sign in to continue.",
        )
    return verify_token(credentials.credentials)


def require_admin(user: Annotated[Claims, Depends(current_user)]) -> Claims:
    if not user.is_admin:
        raise ServiceError(
            f"user {user.user_id} is not an admin",
            ErrorCategory.FORBIDDEN,
            user_message="You do not have access to this.",
        )
    return user


def require_participant(user: Annotated[Claims, Depends(current_user)]) -> Claims:
    """A person who may talk to Mani. Admin accounts read conversations; they never take part."""
    if user.is_admin:
        raise ServiceError(
            f"admin {user.user_id} tried to send a chat message",
            ErrorCategory.FORBIDDEN,
            user_message="Admin accounts can read conversations but cannot chat.",
        )
    return user


CurrentUser = Annotated[Claims, Depends(current_user)]
AdminUser = Annotated[Claims, Depends(require_admin)]
Participant = Annotated[Claims, Depends(require_participant)]


async def _typed(request: Request) -> str:
    """What the request's body says they typed, or nothing: the body is read once and kept for the route."""
    try:
        body = await request.json()
    except ValueError:
        return ""
    content = body.get("content") if isinstance(body, dict) else None
    return content if isinstance(content, str) else ""


async def require_chat_open(request: Request, user: Participant) -> Claims:
    """A participant whose chat is not paused. The connection is short and closed before the turn begins. A message
    sent during a pause is read by no model; when its words plainly tell of an act, the refusal names 911, and the
    pause starts over when the setting says so."""
    async with pool.as_user(user) as conn:
        pause = await pauses.active(conn, user.user_id)
    if pause is None:
        return user
    typed = await _typed(request)
    settings = get_settings()
    if settings.crisis_pause_restarts_on_emergency and tells_of_an_emergency(typed):
        async with pool.as_user(user) as conn:
            pause = await pauses.start(conn, user.user_id, pause.thread_id, settings.crisis_pause_seconds,
                                       danger.Row.ACTED.value)
    raise paused_error(pause, typed)


ChatOpen = Annotated[Claims, Depends(require_chat_open)]
