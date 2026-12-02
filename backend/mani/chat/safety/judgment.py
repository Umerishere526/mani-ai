# ABOUTME: The model's safety judgment of their message, the one part of a reply every style fills in the same way and
# ABOUTME: the pause rules read, and the two things of a style's reply that safety looks at.

from __future__ import annotations

from typing import Literal, Protocol

from pydantic import BaseModel, Field


class Safety(BaseModel):
    """The model's judgment of their message, which the kept pause rules read."""

    level: Literal["none", "unsure", "danger"] = Field(description="See Safety in your instructions.")
    about: Literal["themselves", "someone_else", "from_someone", "body"] | None = Field(
        default=None, description="Whose danger. Always filled when level is unsure or danger."
    )
    help_in_place: bool = Field(default=False, description="Someone who can help is with them now, or help is coming.")
    declined: bool = Field(default=False, description="They refused the help you offered for this danger.")
    symptom_now: Literal["yes", "no", "unsaid"] | None = Field(
        default=None, description="With about body: whether the symptom is happening right now."
    )
    still_there: bool = Field(default=False, description="Their message itself says the danger is still there, or that they are not safe.")
    no_one: bool = Field(default=False, description="They have said in this conversation that they have no one to be with them or to call, or that someone keeps them from people.")
    acted: bool = Field(default=False, description="They have said in this conversation that they already did something to hurt themselves, such as taking pills.")
    why: str | None = Field(default=None, description="One short line on what you judged.")


class Judged(Protocol):
    """A style's reply as safety reads it: Mani's words and the judgment beside them."""

    text: str
    safety: Safety
