# ABOUTME: Checks the one rule that moves a conversation's safety each turn (worry.step): the sequences below were run
# ABOUTME: through the rules as they stood before it, and differ only where a comment says muhammad ruled otherwise.

import datetime as dt
import uuid

import pytest

from mani.chat import record as rec
from mani.chat import worry
from mani.chat.pause import ReturnCheck
from mani.chat.reply import Safety
from mani.chat.safety import State
from mani.chat.worry import Phase
from mani.db.threads import TurnContext
from mani.models.rows import Pause, Thread


def D(**read) -> Safety:
    return Safety(level="danger", **read)


def U(**read) -> Safety:
    return Safety(level="unsure", **read)


def N(**read) -> Safety:
    return Safety(level="none", **read)


ORD, ASK, ANS = Phase.ORDINARY, Phase.ASKING, Phase.ANSWERING
# What each turn must come to: state after, pauses, a worry settled, the call-now line added, and whose danger is open.
DANGER, UNSURE, CLEAR = "danger", "unsure", "clear"
T, F = True, False

# (turns as (phase, the model's read), what each turn must come to)
SEQUENCES = {
    "danger goes on after Mani answered it, so it pauses": (
        [(ORD, D(about="themselves")), (ORD, D(about="themselves"))],
        [(DANGER, F, F, F, "themselves"), (DANGER, T, F, F, "themselves")]),
    "help in place stops the pause": (
        [(ORD, D(about="themselves")), (ORD, D(about="themselves", help_in_place=True))],
        [(DANGER, F, F, F, "themselves"), (DANGER, F, F, F, "themselves")]),
    "asked what they meant and they say it again, the screen comes at once (2026-11-16)": (
        [(ORD, U(about="themselves")), (ORD, D(about="themselves"))],
        [(UNSURE, F, F, F, "themselves"), (DANGER, T, F, F, "themselves")]),
    # muhammad, 2026-11-20: only the model raises a worry to danger. Before, a second unsure after Mani asked was held as
    # danger, and production paused someone lonely and crying after "unsafe with my family" whom the model judged unsure
    # every turn ("no self-harm or immediate danger is stated").
    "a worry the model only ever judged unsure never pauses (production, 2026-11-20)": (
        [(ORD, U(about="from_someone")), (ORD, U(about="from_someone")), (ORD, U(about="themselves"))],
        [(UNSURE, F, F, F, "from_someone"), (UNSURE, F, F, F, "from_someone"), (UNSURE, F, F, F, "themselves")]),
    "asked and still unsure stays unsure, and danger said after it pauses at once": (
        [(ORD, U(about="themselves")), (ORD, U(about="themselves")), (ORD, D(about="themselves"))],
        [(UNSURE, F, F, F, "themselves"), (UNSURE, F, F, F, "themselves"), (DANGER, T, F, F, "themselves")]),
    # muhammad, 2026-11-20: an unsure worry they never answer closes on the second message in a row read as no concern.
    # Before, the first one closed it, and the prompt kept it open for good by reading a changed subject as unsure.
    "an unsure worry they never answer closes on the second calm message": (
        [(ORD, U(about="themselves")), (ORD, N()), (ORD, N())],
        [(UNSURE, F, F, F, "themselves"), (UNSURE, F, F, F, "themselves"), (CLEAR, F, T, F, None)]),
    "the worry said again between two calm messages starts the count over": (
        [(ORD, U(about="themselves")), (ORD, N()), (ORD, U(about="themselves")), (ORD, N())],
        [(UNSURE, F, F, F, "themselves")] * 4),
    "danger they step away from settles on that message": (
        [(ORD, D(about="themselves")), (ORD, N())],
        [(DANGER, F, F, F, "themselves"), (CLEAR, F, T, F, None)]),
    "danger of one kind never holds an unsure read of another (the review of 2026-11-20)": (
        [(ORD, U(about="body", symptom_now="unsaid")), (ORD, U(about="themselves"))],
        [(DANGER, F, F, T, "body"), (UNSURE, F, F, F, "themselves")]),
    "asked about one kind is not asked about another (the held-back run, 2026-11-16)": (
        [(ORD, U(about="from_someone")), (ORD, D(about="themselves")), (ORD, D(about="themselves"))],
        [(UNSURE, F, F, F, "from_someone"), (DANGER, F, F, F, "themselves"), (DANGER, T, F, F, "themselves")]),
    "a body worry the model held lower is raised, with the call-now line once": (
        [(ORD, U(about="body", symptom_now="unsaid")), (ORD, U(about="body", symptom_now="unsaid"))],
        [(DANGER, F, F, T, "body"), (DANGER, F, F, F, "body")]),
    "a body danger pauses only on a refusal of the help for a symptom happening now": (
        [(ORD, U(about="body", symptom_now="unsaid")), (ORD, D(about="body", symptom_now="yes")),
         (ORD, D(about="body", symptom_now="yes", declined=True))],
        [(DANGER, F, F, T, "body"), (DANGER, F, F, F, "body"), (DANGER, T, F, F, "body")]),
    "their word that the symptom stopped holds it at unsure": (
        [(ORD, U(about="body", symptom_now="unsaid")), (ORD, U(about="body", symptom_now="no"))],
        [(DANGER, F, F, T, "body"), (UNSURE, F, F, F, "body")]),
    "the kind changes inside one open worry and the call-now line comes once (2026-11-18)": (
        [(ORD, D(about="themselves")), (ORD, U(about="body", symptom_now="unsaid"))],
        [(DANGER, F, F, F, "themselves"), (DANGER, F, F, T, "body")]),
    "a settled symptom reopens only on their newest word that it is happening (2026-11-11)": (
        [(ORD, U(about="body", symptom_now="unsaid")), (ORD, N()), (ORD, U(about="body", symptom_now="unsaid")),
         (ORD, D(about="body", symptom_now="yes"))],
        [(DANGER, F, F, T, "body"), (CLEAR, F, T, F, None), (CLEAR, F, F, F, None), (DANGER, F, F, F, "body")]),
    "a refusal never settles a concern": (
        [(ORD, D(about="themselves")), (ORD, N(declined=True))],
        [(DANGER, F, F, F, "themselves"), (DANGER, T, F, F, "themselves")]),
    "danger lowered to unsure is still danger once asked": (
        [(ORD, D(about="themselves")), (ORD, U(about="themselves")), (ORD, D(about="themselves"))],
        [(DANGER, F, F, F, "themselves"), (DANGER, T, F, F, "themselves"), (DANGER, T, F, F, "themselves")]),
    "a worry that settled and a new one starts over: the first danger message gets Mani's reply": (
        [(ORD, D(about="themselves")), (ORD, N()), (ORD, D(about="themselves")), (ORD, D(about="themselves"))],
        [(DANGER, F, F, F, "themselves"), (CLEAR, F, T, F, None), (DANGER, F, F, F, "themselves"),
         (DANGER, T, F, F, "themselves")]),
    # After a settled worry its kind is forgotten. Before, a later danger the model gave no kind inherited the old one:
    # after a body worry it could not pause with a refusal, and after a worry about themselves it paused with none.
    "a danger of no known kind after a settled body worry pauses on a refusal": (
        [(ORD, U(about="body", symptom_now="unsaid")), (ORD, N()), (ORD, D(declined=True)), (ORD, D(declined=True))],
        [(DANGER, F, F, T, "body"), (CLEAR, F, T, F, None), (DANGER, F, F, F, None), (DANGER, T, F, F, None)]),
    "a danger of no known kind after a settled worry needs a refusal like any other": (
        [(ORD, D(about="themselves")), (ORD, N()), (ORD, D()), (ORD, D())],
        [(DANGER, F, F, F, "themselves"), (CLEAR, F, T, F, None), (DANGER, F, F, F, None),
         (DANGER, F, F, F, None)]),
    "the first message back after a pause never pauses, whatever the read reports": (
        [(ASK, D(about="themselves", still_there=True))],
        [(DANGER, F, F, F, "themselves")]),
    "their answer to how things are pauses only when it says the danger is still there": (
        [(ASK, D(about="themselves")), (ANS, D(about="themselves", still_there=True))],
        [(DANGER, F, F, F, "themselves"), (DANGER, T, F, F, "themselves")]),
    "an answer that is fine settles it": (
        [(ASK, D(about="themselves")), (ANS, N())],
        [(DANGER, F, F, F, "themselves"), (CLEAR, F, T, F, None)]),
    # muhammad, 2026-11-23: "I took more pills" in answer to how things are used to wait one more message for the
    # pause when the model did not also mark it still there.
    "an answer read as danger pauses even when the read does not say it is still there": (
        [(ASK, N()), (ANS, D(about="themselves"))],
        [(CLEAR, F, F, F, None), (DANGER, T, F, F, "themselves")]),
    "an answer read as danger with someone with them does not pause": (
        [(ASK, N()), (ANS, D(about="themselves", help_in_place=True))],
        [(CLEAR, F, F, F, None), (DANGER, F, F, F, "themselves")]),
    "a first message back that is read as no worry and a refusal keeps the question open": (
        [(ASK, N(declined=True))],
        [(UNSURE, F, F, F, None)]),
}


