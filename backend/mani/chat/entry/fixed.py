# ABOUTME: The style button's reply, the one fixed turn before a conversation has a style: that style's opener, or the
# ABOUTME: question about a pause that ran out. Every other fixed reply is the style's own fixed.py.

from __future__ import annotations

from mani.chat.entry.result import Turn
from mani.chat.greeting import openers
from mani.chat.safety import pause
from mani.chat.thread import record as rec
from mani.db import messages as messages_db
from mani.db import threads
from mani.models.rows import SupportStyle


async def open_in_style(conn, ctx, content: str, style: SupportStyle, client_message_id) -> Turn:
    """The chosen style, with that style's fixed opener and no model call. While a pause that has run out still owes
    the question how things are, that question is the opener, and it is recorded as asked."""
    check = pause.return_check(ctx)
    reply = openers(check is not None)[style.value]
    pair = await messages_db.create_pair(conn, ctx.thread.id, content, reply, selected_prompt=content.strip(),
                                         client_message_id=client_message_id)
    updates = threads.ThreadUpdates(conversation_style=style)
    if check is not None and not pair.was_duplicate:
        updates.understanding = rec.return_check(ctx.thread.understanding or {}, str(check.pause_id), "asked")
    await threads.apply(conn, ctx.thread.id, ctx.thread.user_id, updates)
    return Turn(message_id=pair.mani_message_id, content=reply, created_at=pair.created_at, title=ctx.thread.title)
