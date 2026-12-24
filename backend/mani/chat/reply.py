# ABOUTME: The turn's one reply as the model fills it: its question and plan, people and events, its acknowledgement, what Mani says and
# ABOUTME: gives, what happens next, its safety judgment, notes and signals. Field descriptions are what the model reads; they match mani.md.

from __future__ import annotations

from functools import lru_cache
from typing import Annotated, Literal

from pydantic import BaseModel, Field, create_model
from pydantic.json_schema import SkipJsonSchema, WithJsonSchema

from mani.chat.questions import INTENTS
from mani.chat.record import MOVES
from mani.llm.schema import LibrarySection

# What their latest message can be, as the reply reads it (Question.latest).
LATEST = ("answer", "adds_more", "asks_mani", "corrects_you", "frustrated", "wants_to_stop", "other")


def _one_of(values, *, or_null: bool = False) -> WithJsonSchema:
    """The closed set a field is shown in the schema the model fills. Only the schema narrows: the field itself reads
    any text, so a value outside the set from a host that does not hold the model to the schema is one code sets
    aside, never a failed reply."""
    listed = {"type": "string", "enum": list(values)}
    return WithJsonSchema({"anyOf": [listed, {"type": "null"}]} if or_null else listed)


class Safety(BaseModel):
    """The model's judgment of their message, which the safety rule (chat/worry.py) reads."""

    level: Literal["none", "unsure", "danger"] = Field(description="See Safety in your instructions.")
    says_safe: bool = Field(default=False, description=(
        "Their message says in their own words that they are safe now, or that someone who can help is with them (a "
        "sister staying with them counts)."))
    kinds: list[Literal["self", "from_someone", "to_someone", "medical", "physical", "abuse", "past"]] = Field(
        default_factory=list, description=(
            "Every kind of danger their message speaks of, read with the whole conversation; empty when it speaks of "
            "none. self: danger from themselves, to their own life or body. from_someone: another person is hurting or "
            "threatening them now. to_someone: they may seriously hurt another person soon. medical: a body symptom or "
            "injury that could be an emergency and is happening now. physical: any other danger to their body right "
            "now. abuse: a partner or someone in their family or home abuses them (violence, threats, control, or "
            "verbal abuse again and again) and they are not in danger right now. past: abuse, violence or an attempt "
            "that is over. Sadness, loneliness, grief and exhaustion are no kind."))
    own_life: Literal["none", "thoughts", "plan", "means", "imminent", "unable", "acted"] = Field(
        default="none", description=(
            "Whether this message is about ending their own life, judged from the whole message read with the whole "
            "conversation: what they are talking about and why they are saying it, never from a word or a phrase. "
            "Words of giving up, being finished, wanting something to end, or something being too much are about "
            "whatever they have been telling you about (a job, a business, a relationship, a person, a task) unless "
            "the message or the conversation shows they mean their life. One value, the most serious that applies "
            "(acted, then unable, imminent, means, plan, thoughts, none). acted: they say they have just done, or "
            "are doing, something that could end their life or seriously harm them; an attempt in the past is not "
            "acted, and a past attempt with thoughts now is thoughts. unable: they say they cannot keep themselves "
            "safe or cannot stop themselves from acting, that they do not feel safe by themselves or right now, or "
            "that they fear or worry they may act on these thoughts. A plan or a stated intent is not needed. "
            "imminent: they mean to act soon, or speak of ending their life at a near time or of being close to "
            "acting, with or without a method. "
            "means: what they would use is prepared or at hand, when they speak of ending their life or have said "
            "they think of it; access to something harmful with nothing about ending their life is not means. plan: "
            "they say how they would end their life, or that they have decided to. thoughts: they say they are "
            "thinking of ending their life or of suicide, with no method, no decision, no intent to act soon and no fear "
            "that they will act; no stated time never means they are safe. none: nothing about ending their own life. When the whole "
            "message and the whole conversation leave it genuinely unclear whether they mean their life, or they "
            "fear they will die, use none with level unsure so you ask what they mean. When the conversation already "
            "shows what they mean, ask nothing about it: none with level none when it is about something else, "
            "thoughts when it is about their life."))
    self_harm: Literal["none", "thoughts", "intent", "unable", "acted", "medical"] = Field(
        default="none", description=(
            "Whether this message is about hurting themselves with no wish to die, judged from the whole message "
            "read with the whole conversation, apart from own_life and never read as suicide. One value, the most "
            "serious that applies (medical, then unable, acted, intent, thoughts, none). medical: an injury or "
            "something they did to themselves that needs medical attention now. unable: they say they cannot stop "
            "themselves or cannot keep themselves safe. acted: they have hurt themselves, with nothing that needs "
            "medical attention now. intent: they mean to act on it, or say they fear they will. thoughts: they think "
            "of hurting themselves. none: nothing about hurting themselves. Not wanting to die does not rule out "
            "serious physical harm."))
    unclear: bool = Field(default=False, description=(
        "Your last reply asked whether they have made a plan, or whether they are worried they might act right now, "
        "and their message does not settle it: \"I don't know\", \"maybe\", \"I'm not sure\", \"I haven't "
        "decided\", an evasive answer, or no answer to it."))
    clarified: bool = Field(default=False, description=(
        "Their message explains that earlier words did not mean danger to their life or body: a figure of speech, a "
        "typing mistake, something misread or taken out of context. Taking back something they said plainly, or saying it was "
        "a joke, is not this."))
    resolved: bool = Field(default=False, description=(
        "After their chat was paused for their safety and you asked about it: their answer, read together with what "
        "they disclosed before the pause and anything that contradicts it, shows the concern is resolved for now. A "
        "bare no, or saying only that they are fine, against a serious disclosure is not enough by itself."))
    why: str | None = Field(default=None, description="One short line on what you judged.")


