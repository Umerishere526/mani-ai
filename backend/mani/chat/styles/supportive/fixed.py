# ABOUTME: This style's turns that cost no model call: a lead-in or example button, a message that is Mani's own last
# ABOUTME: reply sent back, and the fixed words when no host answered.

from __future__ import annotations

import logging

from mani.chat.entry.result import Turn
from mani.chat.framework.techniques import STEPS
from mani.chat.safety import state as safety
from mani.chat.styles.supportive.framework import steps_text
from mani.chat.styles.supportive.labels import COPIED_BACK
from mani.chat.styles.supportive.repairs import start_buttons
from mani.db import messages as messages_db
from mani.db import threads
from mani.llm.schema import SmartPrompt
from mani.models.rows import Framework

logger = logging.getLogger(__name__)


async def explained(conn, ctx, content, framework: Framework, style: str, tapped, client_message_id) -> Turn:
    """A lead-in button: the client's five steps for their style, word for word, with no model call. The offer moves
    to its steps, where the next answer starts it, sets it aside or lets it lapse."""
    turn = await fixed_step(conn, ctx, content, steps_text(framework, style),
                             start_buttons(framework, with_example=True), tapped, client_message_id)
    if not turn.was_duplicate and ctx.technique is not None:
        await threads.apply(conn, ctx.thread.id, ctx.thread.user_id,
                            threads.ThreadUpdates(technique=ctx.technique.model_copy(update={"phase": STEPS})))
    return turn


async def fixed_step(conn, ctx, content, text: str, prompts: list[SmartPrompt], tapped, client_message_id) -> Turn:
    """One of the client's fixed offer steps (the five steps, the example), sent with its buttons and no model call."""
    pair = await messages_db.create_pair(
        conn, ctx.thread.id, content, text, selected_prompt=tapped.label,
        prompt_options=[p.model_dump(mode="json", exclude_none=True) for p in prompts],
        client_message_id=client_message_id,
    )
    return Turn(message_id=pair.mani_message_id, content=text, created_at=pair.created_at, prompts=prompts,
                title=ctx.thread.title, was_duplicate=pair.was_duplicate)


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
