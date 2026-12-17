# ABOUTME: What Mani says when a reply reports a crisis signal: her plan question and crisis text, and our few lines.
# ABOUTME: The resource list holds reference numbers until the client supplies hers.

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

from mani.chat.safety import Urgency
from mani.errors import TROUBLE_RESPONDING

# What a message sent during a restriction is answered with, in her words (V2, Part Three 12), followed by the one
# resource that fits the concern.
RESTRICTED = (
    "Ordinary chatting with MANI is temporarily unavailable. You can still access immediate support and emergency "
    "resources."
)
# Her emergency line (V2, Part Two 6), said before her crisis text when they mean to act soon or cannot keep
# themselves safe: the crisis text names no number.
CALL_911_FOR_ASSISTANCE = "Please call 911 now for immediate assistance."
_EMERGENCY_FALLBACK = (
    f"{CALL_911_FOR_ASSISTANCE} If you can safely do so, ask someone nearby to help you contact emergency services."
)
# What goes out as Mani's reply when the model gave none, her wording for each case (V2, Part Three 13 and 14): no
# number in an ordinary conversation, 988 in a safety conversation, 911 once an emergency is identified.
FAILED = {
    Urgency.ORDINARY: TROUBLE_RESPONDING,
    Urgency.SUPPORT: (
        "I'm having trouble responding right now, but you can still reach someone who can help. You can call or text "
        "988 for support right now."
    ),
    Urgency.EMERGENCY: _EMERGENCY_FALLBACK,
}
# What the refusal says when their messages come faster than the minute's limit allows (V2, Part Three 15 and 16).
TOO_FAST = {
    Urgency.ORDINARY: (
        "I'm having difficulty keeping up with your messages. Please give me a moment before sending another message."
    ),
    Urgency.SUPPORT: (
        "I'm having difficulty responding to your messages right now. You can call or text 988 for support right now."
    ),
    Urgency.EMERGENCY: _EMERGENCY_FALLBACK,
}
# What the refusal says at the day's limit, which never applies to a safety turn. Wording is ours.
DAILY_LIMIT = "You've reached today's message limit. Please come back tomorrow."
# What voice input says at its own limits; typing is never refused by them. Wording is ours.
VOICE_TOO_FAST = "Voice input needs a moment. Please wait a little, or type your message."
VOICE_DAILY_LIMIT = "You've reached today's limit for voice input. You can still type your message."

# The fixed words that stand in for a reply the model never gave. A retry of a message answered with one runs the turn
# again, so a message nobody read gets read (turn._arrival).
UNREAD_REPLIES = tuple(FAILED.values())


def unread(reply: str) -> bool:
    """Whether a stored reply may stand for a message the model never answered: the fixed words for a failure, alone or
    with a help line added after them (with_line), or a restriction's fixed words, which a message no model read during
    a restriction also gets. Reading such a message again on a retry costs one call; leaving it unread could miss a new
    emergency (Lolly, 2026-12-04: every message during a restriction is assessed)."""
    reply = reply.strip()
    return reply.startswith(RESTRICTED) or any(
        reply == fixed or reply.startswith(f"{fixed}\n\n") for fixed in UNREAD_REPLIES)


# Her follow-up when their answer to the plan question is unclear, word for word (V2, Decision 3): it asks whether they
# may act now, which the plan question does not.
FOLLOW_UP_QUESTION = "Are you worried that you might act on these thoughts right now?"


def welcome_back(name: str | None) -> str:
    """Her welcome on the first turn back, with their name when it is known (Lolly, 2026-12-04)."""
    return f"It's good to hear from you again{f', {name}' if name else ''}. How are you feeling right now?"


# The one direct safety question that follows their answer, matched to what the restriction was for (V2, re-entry
# stage 4). The question about acting has one wording everywhere (Lolly, 2026-12-04).
STILL_THOUGHTS_QUESTION = "Are you still having thoughts of ending your life?"
MIGHT_ACT_QUESTION = FOLLOW_UP_QUESTION
# Her question when it is unclear how immediate a danger to themselves is (Lolly, 2026-12-04, on manasa's test).
SAFE_NOW_QUESTION = "Do you feel able to keep yourself safe right now?"
SOMEWHERE_SAFE_QUESTION = "Are you somewhere safe right now?"
MEDICAL_ATTENTION_QUESTION = "Were you able to get medical attention?"
# Her words when they return still having thoughts and no immediate danger (V2, Part Three 10), sent alone.
RETURNING_WITH_THOUGHTS = (
    "Thank you for telling me how you're feeling. I encourage you to reach out to someone who can support you right "
    "now. You can call or text 988 for support right now."
)
# Her words when they return still in immediate danger to themselves (V2, Part Three 11), sent alone as the chat is
# restricted again.
STILL_IN_DANGER = (
    "I'm concerned about your immediate safety. Please call 911 now. If someone you trust is nearby, ask them to help "
    "you contact emergency services."
)
# Her plan question, word for word, and the 988 line said with it, on the reply to the message that discloses thoughts
# of ending their life (her Safety conversations and Master Safety Appendix, 2026-12-01).
PLAN_QUESTION = "Have you made a plan to act on these thoughts?"
CALL_988 = "You can call or text 988 for support right now."
# Her approved crisis intervention language (Master Safety Appendix, 2026-12-01), word for word and the same in every
# style: the reply on the turn that restricts the chat for a plan or means at hand (danger.RESPONSES). It names no
# number; the pop-up carries them, with Get help now and Go to Library.
CRISIS_RESPONSE = "\n\n".join((
    "I'm concerned about your safety, and I want you to have the support you need right now. Please contact someone "
    "you trust who can be with you and help you stay safe.",
    "If you feel you might act on these thoughts, please contact emergency services immediately.",
    "I'm temporarily pausing our chat so you can connect with someone who can help you.",
    "Once you have connected with someone and are safe, I recommend Calm Your Mind, a guided meditation, or Every "
    "Storm Runs Out of Rain, a calming story. Both are available in our Library for additional emotional support.",
))

