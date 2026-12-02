# ABOUTME: What a reply changes on the thread: its record (notes, outcomes, the questions asked, the point made), its framework state
# ABOUTME: and title, with the safety keys and state that every style shares (chat/safety/writes.py).

from __future__ import annotations

from mani.chat.safety import writes
from mani.chat.styles.reflective import questions
from mani.chat.styles.reflective.fields import TurnReply
from mani.chat.styles.reflective.repairs import clean_title
from mani.chat.thread import record as rec
from mani.db import threads


def thread_updates(ctx, reply: TurnReply, decision, judgment, *, record, check, answering, end_check_asked,
             wants_title, asked: str | None, off: bool = False) -> tuple[threads.ThreadUpdates, dict]:
    """The thread's changes and its record after this turn. `asked`: the question an open-chat reply sent ("" for
    none), else None."""
    after = rec.with_outcomes(record, notes=reply.notes, declined=decision.declined, finished=decision.finished)
    after = rec.with_point(after, reply.point)
    after = rec.with_where(after, reply.where)
    after = rec.with_distress(after, reply.distress)
    if decision.close is not None:
        after = {**after, rec.CLOSE: decision.close}
    if asked is not None:
        intent = reply.question.intent.strip().lower()
        after = rec.with_question(after, asked,
                                  (intent if intent in questions.INTENTS else "unsaid") if asked else "none",
                                  move=reply.question.move.strip().lower(), off=off)
    after, state = writes.safety_after(
        after, ctx, judgment, end_check=decision.end_check, technique=decision.technique,
        retire_technique=decision.retire_technique, check=check, answering=answering, end_check_asked=end_check_asked)
    updates = threads.ThreadUpdates()
    if state is not None:
        updates.safety = state
    if after != record:
        updates.understanding = after
    if decision.technique is not None:
        updates.technique = decision.technique
    updates.retire_technique = decision.retire_technique
    if wants_title and (title := clean_title(reply.title)):
        updates.title = title
    return updates, after
