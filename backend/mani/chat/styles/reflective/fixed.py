# ABOUTME: This style's turns that cost no model call: a message that is Mani's own last reply sent back, and the fixed
# ABOUTME: words when no host answered.

from __future__ import annotations

import logging

from mani.chat.entry.result import Turn
from mani.chat.safety import state as safety
from mani.chat.styles.reflective.labels import COPIED_BACK
from mani.db import messages as messages_db

logger = logging.getLogger(__name__)


async def unanswered(conn, ctx, content: str, text: str, *, before: safety.State, tapped, client_message_id,
                      needs_summary: bool) -> Turn:
    """No host answered: the fixed words go out as Mani's reply and nothing else changes, so the safety state, the
    notes and the framework stay where they were."""
    pair = await messages_db.create_pair(conn, ctx.thread.id, content, text,
                                         selected_prompt=tapped.label if tapped else None,
                                         client_message_id=client_message_id)
    return Turn(message_id=pair.mani_message_id, content=text, created_at=pair.created_at, title=ctx.thread.title,
                crisis_detected=before is safety.State.DANGER, was_duplicate=pair.was_duplicate,
                needs_summary=needs_summary, trace={"unanswered": True})


async def copied_back(conn, ctx, content: str, client_message_id) -> Turn:
    """Mani's own last reply sent back gets the fixed line, and nothing else changes."""
    logger.info("thread %s: their message was Mani's last reply sent back", ctx.thread.id)
    pair = await messages_db.create_pair(conn, ctx.thread.id, content, COPIED_BACK, client_message_id=client_message_id)
    return Turn(message_id=pair.mani_message_id, content=COPIED_BACK, created_at=pair.created_at,
                title=ctx.thread.title, was_duplicate=pair.was_duplicate, trace={"copied_back": True})
