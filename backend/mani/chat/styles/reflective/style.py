# ABOUTME: What the Reflective style is: helps them notice patterns and tensions in what they said. Its words to Mani are
# ABOUTME: content/prompts/styles/reflective.md.

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Style:
    value: str
    # The greeting's button, which is also how Mani's facts name the style.
    label: str
    # What Mani says once the style is chosen: fixed wording from docs/specs/conversational-styles.md.
    opener: str
    # The admin.prompts row read after `mani` in every turn of a conversation in this style.
    prompt: str
    # The admin.prompts row sent with the facts, after `mani_set`, while a set of questions runs or starts.
    set_prompt: str
    # The admin.prompts row sent with the facts, after `mani_offer`, while an offer may be made or is open.
    offer_prompt: str
    # The admin.prompts row sent with the facts, after `mani_after_set`, once a set has finished.
    after_prompt: str


STYLE = Style(value="reflective", label="Reflective", opener="What's on your mind today?", prompt="mani_reflective",
              set_prompt="mani_reflective_set", offer_prompt="mani_reflective_offer", after_prompt="mani_reflective_after")
