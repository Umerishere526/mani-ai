# ABOUTME: When a turn after a pause owes the welcome and the safety question of re-entry, and the refusal every chat
# ABOUTME: route gives while a person is paused. Pure: the turn asks with its context.

from __future__ import annotations

import uuid
from dataclasses import dataclass

from mani.chat import crisis, danger, record
from mani.db.threads import TurnContext
from mani.errors import ErrorCategory, ServiceError
from mani.models.rows import Pause


@dataclass(frozen=True)
class ReturnCheck:
    """The welcome owed by this turn for pause `pause_id`, with the danger that pause rested on (a danger.Row value;
    None for a pause that kept none)."""

    pause_id: uuid.UUID
    paused_for: str | None = None


def return_check(ctx: TurnContext) -> ReturnCheck | None:
    """The re-entry this turn owes for the person's latest pause that has run out, or None. Whichever conversation
    they return to welcomes them once per pause, until the reassessment is done in any conversation (the client's V2
    safety protocol, Part Two 2 and 3: a new conversation never bypasses it)."""
    held = ctx.pause
    if held is None or held.checked_at is not None or record.return_check_pause(ctx.thread.understanding) == str(held.id):
        return None
    return ReturnCheck(held.id, held.paused_for)


def answering(ctx: TurnContext) -> str | None:
    """The pause whose welcome Mani's last reply asked, so this message answers it; None otherwise."""
    return record.return_check_pause(ctx.thread.understanding, state="asked")


def checking(ctx: TurnContext) -> str | None:
    """The pause whose direct safety question Mani's last reply asked, so this message answers it; None otherwise."""
    return record.return_check_pause(ctx.thread.understanding, state="checking")


def paused_error(pause: Pause) -> ServiceError:
    """The refusal every chat route gives while a person is paused; the client shows the pause from `paused_from` to
    `paused_until`."""
    return ServiceError(
        f"chat for user {pause.user_id} is paused until {pause.ends_at.isoformat()}",
        ErrorCategory.CHAT_PAUSED,
        user_message=f"Your chat with Mani is paused for now. {crisis.IN_DANGER}",
        details={"paused_from": pause.started_at.isoformat(), "paused_until": pause.ends_at.isoformat(),
                 "safety_lead": danger.lead(pause.paused_for)},
    )