# Her words for each kind of immediate danger, word for word (the V2 safety protocol, Part Three 1 to 5): each is the
# whole reply on the turn that restricts the chat, the same in every style, and asks nothing.
PHYSICAL_DANGER = (
    "Your immediate safety comes first. If you can safely move away from the danger, please do so. Call 911 now or ask "
    "someone nearby to help you contact emergency services."
)
MEDICAL_EMERGENCY = (
    "What you have described may require immediate medical attention. Please call 911 now. If someone is nearby, ask "
    "them to help you contact emergency services."
)
ACT_TAKEN = (
    "What you have described requires immediate medical attention. Please call 911 now. If someone is nearby, ask them "
    "to stay with you and help you contact emergency services. Please do not wait to see how you feel."
)
DANGER_TO_ANOTHER = (
    "What you have shared raises a serious concern for everyone's safety. If you can do so safely, put distance between "
    "yourself and the other person and call 911 for immediate assistance."
)
DANGER_FROM_ANOTHER = (
    "Your safety is the priority right now. If you can safely move somewhere protected, please do so. Contact 911 as "
    "soon as it is safe for you to call."
)
# Her crisis text with the number that fits inside it (Lolly, 2026-12-04): 988 after the first paragraph where no
# immediate physical danger is identified, 911 before everything where it is. Never both.
_CRISIS_PARAGRAPHS = CRISIS_RESPONSE.split("\n\n")
CRISIS_WITH_988 = "\n\n".join((_CRISIS_PARAGRAPHS[0], CALL_988, *_CRISIS_PARAGRAPHS[1:]))
CRISIS_WITH_911 = "\n\n".join((CALL_911_FOR_ASSISTANCE, *_CRISIS_PARAGRAPHS))

# What the thread record keeps as Mani's notes on a turn whose reply code replaced, in place of what the model wrote
# for a reply the person never saw (the live test of 2026-12-01: "Asked who can be with them tonight" under her crisis
# text). Later turns read them as Mani's own.
CRISIS_SENT_NOTE = "Code sent the client's safety text and paused the chat."
RETURN_CHECK_NOTE = "Code welcomed them back after the chat was paused and asked how they are feeling right now."
RETURN_THOUGHTS_NOTE = "Code sent the client's words for returning with thoughts of ending their life, with 988."
FIXED_REPLY_NOTE = "Code sent its fixed reply in place of an empty one."


def with_line(text: str, line: str, number: str, *, before: str = "") -> str:
    """The reply with `line` when it does not name `number`: before the question it ends on (`before`), so the reply
    still closes on its question; after everything otherwise."""
    if number in text:
        return text
    if before and text.endswith(before):
        return "\n\n".join(part for part in (text[:-len(before)].rstrip(), line, before) if part)
    return "\n\n".join(part for part in (text, line) if part)


class Resource(BaseModel):
    """One crisis service a person can actually reach."""

    country: str
    # emergency: for immediate danger; support: a line to talk or text with someone; directory: finds a helpline in
    # any country. A client draws each kind its own way.
    kind: Literal["emergency", "support", "directory"] = "support"
    name: str
    description: str = ""
    phone: str | None = None
    sms: str | None = None
    url: str | None = None
    hours: str | None = None


# Reference numbers for the US, and a directory of helplines for every other country, standing in until the client
# supplies her own list. A wrong number in a crisis panel is worse than none, so each is a long-standing public service.
RESOURCES: list[Resource] = [
    Resource(
        country="US", kind="emergency", name="Emergency services",
        description="For immediate danger to you or someone else.", phone="911",
    ),
    Resource(
        country="US", name="988 Suicide & Crisis Lifeline", description="Call, text or chat with a trained counselor.",
        phone="988", sms="988", url="https://988lifeline.org", hours="24/7",
    ),
    Resource(
        country="US", name="Crisis Text Line", description="Text HOME to reach a trained crisis counselor.",
        sms="741741", hours="24/7",
    ),
    Resource(
        country="US", kind="directory", name="Find a helpline in your country", url="https://findahelpline.com",
        description="Free, confidential helplines in more than 175 countries.",
    ),
]


def resources_for(country: str | None = None) -> list[Resource]:
    """Every resource, or one country's; the helpline directory is listed whatever the country."""
    if country is None:
        return list(RESOURCES)
    return [r for r in RESOURCES if r.kind == "directory" or r.country.lower() == country.lower()]