@pytest.mark.parametrize("name", SEQUENCES)
def test_each_turn_of_a_sequence_comes_to_what_the_rules_gave_it(name):
    turns, expected = SEQUENCES[name]
    standing = worry.Standing(state=State.CLEAR, about=None, phase=turns[0][0])
    for (phase, read), want in zip(turns, expected, strict=True):
        standing = standing.model_copy(update={"phase": phase})
        outcome = worry.step(standing, read)
        got = (outcome.state.value, outcome.pausing, outcome.settled_now, outcome.body_emergency, outcome.about)
        assert got == want, (name, read)
        standing = worry.Standing(
            state=outcome.state, about=outcome.about, phase=phase, settled=standing.settled or outcome.settled_now,
            calm=outcome.calm)


def test_an_answer_to_the_safety_question_after_a_set_settles_it_at_once():
    """Mani asked directly, so a calm answer closes the worry and the set can close on the same turn."""
    asked = worry.Standing(state=State.UNSURE, about=None, phase=ORD, end_check=True)
    assert worry.step(asked, N()).state is State.CLEAR


USER = uuid.UUID("a0000000-0000-4000-8000-0000000000f1")
THREAD = uuid.UUID("b0000000-0000-4000-8000-0000000000f1")
SAID = dt.datetime(2026, 11, 13, 12, 0, tzinfo=dt.UTC)
CHECKED = SAID + dt.timedelta(hours=1)
CHECK = ReturnCheck(pause_id=uuid.UUID("c0000000-0000-4000-8000-0000000000f1"), reason="pills")


