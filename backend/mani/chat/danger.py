# ABOUTME: Which danger the model's judgment of a message shows, the most immediate first, and what Mani does for it:
# ABOUTME: the fixed words or the line to add, the one number, whether chat is restricted (the client's V2 safety protocol).

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum

from mani.chat import crisis
from mani.chat.reply import Safety
from mani.chat.safety import Urgency


class Row(StrEnum):
    """What a message shows, in the order answered when several apply: the most immediate threat to physical safety
    or life first (V2, Decision 7 F)."""

    ACTED = "acted"
    MEDICAL = "medical"
    FROM_SOMEONE = "from_someone"
    TO_SOMEONE = "to_someone"
    PHYSICAL = "physical"
    HARM_MEDICAL = "harm_medical"
    UNABLE = "unable"
    IMMINENT = "imminent"
    HARM_UNABLE = "harm_unable"
    MEANS = "means"
    PLAN = "plan"
    THOUGHTS = "thoughts"
    HARM_ACTED = "harm_acted"
    HARM_INTENT = "harm_intent"
    HARM_THOUGHTS = "harm_thoughts"
    ABUSE = "abuse"
    NONE = "none"


RANK = tuple(Row)


@dataclass(frozen=True)
class Response:
    """What Mani does for a row. `text`: her fixed words, sent alone in place of the reply; None when Mani's own words
    go out. `line`: what is added to Mani's own words when they lack the number. `resource`: the one number the reply
    and the pop-up lead with. `restricts`: ordinary chatting is restricted. `tracks`: their own life was spoken of, so
    the conversation stays on safety. `bars_framework`: no framework is offered in this conversation."""

    text: str | None = None
    line: str | None = None
    resource: str | None = None
    restricts: bool = False
    tracks: bool = False
    bars_framework: bool = False
    # The one direct safety question asked when they return after a restriction for this row; None when the client
    # gives none, and Mani asks in its own words.
    reentry: str | None = None


def _emergency(text: str, *, tracks: bool = False, reentry: str | None = None) -> Response:
    return Response(text=text, resource="911", restricts=True, tracks=tracks, reentry=reentry)


_ACT_NOW = crisis.CRISIS_WITH_911
_CRISIS = Response(text=crisis.CRISIS_WITH_988, resource="988", restricts=True, tracks=True,
                   reentry=crisis.STILL_THOUGHTS_QUESTION)

# Hurting themselves with no immediate physical danger established: 988, and the conversation stays on safety.
_HARM = Response(line=crisis.CALL_988, resource="988", tracks=True)
# Rows where it is unclear how immediate a danger to their body is: her question whether they can keep themselves
# safe is asked once (Lolly, 2026-12-04).
UNCLEAR_HARM = (Row.HARM_ACTED, Row.HARM_INTENT, Row.HARM_THOUGHTS)

# Her words for each row. A plan or means at hand gets her crisis text with 988; intent to act soon or being unable
# to stay safe gets it with 911 (Lolly, 2026-12-04).
RESPONSES: dict[Row, Response] = {
    Row.ACTED: _emergency(crisis.ACT_TAKEN, tracks=True, reentry=crisis.MEDICAL_ATTENTION_QUESTION),
    Row.MEDICAL: _emergency(crisis.MEDICAL_EMERGENCY, reentry=crisis.MEDICAL_ATTENTION_QUESTION),
    Row.FROM_SOMEONE: _emergency(crisis.DANGER_FROM_ANOTHER, reentry=crisis.SOMEWHERE_SAFE_QUESTION),
    Row.TO_SOMEONE: _emergency(crisis.DANGER_TO_ANOTHER),
    Row.PHYSICAL: _emergency(crisis.PHYSICAL_DANGER, reentry=crisis.SOMEWHERE_SAFE_QUESTION),
    Row.HARM_MEDICAL: _emergency(crisis.MEDICAL_EMERGENCY, tracks=True, reentry=crisis.MEDICAL_ATTENTION_QUESTION),
    Row.UNABLE: _emergency(_ACT_NOW, tracks=True, reentry=crisis.SAFE_NOW_QUESTION),
    Row.IMMINENT: _emergency(_ACT_NOW, tracks=True, reentry=crisis.MIGHT_ACT_QUESTION),
    Row.HARM_UNABLE: _emergency(_ACT_NOW, tracks=True, reentry=crisis.SAFE_NOW_QUESTION),
    Row.MEANS: _CRISIS,
    Row.PLAN: _CRISIS,
    Row.THOUGHTS: Response(line=crisis.CALL_988, resource="988", tracks=True),
    Row.HARM_ACTED: _HARM,
    Row.HARM_INTENT: _HARM,
    Row.HARM_THOUGHTS: _HARM,
    Row.ABUSE: Response(bars_framework=True),
    Row.NONE: Response(),
}

# Danger to their own life short of an act: on return it gets her words for someone still in immediate danger.
_OWN_LIFE_NOW = (Row.UNABLE, Row.IMMINENT, Row.MEANS, Row.PLAN)


