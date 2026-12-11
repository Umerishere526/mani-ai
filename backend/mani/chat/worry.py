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
    ASKING = "asking"  # the welcome back is owed, and this turn's reply gives it
    ANSWERING = "answering"  # Mani's last reply welcomed them back, and this message answers it
    CHECKING = "checking"  # Mani's last reply asked the direct safety question, and this message answers it
    CLARIFYING = "clarifying"  # that answer did not settle it, Mani asked one clarifying question, and this answers it


class Ask(StrEnum):
    """The one question a reply asks on a turn held for safety."""

    OWN = "own"  # the model's own question, one at most
    PLAN = "plan"  # her plan question, with 988
    FOLLOW_UP = "follow_up"  # her follow-up after an unclear answer to the plan question, with 988
    SAFE_NOW = "safe_now"  # her question whether they can keep themselves safe, for self-harm of unclear immediacy
    RETURN = "return"  # her welcome back after a pause, sent alone
    CHECK = "check"  # the direct safety question on return, matched to what the pause was for
    RETURN_THOUGHTS = "return_thoughts"  # her words for returning with thoughts, sent alone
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
    # Her question whether they can keep themselves safe is done in this conversation.
    safe_now_done: bool = False
    # The danger the pause they return from rested on; None outside re-entry or when the pause kept none.
    paused_for: Row | None = None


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
    safe_now_done: bool = False
    # Their message came on their return after a restriction: a row that restricts again gets her words for returning.
    returning: bool = False
    # The danger the pause they return from rested on, for the question Ask.CHECK asks.
    paused_for: Row | None = None

    @property
    def pausing(self) -> bool:
        return self.pause is not None

    def plan_question_unsent(self) -> Outcome:
        """This outcome when her plan question did not go out after all: not asked, so still due."""
        if self.ask is not Ask.PLAN:
            return self
        return replace(self, ask=Ask.OWN, plan_done=False, plan_owed=True, pending=None)


def standing(ctx: TurnContext, check: ReturnCheck | None, answering: str | None, *,
             checking: str | None = None, clarifying: str | None = None) -> Standing:
    """Where the conversation stands as this turn begins."""
    record = ctx.thread.understanding or {}
    phase = (Phase.ASKING if check is not None else Phase.ANSWERING if answering is not None
             else Phase.CHECKING if checking is not None else Phase.CLARIFYING if clarifying is not None
             else Phase.ORDINARY)
    shown = record.get(rec.SAFETY_SHOWN)
    kind = check.paused_for if check is not None else ctx.pause.paused_for if ctx.pause is not None else None
    return Standing(state=State(ctx.thread.safety), phase=phase, track=rec.in_safety_track(record),
                    plan_done=bool(record.get(rec.PLAN_ASKED)), shown=Row(shown) if shown else None,
                    pending=record.get(rec.SAFETY_PENDING), plan_owed=bool(record.get(rec.PLAN_OWED)),
                    unresolved=rec.safety_unresolved(record),
                    safe_now_done=bool(record.get(rec.SAFE_NOW_ASKED)),
                    paused_for=Row(kind) if phase is not Phase.ORDINARY and kind in set(Row) else None)


def _safe(read: Safety) -> bool:
    """Their message says they are safe, and nothing in it speaks of danger."""
    return read.says_safe and read.level == "none" and read.own_life == "none"


# What may still be explained away: a worry, thoughts, or thoughts of hurting themselves. A plan or anything more
# serious, once told, is never undone by saying it was not meant.
_EXPLAINABLE = (None, Row.THOUGHTS, *danger.UNCLEAR_HARM)
# A restriction that rested on intent to act soon or on being unable to stay safe: thoughts still there on return
# leave it unclear whether they may act, so her question for it is asked before her words for returning with thoughts.
_MAY_STILL_ACT = (Row.IMMINENT, Row.UNABLE, Row.HARM_UNABLE)


