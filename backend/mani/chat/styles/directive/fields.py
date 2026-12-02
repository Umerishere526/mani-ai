# ABOUTME: The turn's one reply as the model fills it: its plan for the question, what Mani says, what happens next,
# ABOUTME: its safety judgment and its own notes. Field descriptions are what the model reads. This style's own copy.

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from mani.chat.safety.judgment import Safety


class Question(BaseModel):
    """The reply's one question and what it is for, decided before the words. Plain text, so an odd value never fails
    the reply; code reads `latest`, sends `ask` after the text and keeps `intent` beside it."""

    latest: str = Field(default="", description=(
        "Their latest message, in one word: answer, adds_more, vague (too short or loose to count as an answer), "
        "unclear (you cannot follow it), asks_mani, asks_for_help, good_news, frustrated (with you), wants_to_stop or "
        "other."))
    move: str = Field(default="", description=(
        "This reply's move, judged from their last replies and their situation: ask, possibilities (two or three drawn "
        "from what they said, asking which is closest), push (a reading, the core or the offer), give (something, no "
        "question), stay (with them, nothing pushed) or help (practical help)."))
    intent: str = Field(default="", description=(
        "What this reply's question is for: problem, tried, obstacle, stakes, impact, belief or goal. none when it asks "
        "nothing."))
    builds_on: str = Field(default="", description=(
        "The few words of theirs, exactly as they wrote them, that this reply's question builds on. Empty when it asks "
        "nothing."))
    adds: str = Field(default="", description=(
        "The one new thing the question could tell you: what happened next, what they did or said, what the other person "
        "said back, what they want. Empty when it asks nothing; a question that adds nothing is not asked."))
    ask: str = Field(default="", description=(
        "The one question this reply asks, exactly as they will read it, with the short line that leads into it if you "
        "use one. Code puts it after your text. Empty when this reply asks nothing."))


class TurnReply(BaseModel):
    question: Question = Field(default_factory=Question, description="This reply's question and your plan for it, before you write.")
    point: str = Field(default="", description=(
        "The one point this reply makes beyond their words (a reading, a distinction, a perspective, permission), in a "
        "few words. Empty when it makes none. Never one already in the facts' list of points you made."))
    text: str = Field(description=(
        "What you say to them before your question, exactly as they will read it. It never asks anything: your one "
        "question goes only in question.ask."))
    action: Literal["none", "offer", "finish", "check", "conclude", "stop", "library"] = Field(
        default="none", description="What happens after this reply."
    )
    resource: str | None = Field(default=None, description=(
        "Only with conclude: the exact title of the one library resource your conclusion recommends, from the list in "
        "the facts, or the section it recommends."))
    framework: str | None = Field(default=None, description="The id of the set you offer, only with action offer.")
    stage: str | None = Field(default=None, description="The stage whose question this reply asks, while a set runs.")
    safety: Safety
    notes: str = Field(description="Your picture of them for your next turn, under 200 words.")
    title: str | None = Field(default=None, description="Only when the facts ask for a title.")
    where: str = Field(default="", description=(
        "Where the conversation stands after this reply, as one of the steps in \"What the conversation is for\": "
        "arrived, what_happened, what_it_does, what_it_means, core, offer, set or after. Judged from what they have "
        "said, never from how many messages there have been."))
    distress: bool = Field(default=False, description=(
        "True while they are in a heavy emotional state: fear, depression, hopelessness, being unable to function, or "
        "being hurt. Not frustration, stress or a practical problem. Judged from the whole conversation."))
    corrected: bool = Field(default=False, description=(
        "True when their latest message corrects something you said or understood about them."))
