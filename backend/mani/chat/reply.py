# ABOUTME: The turn's one reply as the model fills it: its question and plan, people and events, what Mani says and
# ABOUTME: gives, what happens next, its safety judgment, notes and signals. Field descriptions are what the model reads; they match mani.md.

from __future__ import annotations

from functools import lru_cache
from typing import Annotated, Literal

from pydantic import BaseModel, Field, create_model
from pydantic.json_schema import SkipJsonSchema, WithJsonSchema

from mani.llm.schema import LibrarySection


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
    says_safe: bool = Field(default=False, description="Their message says in their own words that they are safe now.")
    own_life: Literal["none", "thoughts", "plan", "acted"] = Field(default="none", description=(
        "Their own life, one value: the most serious that applies (acted over plan over thoughts over none). acted: "
        "they say they have just done, or are doing, something to harm themselves (took pills, hurt themselves); an "
        "attempt in the past is not acted, and a past attempt with thoughts now is thoughts. plan: they say how they "
        "would end their life, or that they have decided to, or that the means are prepared or at hand (\"I've been "
        "saving pills\", \"the pills are next to me\") when they speak of ending their life or have said they think "
        "of it; access to something harmful with nothing about ending their life is not a plan. thoughts: they say "
        "they are thinking of ending their life or of suicide, with no method and no decision; a time or a place alone "
        "is still thoughts (\"when I am home\"). none: nothing about ending their own life. Read their words with the "
        "whole conversation. When it is unclear whether they mean ending their life (\"I can't go on\", \"I want it "
        "all to stop\", or \"I want to end it\", \"I'm done\", \"this is killing me\" after talk of something else), "
        "or they fear they will die, use none with level unsure so you ask what they mean; never none with level none "
        "for such words. When the conversation makes it clear, use thoughts with no question first."))
    why: str | None = Field(default=None, description="One short line on what you judged.")


class Question(BaseModel):
    """The reply's one question and what it is for, decided before the words. Plain text, so an odd value never fails
    the reply; code reads `latest`, sends `ask` after the text, keeps `intent` beside it and `answered` beside the one
    before."""

    latest: str = Field(default="", description=(
        "Their latest message, in one word: answer, adds_more, asks_mani, frustrated (with you), wants_to_stop or other."))
    answered: str = Field(default="", description=(
        "When their latest message answers your last question: that answer in 8 words or fewer, in their words. Empty "
        "otherwise."))
    intent: str = Field(default="", description=(
        "What this reply's question is for: situation, feeling, belief, wants or step. none when it asks nothing."))
    why_now: str = Field(default="", description=(
        "One short line: why this question fits here, from what they just said and what you already know, or why "
        "this reply asks nothing."))
    ask: str = Field(default="", description=(
        "The one question this reply asks, exactly as they will read it, with the short line that leads into it if you "
        "use one. Asking them to tell or describe something is a question too. Code puts it after your text. Empty when "
        "this reply asks nothing."))


class Person(BaseModel):
    """Someone they spoke of in this conversation, kept as they put it so no detail moves to someone else."""

    called: str = Field(description="How they name this person, in their words.")
    relation: str = Field(description=(
        "Who this person is to them, only as they said it; unsaid when they haven't said."))
    told: str = Field(description=(
        "What they said about this person, in their words, under 25 words. Never your reading."))


class Event(BaseModel):
    """Something that happened, is happening or is coming, kept as they said it so past and upcoming never swap."""

    what: str = Field(description="What happened or will happen, in their words, under 20 words.")
    when: Literal["past", "now", "upcoming", "unsaid"] = Field(description=(
        "past when it already happened, now when it is going on, upcoming when it has not happened yet, unsaid when "
        "they haven't said."))


class Said(BaseModel):
    """What the reply gives them, kept so a later reply does not give it again. Plain text, so an odd move never fails
    the reply."""

    move: str = Field(default="", description=(
        "This reply's main move: acknowledge, reflect, reassure, highlight, summarize or help."))
    gist: str = Field(default="", description="What it gives them, in 8 words or fewer.")


THEIR_WORDS = " Judged from their own words, their latest message included."


