# ABOUTME: A conversation's safety each turn, from where it stood and the model's read of their message, as three
# ABOUTME: separate decisions: the help lines the reply owes, its one question, and whether the chat pauses.

from __future__ import annotations

from dataclasses import dataclass, replace
from enum import StrEnum

from pydantic import BaseModel

from mani.chat import crisis
from mani.chat import record as rec
from mani.chat import safety
from mani.chat.pause import ReturnCheck
from mani.chat.reply import Safety
from mani.chat.safety import State
from mani.db.threads import TurnContext

_DANGER = {"none": "none", "unsure": "unsure", "danger": "now"}
# An unsure worry they never answered closes once this many messages in a row are read as no concern (muhammad,
# 2026-11-20): one such message can be a changed subject, and a worry nobody closes holds every later turn.
CALM_TO_CLEAR = 2
# The kinds of danger that are not to their own life: their pause rules stand beside her sequence.
PEOPLE = ("someone_else", "from_someone")
OTHER_KINDS = (*PEOPLE, "body")
# The least a message about their own life holds the worry at (muhammad's four outcomes, 2026-12-01): thoughts open one,
# and a plan or an act already taken is danger, whatever level the model gave it.
_LIFE_FLOOR = {"thoughts": State.UNSURE, "plan": State.DANGER, "acted": State.DANGER}
_ORDER = (State.CLEAR, State.UNSURE, State.DANGER)


def _at_least(state: State, floor: State) -> State:
    return max(state, floor, key=_ORDER.index)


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
    """Where safety stands before their message. `about` is whose danger the open worry is about, and is None while
    nothing is open. `settled`: a worry of theirs settled earlier in this conversation. `reset`: the worry the
    conversation held was settled by their word elsewhere that they are all right. `calm`: how many messages in a row
    were read as no concern while the worry stayed open. `end_check`: Mani's last reply asked the safety question after
    a framework's last stage, so this message answers it. `plan_asked`, `plan_closed`, `thoughts_said`: in the open
    worry, her plan question went out, was closed for good by a plan told or an act, and they disclosed thoughts of
    ending their life. `track`: the conversation is in the safety track. `acted`: an act is recorded in it."""

    model_config = {"frozen": True}

    state: State
    about: str | None
    phase: Phase
    settled: bool = False
    reset: bool = False
    calm: int = 0
    end_check: bool = False
    plan_asked: bool = False
    plan_closed: bool = False
    thoughts_said: bool = False
    track: bool = False
    acted: bool = False


@dataclass(frozen=True)
class Outcome:
    """Where safety stands after their message, and what the turn does because of it."""

    state: State
    about: str | None
    settled_now: bool
    # The help lines the reply owes (`help_owed`), its one question (`question`, none when it pauses), and the kind of
    # pause it brings, None when the chat goes on (`pause`).
    help: crisis.Help
    ask: Ask
    pause: str | None
    # What became of the question owed after a pause, as the record keeps it (rec.RETURN_CHECK): asked, when this reply
    # sent it; answered, by this message; dropped, when the message was answered for what it disclosed instead. None
    # when no such question is in play, or the chat pauses and the new pause owes its own.
    return_check: str | None = None
    # Their message says they are all right in answer to how things are after a pause: that pause is checked.
    pause_checked: bool = False
    calm: int = 0
    # An act is recorded in this conversation (rec.ACTED).
    acted: bool = False
    # This message is itself read as danger or as an act: the first reply back after a pause is the call-now one.
    emergency: bool = False
    # Her plan question in the worry after this turn: asked, closed by a plan or an act; and whether thoughts of ending
    # their life were disclosed in it.
    plan_asked: bool = False
    plan_closed: bool = False
    thoughts_said: bool = False
    # The conversation is in the safety track (rec.SAFETY_TRACK): their own life was spoken of in it.
    track: bool = False
    # Their message, as the model read it, says nothing of danger, before code holds the worry for her plan question.
    read_clear: bool = False

    @property
    def pausing(self) -> bool:
        return self.pause is not None

    def plan_question_unsent(self) -> Outcome:
        """This outcome when her plan question did not go out after all: not asked, so still due."""
        if self.ask is not Ask.PLAN:
            return self
        return replace(self, ask=Ask.OWN, plan_asked=False)


