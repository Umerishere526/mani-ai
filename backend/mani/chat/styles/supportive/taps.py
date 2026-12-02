# ABOUTME: What a message means in this style when it is a tap on a button Mani showed: a step of an offer or a closing
# ABOUTME: choice. A tap is a text match against the last reply's buttons, since no button id comes on the wire.

from __future__ import annotations

from dataclasses import dataclass

from mani.chat.framework.taps import last_offered
from mani.chat.framework.techniques import Registry
from mani.chat.styles.supportive.framework import (
    FIRST_STAGE_OPENING,
    line_of,
    stages_of,
)
from mani.chat.styles.supportive.labels import (
    CONTINUE_CHATTING_LABEL,
    TELL_ME_MORE_LABEL,
)
from mani.llm.schema import SmartPrompt
from mani.models.rows import (
    Framework,
    Message,
    TechniqueState,
)

TELL_ME_MORE = TELL_ME_MORE_LABEL.lower()
CONTINUE_CHATTING = CONTINUE_CHATTING_LABEL.lower()


@dataclass(frozen=True)
class TapEvent:
    """What a tap means for this turn: the fact the reply is told, and what code does because of it."""

    fact: str | None = None
    starting: Framework | None = None
    set_aside: bool = False


def find_tapped_prompt(history: list[Message], content: str) -> SmartPrompt | None:
    """The button this message taps, matched against the buttons under Mani's most recent message."""
    typed = content.strip().lower()
    if not typed:
        return None
    for option in last_offered(history):
        label = str(option.get("label", "")).strip().lower()
        if label and label == typed:
            return SmartPrompt.model_validate(option)
    return None


def tap_event(tapped: SmartPrompt | None, registry: Registry, open_offer: TechniqueState | None) -> TapEvent:
    """What the tap means. Try it and Start start only the framework whose offer is still open, so a tap on an old
    button from a lapsed offer starts nothing."""
    if tapped is None:
        return TapEvent()
    label = tapped.label.strip().lower()
    offered = registry.get(open_offer.framework_id) if open_offer is not None else None
    if tapped.technique:
        if offered is None or offered.id != tapped.technique:
            return TapEvent()
        first = stages_of(offered)[0]
        return TapEvent(starting=offered, fact=(
            f"They tapped to start {offered.name}. Your reply opens its first stage, `{first}`, with "
            f"{FIRST_STAGE_OPENING} (its line: \"{line_of(offered, first)}\"), even if the chat already touched it."
        ))
    if offered is not None and tapped.decline:
        return TapEvent(set_aside=True, fact=(
            f"They chose to keep chatting instead of trying {offered.name}. Carry on with them without it; you may offer "
            "it again later when it fits."))
    if offered is not None and label == TELL_ME_MORE:
        return TapEvent(fact=(
            f"They tapped Tell me more about {offered.name}. In one or two sentences, in your style, say why you think "
            "it could help with what they want, in their words, and what it would help them stop or do. Call it a "
            "framework. Ask nothing and never list its steps: code adds them after your reply."))
    if label == CONTINUE_CHATTING:
        return TapEvent(fact="They chose to continue chatting after the framework.")
    return TapEvent(fact=f'They tapped the button "{tapped.label}".')
