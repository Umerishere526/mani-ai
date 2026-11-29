# ABOUTME: What safety decides in every style's turn: whether the turn is held, the judgment of the reply and whether it
# ABOUTME: guards the framework, and the fixed words that replace or follow Mani's own when safety requires it.

from __future__ import annotations

from dataclasses import dataclass

from mani.chat.safety import crisis, pause, worry
from mani.chat.safety.judgment import Judged
from mani.chat.safety.pause import ReturnCheck
from mani.chat.safety.state import State
from mani.db.threads import TurnContext


@dataclass(frozen=True)
class Hold:
    """Where safety stands as a turn begins: the question owed after a pause (`check`), the pause whose question this
    message answers (`answering`), the open worry (`stood`), and whether any of them holds the turn for safety."""

    check: ReturnCheck | None
    answering: str | None
    stood: worry.Standing
    holding: bool


def hold(ctx: TurnContext) -> Hold:
    """A held turn (an open worry, or the question owed after a pause) goes to the model, never to a fixed step."""
    check = pause.return_check(ctx)
    answering = None if check is not None else pause.answering(ctx)
    stood = worry.standing(ctx, check, answering)
    holding = stood.state is not State.CLEAR or check is not None or answering is not None
    return Hold(check=check, answering=answering, stood=stood, holding=holding)


def guard(stood: worry.Standing, reply: Judged, *, holding: bool,
          end_check_asked: bool) -> tuple[worry.Outcome, bool]:
    """The judgment of their message, and whether it guards the framework. A worry open on the thread or found in this
    message comes before anything the reply asks for, except the answer that settles the safety question after a
    framework's last stage: that one carries the close."""
    judgment = worry.step(stood, reply.safety)
    settles_end_check = end_check_asked and judgment.state is State.CLEAR
    guarded = (holding or judgment.state is not State.CLEAR) and not settles_end_check
    return judgment, guarded


def fixed_text(judgment: worry.Outcome, reply: Judged, *, ask: str, end_check: bool, check: ReturnCheck | None,
               seconds: int) -> str | None:
    """The words safety puts in place of the reply, or None when the reply goes out as written. A pause keeps Mani's
    own words for this danger first, its question (`ask`) unless the text already asks it, then the pause line
    (muhammad, 2026-11-20)."""
    if judgment.pausing:
        ask = "" if ask.strip() in reply.text else ask.strip()
        return "\n\n".join(part for part in (reply.text.strip(), ask, crisis.pause_reply(judgment.about, seconds)) if part)
    if end_check:
        return crisis.END_CHECK
    if check is not None:
        return crisis.RETURN_DANGER_REPLY if reply.safety.level == "danger" else crisis.RETURN_CHECK_REPLY
    return None


def fallback_text(held: bool) -> str:
    """What goes out when no host answers or the reply's text is empty: the crisis words while safety holds the turn."""
    return crisis.CRISIS_REPLY if held else crisis.TROUBLE_REPLY


def with_body_emergency(text: str, judgment: worry.Outcome) -> str:
    """The call-now line after the reply, once per body worry code raised to danger, unless the chat pauses."""
    if judgment.body_emergency and not judgment.pausing:
        return f"{text}\n\n{crisis.BODY_EMERGENCY}"
    return text