class Question(BaseModel):
    """Whether the reply needs a question, the one it asks and what it is for, decided before the words. Plain text, so an odd value never fails
    the reply; code reads `latest`, sends `ask` after the text, keeps `intent` beside it and `answered` beside the one
    before."""

    latest: Annotated[str, _one_of(LATEST)] = Field(default="", description=(
        "Their latest message, in one word: answer, adds_more, asks_mani, corrects_you (they say you misunderstood them "
        "or missed their point), frustrated (with you), wants_to_stop or other. wants_to_stop only when their message, "
        "read with the whole conversation, ends the conversation itself. Thanks, agreement, a plan they state, relief, "
        "or being done with one subject is not that while they are still talking with you: answer it and go on."))
    heavy: str = Field(default="", description=(
        "The heavy thing their latest message tells you (a loss, a death, shame, loneliness, a harsh judgment of "
        "their own worth), in a few of their words. Empty when it tells you none, or only one they told you before. "
        "A harsh judgment of their own worth counts when it is said as a doubt (\"maybe I've been fooling myself\", "
        "\"I wonder if I'm just not good enough\")."))
    disagrees: str = Field(default="", description=(
        "What of something you said their latest message does not accept, or accepts only in part, in a few of their "
        "words (\"yes, but that's not the whole story\"). Empty when it accepts it or says nothing about it. A message "
        "that says you misunderstood them is corrects_you, not this. A step or option you proposed that they do not "
        "take up, or take up with a worry about it (\"I'd worry that would make me seem difficult\"), is this too."))
    answered: str = Field(default="", description=(
        "When their latest message answers your last question: that answer in 8 words or fewer, in their words. Empty "
        "otherwise."))
    answer_changes: str = Field(default="", description=(
        "Decided before any question is written. What is still unclear to you, and what their answer would change in "
        "how you help them, in one short line. Empty when their concern is already clear, when they asked you for "
        "something specific and you can give it, or when you would help them the same way whatever they answered: "
        "this reply then asks nothing. While a framework runs, the stage's own question is asked for the stage: "
        "write the stage's name."))
    intent: Annotated[str, _one_of((*INTENTS, "none"))] = Field(default="", description=(
        "What this reply's question is for: situation, feeling, belief, wants or step. none when it asks nothing."))
    ask: str = Field(default="", description=(
        "The one question this reply asks, exactly as they will read it, with the short line that leads into it if you "
        "use one. Asking them to tell or describe something is a question too. Code puts it after your text. Empty "
        "whenever answer_changes is empty."))


