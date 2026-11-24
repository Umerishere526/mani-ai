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


class Rejected(BaseModel):
    """Something of Mani's they pushed back on: a reading of them they say is wrong, a point they disagree with, or a
    subject they told Mani to leave."""

    reading: str = Field(description="What you said or assumed, briefly.")
    kind: Literal["misread", "disagreed_with_point", "redirected"] = Field(description=(
        "`misread`: your reading of what they feel, mean or want, or of what happened, which they say is wrong. "
        "`disagreed_with_point`: a fair point you made that they disagree with; code keeps it apart and hands it back so "
        "you never make it again in other words. `redirected`: they told you to leave a subject or come back to one "
        "(\"we went off topic\", \"that's not what I asked\"): `reading` is the subject to leave, `instead` what they "
        "want to stay on; code hands it back before every reply for the rest of the conversation."))
    instead: str | None = Field(description="What they said is true instead, briefly; null if they didn't say.")


class Route(BaseModel):
    """Where the conversation is, read before the reply is written. Code stores it and hands it back in one line; it
    acts on none of it."""

    situation: Literal["understand", "core", "offer", "set", "after_set", "vent", "dont_know", "declined",
                       "practical", "safety"] = Field(description="The moment you read: see Read the moment in your "
                                                                  "instructions.")
    core: str | None = Field(description=(
        "The belief or fear underneath, in your words, as soon as it is plain from their words, as a guess they can "
        "correct; null while it is not."))
    core_confirmed: bool = Field(description="Whether they have said your guess at the core fits.")
    wants: str | None = Field(description=(
        "What they want to be different, as soon as it is plain from their words, as a guess they can correct; null "
        "while it is not."))
    came_for: str | None = Field(default=None, description=(
        "What they came to talk about, in a few of your words; keep it from turn to turn unless they change it."))
    came_for_when: Literal["past", "now", "ahead"] | None = Field(default=None, description=(
        "Whether what they came for has already happened, is happening now, or is still ahead."))
    on_now: str | None = Field(default=None, description="What their latest message is about, in a few words.")


class TurnReply(BaseModel):
    rejected: list[Rejected] = Field(default_factory=list, description=(
        "What they pushed back on in their latest message: a reading of yours they say is wrong, a point you made "
        "that they disagree with, or a subject they told you to leave, each with its kind. Usually empty."))
    route: Route = Field(description=(
        "Your reading of the moment, decided before you write: see What you fill in, in your instructions."))
    text: str = Field(description="What you say to them, exactly as they will read it.")
    action: Literal["none", "offer", "finish", "stop", "library", "feelings"] = Field(
        default="none", description="What happens after this reply."
    )
    framework: str | None = Field(default=None, description="The id of the set you offer, only with action offer.")
    stage: str | None = Field(default=None, description="The stage this reply is on, while a set runs.")
    safety: Safety
    notes: str = Field(description=(
        "Your private notes for your next turn, under 150 words: what they have already told you (what happened, what "
        "they feel and want, what they answered) and the points you have already made; never a list of things to ask."))
    title: str | None = Field(default=None, description="Only when the facts ask for a title.")
    options: list[str] = Field(default_factory=list, description=(
        "On a chat reply that asks a question, up to three short possible answers, in their own terms and drawn only from "
        "what they told you, shown as buttons; they can always type instead. Empty inside a set of questions, on any "
        "reply about safety, when you ask how something feels to them, and when your question has no few natural "
        "answers."))
