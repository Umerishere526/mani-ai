# ABOUTME: The turn's one reply as the model fills it: the readings they rejected, its route, what Mani says, what happens
# ABOUTME: next, its safety judgment and its notes. Field descriptions are what the model reads; they match mani.md.

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class Safety(BaseModel):
    """The model's judgment of their message, which the kept pause rules read."""

    level: Literal["none", "unsure", "danger"] = Field(description="See Safety in your instructions.")
    about: Literal["themselves", "someone_else", "from_someone", "body"] | None = Field(
        default=None, description="Whose danger, when there is any."
    )
    help_in_place: bool = Field(default=False, description="Someone who can help is with them now, or help is coming.")
    declined: bool = Field(default=False, description="They refused the help you offered for this danger.")
    symptom_now: Literal["yes", "no", "unsaid"] | None = Field(
        default=None, description="With about body: whether the symptom is happening right now."
    )
    still_there: bool = Field(default=False, description="Their message itself says the danger is still there.")
    why: str | None = Field(default=None, description="One short line on what you judged.")


class Tried(BaseModel):
    """One angle already taken in this conversation, and whether it opened anything."""

    angle: str = Field(description="The angle, in a few words.")
    landed: Literal["opened", "nowhere"] = Field(description="Whether it opened something new for them.")


class Link(BaseModel):
    """Something they said earlier that gives meaning to what they just said."""

    latest: str = Field(description="Their latest point, briefly.")
    earlier: str = Field(description="One earlier thing they said, briefly; never a summary.")
    adds: str = Field(description="What connecting them suggests about them, as a possibility.")


class Rejected(BaseModel):
    """Something of Mani's they pushed back on: a reading of them they say is wrong, or a point they disagree with."""

    reading: str = Field(description="What you said or assumed, briefly.")
    kind: Literal["misread", "disagreed_with_point"] = Field(description=(
        "`misread`: your reading of what they feel, mean or want, or of what happened, which they say is wrong. "
        "`disagreed_with_point`: a fair point you made that they disagree with; it stays open, as an angle in `tried` "
        "marked `nowhere`."))
    instead: str | None = Field(description="What they said is true instead, briefly; null if they didn't say.")


class Route(BaseModel):
    """Where this reply is going, decided before it is written. Code stores it and hands back all but its guesses about
    what they feel and need; it acts on none of it."""

    goal: str | None = Field(description="What they want from this conversation, briefly; null while it is not clear.")
    feeling: str = Field(description="Your current guess at the feeling underneath what they said.")
    underneath: str | None = Field(description=(
        "The deeper thing it touches (a fear, a belief, something from their past), as your current guess; null while "
        "you can't see it yet."))
    keeps_going: str | None = Field(description="What seems to keep it going, as a guess; null if not yet.")
    helps: str | None = Field(description="What already helps them or what they have going for them; null if not yet.")
    needs: str | None = Field(description=(
        "What they need from this conversation now: to be heard, clarity, another way to see it, or a practical step; "
        "null while you can't tell."))
    doesnt_fit: list[str] = Field(description=(
        "What they've said that doesn't fit their account or belief, briefly; empty if nothing yet."))
    link: Link | None = Field(default=None, description=(
        "Something they said earlier that gives meaning to what they just said, when there is one; null otherwise, "
        "which is most replies."))
    where: Literal["moving", "stuck"] = Field(description="Whether they are moving toward it or stuck.")
    why: str = Field(description="One line on why you judged moving or stuck.")
    tried: list[Tried] = Field(description="Every angle taken so far in this conversation.")
    related: bool = Field(description=(
        "Whether you have related yet in this conversation: said a feeling like theirs is common, or given an example "
        "about other people."))
    next: Literal["listen", "support", "stay", "angle", "suggestion", "offer", "set"] = Field(description=(
        "The step this reply takes; `stay` when something painful, or the deeper thing, has just come out."))


class TurnReply(BaseModel):
    rejected: list[Rejected] = Field(default_factory=list, description=(
        "What they pushed back on in their latest message: a reading of yours they say is wrong, or a point you made "
        "that they disagree with, each with its kind. Usually empty."))
    route: Route = Field(description=(
        "Your working picture, decided before you write: see Your working picture in your instructions."))
    text: str = Field(description="What you say to them, exactly as they will read it.")
    action: Literal["none", "offer", "finish", "stop", "library"] = Field(
        default="none", description="What happens after this reply."
    )
    framework: str | None = Field(default=None, description="The id of the set you offer, only with action offer.")
    stage: str | None = Field(default=None, description="The stage whose question this reply asks, while a set runs.")
    safety: Safety
    notes: str = Field(description="Your private working notes for your next turn, under 150 words.")
    title: str | None = Field(default=None, description="Only when the facts ask for a title.")