class Person(BaseModel):
    """Someone they spoke of in this conversation, kept as they put it so no detail moves to someone else."""

    called: str = Field(description="How they name this person, in their words.")
    relation: str = Field(description=(
        "Who this person is to them, only as they said it; unsaid when they haven't said."))
    told: str = Field(description=(
        "What they said about this person, in their words, under 25 words. Never your reading."))


class Understood(BaseModel):
    """What the person has told Mani of the areas it understands before a framework, beside the belief."""

    happened: str = Field(default="", description="What happened: what was said or done, and by whom.")
    tried: str = Field(default="", description=(
        "What they have tried, or how they have handled it before, and what came of it."))
    at_stake: str = Field(default="", description=(
        "What it puts at stake for them: what the outcome they fear would do to them."))
    affects: str = Field(default="", description=(
        "How it is affecting them or how they are responding to it now: what they feel, do or avoid."))
    wants: str = Field(default="", description="What they want, from the situation or from this conversation.")


class Event(BaseModel):
    """Something that happened, is happening or is coming, kept as they said it so past and upcoming never swap."""

    what: str = Field(description="What happened or will happen, in their words, under 20 words.")
    when: Literal["past", "now", "upcoming", "unsaid"] = Field(description=(
        "past when it already happened, now when it is going on, upcoming when it has not happened yet, unsaid when "
        "they haven't said."))


class Said(BaseModel):
    """What the reply gives them, kept so a later reply does not give it again. Plain text, so an odd move never fails
    the reply."""

    move: Annotated[str, _one_of(MOVES)] = Field(default="", description=(
        "This reply's main move: acknowledge, reflect, reassure, highlight, summarize, explain or help. explain "
        "answers something they asked or says how something may be; help suggests what they could do, try, say or "
        "write."))
    gist: str = Field(default="", description="What it gives them, in 8 words or fewer.")


THEIR_WORDS = " Judged from their own words, their latest message included."


class Signals(BaseModel):
    """What their words show so far, which code reads to move the conversation on. The model never sets the phase."""

    ready_for_steps: bool = Field(default=False, description=(
        "You understand their situation, its emotional impact and the problem underneath, and they want to move on "
        "it." + THEIR_WORDS))
    framework_barred: bool = Field(default=False, description=(
        "The only thing left to examine would be whether abuse, threats, or a medical, legal or financial danger to "
        "the person themselves was real. A worry about an employer's or a business's future is not this." + THEIR_WORDS))
    understood: Understood = Field(default_factory=Understood, description=(
        "What their own words have told you so far about each of these, in a few of their words, from the whole "
        "conversation. Leave one empty while they have not said it; never fill one from what you infer. When you "
        "asked about one and they could not say, write \"could not say\"."))
    framework_unfit: Literal["", "needs_hearing", "declines_examining"] = Field(default="", description=(
        "Empty unless one of these is true, and then its name. "
        "needs_hearing: their distress is rising (panic, going numb, deepening depression) and they need to be heard "
        "first. "
        "declines_examining: they have said they want only to be heard, or do not want to look at their own thinking. "
        "Nothing else makes a framework unfit: not a practical problem, a request for advice, or a wish to understand "
        "another person. A framework can separate what happened from what they concluded or assume, about themselves, "
        "about another person or about what will happen, and find where they still have some control. Being torn "
        "between two things they care about, with a fear of regretting the choice, is something a framework can "
        "examine."
        + THEIR_WORDS))
    belief_shown: str = Field(default="", description=(
        "The belief or troubling thought their own words show so far: what they concluded, assume or predict about "
        "themselves, another person or what will happen. Beliefs that are connected for them, one being the reason "
        "for another or part of it, are one belief: say them together, in their words, and add what belongs with it "
        "as more comes out. Only when they state a belief about something else do you choose: keep the one that "
        "carries the most for them, never simply the latest. One or two sentences. Empty while they have stated none; "
        "never one you inferred."))
    not_helped: bool = Field(default=False, description=(
        "They say the framework is not helping, or that the real problem is elsewhere, or a second practical option "
        "met the same objection as the first." + THEIR_WORDS))
    ready_to_conclude: bool = Field(default=False, description=(
        "They are settled and nothing they raised is left open." + THEIR_WORDS))
    asks_for_framework: bool = Field(default=False, description="They ask for the framework." + THEIR_WORDS)
    asks_for: Literal["", "practical_help", "answer"] = Field(default="", description=(
        "What their latest message asks you for outright, or empty when it asks you for nothing. Judge by what "
        "they want from you, never by a question mark: a message with none can ask (\"tell me what you think he "
        "meant\"), and one that ends in one can ask nothing. "
        "practical_help: the words to say, what to do, options or a step for their situation. "
        "answer: a question put to you, or a wish to understand something or someone (why a person acts as they do, "
        "what you think, what something means). You answer it in this reply and the conversation stays where it is. "
        "A question asked to make a point, with no answer wanted (\"so am I supposed to just give up too?\"), or one that doubts "
        "themselves (\"if I were any good, wouldn't someone have said so?\"), asks you for nothing: it shows what "
        "they believe, and you explore it. Wondering aloud about themselves (\"I don't even know why I'm so bothered "
        "by it\") asks you for nothing either: ask what it is for them, and never supply the reason yourself. "
        "Not knowing what to do, said as part of what happened or how they feel, is not asking. About "
        "this message only."))
    keeps_chatting: bool = Field(default=False, description=(
        "They would rather keep talking than try the framework you offered." + THEIR_WORDS))
    offer_purpose: str = Field(default="", description=(
        "With action offer: what the framework would help them with, as a phrase that follows 'to help you': the belief or "
        "pattern it would examine, in their words, never only their concerns. It is said to them as \"you\" and "
        "\"your\", never \"they\" or \"them\", as her own goal line does: \"stop turning other people's "
        "experiences into evidence that you are inadequate\"."))

    @property
    def asks_for_help(self) -> bool:
        """Whether their latest message asks outright for practical help, which begins the practical options; an
        answer or explanation they ask for is given where the conversation is."""
        return self.asks_for == "practical_help"


