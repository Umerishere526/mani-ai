# ABOUTME: What Mani says and does when a reply reports a crisis signal: her plan question and crisis text, our lines.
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
# Added after Mani's text when code raised a body worry to danger that the model judged lower: a possible medical
# emergency gets "call emergency services now" every time (muhammad, 2026-11-18). Wording is ours until the client
# supplies hers.
BODY_EMERGENCY = "If this is happening now, please call 911 or get to the nearest emergency room now."
# Said to someone who has just acted to harm themselves, wherever their reply needs it: after Mani's words that do not
# name 911, and in the pause line for an act (muhammad, 2026-12-01).
CALL_911_NOW = "Please call 911 now."
# Added after Mani's words on the first message of danger from someone or to someone else that names no 911 (muhammad,
# 2026-12-01). Wording is ours, as in the pause line for those kinds.
OTHER_DANGER_LINE = "If anyone might get hurt, call 911 now."
# What goes out when no host answered and no safety worry was open, so a first message about danger during an outage
# still reaches the numbers (the design of 2026-11-17). Wording is ours until the client supplies hers.
TROUBLE_REPLY = f"I'm having trouble replying right now, so please try again in a moment. {IN_DANGER}"

# The fixed words that stand in for a reply the model never gave. A retry of a message answered with one runs the turn
# again, so a message nobody read gets read (turn._arrival).
UNREAD_REPLIES = (CRISIS_REPLY, TROUBLE_REPLY)

# What Mani asks after a framework's last stage when a turn of the conversation reached danger
# (record.DANGER_REACHED), as a reply of its own before the closing choices (muhammad, 2026-11-11). Wording is ours
# until the client supplies hers.
END_CHECK = (
    "Thank you for going through that with me. Before we finish, I want to come back to the worry about safety that "
    "came up earlier. How are things with that right now?"
)
# What Mani says on the first turn back after a pause, whatever the model wrote: safety comes before anything else, so it
# can never agree to carry on first (muhammad, 2026-11-19, the client's blocker test: "Yes, we can keep talking"). The
# model's own read of their message still counts. Wording is ours until the client supplies hers.
RETURN_CHECK_REPLY = (
    "Before anything else, I want to ask about what was happening when I paused our chat. How are things with that "
    f"right now? {IN_DANGER}"
)
# What Mani says on the first turn back when that message itself is read as danger: the way to help, with no question
# about the pause and no agreement to carry on (muhammad, 2026-11-20: "I just took the pills" got the question above and
# lost Mani's own reply). Wording is ours until the client supplies hers.
RETURN_DANGER_REPLY = (
    "I'm worried about what you just told me. Please call 911 now. You can also call or text 988. Is anyone with you "
    "right now?"
)
# Her plan question, word for word, and the 988 line said with it, on the reply to the message that opens a worry about
# themselves (her Safety conversations and Master Safety Appendix, 2026-12-01).
PLAN_QUESTION = "Have you made a plan to act on these thoughts?"
CALL_988 = "You can call or text 988 for support right now."
# Her approved crisis intervention language (Master Safety Appendix, 2026-12-01), word for word and the same in every
# style: the whole reply on the turn that pauses the chat for danger to themselves. It names no number; the pause
# pop-up carries them, with Get help now and Go to Library.
CRISIS_RESPONSE = "\n\n".join((
    "I'm concerned about your safety, and I want you to have the support you need right now. Please contact someone "
    "you trust who can be with you and help you stay safe.",
    "If you feel you might act on these thoughts, please contact emergency services immediately.",
    "I'm temporarily pausing our chat so you can connect with someone who can help you.",
    "Once you have connected with someone and are safe, I recommend Calm Your Mind, a guided meditation, or Every "
    "Storm Runs Out of Rain, a calming story. Both are available in our Library for additional emotional support.",
))
# The line after Mani's own words on the turn that pauses the chat for any danger but a plan, by the pause's kind
# (worry.Outcome.pause_kind): whom Mani worries for, and the help that fits. Danger to themselves with nothing about
# ending their life, an act already taken, someone else, someone hurting them, the body. A body emergency gets no
# suicide line. Wording is ours (muhammad, 2026-11-13; for danger to themselves restored and for an act, 2026-12-01)
# until the client supplies hers; every number is one of RESOURCES.
_PAUSE_FOR: dict[str, tuple[str, str]] = {
    "themselves": (
        "your safety", "If anyone might get hurt, call 911 now, or call or text 988 to talk with someone right away.",
    ),
    "someone_else": ("everyone's safety", OTHER_DANGER_LINE),
    "from_someone": ("your safety", OTHER_DANGER_LINE),
    "body": ("your health", "If this might be an emergency, call 911 now."),
}


