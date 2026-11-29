# ABOUTME: What the Supportive style is: warmer, more room for how it feels, replies grow as they tell more. Its words to Mani are
# ABOUTME: content/prompts/styles/supportive.md.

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
    # How long the reply to how they feel after a set's last stage is.
    closing_length: str


STYLE = Style(value="supportive", label="Supportive", opener="How can I support you today?", prompt="mani_supportive",
              set_prompt="mani_supportive_set", offer_prompt="mani_supportive_offer",
              closing_length="in a sentence or two")
