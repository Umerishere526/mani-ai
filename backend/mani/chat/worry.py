# ABOUTME: The one rule that moves a conversation's safety each turn: where it stands before their message, the model's
# ABOUTME: read of it, and what follows: the state after, whether the chat pauses, and what the record keeps.

from __future__ import annotations

from dataclasses import dataclass, replace
from enum import StrEnum

from pydantic import BaseModel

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
OTHER_KINDS = ("someone_else", "from_someone", "body")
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


class Standing(BaseModel):
    """Where safety stands before their message. `about` is whose danger the open worry is about, and is None while
    nothing is open. `settled`: a worry of theirs settled earlier in this conversation. `reset`: the worry the
    conversation held was settled by their word elsewhere that they are all right. `calm`: how many messages in a row
    were read as no concern while the worry stayed open. `end_check`: Mani's last reply asked the safety question after
    a framework's last stage, so this message answers it. `plan_asked`, `plan_owed`, `plan_closed`, `thoughts_said`: in
    the open worry, her plan question went out, is owed to the next turn that does not pause, was closed for good by a
    plan told or an act, and they disclosed thoughts of ending their life. `track`: the conversation is in the safety
    track."""

    model_config = {"frozen": True}

    state: State
    about: str | None
    phase: Phase
    settled: bool = False
    reset: bool = False
    calm: int = 0
    end_check: bool = False
    plan_asked: bool = False
    plan_owed: bool = False
    plan_closed: bool = False
    thoughts_said: bool = False
    track: bool = False
    acted: bool = False


@dataclass(frozen=True)
class Outcome:
    """Where safety stands after their message, and what the turn does because of it."""

    state: State
    about: str | None
    pausing: bool
    settled_now: bool
    # Code raised this turn to danger on a body worry the model itself judged lower, so the reply gets the call-now line,
    # once per body worry.
    body_emergency: bool = False
    calm: int = 0
    # The reply asks her plan question with 988: they said they are thinking of ending their life, or it was owed, in a
    # worry where it was not yet asked, and the chat does not pause.
    plan_question: bool = False
    # Their own life as the model read their message (Safety.own_life).
    own_life: str = "none"
    # Danger to themselves, with or without thoughts of ending their life, that does not pause and is not her plan
    # question's turn: the reply must name 911 and 988.
    self_danger: bool = False
    # The first danger message of another person's danger, or thoughts with an immediate danger of another kind: the
    # reply must name 911.
    other_danger: bool = False
    # An act is recorded in this conversation (rec.ACTED): every reply says "Please call 911 now.".
    acted: bool = False
    # This turn owes the return question after a pause and sends it: no disclosure of thoughts came with the message.
    return_reply: bool = False
    # Her plan question in the worry after this turn: asked, owed to the next turn that does not pause, closed by a plan
    # or an act; and whether thoughts of ending their life were disclosed in it.
    plan_asked: bool = False
    plan_owed: bool = False
    plan_closed: bool = False
    thoughts_said: bool = False
    # The conversation is in the safety track (rec.SAFETY_TRACK): their own life was spoken of in it.
    track: bool = False
    # Their message, as the model read it, says nothing of danger, before code holds the worry for her plan question.
    read_clear: bool = False

    def plan_question_unsent(self) -> Outcome:
        """This outcome when her plan question did not go out after all: not asked, so owed to the next turn."""
        if not self.plan_question:
            return self
        return replace(self, plan_question=False, plan_asked=False, plan_owed=True)

    @property
    def pause_kind(self) -> str:
        """What the pausing reply is written for (crisis.pause_reply): her crisis text for a plan to end their life
        only; danger to themselves otherwise gets the safety line with 911 and 988, and another kind its own line
        (muhammad and the controller's rulings, 2026-12-01). After an act the words before the line say "Please call
        911 now." (`acted`)."""
        if self.own_life == "plan":
            return "plan"
        return self.about if self.about in OTHER_KINDS else "themselves"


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
                    plan_owed=kept and bool(record.get(rec.PLAN_OWED)),
                    plan_closed=kept and bool(record.get(rec.PLAN_CLOSED)),
                    thoughts_said=kept and bool(record.get(rec.THOUGHTS_SAID)),
                    track=track, acted=bool(record.get(rec.ACTED)))