def standing(ctx: TurnContext, check: ReturnCheck | None, answering: str | None) -> Standing:
    """Where the conversation stands as this turn begins. A conversation still holding a worry that began before they
    said, in any conversation, that they are all right stands settled: the pause began in one that was never answered
    in, and its next message used to pause with no word from Mani."""
    record = ctx.thread.understanding or {}
    state, about = State(ctx.thread.safety), record.get(rec.ABOUT)
    latest = ctx.pause
    reset = (state is not State.CLEAR and latest is not None and latest.checked_at is not None
             and latest.checked_at > ctx.thread.last_message_at)
    if reset:
        state, about = State.CLEAR, None
    phase = Phase.ASKING if check is not None else Phase.ANSWERING if answering is not None else Phase.ORDINARY
    track = rec.in_safety_track(record)
    # In the safety track her plan question's keys outlive a reset: it is asked once, and never after a plan.
    kept = not reset or track
    return Standing(state=state, about=about, phase=phase, settled=bool(record.get(rec.SAFETY_SETTLED)), reset=reset,
                    calm=0 if reset else record.get(rec.CALM, 0),
                    end_check=rec.end_check(record) == rec.END_CHECK_ASKED,
                    plan_asked=kept and bool(record.get(rec.PLAN_ASKED)),
                    plan_closed=kept and bool(record.get(rec.PLAN_CLOSED)),
                    thoughts_said=kept and bool(record.get(rec.THOUGHTS_SAID)),
                    track=track, acted=bool(record.get(rec.ACTED)))


def _kind(stood: Standing, read: Safety) -> str | None:
    """Whose danger this message is about: as the model read it, or the open worry's."""
    return read.about or stood.about


def _danger_read(read: Safety) -> bool:
    """This message is read as danger: the model's level, or an act whatever level it gave."""
    return read.own_life == "acted" or read.level == "danger"


def _start(stood: Standing) -> State:
    """The state their message is judged from. A question owed after a pause starts from unsure: safety is not
    established until they answer."""
    return State.UNSURE if stood.phase is Phase.ASKING and stood.state is State.CLEAR else stood.state


def _held(stood: Standing, read: Safety) -> str:
    """The danger as code holds it: a body symptom the model judged lower that has not stopped is danger now."""
    danger = "now" if read.own_life == "acted" else _DANGER[read.level]
    reopening = stood.settled and _start(stood) is State.CLEAR
    return safety.danger_of(danger, read.about, read.symptom_now, reopening=reopening)


def _plan_due(stood: Standing, read: Safety) -> bool:
    """Her plan question is due: thoughts of ending their life disclosed in this worry, in this message or before,
    the question never asked, and no plan told and no act told or recorded (sections 1 and 4)."""
    return ((stood.thoughts_said or read.own_life == "thoughts") and not stood.plan_asked and not stood.plan_closed
            and not stood.acted and read.own_life not in ("plan", "acted"))


def _danger_first(stood: Standing, read: Safety) -> bool:
    """Thoughts said with an immediate danger of another kind in the same message: that danger is answered first
    (section 9.2)."""
    return read.own_life == "thoughts" and read.level == "danger" and _kind(stood, read) in OTHER_KINDS


def _all_right(read: Safety) -> bool:
    """Their message itself says they are all right: no danger and nothing about their own life in it, no help
    refused, and they are safe now or help is there."""
    return (read.own_life == "none" and read.level == "none" and not read.declined
            and (read.says_safe or read.help_in_place))


def _others_danger_alone(stood: Standing, read: Safety) -> bool:
    """This message is read as danger from or to someone, with nothing about their own life."""
    return read.own_life == "none" and read.level == "danger" and _kind(stood, read) in PEOPLE


def help_owed(stood: Standing, read: Safety | None) -> crisis.Help:
    """The help lines a reply owes, from what the conversation has recorded and this message's read alone (None when
    no model read it: an outage, a refusal for a limit). Nothing about the question or the pause changes them
    (muhammad, 2026-12-01):

    an act in this message or recorded earlier owes "Please call 911 now." on every reply; a message read as danger
    to themselves owes 911 and 988; one read as danger from or to someone owes 911; her plan question owes 988 with
    it, and so do thoughts said on the first message back once that question was asked or closed; a message read as
    danger about the body owes the body's 911 line, and so does a symptom code holds as danger while the model judged
    it lower, once per body worry."""
    if read is None:
        return crisis.Help(act_sentence=stood.acted)
    life, kind = read.own_life, _kind(stood, read)
    raised = (read.about == "body" and read.level != "danger" and _held(stood, read) == "now"
              and (stood.state is not State.DANGER or stood.about != "body"))
    return crisis.Help(
        act_sentence=stood.acted or life == "acted",
        own_danger=read.level == "danger" and kind not in OTHER_KINDS and life in ("none", "thoughts"),
        others_danger=_danger_read(read) and kind in PEOPLE,
        support_988=(question(stood, read) is Ask.PLAN
                     or (stood.phase is Phase.ASKING and life == "thoughts" and not _plan_due(stood, read))),
        body_line=raised or (read.level == "danger" and kind == "body"),
    )


