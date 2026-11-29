# ABOUTME: The chat endpoints - read a thread's history, send one turn, and run what it left for after the reply.
# ABOUTME: Sending holds no connection while the model thinks; the work after a reply is the app's own request.

import datetime as dt
import uuid

from fastapi import APIRouter, Query

from mani.auth.deps import ChatOpen, CurrentUser
from mani.chat import entry as chat_entry
from mani.chat import runner
from mani.clock import ClientZone
from mani.db import messages as messages_db
from mani.db import reply_feedback, threads
from mani.db.deps import UserConn
from mani.errors import ErrorCategory, ServiceError
from mani.models.api import (
    EditMessageIn,
    FeedbackIn,
    FeedbackOut,
    FollowUpOut,
    MessageListOut,
    SendMessageIn,
    TurnOut,
)
from mani.routers.serializers import to_messages
from mani.routers.turns import respond

router = APIRouter(prefix="/v1/threads/{thread_id}/messages", tags=["chat"])


@router.get("", response_model=MessageListOut)
async def list_messages(
    user: CurrentUser,
    conn: UserConn,
    thread_id: uuid.UUID,
    limit: int = Query(default=messages_db.DEFAULT_PAGE, ge=1, le=100),
    cursor: dt.datetime | None = None,
) -> MessageListOut:
    if await threads.get(conn, thread_id, user.user_id) is None:
        raise ServiceError(f"thread {thread_id} not found for user {user.user_id}", ErrorCategory.NOT_FOUND,
                           user_message="That conversation is not available.")
    page = await messages_db.list_for_thread(conn, thread_id, user.user_id, limit, cursor)
    live = await messages_db.latest_mani_id(conn, thread_id, user.user_id)
    shown = {str(m.id) for m in page.messages}
    rated = await reply_feedback.for_thread(conn, thread_id, user.user_id)
    return MessageListOut(
        messages=to_messages(page.messages, live), next_cursor=page.next_cursor,
        feedback={message_id: rating for message_id, rating in rated.items() if message_id in shown},
    )


@router.put("/{message_id}/feedback", response_model=FeedbackOut)
async def rate_reply(
    user: CurrentUser, conn: UserConn, thread_id: uuid.UUID, message_id: uuid.UUID, body: FeedbackIn
) -> FeedbackOut:
    """A tester's 👍 or 👎 on one of Mani's replies, replacing any earlier one, with an optional note."""
    stored = await reply_feedback.rate(conn, user.user_id, thread_id, message_id, body.rating, body.reason)
    if stored is None:
        raise ServiceError(f"message {message_id} is not a reply in thread {thread_id} for user {user.user_id}",
                           ErrorCategory.NOT_FOUND, user_message="That reply is not available.")
    return stored


@router.delete("/{message_id}/feedback", status_code=204)
async def clear_reply_rating(user: CurrentUser, conn: UserConn, thread_id: uuid.UUID, message_id: uuid.UUID) -> None:
    await reply_feedback.clear(conn, user.user_id, message_id)


@router.post("", response_model=TurnOut, status_code=201)
async def send(
    user: ChatOpen,
    zone: ClientZone,
    thread_id: uuid.UUID,
    body: SendMessageIn,
) -> TurnOut:
    """One user message in, one reply out, with one provider call on the person's wait. The summary, when due, is
    asked for by the app after the reply (`follow_up` below).
    """
    turn = await runner.send(user, thread_id, body.content, body.client_message_id, zone=zone)
    return await respond(thread_id, turn)


@router.post("/{message_id}/edit", response_model=TurnOut, status_code=201)
async def edit(
    user: ChatOpen,
    zone: ClientZone,
    thread_id: uuid.UUID,
    message_id: uuid.UUID,
    body: EditMessageIn,
) -> TurnOut:
    """Replace the person's last message: it and Mani's reply are removed, the thread state returns to what it
    was before that turn, and the new text runs as a fresh turn. The write takes it back and runs the new text in
    one transaction, so a failed turn leaves the original exchange in place."""
    turn = await runner.edit(user, thread_id, message_id, body.content, zone=zone)
    return await respond(thread_id, turn)


@router.post("/{message_id}/follow-up", response_model=FollowUpOut)
async def follow_up(user: ChatOpen, thread_id: uuid.UUID, message_id: uuid.UUID) -> FollowUpOut:
    """The work a turn leaves for after its reply `message_id`, which is the summary when it falls due, asked for by
    the app once the reply is shown.

    A request of its own, not work left running after the turn's response: on Vercel the instance stops once a
    response is sent. Runs only what the turn stored for this reply, once; a summary that fails stays waiting
    (`pending`) for the next request. Any other call does nothing and costs nothing.
    """
    done = await chat_entry.follow_up(user, thread_id, message_id)
    return FollowUpOut(summarized=bool(done and done.summarized), pending=bool(done and done.pending))
