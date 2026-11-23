# ABOUTME: What the planner decides before any words are written, and what the writer returns: the two calls of a turn.
# ABOUTME: Field descriptions are what the models read; code checks the plan's evidence before anything is kept.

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


class Said(BaseModel):
    """Something they said that matters, as evidence: kept only when its text is found in the message it names."""

    message: int = Field(description="Their message it comes from, by its number ([their message N]).")
    text: str = Field(description="What they said, close to their words, briefly.")
    restates: int | None = Field(description=(
        "The id of a kept said entry this says again in other words; null when it is new. New wording is not new "
        "evidence."))


class Pushback(BaseModel):
    """Something of Mani's they pushed back on in their latest message."""

    about: str = Field(description="What you said, assumed or asked, briefly.")
    kind: Literal["misread", "disagreed_with_point", "already_said"] = Field(description=(
        "`misread`: your reading of what they feel, mean or want, or of what happened, which they say is wrong. "
        "`disagreed_with_point`: a fair point you made that they disagree with. `already_said`: you asked what they "
        "had already told you."))
    instead: str | None = Field(description="What they said is true instead, briefly; null if they didn't say.")
    said: list[int] = Field(description="The ids of the said entries holding their words of pushback.")


class Confirmed(BaseModel):
    """A reading of Mani's they agreed with."""

    reading: str = Field(description="The reading they agreed with, briefly.")
    said: int = Field(description="The id of the said entry holding their words of agreement.")


class Summary(BaseModel):
    """A short summary of the planner's, standing on what they said."""

    summary: str = Field(description="In a few words.")
    said: list[int] = Field(description="The ids of the said entries it stands on, from any of their messages.")


class Guesses(BaseModel):
    """Mani's current readings of them: guesses, never evidence."""

    feeling: str | None = Field(description="Your guess at the feeling underneath; null if you can't tell.")
    underneath: str | None = Field(description="Your guess at the deeper thing it touches; null if you can't see it.")
    keeps_going: str | None = Field(description="Your guess at what keeps it going; null if not yet.")
    needs: str | None = Field(description=(
        "Your guess at what they need now: to be heard, clarity, another way to see it, or a practical step."))


class Reasoning(BaseModel):
    """Whether the reasoning in their latest message holds."""

    verdict: Literal["none", "holds", "partly", "doesnt_hold"] = Field(description=(
        "`none` when their latest message offers no reasoning."))
    both_truths: str | None = Field(description=(
        "With partly or doesnt_hold: one line saying what is fair in it and what isn't; otherwise null."))


class ChallengeMove(BaseModel):
    """What this reply does with a point that examines their reasoning."""

    move: Literal["none", "raise", "reword", "hold", "drop"] = Field(description=(
        "`raise` a new point, `reword` one that didn't land, `hold` one they disagreed with, `drop` one that has gone "
        "nowhere or has no ground; `none` for no challenge."))
    point: str | None = Field(description="The point, in your words; null with none.")
    grounded_in: list[int] = Field(description="The ids of the said entries it stands on; never your own guesses.")


class StageAnswer(BaseModel):
    """A stage of the set that what they said answers."""

    stage: str = Field(description="The stage's id.")
    said: list[int] = Field(description="The ids of the said entries that answer it.")


class SetMove(BaseModel):
    """What happens with the sets of questions."""

    action: Literal["none", "offer", "finish", "stop", "library"] = Field(description="What happens after this reply.")
    framework: str | None = Field(description="The id of the set you offer, only with offer.")
    stages_answered: list[StageAnswer] = Field(description=(
        "The stages their latest message answers; on the turn that starts a set, every stage the whole conversation "
        "answers."))
    stage: str | None = Field(description="The stage this reply asks, while a set runs.")


class OfferCheck(BaseModel):
    """What shows the set fits now, given with an offer."""

    heard: str = Field(description="What shows they feel heard.")
    belief: Summary = Field(description="The belief in their way, standing on what they said.")


Step = Literal["listen", "support", "stay", "explore", "angle", "challenge", "insight", "suggestion", "relate", "safety",
               "offer", "stage", "close"]


class Plan(BaseModel):
    """What this reply needs, decided before it is written. No words for them."""

    safety: Safety
    pushback: list[Pushback] = Field(default_factory=list, description=(
        "What they pushed back on in their latest message. Usually empty."))
    said: list[Said] = Field(default_factory=list, description=(
        "New things from their latest message worth keeping. New entries get ids from the number the facts give."))
    confirmed: list[Confirmed] = Field(default_factory=list, description="Readings of yours their message agrees with.")
    goal: Summary | None = Field(default=None, description="What they want from this, once they have said it.")
    guesses: Guesses = Field(default_factory=lambda: Guesses(feeling=None, underneath=None, keeps_going=None,
                                                             needs=None))
    open_threads: list[str] = Field(default_factory=list, description=(
        "Things they raised you haven't picked up, in your words."))
    landed: Literal["opened", "nowhere"] | None = Field(default=None, description=(
        "Whether your last reply's angle or challenge opened something, judged from their reply; null on the first."))
    latest_reasoning: Reasoning = Field(default_factory=lambda: Reasoning(verdict="none", both_truths=None))
    challenge: ChallengeMove = Field(default_factory=lambda: ChallengeMove(move="none", point=None, grounded_in=[]))
    step: Step = Field(description="The step this reply takes.")
    adds: str | None = Field(default=None, description=(
        "The one thing this reply contributes, in your words; null when warmth alone is right."))
    question: str | None = Field(default=None, description=(
        "The one question this reply asks, or null; never one they have answered."))
    set: SetMove = Field(default_factory=lambda: SetMove(action="none", framework=None, stages_answered=[], stage=None))
    offer_check: OfferCheck | None = Field(default=None, description="Only with an offer.")
    title: str | None = Field(default=None, description="Only when the facts ask for a title.")


class Writing(BaseModel):
    """What the writer returns: the words MANI says."""

    text: str = Field(description="What you say to them, exactly as they will read it.")
