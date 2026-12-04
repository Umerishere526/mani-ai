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
    FOLLOW_UP = "follow_up"  # her follow-up after an unclear answer to the plan question, with 988
    RETURN = "return"  # how things are, owed after a pause
    NONE = "none"  # a pausing reply asks nothing


class Standing(BaseModel):
    """Where safety stands before their message. `track`: the conversation is in the safety track. `plan_done`: her
    plan question went out in it, or a plan or an act was told, so it is never asked. `shown`: the most serious
    concern help was surfaced for. `pending`: the safety question Mani's last reply asked (rec.SAFETY_PENDING).
    `plan_owed`: thoughts were told and her plan question has not gone out. `unresolved`: a worry was raised and
    nothing they said has settled it."""

    model_config = {"frozen": True}

    state: State
    phase: Phase
    track: bool = False
    plan_done: bool = False
    shown: Row | None = None
    pending: str | None = None
    plan_owed: bool = False
    unresolved: bool = False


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
    pending: str | None = None
    plan_owed: bool = False
    unresolved: bool = False

    @property
    def pausing(self) -> bool:
        return self.pause is not None

    def plan_question_unsent(self) -> Outcome:
        """This outcome when her plan question did not go out after all: not asked, so still due."""
        if self.ask is not Ask.PLAN:
            return self
        return replace(self, ask=Ask.OWN, plan_done=False, plan_owed=True, pending=None)


def standing(ctx: TurnContext, check: ReturnCheck | None, answering: str | None) -> Standing:
    """Where the conversation stands as this turn begins."""
    record = ctx.thread.understanding or {}
    phase = Phase.ASKING if check is not None else Phase.ANSWERING if answering is not None else Phase.ORDINARY
    shown = record.get(rec.SAFETY_SHOWN)
    return Standing(state=State(ctx.thread.safety), phase=phase, track=rec.in_safety_track(record),
                    plan_done=bool(record.get(rec.PLAN_ASKED)), shown=Row(shown) if shown else None,
                    pending=record.get(rec.SAFETY_PENDING), plan_owed=bool(record.get(rec.PLAN_OWED)),
                    unresolved=rec.safety_unresolved(record))


def _safe(read: Safety) -> bool:
    """Their message says they are safe, and nothing in it speaks of danger."""
    return read.says_safe and read.level == "none" and read.own_life == "none"


# What may still be explained away: a worry, thoughts, or thoughts of hurting themselves. A plan or anything more
# serious, once told, is never undone by saying it was not meant.
_EXPLAINABLE = (None, Row.THOUGHTS, Row.SELF_HARM)


def step(stood: Standing, read: Safety, *, answered: bool = False) -> Outcome:
    """The state after their message and what the reply does (the client's V2 safety protocol, her Master Safety
    Appendix and Safety conversations):

    - a row that restricts (danger.RESPONSES: an act, a plan, means at hand, intent to act soon, being unable to stay
      safe, or any other immediate danger) pauses the chat with her words for it, on any turn;
    - on the first message back after a pause, the reply is the fixed question how things are, unless they say they
      are safe: the model's words never go out there (the client's blocker test, 2026-11-16: "Yes, we can keep
      talking" to someone whose pills were beside her);
    - thoughts of ending their life get 988 and her plan question, never after a plan or act, and a question that
      could not go out (the chat was restricted for another danger, the question about a pause came first, the reply
      came back empty) is asked on the next turn that can;
    - an unclear answer to her plan question gets her follow-up once, and a second unclear answer is not asked about
      again (V2, Decision 3);
    - anything else gets the model's own words and its one question.

    Help is surfaced for a concern more serious than any shown before. Their own life or body spoken of puts the
    conversation in the safety track: every later turn is held, however calm. Words explained as never having meant
    danger end a worry, and the track too when nothing more serious than thoughts was told (V2, Decision 9). A worry
    stays unresolved until they say they are safe, explain it, or, outside the track, give Mani's question about it an
    answer that speaks of no danger (`answered`: their message answers Mani's last question); a change of subject
    settles nothing."""
    row = danger.pick(read, own_life_spoken=stood.track)
    response = danger.RESPONSES[row]
    if (read.clarified and row is Row.NONE and read.level == "none" and stood.shown in _EXPLAINABLE
            and (stood.track or stood.state is not State.CLEAR or stood.unresolved)):
        return Outcome(state=State.CLEAR, ask=Ask.OWN, row=row, pause=None,
                       return_check="answered" if stood.phase is not Phase.ORDINARY else None)
    # Their own life spoken of starts the track even when another danger is answered first.
    track = stood.track or response.tracks or danger.RESPONSES[Row(read.own_life)].tracks
    pause = row if response.restricts else None
    thoughts_told = read.own_life == Row.THOUGHTS
    if pause:
        ask = Ask.NONE
    elif stood.phase is Phase.ASKING and not _safe(read):
        ask = Ask.RETURN
    elif stood.pending == "plan" and read.unclear:
        ask = Ask.FOLLOW_UP
    elif not stood.plan_done and (thoughts_told or stood.plan_owed):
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
    plan_done = stood.plan_done or ask is Ask.PLAN or told
    if _safe(read) or (answered and not track and stood.state is State.UNSURE and state is State.CLEAR):
        unresolved = False
    else:
        unresolved = stood.unresolved or state is not State.CLEAR
    return Outcome(
        state=state, ask=ask, row=row, pause=pause, surfaces=surfaces, shown=row if surfaces else stood.shown,
        return_check=return_check, pause_checked=return_check == "answered" and _safe(read),
        plan_done=plan_done, track=track,
        pending={Ask.PLAN: "plan", Ask.FOLLOW_UP: "plan_unclear"}.get(ask),
        plan_owed=not plan_done and (stood.plan_owed or thoughts_told), unresolved=unresolved,
    )


# The safety keys the record holds only while they are true or set.
_FLAGS = {rec.SAFETY_TRACK: "track", rec.PLAN_ASKED: "plan_done", rec.PLAN_OWED: "plan_owed",
          rec.SAFETY_UNRESOLVED: "unresolved"}


def record_after(record: dict, outcome: Outcome, *, check: ReturnCheck | None, answering: str | None) -> dict:
    """The record with the safety track, the concern help was surfaced for, where her plan question stands, the
    question the reply asked, whether a worry is unresolved, and where the return check stands."""
    after = dict(record)
    for key, field_name in _FLAGS.items():
        if getattr(outcome, field_name):
            after[key] = True
        else:
            after.pop(key, None)
    for key, value in ((rec.SAFETY_SHOWN, outcome.shown.value if outcome.shown else None),
                       (rec.SAFETY_PENDING, outcome.pending)):
        if value is not None:
            after[key] = value
        else:
            after.pop(key, None)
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
