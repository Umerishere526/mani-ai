# ABOUTME: What belongs to one conversation style alone: its prompt file and what happens after a set. A change to one
# ABOUTME: style reaches no other (muhammad, 2026-11-23).

from __future__ import annotations

from dataclasses import dataclass


def prompt_name(style: str) -> str:
    """The prompt row, and the file in content/prompts, that holds this style's whole prompt."""
    return f"mani-{style}"


@dataclass(frozen=True)
class Flow:
    """What code does after a set in one style. `next_step`: the new belief, or leaving a set part-way, goes on to a
    next step worked out together before how they feel; otherwise how they feel comes straight after the new belief and
    leaving a set declines it, as on main. `feelings`: the buttons under how they feel now. `stock_edit`: a reply with a
    stock phrase, or one that opens the way an earlier reply did, is edited once (every style: the live chats of
    2026-11-23 showed both in Directive and Reflective)."""

    next_step: bool
    feelings: tuple[str, ...]
    stock_edit: bool


# Supportive and Reflective as on main (d894d94), with the client's buttons of her sequence document (2026-11-18).
# Directive as built on feat/framework-as-chat: its buttons fit the question, name no state they did not mention, and
# two say it has not helped (muhammad, 2026-11-23, after the client's review of the same day).
_MAIN = Flow(next_step=False, feelings=("Stronger", "More focused", "Still a bit tired"), stock_edit=True)
FLOWS = {
    "directive": Flow(next_step=True, feelings=("Better", "Clearer", "About the same", "Still struggling"),
                      stock_edit=True),
    "supportive": _MAIN,
    "reflective": _MAIN,
}


def flow_of(style: str) -> Flow:
    return FLOWS[style]
