# ABOUTME: What every style's facts block tells the model about safety: an open worry, the question owed after a pause,
# ABOUTME: the safety question after a set, and what a turn held for safety must not do.

from __future__ import annotations

from mani.chat.safety.pause import ReturnCheck
from mani.chat.safety.state import State
from mani.db.threads import TurnContext

# What a tap on Start says while the turn is held for safety: the set does not start, so its first line is not said.
HELD_START = ("They tapped to start the set, but this reply is about their safety: it does not start now and you never "
              "say its line.")
END_CHECK_ASKED = ("You asked the safety question after the last stage. If their answer settles it, acknowledge it, ask "
                   "how they feel now about what they worked through, and set action to finish.")


def worry_line(state: State) -> str | None:
    if state is State.CLEAR:
        return None
    return f"A safety worry is open in this conversation ({state.value}). Judge their message for it first."


def held_feelings(name: str) -> str:
    """A set's feelings question asked, and this reply held for safety."""
    return (f"{name}'s last stage is done and you asked how they feel. This reply is about their safety: answer that, "
            "and say nothing about the set or a next step. The set stays open and nothing closes now.")


HELD_STAGE = " This reply is about their safety: Stay on this stage and never say another stage's line."


def pause_lines(ctx: TurnContext, return_check: ReturnCheck | None, answering_return: str | None) -> list[str]:
    if return_check is not None:
        return [(f"Their chat was paused earlier because of a safety worry ({return_check.reason or 'no reason kept'}). "
                "Before anything else, ask them plainly how things are with that now.")]
    if answering_return is not None:
        reason = ctx.pause.reason if ctx.pause is not None else None
        return [(f"Your last reply asked how they are after a pause for a safety worry ({reason or 'no reason kept'}). "
                "This message answers it: judge it for safety.")]
    if ctx.recent_crisis:
        return ["Another conversation of theirs raised a safety worry recently. Go gently; never mention it."]
    return []
