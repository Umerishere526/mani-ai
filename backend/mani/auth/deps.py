# ABOUTME: FastAPI dependencies that turn an Authorization header into a verified caller.
# ABOUTME: Endpoints take CurrentUser, Participant, ChatOpen or AdminUser; they never read an id from the request.

from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from mani.auth.jwt import ADMIN_ROLE, Claims, verify_token
from mani.chat.pause import paused_error
from mani.db import pauses, pool, sessions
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


async def require_admin(user: Annotated[Claims, Depends(current_user)]) -> Claims:
    """An admin reads every person's conversations, so the token's word is not enough: it stays valid until it
    expires, after a sign-out, a deleted account or a removed grant. The token is asked first, so anyone it does
    not call an admin is refused before the database is reached."""
    forbidden = ServiceError(
        f"user {user.user_id} is not an admin",
        ErrorCategory.FORBIDDEN,
        user_message="You do not have access to this.",
    )
    if not user.is_admin:
        raise forbidden
    async with pool.as_admin() as conn:
        signed_in, role = await sessions.admin_standing(conn, user.user_id, user.raw.get("session_id"))
    if not signed_in:
        raise ServiceError(
            f"admin {user.user_id} used a token whose session has ended",
            ErrorCategory.UNAUTHENTICATED,
            user_message="Your session has expired. Please sign in again.",
        )
    if role != ADMIN_ROLE:
        raise forbidden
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


async def require_chat_open(user: Participant) -> Claims:
    """A participant whose chat is not paused, for what is not a new message (an edit, a follow-up). A message sent
    during a pause is not refused here: the turn reads it (chat/turn.py). The connection is short and closed before
    the work begins."""
    async with pool.as_user(user) as conn:
        pause = await pauses.active(conn, user.user_id)
    if pause is not None:
        raise paused_error(pause)
    return user


ChatOpen = Annotated[Claims, Depends(require_chat_open)]