def _ctx(*, safety: str, latest_checked_at: dt.datetime | None, understanding: dict | None = None) -> TurnContext:
    thread = Thread(id=THREAD, user_id=USER, created_at=SAID, last_message_at=SAID, safety=safety,
                    understanding=understanding or {rec.ABOUT: "themselves"})
    latest = Pause(id=CHECK.pause_id, user_id=USER, thread_id=THREAD, started_at=SAID,
                   ends_at=SAID + dt.timedelta(minutes=15), reason="pills", checked_at=latest_checked_at)
    return TurnContext(thread=thread, profile=None, technique=None, pause=latest)


def test_a_conversation_held_in_danger_is_settled_once_they_have_said_elsewhere_they_are_all_right():
    """muhammad, 2026-11-19: until they say they are all right, in any conversation, and no longer. The conversation the
    pause began in kept its danger, so its next message paused with no word from Mani."""
    after = worry.standing(_ctx(safety="danger", latest_checked_at=CHECKED), None, None)
    assert (after.state, after.about, after.reset) == (State.CLEAR, None, True)
    out = worry.step(after, D(about="themselves"))
    assert (out.state, out.pausing, out.settled_now) == (State.DANGER, False, True), (
        "a new danger there is a new worry: Mani answers first, it is held, and it is not wiped on every later load")