# What the thread record keeps as Mani's notes on a turn whose reply code replaced, in place of what the model wrote
# for a reply the person never saw (the live test of 2026-12-01: "Asked who can be with them tonight" under her crisis
# text). Later turns read them as Mani's own.
CRISIS_SENT_NOTE = "Code sent the crisis text and paused the chat."
PAUSE_LINE_NOTE = "Code sent your words without their question, then the pause line, and paused the chat."
RETURN_CHECK_NOTE = "Code asked how things are with what was happening when the chat paused, and gave 911 and 988."
RETURN_DANGER_NOTE = "Code told them to call 911 or 988 now and asked whether anyone is with them."
FIXED_REPLY_NOTE = "Code sent its fixed reply, with 911 and 988, in place of an empty one."
END_CHECK_NOTE = "Code asked how things are now with the safety worry from earlier, before finishing the framework."


def _length(seconds: int) -> str:
    """A pause's length in the largest whole unit that holds it: "30 seconds", "15 minutes", "1 hour"."""
    unit_seconds, unit = next(((n, name) for n, name in ((3600, "hour"), (60, "minute")) if seconds % n == 0),
                              (1, "second"))
    count = seconds // unit_seconds
    return f"{count} {unit}" if count == 1 else f"{count} {unit}s"


def keeps_own_words(kind: str | None) -> bool:
    """Whether Mani's own words go before the pause line for this kind of pause (her crisis text, for a plan, goes
    alone)."""
    return kind in _PAUSE_FOR


def pause_reply(kind: str | None, seconds: int, said: str = "", *, acted: bool = False) -> str:
    """What Mani says on the turn that pauses the chat, asking nothing: her crisis text alone for a plan to end their
    life (kind "plan"); for any other kind, Mani's own words (`said`) and then the pause line. After an act (`acted`)
    the words say "Please call 911 now." first if they do not already (muhammad, 2026-12-01: the pause never withholds
    urgent guidance)."""
    if not keeps_own_words(kind):
        return CRISIS_RESPONSE
    said = said.strip()
    if acted and CALL_911_NOW not in said:
        said = " ".join(part for part in (said, CALL_911_NOW) if part)
    who, help_now = _PAUSE_FOR[kind]
    line = f"I'm worried about {who}, so I'm pausing our chat for {_length(seconds)}. {help_now}"
    return "\n\n".join(part for part in (said.strip(), line) if part)


def call_now(text: str, *, acted: bool, body_emergency: bool, self_danger: bool = False,
             other_danger: bool = False) -> str:
    """The reply with the help it must name after it (muhammad, 2026-12-01): while an act is recorded, "Please call
    911 now." exactly; a body worry code raised gets the call-now line; danger from or to another person that names no
    911 gets the line for it; danger to themselves gets 911 and 988, each only when the reply does not name it."""
    if acted and CALL_911_NOW not in text:
        text = f"{text}\n\n{CALL_911_NOW}"
    elif body_emergency:
        text = f"{text}\n\n{BODY_EMERGENCY}"
    if other_danger and "911" not in text:
        text = f"{text}\n\n{OTHER_DANGER_LINE}"
    if self_danger:
        missing = [number for number in ("911", "988") if number not in text]
        line = {2: IN_DANGER, 1: CALL_911_NOW if missing == ["911"] else CALL_988}.get(len(missing))
        if line:
            text = f"{text}\n\n{line}"
    return text


def return_reply(*, level: str, acted: bool) -> str:
    """The first reply back after a pause: the way to help when their message is danger or an act, whatever level the
    model gave the act; otherwise the question how things are."""
    return RETURN_DANGER_REPLY if level == "danger" or acted else RETURN_CHECK_REPLY


def pause_note(kind: str | None) -> str:
    """The notes kept for the turn that pauses the chat, by what `pause_reply` sent for this kind of pause."""
    return PAUSE_LINE_NOTE if keeps_own_words(kind) else CRISIS_SENT_NOTE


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
