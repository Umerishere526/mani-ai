# ABOUTME: What the verifier, who reads the whole chat before each reply, found that earlier replies missed: code keeps
# ABOUTME: a finding only on words copied from the chat, and words it for the writer's draft and the overseer's review.

from __future__ import annotations

from collections.abc import Sequence
from typing import Literal

from pydantic import BaseModel, Field

from mani.chat.reading import quoted

# How the block of findings begins for the writer, and how it begins and ends for the overseer, who answers each.
WRITER_HEADING = ("Before you write: a reader of the whole chat found what earlier replies missed. Fix each in this "
                  "reply:")
OVERSEER_HEADING = "The verifier, who read the whole chat, found:"
OVERSEER_ASK = ("Answer each in hints, in this order: handled true when this draft fixes it or at least doesn't repeat "
                "it.")


class Miss(BaseModel):
    """Something an earlier reply of Mani's missed or got wrong about the person, shown by words copied from the
    chat."""

    kind: Literal["repeated_question", "misremembered", "missed_thought", "skipped_stage", "stuck", "argued_reason",
                  "other"] = Field(description="See The kinds of miss in your instructions.")
    what: str = Field(description="One plain line saying what went wrong.")
    quote: str = Field(description="The words that show it, copied exactly from the chat.")
    hint: str = Field(description="One plain line on what the next reply should do instead; never its wording.")
    angle_quote: str | None = Field(default=None, description=(
        "With stuck only: their earlier words the new angle rests on, copied exactly. Otherwise null."))


class Verification(BaseModel):
    """What the verifier found in the whole chat; usually nothing."""

    misses: list[Miss] = Field(default_factory=list, description="Empty when all is well; at most three.")


def kept_misses(verification: Verification, texts: Sequence[str]) -> list[Miss]:
    """The misses whose quote, and angle quote when there is one, appear in the chat's texts."""
    return [miss for miss in verification.misses
            if quoted(miss.quote, texts) and (miss.angle_quote is None or quoted(miss.angle_quote, texts))]


def finding(miss: Miss) -> str:
    """One miss as the writer and the overseer read it: what went wrong, the words that show it, what to do instead."""
    line = f'{_sentence(miss.what)} The words: "{miss.quote}". Instead: {_sentence(miss.hint)}'
    if miss.angle_quote is not None:
        line += f' Their earlier words for it: "{miss.angle_quote}".'
    return line


def writer_hints(misses: Sequence[Miss]) -> str | None:
    """The findings as the writer reads them before its first draft; None when there are none."""
    return f"{WRITER_HEADING}\n{_numbered(misses)}" if misses else None


def overseer_hints(misses: Sequence[Miss]) -> str | None:
    """The findings as the overseer reads them after the draft, with how to answer them; None when there are none."""
    return f"{OVERSEER_HEADING}\n{_numbered(misses)}\n{OVERSEER_ASK}" if misses else None


def _numbered(misses: Sequence[Miss]) -> str:
    return "\n".join(f"{number}. {finding(miss)}" for number, miss in enumerate(misses, start=1))


def _sentence(text: str) -> str:
    text = text.strip()
    return text if text.endswith((".", "?", "!")) else f"{text}."