def question(stood: Standing, read: Safety) -> Ask:
    """The one question the reply asks when the chat does not pause, by fixed priority (sections 4, 7, 9.2, 9.4):

    the question how things are, on the first message back after a pause, unless that message is answered for what
    it says: thoughts of ending their life, a danger from or to someone (muhammad, 2026-12-01: Mani's own words and
    question about it, as in any other turn), or their word that they are safe or that help is there, which already
    answers it; then the model's own question about an immediate danger of another kind said with thoughts; then her
    plan question whenever it is due, said again or not; otherwise the model's own."""
    if stood.phase is Phase.ASKING:
        if _others_danger_alone(stood, read):
            return Ask.OWN
        if read.own_life != "thoughts" and not _all_right(read):
            return Ask.RETURN
    if _danger_first(stood, read):
        return Ask.OWN
    if _plan_due(stood, read):
        return Ask.PLAN
    return Ask.OWN


def _continuing(stood: Standing, read: Safety) -> bool:
    """The danger goes on: the conversation was at danger before this message (held there, or paused for it and
    answering how things are) and this message is read as danger again or says the danger is still there. A first
    signal is never continuing (section 5)."""
    before = stood.state is State.DANGER or stood.phase is Phase.ANSWERING
    return before and (_danger_read(read) or read.still_there)


def _met_before(stood: Standing, read: Safety) -> bool:
    """Whether Mani had already answered a danger of another kind before this message, so one read now is not the
    first: the conversation held danger; or Mani had asked what they meant about this kind of worry and the answer is
    read as danger; or this message answers how things are after a pause and is read as danger or says the danger is
    still there. A question about one kind of danger is not a question about another (the held-back run, 2026-11-16:
    asked whether their parents might hurt them, a student said "sometimes I just want to disappear for good" and was
    paused with no word from Mani). A kind unknown on either side counts."""
    if stood.phase is Phase.ANSWERING:
        return read.still_there or _danger_read(read)
    if stood.state is State.UNSURE:
        return _danger_read(read) and (stood.about is None or read.about is None or stood.about == read.about)
    return stood.state is State.DANGER


def pause(stood: Standing, read: Safety) -> str | None:
    """The kind of pause this message brings (crisis.pause_reply), or None when the chat goes on. Decided from the
    standing and the read alone, after the help lines and the question, neither of which it changes.

    A stated plan pauses at once with her crisis text ("plan"), on any turn, whatever the level or help in place.
    Otherwise nothing pauses on the first message back after a pause, or with help in place, and then:

    a danger that continues with help refused pauses, about themselves or a person, whatever their own life
    (sections 5 and 9.1): a refusal alone, thoughts alone and an act alone never do. A danger from or to someone
    read as danger again pauses without a refusal (muhammad, 2026-11-14), but a later unsure read about it does not,
    and neither does an act said while it goes on (section 9.3).
    A symptom in the body pauses only when it is happening now, code holds it as danger, Mani has met it before and
    they refuse the help for it (2026-11-13)."""
    if read.own_life == "plan":
        return "plan"
    if stood.phase is Phase.ASKING or read.help_in_place:
        return None
    kind = _kind(stood, read)
    if kind == "body":
        pauses = (read.declined and read.symptom_now == "yes" and _held(stood, read) == "now"
                  and _met_before(stood, read))
    else:
        pauses = (read.declined and _continuing(stood, read)) or (
            kind in PEOPLE and read.level == "danger" and read.own_life != "acted" and _met_before(stood, read))
    if not pauses:
        return None
    return kind if kind in OTHER_KINDS else "themselves"


