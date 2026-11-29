# ABOUTME: What safety writes after every style's reply: the record's safety keys and the thread's safety state, the
# ABOUTME: danger flag recorded once for review, and the pause it starts.

from __future__ import annotations

import logging

from mani.chat.framework.techniques import FEELINGS
from mani.chat.safety import state as safety
from mani.chat.safety import worry
from mani.chat.safety.judgment import Judged
from mani.chat.safety.pause import ReturnCheck
from mani.chat.thread import record as rec
from mani.db import pauses, threads
from mani.models.rows import TechniqueOutcome, TechniqueState

logger = logging.getLogger(__name__)


def safety_after(record: dict, ctx, judgment: worry.Outcome, *, end_check: bool, technique: TechniqueState | None,
                 retire_technique: bool, check: ReturnCheck | None, answering: str | None,
                 end_check_asked: bool) -> tuple[dict, str | None]:
    """The record with its safety keys after this turn, and the thread's safety state when it changes."""
    after = worry.record_after(record, judgment, check=check, answering=answering)
    state = judgment.state.value if judgment.state.value != ctx.thread.safety else None
    if end_check:
        after[rec.SAFETY_END_CHECK] = rec.END_CHECK_ASKED
        state = safety.State.UNSURE.value
    elif end_check_asked and technique is not None and technique.phase == FEELINGS:
        after[rec.SAFETY_END_CHECK] = rec.END_CHECK_DONE
    elif end_check_asked and (retire_technique or (
            technique is not None and technique.outcome is not TechniqueOutcome.ACCEPTED)):
        # The set ended another way while the question waited, so no question stays marked as asked.
        after.pop(rec.SAFETY_END_CHECK)
    elif judgment.settled_now and rec.end_check(after) == rec.END_CHECK_DONE:
        after.pop(rec.SAFETY_END_CHECK)
    return after, state


async def record_danger(conn, ctx, before: safety.State, judgment: worry.Outcome, pair) -> bool:
    """The turn that first finds danger is recorded once for review (admin.crisis_events), never with their words."""
    if pair.was_duplicate or judgment.state is not safety.State.DANGER or before is safety.State.DANGER:
        return False
    logger.warning("thread %s may be in danger (%s)", ctx.thread.id, judgment.about)
    await threads.mark_crisis(conn, ctx.thread.id, f"safety: {judgment.about or 'danger'}", pair.user_message_id)
    return True


async def pause_writes(conn, ctx, judgment: worry.Outcome, reply: Judged, *, answering, pair, seconds):
    """An answer to the return check that settles it marks that pause checked; a pausing turn starts a pause."""
    if pair.was_duplicate:
        return None
    if answering is not None and judgment.state is safety.State.CLEAR:
        await pauses.mark_checked(conn, answering, ctx.thread.user_id)
    if judgment.pausing:
        return await pauses.start(conn, ctx.thread.user_id, ctx.thread.id, seconds, reply.safety.why)
    return None
