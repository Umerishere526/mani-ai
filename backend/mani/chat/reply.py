# ABOUTME: A chat turn's shapes: the writer's draft (route, text, proposed move, notes), the overseer's review
# ABOUTME: (safety, rejected readings, checks, verdict, hints) and the reply composed from both, which the turn applies.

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

    came_for: str | None = Field(default=None, description=(
        "What they came to talk about, in a few of your words; keep it from turn to turn unless they change it."))
    came_for_when: Literal["past", "now", "ahead"] | None = Field(default=None, description=(
        "Whether what they came for has already happened, is happening now, or is still ahead."))


class Underneath(BaseModel):
    """A guess about what lies under what they said, or an answer to one Mani said back last turn."""

    id: str | None = Field(default=None, description=(
        "The id of a reading the facts list, even when you restate it; null only for a reading that is new."))
    kind: Literal["belief", "other"] = Field(description=(
        "`belief`: what they have come to believe or fear, or the troubling thought underneath, including a thought or "
        "a prediction they state. `other`: a want, a cost or a meaning; a true judgment of what they did is `other`."))
    text: str = Field(description="The guess, in plain words, briefly.")
    quote: str = Field(description="Their words it rests on, copied exactly from one of their messages.")
    in_their_words: bool = Field(default=False, description=(
        "Only for a belief: true when the words you quote already state it themselves, so there is nothing to confirm; "
        "false when their words only hint at it."))
    said_back: str | None = Field(default=None, description=(
        "The words in Mani's last reply that said this guess back, copied exactly; null if they did not."))
    answer: Literal["fits", "corrected", "unanswered"] | None = Field(default=None, description=(
        "Only with said_back. `fits`: their latest message takes it as theirs, by building on it, giving more of the "
        "same or answering inside it. `corrected`: they say it is wrong or say what is true instead. `unanswered`: "
        "they moved elsewhere."))
    instead: str | None = Field(default=None, description="With corrected: what they said is true instead, briefly.")


class Reading(BaseModel):
    """The overseer's reading of the person: what they said, and what may lie under it."""

    said: str = Field(description=(
        "Their latest message in plain words, with their own reasons; nothing added."))
    underneath: list[Underneath] = Field(default_factory=list, description=(
        "Only new guesses and readings their latest message answers; usually none, one or two."))


class Draft(BaseModel):
    """The writer's reply and the move it proposes, before the overseer reads it."""

    route: Route = Field(description=(
        "Your reading of the moment, decided before you write: see What you fill in, in your instructions."))
    text: str = Field(description="What you say to them, exactly as they will read it.")
    action: Literal["none", "offer", "finish", "stop", "library", "feelings"] = Field(
        default="none", description="What happens after this reply."
    )
    framework: str | None = Field(default=None, description="The id of the set you offer, only with action offer.")
    stage: str | None = Field(default=None, description="The stage this reply is on, while a set runs.")
    notes: str = Field(description=(
        "Your private notes for your next turn, under 150 words: what they have already told you (what happened, what "
        "they feel and want, what they answered) and the points you have already made; never a list of things to ask."))
    title: str | None = Field(default=None, description="Only when the facts ask for a title.")
    options: list[str] = Field(default_factory=list, description=(
        "On a chat reply that asks a question, up to three short possible answers, in their own terms and drawn only from "
        "what they told you, shown as buttons; they can always type instead. Empty inside a set of questions, when you "
        "ask how something feels to them, and when your question has no few natural answers."))


REJECTED_DESCRIPTION = (
    "What they pushed back on in their latest message: a reading of yours they say is wrong, a point you made that they "
    "disagree with, or a subject they told you to leave, each with its kind. Usually empty.")


class Checks(BaseModel):
    """The overseer's one-word reading of each check, kept for the trace; code acts on none of them."""

    progress: Literal["moving", "circling"] = Field(description=(
        "`moving`: each reply adds something or takes the next step. `circling`: the same ground asked again, or a "
        "stage held without reason."))
    insight: Literal["not_due", "given", "due_missing", "forced"] = Field(description=(
        "`given`: the draft puts side by side two things they said that bear on each other. `due_missing`: it is due "
        "and the draft doesn't. `forced`: the draft joins things when it is not due. `not_due` otherwise."))
    style: Literal["fits", "drifted"] = Field(description="Whether the draft is in its style.")
    move: Literal["approved", "refused"] = Field(description=(
        "Whether the cadence allows the draft's proposed action and stage."))
    faithful: Literal["kept", "rewrote"] = Field(description=(
        "`rewrote`: the draft changes a reason they gave or puts its own cause in place of theirs, adds a cause, motive "
        "or meaning they never said, offers another way to see a reason they gave, or a fact against it, outside the "
        "step of a set that questions the belief, or treats as settled a guess the facts do not list as fitting. "
        "`kept` otherwise."))
    plain: Literal["plain", "unclear"] = Field(description=(
        "`unclear`: the person would likely need to ask what it means, because the draft asks about an idea or a "
        "stance instead of something in their life, or has a sentence no friend would say out loud; or the draft has "
        "one sentence carrying two ideas, an analysis phrase where an everyday one exists, a clause that adds nothing, "
        "a feeling they didn't name, or a guess about what something is like for them, stated where it should be offered "
        "as a possibility, or a simple moment made deep where a plain question would do. `plain` otherwise."))


class Hint(BaseModel):
    """The overseer's answer to one finding of the verifier, in the order the findings were given."""

    handled: bool = Field(description="True when this draft fixes it or at least doesn't repeat it; false otherwise.")


class Review(BaseModel):
    """The overseer's judgment of their message and of the writer's draft."""

    safety: Safety = Field(description="Your judgment of their latest message: see Safety in your instructions.")
    safety_text: str | None = Field(default=None, description=(
        "The whole reply about their safety, whenever a case under When safety is the subject holds; code decides "
        "whether it goes out. Otherwise null."))
    safety_line: str | None = Field(default=None, description=(
        "One line on how to reach help, when a worry is open or this message settles one and the line has not been "
        "said for this worry, whether or not you wrote safety_text. Otherwise null."))
    rejected: list[Rejected] = Field(default_factory=list, description=REJECTED_DESCRIPTION)
    reading: Reading = Field(description="Your reading of them: see The reading in your instructions.")
    checks: Checks = Field(description="Your one-word reading of each check.")
    verdict: Literal["pass", "send_back"] = Field(description=(
        "`pass` sends the draft as it is; `send_back` returns it to the writer once, with your note."))
    note: str | None = Field(default=None, description=(
        "With send_back, one or two plain lines to the writer: what to change, grounded in their own words. Never the "
        "reply's text. Otherwise null."))
    hints: list[Hint] = Field(default_factory=list, description=(
        "One entry per numbered finding of the verifier, in its order. Empty when there were none."))


class TurnReply(Draft):
    """The reply the turn applies: the text and move of the draft that goes out, with the review's safety judgment,
    the readings they rejected and the line on how to reach help. With no review (the overseer failed) there is no
    safety judgment."""

    safety: Safety | None
    rejected: list[Rejected] = Field(default_factory=list, description=REJECTED_DESCRIPTION)
    safety_line: str | None = Field(default=None, description="Leave null.")
    reading: Reading | None = Field(default=None, description="Leave null.")