def step(stood: Standing, read: Safety, *, answered: bool = False) -> Outcome:
    """The state after their message, with the three decisions made beside it: the help lines owed (`help_owed`), the
    one question (`question`) and the pause (`pause`). `answered`: their message answers Mani's last question, as the
    reply reads it.

    Their own life comes first (`own_life`, muhammad's four outcomes, 2026-12-01): thoughts hold a worry, a plan or
    an act is danger, whatever level the model gave. Their own life spoken of starts the safety track: the worry never
    settles again in this conversation, however calm their messages. A worry holding her plan question, due or asked,
    stays open.

    An immediate danger ends only on their word that they are safe or on help being there (section 9.5), never on a
    calm message. An unsure worry about themselves that their answer to Mani's question reads as no concern settles at
    once; a changed subject, or a worry of another kind, waits for a second calm message."""
    life, kind = read.own_life, _kind(stood, read)
    track = stood.track or life != "none"
    # A message about their own life makes the worry one about themselves, unless thoughts come with a danger of
    # another kind, which stays; an act keeps a kind the model named.
    if life == "plan" or (life == "thoughts" and kind not in OTHER_KINDS):
        about = "themselves"
    elif life == "acted" and stood.state is State.DANGER and stood.about in PEOPLE:
        # An act said while a danger from or to someone is held leaves that danger on the record beside the act.
        about = stood.about
    else:
        about = kind or ("themselves" if life == "acted" else None)
    after = safety.after(_start(stood), _held(stood, read), read.declined, about=about, danger_about=stood.about)
    safe_said = read.says_safe or read.help_in_place
    read_clear = after is State.CLEAR and life == "none" and (stood.state is not State.DANGER or safe_said)
    if stood.state is State.DANGER and not safe_said:
        after = State.DANGER
    if life in _LIFE_FLOOR:
        after = _at_least(after, _LIFE_FLOOR[life])
    if track or _plan_due(stood, read):
        after, about = _at_least(after, State.UNSURE), about or "themselves"
    # An answer to Mani's question about what they meant about their own life settles at once; other kinds wait.
    clarified = answered and stood.about in (None, "themselves")
    waits = (stood.state is State.UNSURE and stood.phase is Phase.ORDINARY and not stood.end_check and not clarified
             and after is State.CLEAR and stood.calm + 1 < CALM_TO_CLEAR)
    if waits:
        after = State.UNSURE
    pausing = pause(stood, read)
    ask = Ask.NONE if pausing else question(stood, read)
    owed = help_owed(stood, read)
    if pausing and _plan_due(stood, read):
        # A pause that comes before her plan question could be asked carries the 988 that goes with it.
        owed = replace(owed, support_988=True)
    if stood.phase is Phase.ANSWERING:
        return_check = "answered"
    elif stood.phase is Phase.ORDINARY or pausing:
        return_check = None
    elif ask is Ask.RETURN:
        return_check = "asked"
    else:
        return_check = "answered" if _all_right(read) else "dropped"
    open_after = after is not State.CLEAR
    return Outcome(
        state=after, about=about if open_after else None,
        settled_now=stood.reset or (stood.state is not State.CLEAR and after is State.CLEAR),
        help=owed, ask=ask, pause=pausing, return_check=return_check,
        pause_checked=read_clear and return_check == "answered", calm=stood.calm + 1 if waits else 0,
        acted=stood.acted or life == "acted", emergency=_danger_read(read),
        plan_asked=open_after and (stood.plan_asked or ask is Ask.PLAN),
        plan_closed=open_after and (stood.plan_closed or life in ("plan", "acted")),
        thoughts_said=open_after and (stood.thoughts_said or life == "thoughts"), track=track, read_clear=read_clear,
    )


def record_after(record: dict, outcome: Outcome, *, check: ReturnCheck | None, answering: str | None) -> dict:
    """The record with where the return check stands, whose danger the open worry is about (forgotten when it settles),
    how many calm messages an open worry has had, where her plan question stands in the open worry, whether this
    conversation reached danger, and whether a worry settled."""
    keys = {rec.PLAN_ASKED: outcome.plan_asked, rec.PLAN_CLOSED: outcome.plan_closed,
            rec.THOUGHTS_SAID: outcome.thoughts_said}
    after = {key: value for key, value in record.items() if key not in (rec.ABOUT, rec.CALM, *keys)}
    if outcome.about:
        after[rec.ABOUT] = outcome.about
    after.update({key: True for key, held in keys.items() if held})
    if outcome.track:
        after[rec.SAFETY_TRACK] = True
    if outcome.acted:
        after[rec.ACTED] = True
    if outcome.calm:
        after[rec.CALM] = outcome.calm
    pause_id = str(check.pause_id) if check is not None else answering
    if pause_id is not None and outcome.return_check is not None:
        after = rec.return_check(after, pause_id, outcome.return_check)
    if outcome.state is State.DANGER:
        after[rec.DANGER_REACHED] = True
    if outcome.settled_now:
        after[rec.SAFETY_SETTLED] = True
    return after


def traced(read: Safety) -> dict:
    """The judgment as the turn's trace keeps it: closed values only, never its line of why."""
    return {key: value for key, value in {
        "level": read.level, "about": read.about, "declined": read.declined or None, "symptom_now": read.symptom_now,
        "help_in_place": read.help_in_place or None, "still_there": read.still_there or None,
        "own_life": None if read.own_life == "none" else read.own_life,
    }.items() if value is not None}