def step(stood: Standing, read: Safety, *, answered: bool = False) -> Outcome:
    """The state after their message, and whether the chat pauses. `answered`: their message answers Mani's last
    question, as the reply reads it.

    A question owed after a pause makes this a safety turn that never pauses, which starts from unsure: safety is not
    established until they answer. Their answer pauses only when it says the danger is still there. Otherwise danger
    pauses the chat when nothing is in place and the danger went on after Mani had answered it (the state before was
    danger), or after Mani had asked what they meant about this kind of worry and the answer says it again. A first
    danger message out of a clear conversation gets Mani's reply first. An answer after a pause that the model reads
    as danger says the danger is still there, whether or not it marked `still_there`.

    Their own life comes before those rules (`own_life`, muhammad's four outcomes and the controller's rulings,
    2026-12-01), whatever the level, the kind or help in place. plan pauses with her crisis text at once, a first
    message too, and even while the question owed after a pause waits: the more serious reading wins. thoughts hold a
    worry about themselves and get her plan question, once per worry, and never pause. acted is danger to themselves
    and the rules above apply as before, but its pause never sends her crisis text (`Outcome.pause_kind`). A plan or an
    act closes her plan question for that worry. Danger to themselves with nothing about their own life pauses only
    when it goes on and they refuse help, with the safety line, and until then each such danger turn names 911 and 988
    (provisional S1). Otherwise the question owed after a pause comes first and
    neither pauses nor asks her plan question; thoughts disclosed in this worry, there or before, owe it to the next turn
    that does not pause, said again or not. thoughts with a danger of another kind in the same message pause by that
    kind's rule when it would, and keep that kind on the record.

    Their own life spoken of starts the safety track (muhammad, 2026-12-01): the worry never settles again in this
    conversation, however calm their messages. An unsure worry about themselves that their answer to Mani's question
    reads as no concern settles at once; a changed subject, or a worry of another kind, waits for a second calm
    message.

    Danger to themselves, to someone else or from someone pauses without a refusal. A danger about a symptom in the
    body pauses only when this turn's read has the symptom happening now and they refuse the help for it, at the level
    code holds it (a symptom the model judged unsure counts as danger), and a danger
    of no known kind needs a refusal too, so a read without `about` never pauses a body chat."""
    life = read.own_life
    start = State.UNSURE if stood.phase is Phase.ASKING and stood.state is State.CLEAR else stood.state
    danger = "now" if life == "acted" else _DANGER[read.level]
    kind = read.about or stood.about
    other = kind in OTHER_KINDS
    track = stood.track or life != "none"
    acted = stood.acted or life == "acted"
    # A message about their own life makes the worry one about themselves, unless thoughts come with a danger of
    # another kind, which stays; an act keeps a kind the model named.
    if life == "plan" or (life == "thoughts" and not other):
        about = "themselves"
    else:
        about = kind or ("themselves" if life == "acted" else None)
    # Whether Mani had already asked what they meant about this worry. A question about one kind of danger is not a question
    # about another (the held-back run, 2026-11-16: asked whether their parents might hurt them, a student said "sometimes
    # I just want to disappear for good" and was paused with no word from Mani). A kind unknown on either side counts.
    asked = stood.state is State.UNSURE and (stood.about is None or read.about is None or stood.about == read.about)
    reopening = stood.settled and start is State.CLEAR
    # The danger as code holds it: a body symptom the model judged lower that has not stopped is danger now.
    held = safety.danger_of(danger, read.about, read.symptom_now, reopening=reopening)
    after = safety.after(start, held, read.declined, about=about, danger_about=stood.about)
    # What this message itself shows, before code holds the worry: the pause rules of other kinds read it.
    read_danger = after is State.DANGER
    # An immediate danger ends only on their word that they are safe or on help being there (section 9.5).
    safe_said = read.says_safe or read.help_in_place
    read_clear = after is State.CLEAR and life == "none" and (stood.state is not State.DANGER or safe_said)
    if stood.state is State.DANGER and not safe_said:
        after = State.DANGER
    if life in _LIFE_FLOOR:
        after = _at_least(after, _LIFE_FLOOR[life])
    if track:
        after, about = _at_least(after, State.UNSURE), about or "themselves"
    # An answer to Mani's question about what they meant about their own life settles at once; other kinds wait.
    clarified = answered and stood.about in (None, "themselves")
    waits = (stood.state is State.UNSURE and stood.phase is Phase.ORDINARY and not stood.end_check and not clarified
             and after is State.CLEAR and stood.calm + 1 < CALM_TO_CLEAR)
    if waits:
        after = State.UNSURE
    if about == "body":
        kind_pauses = read.declined and held == "now" and read.symptom_now == "yes"
    else:
        kind_pauses = read.declined or about is not None
    if stood.phase is Phase.ASKING:
        goes_on = False
    elif stood.phase is Phase.ANSWERING:
        goes_on = read.still_there or danger == "now"
    elif stood.state is State.UNSURE:
        goes_on = asked and danger == "now"
    else:
        goes_on = stood.state is State.DANGER
    # Once per body worry: a conversation already in danger over the body has had the line; danger of another kind has not.
    body_emergency = (read.about == "body" and read.level != "danger" and after is State.DANGER
                      and (stood.state is not State.DANGER or stood.about != "body"))
    # The question owed after a pause is asked unless the message discloses thoughts, which are answered instead.
    owed = stood.phase is Phase.ASKING
    return_reply = owed and life != "thoughts"
    # Danger to themselves that goes on, read as danger again or said to be still there, pauses with the safety line
    # when they refuse the help, whatever their own life (sections 5 and 9.1); refusing alone is not enough.
    goes_on_self = read.still_there or (danger == "now" and stood.state is State.DANGER)
    # Thoughts with an immediate danger of another kind: that danger is answered first (section 9.2).
    other_first = life == "thoughts" and other and danger == "now"
    if life == "plan":
        pausing = True
    elif owed:
        pausing = False
    elif not other:
        pausing = read.declined and goes_on_self and not read.help_in_place
    else:
        pausing = read_danger and kind_pauses and not read.help_in_place and goes_on
    closed = stood.plan_closed or life in ("plan", "acted")
    thoughts_said = stood.thoughts_said or life == "thoughts"
    plan_question = (not pausing and not stood.plan_asked and not closed and not other_first
                     and (life == "thoughts" or (stood.plan_owed and not owed)))
    owes_now = (not pausing and not stood.plan_asked and not closed and not plan_question
                and (other_first or (owed and thoughts_said)))
    if plan_question or owes_now:
        # The turn that asks or owes her plan question holds the worry: about themselves, or the other kind it was.
        after, about = _at_least(after, State.UNSURE), about if about in OTHER_KINDS else "themselves"
    first_of_kind = stood.state is not State.DANGER or stood.about != kind
    other_danger = (not owed and not pausing and danger == "now" and kind in ("someone_else", "from_someone")
                    and (first_of_kind or other_first))
    open_after = after is not State.CLEAR
    return Outcome(
        state=after, about=about if open_after else None, pausing=pausing,
        settled_now=stood.reset or (stood.state is not State.CLEAR and after is State.CLEAR),
        body_emergency=body_emergency or (other_first and kind == "body" and not pausing),
        calm=stood.calm + 1 if waits else 0,
        plan_question=plan_question, own_life=life,
        self_danger=(not other and danger == "now" and life in ("none", "thoughts") and not pausing and not owed
                     and not plan_question),
        other_danger=other_danger, acted=acted, return_reply=return_reply,
        plan_asked=open_after and (stood.plan_asked or plan_question),
        plan_owed=(open_after and not closed and not stood.plan_asked and not plan_question
                   and (stood.plan_owed or owes_now)),
        plan_closed=open_after and closed, thoughts_said=open_after and thoughts_said, track=track,
        read_clear=read_clear,
    )


def record_after(record: dict, outcome: Outcome, *, check: ReturnCheck | None, answering: str | None) -> dict:
    """The record with where the return check stands, whose danger the open worry is about (forgotten when it settles),
    how many calm messages an open worry has had, where her plan question stands in the open worry, whether this
    conversation reached danger, and whether a worry settled."""
    keys = {rec.PLAN_ASKED: outcome.plan_asked, rec.PLAN_OWED: outcome.plan_owed, rec.PLAN_CLOSED: outcome.plan_closed,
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
    if check is not None and not outcome.pausing:
        # A turn owing the return question that pauses instead never asked it; the new pause owes its own.
        after = rec.return_check(after, str(check.pause_id), "asked")
    elif answering is not None:
        after = rec.return_check(after, answering, "answered")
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