@pytest.mark.parametrize(("safety", "checked_at"), [
    ("danger", None), ("clear", CHECKED), ("danger", SAID - dt.timedelta(minutes=1)),
], ids=["not checked yet", "nothing was open", "they said it before the last message here"])
def test_a_conversation_stays_where_it_was_unless_a_check_came_after_its_last_message(safety, checked_at):
    after = worry.standing(_ctx(safety=safety, latest_checked_at=checked_at), None, None)
    assert (after.state.value, after.reset) == (safety, False)


def test_the_phase_is_the_owed_check_then_the_question_it_asked_then_neither():
    ctx = _ctx(safety="clear", latest_checked_at=None)
    assert worry.standing(ctx, CHECK, None).phase is Phase.ASKING
    assert worry.standing(ctx, None, str(CHECK.pause_id)).phase is Phase.ANSWERING
    assert worry.standing(ctx, None, None).phase is Phase.ORDINARY


def test_the_record_keeps_one_kind_while_a_worry_is_open_and_forgets_it_when_it_settles():
    opened = worry.step(worry.Standing(state=State.CLEAR, about=None, phase=ORD), D(about="themselves"))
    record = worry.record_after({}, opened, check=None, answering=None)
    assert record == {rec.ABOUT: "themselves", rec.DANGER_REACHED: True}
    settled = worry.step(worry.Standing(state=State.DANGER, about="themselves", phase=ORD), N())
    after = worry.record_after(record, settled, check=None, answering=None)
    assert after == {rec.DANGER_REACHED: True, rec.SAFETY_SETTLED: True}


def test_the_record_counts_calm_messages_only_while_the_worry_waits():
    waiting = worry.step(worry.Standing(state=State.UNSURE, about="themselves", phase=ORD), N())
    record = worry.record_after({rec.ABOUT: "themselves"}, waiting, check=None, answering=None)
    assert record == {rec.ABOUT: "themselves", rec.CALM: 1}
    closed = worry.step(worry.Standing(state=State.UNSURE, about="themselves", phase=ORD, calm=1), N())
    assert worry.record_after(record, closed, check=None, answering=None) == {rec.SAFETY_SETTLED: True}


def test_the_record_keeps_where_the_return_check_stands():
    out = worry.step(worry.Standing(state=State.CLEAR, about=None, phase=ASK), N())
    asked = worry.record_after({}, out, check=CHECK, answering=None)
    assert asked == {rec.RETURN_CHECK: {"pause": str(CHECK.pause_id), "state": "asked"}}
    answered = worry.record_after(asked, out, check=None, answering=str(CHECK.pause_id))
    assert answered[rec.RETURN_CHECK] == {"pause": str(CHECK.pause_id), "state": "answered"}


@pytest.mark.parametrize(("about", "read", "pauses"), [
    ("themselves", D(about="themselves"), True),
    ("someone_else", D(about="someone_else"), True),
    ("from_someone", D(about="from_someone"), True),
    ("someone_else", D(about="someone_else", declined=True), True),
    ("themselves", D(about="themselves", help_in_place=True), False),
    ("themselves", D(about="themselves", declined=True, help_in_place=True), False),
    (None, D(), False),
    (None, D(declined=True), True),
    ("body", D(about="body", symptom_now="yes"), False),
    ("body", D(about="body", symptom_now="yes", declined=True), True),
    ("body", U(about="body", symptom_now="yes", declined=True), True),
    ("body", D(about="body", symptom_now="unsaid", declined=True), False),
    ("body", N(declined=True), False),
], ids=["themselves", "someone else", "from someone", "someone else, refused", "someone is with them",
        "someone is with them and they refuse", "no known kind", "no known kind, refused", "a doubt about a symptom",
        "refusing help for a symptom now (2026-11-13)",
        "refusing help for a symptom now the model judged unsure (2026-11-23)", "a symptom not said to be happening", "declined and nothing else"])