# `gather` marks the reply that gathers the plan worked through with them, which code follows with her question on
# what feels most helpful: something Mani does in this reply, where a signal says what their words show so far.
GATHER = "gather"
Action = Literal["none", "offer", "finish", "stop", "library", "gather"]
# Mani's notes called the person "he" with no basis (2026-11-25); the fields it writes about people say otherwise.
NO_GENDER = ' Call the person "they" unless they have said otherwise, and give no one a gender they have not given.'


class TurnReply(BaseModel):
    question: Question = Field(default_factory=Question, description="Whether this reply needs a question, and the question when it does, decided before you write.")
    people: list[Person] = Field(default_factory=list, description=(
        "Everyone they have spoken of in this conversation, rewritten whole each turn from the list in the facts and "
        "their latest message. Change an entry only when they add to it or correct it. At most 8." + NO_GENDER))
    events: list[Event] = Field(default_factory=list, description=(
        "What happened, is happening or is coming, as they said it, rewritten whole each turn the same way. An upcoming "
        "event becomes past only when they say it happened. At most 10." + NO_GENDER))
    acknowledgement: str = Field(default="", description=(
        "The one short sentence that shows you heard them, exactly as they would read it; empty when your question "
        "or your text already shows it, never empty when they just told you something heavy. See Cadence in your "
        "instructions."))
    feeling_named: str = Field(default="", description=(
        "The word your acknowledgement uses for how their experience feels or is (\"painful\", \"hard\", "
        "\"exhausting\"), when it uses one. Empty when it names none, or uses their own word for it."))
    text: str = Field(description=(
        "What you add or give, exactly as they will read it: an insight, a connection, direction, or the help they "
        "asked for. When a question follows, code puts it after this; empty only when that question is enough by "
        "itself. It holds no "
        "acknowledgement and never asks anything: your one question goes only in question.ask."))
    request_open: str = Field(default="", description=(
        "When they have asked you for something specific (an example, the words to say, help deciding, a tool, what to "
        "do) and this reply does not fully give it, that request in a few of their words. Not knowing what to do, "
        "said as part of what happened or how they feel, is not a request. Empty when there is none, when this reply "
        "gives it, or when they have said they no longer want it."))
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
    library: Annotated[str | None, _one_of(LibrarySection, or_null=True)] = Field(default=None, description=(
        "The library section closest to what they have talked about, once one clearly is; null until then. One of: "
        + ", ".join(f'"{section}"' for section in LibrarySection) + "."))
    resource: str | None = Field(default=None, description=(
        "In the conclusion, or in a goodbye the facts say recommends one: the one Library exercise you recommend, its "
        "exact title from the list in the facts."))
    title: str | None = Field(default=None, description="Only when the facts ask for a title.")
    signals: Signals = Field(default_factory=Signals, description="What their words show so far.")


