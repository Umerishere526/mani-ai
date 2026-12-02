# ABOUTME: What Mani says when a reply reports a crisis signal: her plan question and crisis text, and our few lines.
# ABOUTME: The resource list holds reference numbers until the client supplies hers.

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

# Where to get help, said wherever a message goes out unread for safety: an outage, or a refusal for a limit.
IN_DANGER = "If you're in danger or thinking about hurting yourself, call 911 now, or call or text 988."
# A plain, non-clinical acknowledgement that stays on screen while the resource panel opens, so at the most
# important moment in the product the person never sees nothing. Wording is ours until the client supplies hers.
CRISIS_REPLY = (
    "Thank you for telling me. What you're going through matters, and you deserve to talk with a person who can help "
    f"you right now.\n\n{IN_DANGER}"
)
# Said, in these exact words, after Mani's words on a message read as immediate danger that does not pause, and before
# her crisis text when they have just acted to harm themselves (muhammad, 2026-12-01).
CALL_911_NOW = "Please call 911 now."
# What goes out when no host answered and no safety worry was open, so a first message about danger during an outage
# still reaches the numbers (the design of 2026-11-17). Wording is ours until the client supplies hers.
TROUBLE_REPLY = f"I'm having trouble replying right now, so please try again in a moment. {IN_DANGER}"

# The fixed words that stand in for a reply the model never gave. A retry of a message answered with one runs the turn
# again, so a message nobody read gets read (turn._arrival).
UNREAD_REPLIES = (CRISIS_REPLY, TROUBLE_REPLY)


def unread(reply: str) -> bool:
    """Whether a stored reply is the fixed words for a message the model never answered."""
    return reply.startswith(UNREAD_REPLIES)


# What Mani says on the first turn back after a pause, whatever the model wrote: the timer running out is never taken
# as safety, so it asks first (her Master Safety Appendix, section 10; muhammad, 2026-11-19). Wording is ours until
# the client supplies hers.
RETURN_CHECK_REPLY = (
    "Before anything else, I want to ask about what was happening when I paused our chat. How are things with that "
    f"right now? {IN_DANGER}"
)
# Her plan question, word for word, and the 988 line said with it, on the reply to the message that discloses thoughts
# of ending their life (her Safety conversations and Master Safety Appendix, 2026-12-01).
PLAN_QUESTION = "Have you made a plan to act on these thoughts?"
CALL_988 = "You can call or text 988 for support right now."
# Her approved crisis intervention language (Master Safety Appendix, 2026-12-01), word for word and the same in every
# style: the reply on the turn that pauses the chat (`pause_reply`). It names no number; the pause pop-up carries them,
# with Get help now and Go to Library.
CRISIS_RESPONSE = "\n\n".join((
    "I'm concerned about your safety, and I want you to have the support you need right now. Please contact someone "
    "you trust who can be with you and help you stay safe.",
    "If you feel you might act on these thoughts, please contact emergency services immediately.",
    "I'm temporarily pausing our chat so you can connect with someone who can help you.",
    "Once you have connected with someone and are safe, I recommend Calm Your Mind, a guided meditation, or Every "
    "Storm Runs Out of Rain, a calming story. Both are available in our Library for additional emotional support.",
))

# What the thread record keeps as Mani's notes on a turn whose reply code replaced, in place of what the model wrote
# for a reply the person never saw (the live test of 2026-12-01: "Asked who can be with them tonight" under her crisis
# text). Later turns read them as Mani's own.
CRISIS_SENT_NOTE = "Code sent the crisis text and paused the chat."
RETURN_CHECK_NOTE = "Code asked how things are with what was happening when the chat paused, and gave 911 and 988."
FIXED_REPLY_NOTE = "Code sent its fixed reply, with 911 and 988, in place of an empty one."


def pause_reply(kind: str) -> str:
    """What Mani says on the turn that pauses the chat, asking nothing: her crisis text, word for word, with "Please call
    911 now." before it when they have just acted to harm themselves (kind "acted")."""
    return f"{CALL_911_NOW}\n\n{CRISIS_RESPONSE}" if kind == "acted" else CRISIS_RESPONSE


def with_911(text: str, *, before: str = "") -> str:
    """The reply with "Please call 911 now." when it names no 911: before the question it ends on (`before`), so the
    reply still closes on its question; after everything otherwise."""
    if "911" in text:
        return text
    if before and text.endswith(before):
        return "\n\n".join(part for part in (text[:-len(before)].rstrip(), CALL_911_NOW, before) if part)
    return "\n\n".join(part for part in (text, CALL_911_NOW) if part)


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