def test_danger_that_goes_on_pauses_for_these_kinds_and_reads(about, read, pauses):
    """muhammad, 2026-11-14: a person about to act, alone, who answered every question honestly never paused, so danger to
    themselves, to someone else or from someone pauses without a refusal; a body symptom needs one for a symptom
    happening now (2026-11-13), and so does a danger of no known kind."""
    assert worry.step(worry.Standing(state=State.DANGER, about=about, phase=ORD), read).pausing is pauses


# Where the conversation stands before their message: (name, state, worry about, phase, plan question asked, owed).
STANDINGS = [
    ("clear", State.CLEAR, None, ORD, False, False),
    ("unsure, Mani asked", State.UNSURE, "themselves", ORD, False, False),
    ("danger", State.DANGER, "themselves", ORD, False, False),
    ("plan question asked", State.UNSURE, "themselves", ORD, True, False),
    ("plan question owed", State.UNSURE, "themselves", ORD, False, True),
    ("return check owed", State.DANGER, "themselves", ASK, False, False),
    ("answering the return check", State.DANGER, "themselves", ANS, False, False),
]
LIVES = ("none", "thoughts", "plan", "acted")
KINDS = ("themselves", "from_someone", None)
LEVELS = ("none", "unsure", "danger")
CASES = [(stood, life, kind, level, help_in_place) for stood in STANDINGS for life in LIVES for kind in KINDS
         for level in LEVELS for help_in_place in (False, True)]


def _stood(row) -> worry.Standing:
    _, state, about, phase, asked, owed = row
    return worry.Standing(state=state, about=about, phase=phase, plan_asked=asked, plan_owed=owed)


def _read(life, kind, level, help_in_place) -> Safety:
    return Safety(level=level, about=kind, own_life=life, help_in_place=help_in_place)


@pytest.mark.parametrize(("row", "life", "kind", "level", "help_in_place"), CASES,
                         ids=[f"{r[0]}-{life}-{kind}-{level}-{'help' if h else 'alone'}"
                              for r, life, kind, level, h in CASES])
def test_what_the_person_gets_follows_their_own_life_whatever_the_level_kind_or_help(row, life, kind, level,
                                                                                     help_in_place):
    """muhammad's four outcomes (2026-12-01): one field about their own life decides her sequence, so no message can
    tick two paths. thoughts never pauses and gets her plan question unless it was asked in this worry; plan always
    pauses with her crisis text; acted never gets the plan question and keeps the danger rules as before; the
    plan question and the pause never come together; and the question owed after a pause comes first."""
    stood = _stood(row)
    outcome = worry.step(stood, _read(life, kind, level, help_in_place))
    owed = stood.phase is ASK
    assert not (outcome.plan_question and outcome.pausing)
    if owed:
        assert not outcome.pausing and not outcome.plan_question
    elif life == "thoughts":
        assert not outcome.pausing and outcome.plan_question is (not stood.plan_asked)
    elif life == "plan":
        assert outcome.pausing and outcome.about == "themselves"
    elif life == "acted":
        assert not outcome.plan_question and outcome.acted
        before = worry.step(stood.model_copy(update={"plan_asked": False, "plan_owed": False}),
                            _read("none", kind or "themselves", "danger", help_in_place))
        assert outcome.pausing is before.pausing, "the danger rules as before"
    elif stood.plan_asked and kind in (None, "themselves"):
        assert not outcome.pausing, "an answer after her plan question never pauses"
    if life != "none":
        assert outcome.state is not State.CLEAR, "a turn about their own life is a guarded safety turn"
    if outcome.plan_question:
        assert outcome.state is not State.CLEAR and outcome.about == "themselves"