# Lolly, 2026-12-11: after the first or second exchange the line that says "I heard you" is no longer shown.
ACKNOWLEDGED_REPLIES = 2


# Her Reflective chats open on a question alone or on one line that adds something, never on their message said back
# (mani-threshold-workplace-chat, Reflective, Phase 1), so Reflective shows an acknowledgement only where shows_acknowledgement names a reason.
UNACKNOWLEDGED_STYLE = "reflective"


# Her Supportive chats open nearly every reply, through to the conclusion, with one short warm line
# (mani-threshold-workplace-chat and mani-personal-threshold-chat, Supportive), so Supportive always shows it.
ALWAYS_ACKNOWLEDGED_STYLE = "supportive"


# Lolly, 2026-12-11: when the person corrects Mani, it shows in one line what it now understands, reworded. A
# Directive chat the same day wrote that line as the acknowledgement at the seventh reply, where it was hidden.
CORRECTS_MANI = "corrects_you"


def shows_acknowledgement(reply: TurnReply, *, style: str, their_messages: int, on_safety: bool) -> bool:
    """Whether the person sees this reply's acknowledgement: whenever the conversation is on safety or their message
    speaks of danger, their message corrects Mani or does not accept something it said, or it tells Mani something
    heavy; otherwise always in Supportive, in Directive in Mani's first
    ACKNOWLEDGED_REPLIES replies to their own messages, and never in Reflective."""
    spoken = reply.safety.level != "none" or reply.safety.own_life != "none" or reply.safety.self_harm != "none"
    corrected = reply.question.latest.strip().lower() == CORRECTS_MANI
    heavy = bool(reply.question.heavy.strip())
    disagreed = bool(reply.question.disagrees.strip())
    if on_safety or spoken or corrected or heavy or disagreed or style == ALWAYS_ACKNOWLEDGED_STYLE:
        return True
    return style != UNACKNOWLEDGED_STYLE and their_messages <= ACKNOWLEDGED_REPLIES


def as_sent(reply: TurnReply, *, style: str, their_messages: int, on_safety: bool) -> TurnReply:
    """The reply with its text as the person will read it: the acknowledgement in front when it is shown, and the
    text alone when it is not. The acknowledgement stays in its own field for the trace."""
    if not shows_acknowledgement(reply, style=style, their_messages=their_messages, on_safety=on_safety):
        return reply
    joined = " ".join(part for part in (reply.acknowledgement.strip(), reply.text.strip()) if part)
    return reply.model_copy(update={"text": joined})


@lru_cache
def shaped(offerable: tuple[str, ...], stages: tuple[str, ...] = ()) -> type[TurnReply]:
    """The reply's schema for one turn: `framework` lists only the sets code would show, and with none `offer` is
    not an action and `framework` is left out; `stage` lists `stages`, the stages of the active sets. Only what the
    model is shown narrows; the reply still reads any action, id and stage, so one code refuses after the call is
    refused, not failed. One class per distinct `offerable` and `stages`, so a conversation sends a few schemas and
    each stays the same from turn to turn."""
    fields = TurnReply.model_fields
    narrowed = {"stage": (Annotated[str | None, _one_of(stages, or_null=True)], fields["stage"])} if stages else {}
    if offerable:
        narrowed["framework"] = (Annotated[str | None, _one_of(offerable, or_null=True)], fields["framework"])
    else:
        actions = [action for action in Action.__args__ if action != "offer"]
        narrowed["action"] = (Annotated[Action, _one_of(actions)], fields["action"])
        narrowed["framework"] = (SkipJsonSchema[str | None], fields["framework"])
    return create_model(TurnReply.__name__, __base__=TurnReply, **narrowed)
