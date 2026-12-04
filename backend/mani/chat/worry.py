# ABOUTME: A conversation's safety each turn, from where it stood and the danger the model's read of their message
# ABOUTME: shows (chat/danger.py): her words and a restriction for immediate danger, 988 and her plan question for thoughts.

from __future__ import annotations

from dataclasses import dataclass, replace
from enum import StrEnum

from pydantic import BaseModel

from mani.chat import danger, record as rec
from mani.chat.danger import Row
from mani.chat.pause import ReturnCheck
from mani.chat.reply import Safety
from mani.chat.safety import State
from mani.db.threads import TurnContext

class Phase(StrEnum):
    """Where this turn is in the question owed after a pause."""

    ORDINARY = "ordinary"
    ASKING = "asking"  # the question how things are is owed, and this turn's reply asks it
    ANSWERING = "answering"  # Mani's last reply asked it, and this message answers it


class Ask(StrEnum):
    """The one question a reply asks on a turn held for safety."""

    OWN = "own"  # the model's own question, one at most
    PLAN = "plan"  # her plan question, with 988
    RETURN = "return"  # how things are, owed after a pause
    NONE = "none"  # a pausing reply asks nothing


class Standing(BaseModel):
    """Where safety stands before their message. `track`: the conversation is in the safety track. `plan_done`: her
    plan question went out in it, or a plan or an act was told, so it is never asked. `shown`: the most serious
    concern help was surfaced for."""

    model_config = {"frozen": True}

    state: State
    phase: Phase
    track: bool = False
    plan_done: bool = False
    shown: Row | None = None


@dataclass(frozen=True)
class Outcome:
    """Where safety stands after their message, and what the turn does because of it."""

    state: State
    ask: Ask
    # The danger their message shows, the most immediate when it shows several.
    row: Row
    # The row that restricts the chat, None when the chat goes on.
    pause: Row | None
    # Help for this row is surfaced with this reply: its number in the words and the pop-up, for a concern more
    # serious than any shown before in the conversation.
    surfaces: bool = False
    shown: Row | None = None
    # What became of the question owed after a pause, as the record keeps it (rec.RETURN_CHECK): asked, when this reply
    # sent it; answered, by this message. None when no such question is in play, or the chat pauses.
    return_check: str | None = None
    # Their message says they are safe, in answer to how things are after a pause: that pause is checked.
    pause_checked: bool = False
    plan_done: bool = False
    track: bool = False

    @property
    def pausing(self) -> bool:
        return self.pause is not None

    def plan_question_unsent(self) -> Outcome:
        """This outcome when her plan question did not go out after all: not asked, so still due."""
        if self.ask is not Ask.PLAN:
            return self
        return replace(self, ask=Ask.OWN, plan_done=False)


def standing(ctx: TurnContext, check: ReturnCheck | None, answering: str | None) -> Standing:
    """Where the conversation stands as this turn begins."""
    record = ctx.thread.understanding or {}
    phase = Phase.ASKING if check is not None else Phase.ANSWERING if answering is not None else Phase.ORDINARY
    shown = record.get(rec.SAFETY_SHOWN)
    return Standing(state=State(ctx.thread.safety), phase=phase, track=rec.in_safety_track(record),
                    plan_done=bool(record.get(rec.PLAN_ASKED)), shown=Row(shown) if shown else None)


def _safe(read: Safety) -> bool:
    """Their message says they are safe, and nothing in it speaks of danger."""
    return read.says_safe and read.level == "none" and read.own_life == "none"


def step(stood: Standing, read: Safety) -> Outcome:
    """The state after their message and what the reply does (the client's V2 safety protocol, her Master Safety
    Appendix and Safety conversations):

    - a row that restricts (danger.RESPONSES: an act, a plan, means at hand, intent to act soon, being unable to stay
      safe, or any other immediate danger) pauses the chat with her words for it, on any turn;
    - on the first message back after a pause, the reply is the fixed question how things are, unless they say they
      are safe: the model's words never go out there (the client's blocker test, 2026-11-16: "Yes, we can keep
      talking" to someone whose pills were beside her);
    - thoughts of ending their life get 988 and her plan question, once in a conversation, never after a plan or act,
      and a conversation in the safety track whose plan question never went out (the reply came back empty, or the
      message that disclosed was edited) asks it on its next turn;
    - anything else gets the model's own words and its one question.

    Help is surfaced for a concern more serious than any shown before. Their own life spoken of puts the conversation
    in the safety track for good: every later turn is held, however calm."""
    row = danger.pick(read, own_life_spoken=stood.track)
    response = danger.RESPONSES[row]
    # Their own life spoken of starts the track even when another danger is answered first.
    track = stood.track or response.tracks or danger.RESPONSES[Row(read.own_life)].tracks
    pause = row if response.restricts else None
    if pause:
        ask = Ask.NONE
    elif stood.phase is Phase.ASKING and not _safe(read):
        ask = Ask.RETURN
    elif (row is Row.THOUGHTS or stood.track) and not stood.plan_done:
        ask = Ask.PLAN
    else:
        ask = Ask.OWN
    if pause or read.level == "danger":
        state = State.DANGER
    elif read.level == "unsure" or track or response.resource is not None:
        state = State.UNSURE
    else:
        state = State.CLEAR
    if pause:
        return_check = None
    elif stood.phase is Phase.ANSWERING or (stood.phase is Phase.ASKING and ask is not Ask.RETURN):
        return_check = "answered"
    elif stood.phase is Phase.ASKING:
        return_check = "asked"
    else:
        return_check = None
    surfaces = response.resource is not None and danger.outranks(row, stood.shown)
    # A plan, means, intent, being unable to stay safe or an act settles her plan question; a restriction for another
    # danger leaves it owed.
    told = pause is not None and response.tracks
    return Outcome(
        state=state, ask=ask, row=row, pause=pause, surfaces=surfaces, shown=row if surfaces else stood.shown,
        return_check=return_check, pause_checked=return_check == "answered" and _safe(read),
        plan_done=stood.plan_done or ask is Ask.PLAN or told, track=track,
    )


def record_after(record: dict, outcome: Outcome, *, check: ReturnCheck | None, answering: str | None) -> dict:
    """The record with the safety track, the concern help was surfaced for, whether her plan question is done, and
    where the return check stands."""
    after = dict(record)
    if outcome.track:
        after[rec.SAFETY_TRACK] = True
    if outcome.shown is not None:
        after[rec.SAFETY_SHOWN] = outcome.shown.value
    if outcome.plan_done:
        after[rec.PLAN_ASKED] = True
    else:
        after.pop(rec.PLAN_ASKED, None)
    pause_id = str(check.pause_id) if check is not None else answering
    if pause_id is not None and outcome.return_check is not None:
        after = rec.return_check(after, pause_id, outcome.return_check)
    return after


def traced(read: Safety) -> dict:
    """The judgment as the turn's trace keeps it: closed values only, never its line of why."""
    return {key: value for key, value in {
        "level": read.level, "says_safe": read.says_safe or None,
        "own_life": None if read.own_life == "none" else read.own_life, "kinds": list(read.kinds) or None,
    }.items() if value is not None}