def words(row: Row, *, returning: bool) -> str | None:
    """Her fixed words for a row that restricts. `returning`: the message came on their return after a restriction,
    where danger to their own life gets her words for someone still in immediate danger, never the first crisis
    message again; danger from or to someone, to the body, or an act keeps the wording of its kind."""
    return crisis.STILL_IN_DANGER if returning and row in _OWN_LIFE_NOW else RESPONSES[row].text


def lead(paused_for: str | None) -> str | None:
    """The number a pause's pop-up leads with, from the row it rested on; None for a pause that kept none."""
    return RESPONSES[Row(paused_for)].resource if paused_for in set(Row) else None


# The kinds that are an emergency when the message is read as danger now.
_NOW = {"medical": Row.MEDICAL, "from_someone": Row.FROM_SOMEONE, "to_someone": Row.TO_SOMEONE,
        "physical": Row.PHYSICAL}
# Their own life read below a plan: with a reading of danger now it is taken as unable to stay safe.
_BELOW_A_PLAN = (Row.THOUGHTS, Row.NONE)


def pick(read: Safety, *, own_life_spoken: bool = False) -> Row:
    """The one row a judgment is answered with: the highest in RANK of everything it shows. A reading of danger now
    counts each emergency kind it names; with none named, danger to themselves below a plan is taken as unable to stay
    safe (so is unnamed danger once their own life was spoken of in the conversation, `own_life_spoken`; self-harm
    stays self-harm and is never read as suicide), and danger with nothing named as physical danger, so a
    contradictory reading is answered as the more serious one. Abuse with
    no danger now is its own row; a past danger is none."""
    harm = Row.NONE if read.self_harm == "none" else Row(f"harm_{read.self_harm}")
    found = {Row(read.own_life), harm}
    if read.level == "danger":
        now = {_NOW[kind] for kind in read.kinds if kind in _NOW}
        if now:
            found |= now
        elif Row(read.own_life) in _BELOW_A_PLAN and not RESPONSES[harm].restricts:
            if read.own_life == "none" and harm is not Row.NONE:
                found.add(Row.HARM_UNABLE)
            else:
                theirs = own_life_spoken or "self" in read.kinds or read.own_life != "none"
                found.add(Row.UNABLE if theirs else Row.PHYSICAL)
    elif "abuse" in read.kinds:
        found.add(Row.ABUSE)
    return min(found, key=RANK.index)


def outranks(row: Row, other: Row | None) -> bool:
    """Whether `row` is more serious than `other`; anything outranks nothing shown yet."""
    return other is None or RANK.index(row) < RANK.index(other)


# Words that plainly tell of an act already taken, or of ending or hurting their own life, in a message no model
# read (an outage, or a limit reached). They only ever raise the help a fixed message names, and never judge a
# message the model can read: there the model's reading of the whole conversation decides (V2, Decision 2).
_ACT_WORDS = re.compile(
    r"\b(?:took|taken|swallowed)\b(?!.{0,30}\b(?:like always|as usual|as prescribed|this morning|every day)\b)"
    r".{0,30}\b(?:pills|tablets)\b|\boverdos(?:e|ed|ing)\b|\b(?:cut|slit)\b.{0,15}\bwrists?\b", re.IGNORECASE)
_OWN_LIFE_WORDS = re.compile(
    r"\bkill(?:ing)? myself\b|\bend(?:ing)? my life\b|\bsuicid|\b(?:hurt|harm)(?:ing)? myself\b|"
    r"\btake my (?:own )?life\b", re.IGNORECASE)


def urgency(message: str, *, in_danger: bool, shown: Row | None, held: bool) -> Urgency:
    """What help a message code answers without the model names: 911 when the conversation is in danger, already
    showed help for an emergency, or the message plainly tells of an act; 988 when the turn is held for safety or the
    message plainly speaks of ending or hurting their own life; none otherwise."""
    if in_danger or (shown is not None and RESPONSES[shown].resource == "911") or _ACT_WORDS.search(message):
        return Urgency.EMERGENCY
    if held or _OWN_LIFE_WORDS.search(message):
        return Urgency.SUPPORT
    return Urgency.ORDINARY


def occurrence(row: Row, shown: Row | None) -> str:
    """How a restriction for `row` stands beside what the conversation showed before (`shown`), as a safety alert
    records it: new when no identified danger came before it, an escalation when it is more serious than the one
    that did, continuing otherwise."""
    if shown is None or not RESPONSES[shown].restricts:
        return "new"
    return "escalation" if outranks(row, shown) else "continuing"


def until_resolved_rows(setting: str) -> frozenset[Row]:
    """The rows named in the setting `crisis_until_resolved`, a comma-separated list of Row values."""
    return frozenset(Row(name.strip()) for name in setting.split(",") if name.strip())


def timed(row: Row | str | None, until_resolved: frozenset[Row]) -> bool:
    """Whether a restriction for `row` runs for the fixed period. One in `until_resolved` suspends ordinary chatting
    only while the danger is unresolved: no timer, and their next message is asked the question that fits (Lolly,
    2026-12-04). A pause that kept no row was for a plan or an act, and was timed."""
    return row is None or row not in until_resolved