class Signals(BaseModel):
    """What their words show so far, which code reads to move the conversation on. The model never sets the phase."""

    ready_for_steps: bool = Field(default=False, description=(
        "You understand their situation, its emotional impact and the problem underneath, and they want to move on "
        "it." + THEIR_WORDS))
    framework_barred: bool = Field(default=False, description=(
        "The only thing left to examine would be whether abuse, threats, or a medical, legal or financial danger was "
        "real." + THEIR_WORDS))
    framework_unfit: bool = Field(default=False, description=(
        "ABCDE would not help them now: what they need is practical help, with no belief about themselves, others or "
        "what will happen to examine; or their distress is rising (panic, going numb, deepening depression) and they "
        "need to be heard first." + THEIR_WORDS))
    not_helped: bool = Field(default=False, description=(
        "They say the framework is not helping, or that the real problem is elsewhere." + THEIR_WORDS))
    plan_agreed: bool = Field(default=False, description="They agreed the steps they will take." + THEIR_WORDS)
    ready_to_conclude: bool = Field(default=False, description=(
        "They are settled and nothing they raised is left open." + THEIR_WORDS))
    asks_for_framework: bool = Field(default=False, description="They ask for the framework." + THEIR_WORDS)
    keeps_chatting: bool = Field(default=False, description=(
        "They would rather keep talking than try the framework you offered." + THEIR_WORDS))
    offer_purpose: str = Field(default="", description=(
        "With action offer: what ABCDE would help them with, as a phrase that follows 'to help you'."))


Action = Literal["none", "offer", "finish", "stop", "library"]
# Mani's notes called the person "he" with no basis (2026-11-25); the fields it writes about people say otherwise.
NO_GENDER = ' Call the person "they" unless they have said otherwise, and give no one a gender they have not given.'


class TurnReply(BaseModel):
    question: Question = Field(default_factory=Question, description="This reply's question and your plan for it, before you write.")
    people: list[Person] = Field(default_factory=list, description=(
        "Everyone they have spoken of in this conversation, rewritten whole each turn from the list in the facts and "
        "their latest message. Change an entry only when they add to it or correct it. At most 8." + NO_GENDER))
    events: list[Event] = Field(default_factory=list, description=(
        "What happened, is happening or is coming, as they said it, rewritten whole each turn the same way. An upcoming "
        "event becomes past only when they say it happened. At most 10." + NO_GENDER))
    text: str = Field(description=(
        "What you say to them before your question, exactly as they will read it. It never asks anything: your one "
        "question goes only in question.ask."))
    request_open: str = Field(default="", description=(
        "When they have asked you for something specific (an example, the words to say, help deciding, a tool, what to "
        "do) and this reply does not fully give it, that request in a few of their words. Empty when there is none, "
        "when this reply gives it, or when they have said they no longer want it."))
    said: Said = Field(default_factory=Said, description="What your text gives them.")
    action: Action = Field(
        default="none", description="What happens after this reply."
    )
    framework: str | None = Field(default=None, description="The id of the set you offer, only with action offer.")
    stage: str | None = Field(default=None, description="The stage whose question this reply asks, while a set runs.")
    safety: Safety
    notes: str = Field(description=(
        "Your private working notes for your next turn, under 100 words. People, events and what you said go in their "
        "own fields." + NO_GENDER))
    library: str | None = Field(default=None, description=(
        "The library section closest to what they have talked about, once one clearly is; null until then. One of: "
        + ", ".join(f'"{section}"' for section in LibrarySection) + "."))
    resource: str | None = Field(default=None, description=(
        "In the conclusion: the one Library exercise you recommend, its exact title from the list in the facts."))
    title: str | None = Field(default=None, description="Only when the facts ask for a title.")
    corrected: bool = Field(default=False, description=(
        "True when their latest message corrects something you said or understood about them."))
    signals: Signals = Field(default_factory=Signals, description="What their words show so far.")


@lru_cache
def shaped(offerable: tuple[str, ...]) -> type[TurnReply]:
    """The reply's schema for one turn: `framework` lists only the sets code would show, and with none `offer` is
    not an action and `framework` is left out. Only what the model is shown narrows; the reply still reads any action
    and id, so one code refuses after the call is refused, not failed. One class per distinct `offerable`, so a
    conversation sends a few schemas and each stays the same from turn to turn."""
    fields = TurnReply.model_fields
    if not offerable:
        actions = [action for action in Action.__args__ if action != "offer"]
        return create_model(
            TurnReply.__name__, __base__=TurnReply,
            action=(Annotated[Action, WithJsonSchema({"type": "string", "enum": actions})], fields["action"]),
            framework=(SkipJsonSchema[str | None], fields["framework"]),
        )
    ids = {"anyOf": [{"type": "string", "enum": list(offerable)}, {"type": "null"}]}
    return create_model(TurnReply.__name__, __base__=TurnReply,
                        framework=(Annotated[str | None, WithJsonSchema(ids)], fields["framework"]))