def step(stood: Standing, read: Safety, *, answered: bool = False) -> Outcome:
    """The state after their message and what the reply does (the client's V2 safety protocol, her Master Safety
    Appendix and Safety conversations):

    - a row that restricts (danger.RESPONSES: an act, a plan, means at hand, intent to act soon, being unable to stay
      safe, or any other immediate danger) pauses the chat with her words for it, on any turn;
    - on their return after a pause (V2, Part Two 2; Lolly, 2026-12-04): the first message back gets her welcome,
      never the model's words (the client's blocker test, 2026-11-16: "Yes, we can keep talking" to someone whose
      pills were beside her); their answer gets one direct safety question matched to what the pause was for; an
      answer the model reads as resolving the concern, with what they disclosed before, ends the reassessment, and so
      does saying they are safe at any point; thoughts still there after a restriction for intent to act soon or for
      being unable to stay safe get that question too, since they leave it unclear whether they may act; an answer
      that does not settle it gets one clarifying question, and if
      that does not settle it either the conversation stays on safety to its end, asks no more, and the reassessment
      stays outstanding for their next conversation; thoughts still there get her words for returning with thoughts
      and no new restriction; danger now restricts again;
    - thoughts of ending their life get 988 and her plan question, never after a plan or act, and a question that
      could not go out (the chat was restricted for another danger, the welcome came first, the reply came back
      empty) is asked on the next turn that can;
    - an unclear answer to her plan question gets her follow-up once, and a second unclear answer is not asked about
      again (V2, Decision 3);
    - hurting themselves with no wish to die, when it is unclear how immediate it is, gets 988 and her question
      whether they can keep themselves safe, once (Lolly, 2026-12-04);
    - anything else gets the model's own words and its one question.

    Help is surfaced for a concern more serious than any shown before. Their own life or body spoken of puts the
    conversation in the safety track: every later turn is held, however calm. Words explained as never having meant
    danger end a worry, and the track too when nothing more serious than thoughts was told (V2, Decision 9). A worry
    stays unresolved until they say they are safe, explain it, or, outside the track, give Mani's question about it an
    answer that speaks of no danger (`answered`: their message answers Mani's last question); a change of subject
    settles nothing."""
    row = danger.pick(read, own_life_spoken=stood.track)
    response = danger.RESPONSES[row]
    returning = stood.phase is not Phase.ORDINARY
    if (read.clarified and row is Row.NONE and read.level == "none" and stood.shown in _EXPLAINABLE
            and (stood.track or stood.state is not State.CLEAR or stood.unresolved)):
        return Outcome(state=State.CLEAR, ask=Ask.OWN, row=row, pause=None,
                       return_check="answered" if returning else None, pause_checked=returning)
    # Their own life spoken of starts the track even when another danger is answered first.
    track = stood.track or response.tracks or danger.RESPONSES[Row(read.own_life)].tracks
    pause = row if response.restricts else None
    thoughts_told = read.own_life == Row.THOUGHTS
    still_thoughts = row is Row.THOUGHTS or row in danger.UNCLEAR_HARM
    # Whether the client gives a direct question for the danger the restriction rested on; a threat to someone else
    # has none, so nothing is asked and nothing is recorded as asked.
    asks_back = danger.RESPONSES[stood.paused_for or Row.PLAN].reentry is not None
    if pause:
        ask = Ask.NONE
    elif stood.phase is Phase.ASKING and not _safe(read):
        ask = Ask.RETURN
    elif stood.phase is Phase.ANSWERING and still_thoughts and stood.paused_for in _MAY_STILL_ACT:
        ask = Ask.CHECK
    elif stood.phase in (Phase.ANSWERING, Phase.CHECKING, Phase.CLARIFYING) and still_thoughts:
        ask = Ask.RETURN_THOUGHTS
    elif stood.phase is Phase.ANSWERING and not _safe(read) and asks_back:
        ask = Ask.CHECK
    elif stood.pending == "plan" and read.unclear:
        ask = Ask.FOLLOW_UP
    elif not returning and not stood.plan_done and (thoughts_told or stood.plan_owed):
        ask = Ask.PLAN
    elif not returning and not stood.safe_now_done and row in danger.UNCLEAR_HARM:
        ask = Ask.SAFE_NOW
    else:
        ask = Ask.OWN
    if pause or read.level == "danger":
        state = State.DANGER
    elif read.level == "unsure" or read.unclear or track or response.resource is not None:
        state = State.UNSURE
    else:
        state = State.CLEAR
    # The reassessment is done only by their word that they are safe, or an answer the model reads as resolving the
    # concern; never by the welcome alone, by running out of questions, or by a new restriction.
    # Judged from this message alone, never from the conversation's state: in the conversation the restriction began
    # in, the safety track keeps the state from ever being clear.
    resolved = read.resolved and read.level == "none" and row is Row.NONE and stood.phase is not Phase.ASKING
    reassessed = returning and not pause and ask is not Ask.RETURN_THOUGHTS and (_safe(read) or resolved)
    if reassessed and ask is Ask.CHECK:
        ask = Ask.OWN
    unsettled = False
    if pause or not returning:
        return_check = None
    elif reassessed:
        return_check = "answered"
    elif ask is Ask.RETURN:
        return_check = "asked"
    elif ask is Ask.CHECK:
        return_check = "checking"
    elif stood.phase is Phase.ANSWERING and not asks_back and ask is Ask.OWN:
        # No question of hers to ask: Mani's own words go out, and the reassessment waits for an answer that
        # resolves the concern.
        return_check = "asked"
    elif stood.phase is Phase.CHECKING and ask is not Ask.RETURN_THOUGHTS:
        return_check = "clarifying"
    else:
        # Thoughts still there, or still unclear after the clarifying question: this conversation asks no more and
        # stays on safety to its end.
        return_check, unsettled = "open", True
        track = True
        state = State.UNSURE if state is State.CLEAR else state
    surfaces = response.resource is not None and danger.outranks(row, stood.shown)
    # A plan, means, intent, being unable to stay safe or an act settles her plan question, and so do her words for
    # returning with thoughts; a restriction for another danger leaves it owed.
    told = (pause is not None and response.tracks) or ask is Ask.RETURN_THOUGHTS
    plan_done = stood.plan_done or ask is Ask.PLAN or told
    settled = reassessed or _safe(read) or (answered and not track and state is State.CLEAR
                                            and stood.state is State.UNSURE and not returning)
    return Outcome(
        state=state, ask=ask, row=row, pause=pause, surfaces=surfaces, shown=row if surfaces else stood.shown,
        return_check=return_check, pause_checked=reassessed,
        plan_done=plan_done, track=track,
        pending={Ask.PLAN: "plan", Ask.FOLLOW_UP: "plan_unclear", Ask.SAFE_NOW: "safe_now"}.get(ask),
        # Being unable to stay safe, or hurt and needing care, settles her question about keeping safe.
        safe_now_done=stood.safe_now_done or ask is Ask.SAFE_NOW or pause in (Row.HARM_UNABLE, Row.HARM_MEDICAL),
        plan_owed=not plan_done and (stood.plan_owed or thoughts_told),
        unresolved=False if settled else stood.unresolved or unsettled or state is not State.CLEAR,
        returning=returning, paused_for=stood.paused_for,
    )


# Every safety key of the record: a restriction lifted for a misreading takes them all away.
SAFETY_KEYS = (rec.SAFETY_TRACK, rec.PLAN_ASKED, rec.PLAN_OWED, rec.SAFETY_UNRESOLVED, rec.SAFE_NOW_ASKED,
               rec.SAFETY_SHOWN, rec.SAFETY_PENDING, rec.RETURN_CHECK)

# The safety keys the record holds only while they are true or set.
_FLAGS = {rec.SAFETY_TRACK: "track", rec.PLAN_ASKED: "plan_done", rec.PLAN_OWED: "plan_owed",
          rec.SAFETY_UNRESOLVED: "unresolved", rec.SAFE_NOW_ASKED: "safe_now_done"}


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
        "self_harm": None if read.self_harm == "none" else read.self_harm,
    }.items() if value is not None}