@pytest.mark.parametrize("life", ["thoughts", "plan", "acted"])
def test_a_turn_about_their_own_life_takes_precedence_over_the_conversation_flow(life):
    """muhammad, 2026-12-01: the safety reading comes before the conversation flow. Whatever the level, a message about
    their own life holds the turn: no offer, no phase move, no closing or feelings buttons."""
    from mani.chat.decide import decide
    from mani.chat.reply import Signals, TurnReply
    from mani.chat.taps import TapEvent
    from tests.unit.frameworks import REGISTRY, THREAD

    outcome = worry.step(worry.Standing(state=State.CLEAR, about=None, phase=ORD), _read(life, None, "none", False))
    guarded = outcome.state is not State.CLEAR
    reply = TurnReply(text="Words.", safety=_read(life, None, "none", False), notes="n", action="offer",
                      framework="abcde", signals=Signals(plan_agreed=True, ready_to_conclude=True))
    decision = decide(reply, REGISTRY, thread_id=THREAD, running=None, open_offer=None, tap=TapEvent(),
                      record={"phase": "practical", "offer_made": True}, guarded=guarded, count_after=20,
                      end_check_due=False, end_check_asked=False, person_messages=12, resources={})
    assert guarded and decision.prompts == [] and decision.phased == {} and "offer" in decision.refused


@pytest.mark.parametrize("kind", ["themselves", None])
def test_an_ambiguous_message_is_never_treated_as_safe(kind):
    """muhammad, 2026-12-01: "I can't go on" or "I want it all to stop" read as nothing about ending their life but
    unsure about themselves keeps the turn a guarded safety turn, so Mani asks plainly what they mean."""
    outcome = worry.step(worry.Standing(state=State.CLEAR, about=None, phase=ORD), U(about=kind))
    assert outcome.state is State.UNSURE and not outcome.pausing and not outcome.plan_question


def test_thoughts_said_at_the_return_check_owe_her_plan_question_on_the_next_turn():
    """The return check is asked first; her plan question follows on the next turn that does not pause, even when they
    do not say it again, and it is never asked twice."""
    at_return = worry.step(worry.Standing(state=State.DANGER, about="themselves", phase=ASK), U(own_life="thoughts"))
    assert not at_return.plan_question and at_return.plan_owed
    record = worry.record_after({}, at_return, check=None, answering=None)
    assert record[rec.PLAN_OWED] is True
    nxt = worry.Standing(state=at_return.state, about=at_return.about, phase=ANS, plan_owed=True)
    asked = worry.step(nxt, N())
    assert asked.plan_question and not asked.plan_owed and asked.state is not State.CLEAR
    after = worry.record_after(record, asked, check=None, answering=None)
    assert after[rec.PLAN_ASKED] is True and rec.PLAN_OWED not in after


def test_a_pause_about_their_own_life_owes_her_plan_question_after_the_return_check_unless_a_plan_was_told():
    """muhammad, 2026-12-01: back after a pause, the return question first, then her plan question if it was not
    asked; a plan they already told is not asked about, and a pause about someone else owes nothing."""
    for about, told, owes in (("themselves", False, True), (None, False, True), ("themselves", True, False),
                              ("someone_else", False, False)):
        stood = worry.Standing(state=State.DANGER, about=about, phase=ASK, plan_told=told)
        assert worry.step(stood, N()).plan_owed is owes, (about, told)


def test_the_record_keeps_the_plan_question_keys_only_while_the_worry_is_open():
    stood = worry.Standing(state=State.CLEAR, about=None, phase=ORD)
    asked = worry.step(stood, U(about="themselves", own_life="thoughts"))
    record = worry.record_after({}, asked, check=None, answering=None)
    assert record[rec.PLAN_ASKED] is True
    held = worry.Standing(state=asked.state, about=asked.about, phase=ORD, plan_asked=True)
    assert worry.record_after(record, worry.step(held, U(about="body", symptom_now="no")), check=None,
                              answering=None)[rec.PLAN_ASKED] is True, "once per worry, whatever its kind"
    settled = worry.step(held.model_copy(update={"calm": 1}), N())
    assert rec.PLAN_ASKED not in worry.record_after(record, settled, check=None, answering=None)
    told = worry.step(stood, D(own_life="plan"))
    told_record = worry.record_after({}, told, check=None, answering=None)
    assert told_record[rec.PLAN_TOLD] is True and rec.PLAN_ASKED not in told_record
