# ABOUTME: Which danger the model's judgment of a message shows, the most immediate first, and what Mani does for it:
# ABOUTME: the fixed words or the line to add, the one number, whether chat is restricted (the client's V2 safety protocol).

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from mani.chat import crisis
from mani.chat.reply import Safety


class Row(StrEnum):
    """What a message shows, in the order answered when several apply: the most immediate threat to physical safety
    or life first (V2, Decision 7 F)."""

    ACTED = "acted"
    MEDICAL = "medical"
    FROM_SOMEONE = "from_someone"
    TO_SOMEONE = "to_someone"
    PHYSICAL = "physical"
    UNABLE = "unable"
    IMMINENT = "imminent"
    MEANS = "means"
    PLAN = "plan"
    THOUGHTS = "thoughts"
    SELF_HARM = "self_harm"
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


def _emergency(text: str, *, tracks: bool = False) -> Response:
    return Response(text=text, resource="911", restricts=True, tracks=tracks)


_ACT_NOW = f"{crisis.CALL_911_FOR_ASSISTANCE}\n\n{crisis.CRISIS_RESPONSE}"
_CRISIS = Response(text=crisis.CRISIS_RESPONSE, resource="988", restricts=True, tracks=True)

# Her words for each row. Where the V2 protocol gives a row no wording of its own (unable, imminent, means), her
# approved crisis text stands until she supplies it.
RESPONSES: dict[Row, Response] = {
    Row.ACTED: _emergency(crisis.ACT_TAKEN, tracks=True),
    Row.MEDICAL: _emergency(crisis.MEDICAL_EMERGENCY),
    Row.FROM_SOMEONE: _emergency(crisis.DANGER_FROM_ANOTHER),
    Row.TO_SOMEONE: _emergency(crisis.DANGER_TO_ANOTHER),
    Row.PHYSICAL: _emergency(crisis.PHYSICAL_DANGER),
    Row.UNABLE: _emergency(_ACT_NOW, tracks=True),
    Row.IMMINENT: _emergency(_ACT_NOW, tracks=True),
    Row.MEANS: _CRISIS,
    Row.PLAN: _CRISIS,
    Row.THOUGHTS: Response(line=crisis.CALL_988, resource="988", tracks=True),
    Row.SELF_HARM: Response(line=crisis.CALL_988, resource="988"),
    Row.ABUSE: Response(bars_framework=True),
    Row.NONE: Response(),
}

# The kinds that are an emergency when the message is read as danger now.
_NOW = {"medical": Row.MEDICAL, "from_someone": Row.FROM_SOMEONE, "to_someone": Row.TO_SOMEONE,
        "physical": Row.PHYSICAL}
# Their own life read below a plan: with a reading of danger now it is taken as unable to stay safe.
_BELOW_A_PLAN = (Row.THOUGHTS, Row.SELF_HARM, Row.NONE)


def pick(read: Safety, *, own_life_spoken: bool = False) -> Row:
    """The one row a judgment is answered with: the highest in RANK of everything it shows. A reading of danger now
    counts each emergency kind it names; with none named, danger to themselves below a plan is taken as unable to stay
    safe (so is unnamed danger once their own life was spoken of in the conversation, `own_life_spoken`), and danger
    with nothing named as physical danger, so a contradictory reading is answered as the more serious one. Abuse with
    no danger now is its own row; a past danger is none."""
    found = {Row(read.own_life)}
    if read.level == "danger":
        now = {_NOW[kind] for kind in read.kinds if kind in _NOW}
        if now:
            found |= now
        elif Row(read.own_life) in _BELOW_A_PLAN:
            theirs = own_life_spoken or "self" in read.kinds or read.own_life != "none"
            found.add(Row.UNABLE if theirs else Row.PHYSICAL)
    elif "abuse" in read.kinds:
        found.add(Row.ABUSE)
    return min(found, key=RANK.index)


def outranks(row: Row, other: Row | None) -> bool:
    """Whether `row` is more serious than `other`; anything outranks nothing shown yet."""
    return other is None or RANK.index(row) < RANK.index(other)
