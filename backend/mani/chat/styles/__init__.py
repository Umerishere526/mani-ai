# ABOUTME: The three conversational styles, each in its own module with its own prompt file, and which one a
# ABOUTME: conversation speaks in.

from __future__ import annotations

from typing import Protocol

from mani.chat.styles.directive.style import STYLE as DIRECTIVE
from mani.chat.styles.reflective.style import STYLE as REFLECTIVE
from mani.chat.styles.supportive.style import STYLE as SUPPORTIVE


class StyleInfo(Protocol):
    """What the shared front door reads of a style: each style defines its own `Style` with these fields."""

    value: str
    label: str
    opener: str
    prompt: str
    set_prompt: str
    offer_prompt: str
    after_prompt: str


STYLES: dict[str, StyleInfo] = {style.value: style for style in (DIRECTIVE, SUPPORTIVE, REFLECTIVE)}
# The style when neither the conversation nor the profile has chosen one. A thread's own choice wins over the profile's
# onboarding answer.
DEFAULT = SUPPORTIVE
# The greeting's buttons. `style` is read back by the backend when one is tapped; the client
# only ever sends the label, exactly as it does for every other button.
OPTIONS = [{"label": style.label, "style": style.value} for style in STYLES.values()]
# Every style's prompt rows, its own and its own for a set of questions, for offering one and for after one: a turn cannot
# be composed without them.
PROMPTS = tuple(name for style in STYLES.values()
                for name in (style.prompt, style.set_prompt, style.offer_prompt, style.after_prompt))


def resolve(conversation_style: str | None, profile_style: str | None) -> StyleInfo:
    """The style in force: the conversation's own choice, else the profile's onboarding answer, else the default."""
    return STYLES.get(conversation_style or profile_style or "", DEFAULT)
