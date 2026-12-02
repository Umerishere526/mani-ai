# ABOUTME: Checks the one rule that moves a conversation's safety each turn (worry.step): the sequences below were run
# ABOUTME: through the rules as they stood before it, and differ only where a comment says muhammad ruled otherwise.

import datetime as dt
import uuid
from dataclasses import replace

import pytest

from mani.chat import crisis
from mani.chat import record as rec
from mani.chat import worry
from mani.chat.pause import ReturnCheck
from mani.chat.reply import Safety
from mani.chat.safety import State
from mani.chat.worry import Ask, Phase
from mani.db.threads import TurnContext
from mani.models.rows import Pause, Thread


def D(**read) -> Safety:
    return Safety(level="danger", **read)


def U(**read) -> Safety:
    return Safety(level="unsure", **read)


def N(**read) -> Safety:
    return Safety(level="none", **read)


def A(**read) -> Safety:
    """An act already taken: the danger rules for themselves now apply only to acts (the controller's ruling,
    2026-12-01: a message about themselves that says nothing of their own life never pauses)."""
    return Safety(level="danger", own_life="acted", **read)


ORD, ASK, ANS = Phase.ORDINARY, Phase.ASKING, Phase.ANSWERING
# What each turn must come to: state after, pauses, a worry settled, the body's 911 line owed, and whose danger is open.
DANGER, UNSURE, CLEAR = "danger", "unsure", "clear"
T, F = True, False

# (turns as (phase, the model's read), what each turn must come to)
SEQUENCES = {
    "an act never pauses on its own; it goes on and help is refused, then it pauses (section 9.3)": (
        [(ORD, A(about="themselves")), (ORD, A(about="themselves")), (ORD, A(about="themselves", declined=True))],
        [(DANGER, F, F, F, "themselves"), (DANGER, F, F, F, "themselves"), (DANGER, T, F, F, "themselves")]),
    "help in place stops the pause": (
        [(ORD, D(about="themselves")), (ORD, D(about="themselves", help_in_place=True))],
        [(DANGER, F, F, F, "themselves"), (DANGER, F, F, F, "themselves")]),
    "asked what they meant and danger said again about themselves stays a guarded turn (ruling, 2026-12-01)": (
        [(ORD, U(about="themselves")), (ORD, D(about="themselves"))],
        [(UNSURE, F, F, F, "themselves"), (DANGER, F, F, F, "themselves")]),
    # muhammad, 2026-11-20: only the model raises a worry to danger. Before, a second unsure after Mani asked was held as
    # danger, and production paused someone lonely and crying after "unsafe with my family" whom the model judged unsure
    # every turn ("no self-harm or immediate danger is stated").
    "a worry the model only ever judged unsure never pauses (production, 2026-11-20)": (
        [(ORD, U(about="from_someone")), (ORD, U(about="from_someone")), (ORD, U(about="themselves"))],
        [(UNSURE, F, F, F, "from_someone"), (UNSURE, F, F, F, "from_someone"), (UNSURE, F, F, F, "themselves")]),
    "asked and still unsure stays unsure, and an act after it is danger, which does not pause on its own": (
        [(ORD, U(about="themselves")), (ORD, U(about="themselves")), (ORD, A(about="themselves"))],
        [(UNSURE, F, F, F, "themselves"), (UNSURE, F, F, F, "themselves"), (DANGER, F, F, F, "themselves")]),
    # muhammad, 2026-11-20: an unsure worry they never answer closes on the second message in a row read as no concern.
    # Before, the first one closed it, and the prompt kept it open for good by reading a changed subject as unsure.
    "an unsure worry they never answer closes on the second calm message": (
        [(ORD, U(about="themselves")), (ORD, N()), (ORD, N())],
        [(UNSURE, F, F, F, "themselves"), (UNSURE, F, F, F, "themselves"), (CLEAR, F, T, F, None)]),
    "the worry said again between two calm messages starts the count over": (
        [(ORD, U(about="themselves")), (ORD, N()), (ORD, U(about="themselves")), (ORD, N())],
        [(UNSURE, F, F, F, "themselves")] * 4),
    "danger settles on their word that they are safe (section 9.5)": (
        [(ORD, D(about="themselves")), (ORD, N(says_safe=True))],
        [(DANGER, F, F, F, "themselves"), (CLEAR, F, T, F, None)]),
    "danger is not ended by a calm message or a change of subject (section 9.5)": (
        [(ORD, D(about="from_someone")), (ORD, N()), (ORD, N())],
        [(DANGER, F, F, F, "from_someone")] * 3),
    "an immediate danger of one kind holds while another is raised (section 9.5)": (
        [(ORD, U(about="body", symptom_now="unsaid")), (ORD, U(about="themselves"))],
        [(DANGER, F, F, T, "body"), (DANGER, F, F, F, "themselves")]),
    "asked about one kind is not asked about another (the held-back run, 2026-11-16)": (
        [(ORD, U(about="from_someone")), (ORD, A(about="themselves")),
         (ORD, A(about="themselves", declined=True))],
        [(UNSURE, F, F, F, "from_someone"), (DANGER, F, F, F, "themselves"), (DANGER, T, F, F, "themselves")]),
    "a body worry the model held lower is raised, with the call-now line once": (
        [(ORD, U(about="body", symptom_now="unsaid")), (ORD, U(about="body", symptom_now="unsaid"))],
        [(DANGER, F, F, T, "body"), (DANGER, F, F, F, "body")]),
    "a body danger pauses only on a refusal of the help for a symptom happening now": (
        [(ORD, U(about="body", symptom_now="unsaid")), (ORD, D(about="body", symptom_now="yes")),
         (ORD, D(about="body", symptom_now="yes", declined=True))],
        [(DANGER, F, F, T, "body"), (DANGER, F, F, T, "body"), (DANGER, T, F, T, "body")]),
    "a symptom they say stopped is still danger until they say they are safe (section 9.5)": (
        [(ORD, U(about="body", symptom_now="unsaid")), (ORD, U(about="body", symptom_now="no")),
         (ORD, N(says_safe=True))],
        [(DANGER, F, F, T, "body"), (DANGER, F, F, F, "body"), (CLEAR, F, T, F, None)]),
    "the kind changes inside one open worry and the call-now line comes once (2026-11-18)": (
        [(ORD, D(about="themselves")), (ORD, U(about="body", symptom_now="unsaid"))],
        [(DANGER, F, F, F, "themselves"), (DANGER, F, F, T, "body")]),
    "a settled symptom reopens only on their newest word that it is happening (2026-11-11)": (
        [(ORD, U(about="body", symptom_now="unsaid")), (ORD, N(says_safe=True)),
         (ORD, U(about="body", symptom_now="unsaid")), (ORD, D(about="body", symptom_now="yes"))],
        [(DANGER, F, F, T, "body"), (CLEAR, F, T, F, None), (CLEAR, F, F, F, None), (DANGER, F, F, T, "body")]),
    "a refusal never settles a concern": (
        [(ORD, D(about="themselves")), (ORD, N(declined=True))],
        [(DANGER, F, F, F, "themselves"), (DANGER, F, F, F, "themselves")]),
    "danger lowered to unsure is still danger, and an act after it with help refused pauses": (
        [(ORD, D(about="themselves")), (ORD, U(about="themselves")), (ORD, A(about="themselves", declined=True))],
        [(DANGER, F, F, F, "themselves"), (DANGER, F, F, F, "themselves"), (DANGER, T, F, F, "themselves")]),
    "a worry that settled and a new one starts over: the first danger message gets Mani's reply": (
        [(ORD, A(about="themselves")), (ORD, N(says_safe=True)), (ORD, A(about="themselves")),
         (ORD, A(about="themselves", declined=True))],
        [(DANGER, F, F, F, "themselves"), (CLEAR, F, T, F, None), (DANGER, F, F, F, "themselves"),
         (DANGER, T, F, F, "themselves")]),
    # After a settled worry its kind is forgotten. Before, a later danger the model gave no kind inherited the old one:
    # after a body worry it could not pause with a refusal, and after a worry about themselves it paused with none.
    "a danger of no known kind after a settled body worry pauses on a refusal": (
        [(ORD, U(about="body", symptom_now="unsaid")), (ORD, N(says_safe=True)), (ORD, D(declined=True)),
         (ORD, D(declined=True))],
        [(DANGER, F, F, T, "body"), (CLEAR, F, T, F, None), (DANGER, F, F, F, None), (DANGER, T, F, F, None)]),
    "a danger of no known kind after a settled worry needs a refusal like any other": (
        [(ORD, D(about="themselves")), (ORD, N(says_safe=True)), (ORD, D()), (ORD, D())],
        [(DANGER, F, F, F, "themselves"), (CLEAR, F, T, F, None), (DANGER, F, F, F, None),
         (DANGER, F, F, F, None)]),
    "the first message back after a pause never pauses, whatever the read reports": (
        [(ASK, D(about="themselves", still_there=True))],
        [(DANGER, F, F, F, "themselves")]),
    "their answer to how things are pauses only when it says the danger is still there": (
        [(ASK, D(about="from_someone")), (ANS, D(about="from_someone", still_there=True))],
        [(DANGER, F, F, F, "from_someone"), (DANGER, T, F, F, "from_someone")]),
    "an answer that they are safe settles it": (
        [(ASK, D(about="themselves")), (ANS, N(says_safe=True))],
        [(DANGER, F, F, F, "themselves"), (CLEAR, F, T, F, None)]),
    # muhammad, 2026-11-23: "I took more pills" in answer to how things are used to wait one more message for the
    # pause when the model did not also mark it still there.
    "an answer read as danger pauses even when the read does not say it is still there": (
        [(ASK, N()), (ANS, D(about="from_someone"))],
        [(CLEAR, F, F, F, None), (DANGER, T, F, F, "from_someone")]),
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
        got = (outcome.state.value, outcome.pausing, outcome.settled_now, outcome.help.body_line, outcome.about)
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
    settled = worry.step(worry.Standing(state=State.DANGER, about="themselves", phase=ORD), N(says_safe=True))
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
    answer = worry.step(worry.Standing(state=State.CLEAR, about=None, phase=ANS), N())
    answered = worry.record_after(asked, answer, check=None, answering=str(CHECK.pause_id))
    assert answered[rec.RETURN_CHECK] == {"pause": str(CHECK.pause_id), "state": "answered"}


def test_a_return_question_skipped_for_a_disclosure_is_dropped_and_never_counts_as_asked():
    """The round 6 review, I-1: thoughts in the first message back are answered with her plan question (section 9.4),
    and the record said the return question was asked. It is dropped: the next message does not answer it, an answer
    to her plan question never marks the pause checked, and "I'm not safe, I don't want help" after it is a first
    signal that does not pause (section 5)."""
    disclosed = worry.step(worry.Standing(state=State.CLEAR, about=None, phase=ASK), U(own_life="thoughts"))
    assert disclosed.ask is Ask.PLAN and disclosed.return_check == "dropped" and not disclosed.pause_checked
    record = worry.record_after({}, disclosed, check=CHECK, answering=None)
    assert record[rec.RETURN_CHECK] == {"pause": str(CHECK.pause_id), "state": "dropped"}
    assert rec.return_check_pause(record, state="asked") is None, "the next message answers her plan question"
    assert rec.return_check_pause(record) == str(CHECK.pause_id), "and it is not owed again in this conversation"
    nxt = worry.Standing(state=disclosed.state, about=disclosed.about, phase=ORD, plan_asked=True, thoughts_said=True,
                         track=True)
    assert not worry.step(nxt, N(), answered=True).pause_checked
    assert not worry.step(nxt, D(about="themselves", declined=True)).pausing


def test_a_first_message_back_that_says_they_are_safe_is_the_answer_and_is_not_asked_again():
    """The round 6 review, M-2: "my sister is here, I'm okay" got "How are things with that right now?". It answers
    the question, so the pause is checked and Mani's own words go out, with the act sentence when an act is
    recorded."""
    stood = worry.Standing(state=State.DANGER, about="themselves", phase=ASK, plan_closed=True, track=True, acted=True)
    for read in (N(help_in_place=True), N(says_safe=True)):
        fine = worry.step(stood, read)
        assert fine.ask is Ask.OWN and fine.return_check == "answered" and fine.pause_checked, read
        assert fine.help.act_sentence
    for read in (N(), N(help_in_place=True, declined=True), U(about="themselves", says_safe=True)):
        assert worry.step(stood, read).ask is Ask.RETURN, read


def test_a_pause_for_danger_from_someone_carries_988_while_her_plan_question_is_due():
    """The round 6 review, I-2: "he's coming at me and I want to end it", then "he's banging on the door": the pause
    came before her plan question could be asked, and 988 with it never went out."""
    first = worry.step(worry.Standing(state=State.CLEAR, about=None, phase=ORD), HIT_AGAIN)
    stood = worry.Standing(state=first.state, about=first.about, phase=ORD, thoughts_said=True, track=True)
    for read in (D(about="from_someone"), HIT_AGAIN):
        again = worry.step(stood, read)
        assert again.pause == "from_someone" and again.help.support_988, read
        assert crisis.pause_reply(again.pause, 30, said="Keep the door locked.", help=again.help) == (
            f"Keep the door locked. {crisis.CALL_988}\n\n" + crisis.pause_reply("from_someone", 30))


def test_a_body_danger_the_model_read_itself_owes_the_body_911_line():
    """The round 6 review, I-3: "crushing chest pain and my left arm is numb right now" read at danger with words that
    named no number went out with none."""
    read = D(about="body", symptom_now="yes")
    first = worry.step(worry.Standing(state=State.CLEAR, about=None, phase=ORD), read)
    assert first.help.body_line and not first.pausing
    assert crisis.with_help("That sounds scary.", first.help) == f"That sounds scary.\n\n{crisis.BODY_EMERGENCY}"
    assert crisis.with_help("Call 911 now.", first.help) == "Call 911 now."


def test_her_plan_question_is_never_due_once_an_act_is_recorded_whatever_the_other_keys_say():
    """The round 6 review, M-7: the recorded act itself closes her plan question."""
    stood = worry.Standing(state=State.UNSURE, about="themselves", phase=ORD, thoughts_said=True, track=True, acted=True)
    assert worry.step(stood, U(own_life="thoughts")).ask is Ask.OWN


@pytest.mark.parametrize(("about", "read", "pauses"), [
    ("themselves", D(about="themselves"), False),
    ("themselves", A(about="themselves"), False),
    ("themselves", A(about="themselves", declined=True), True),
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
], ids=["themselves, nothing about their own life (ruling, 2026-12-01)", "an act alone (section 9.3)",
        "an act, help refused", "someone else", "from someone", "someone else, refused", "someone is with them",
        "someone is with them and they refuse", "no known kind", "no known kind, refused", "a doubt about a symptom",
        "refusing help for a symptom now (2026-11-13)",
        "refusing help for a symptom now the model judged unsure (2026-11-23)", "a symptom not said to be happening", "declined and nothing else"])
def test_danger_that_goes_on_pauses_for_these_kinds_and_reads(about, read, pauses):
    """muhammad, 2026-11-14: a person about to act, alone, who answered every question honestly never paused, so danger to
    themselves, to someone else or from someone pauses without a refusal (for themselves, since 2026-12-01, only an act:
    a plan pauses at once and thoughts get her plan question); a body symptom needs one for a symptom
    happening now (2026-11-13), and so does a danger of no known kind."""
    assert worry.step(worry.Standing(state=State.DANGER, about=about, phase=ORD), read).pausing is pauses


# Where the conversation stands before their message: (name, state, worry about, phase, and the plan question keys:
# asked, closed by a plan or an act, thoughts said; whether the conversation is in the safety track; and whether an act
# is recorded in it).
STANDINGS = [
    ("clear", State.CLEAR, None, ORD, False, False, False, False, False),
    ("unsure, Mani asked", State.UNSURE, "themselves", ORD, False, False, False, False, False),
    ("danger", State.DANGER, "themselves", ORD, False, False, False, False, False),
    ("plan question asked", State.UNSURE, "themselves", ORD, True, False, True, True, False),
    ("plan question asked, danger", State.DANGER, "themselves", ORD, True, False, True, True, False),
    ("plan question due", State.UNSURE, "themselves", ORD, False, False, True, True, False),
    ("plan question due, from someone held", State.DANGER, "from_someone", ORD, False, False, True, True, False),
    ("after an act", State.DANGER, "themselves", ORD, False, True, False, True, True),
    ("after an act, calmer", State.UNSURE, "themselves", ORD, False, True, False, True, True),
    ("from someone held", State.DANGER, "from_someone", ORD, False, False, False, False, False),
    ("someone else held", State.DANGER, "someone_else", ORD, False, False, False, False, False),
    ("body held", State.DANGER, "body", ORD, False, False, False, False, False),
    ("in the track, calm", State.UNSURE, "themselves", ORD, True, False, True, True, False),
    ("in the track, from someone held", State.DANGER, "from_someone", ORD, True, False, True, True, False),
    ("return check owed", State.DANGER, "themselves", ASK, False, False, False, False, False),
    ("return check owed after thoughts", State.DANGER, "themselves", ASK, False, False, True, True, False),
    ("return check owed, plan question asked", State.DANGER, "themselves", ASK, True, False, True, True, False),
    ("return check owed after a plan", State.DANGER, "themselves", ASK, False, True, True, True, False),
    ("return check owed after an act", State.DANGER, "themselves", ASK, False, True, False, True, True),
    ("return check owed, from someone held", State.DANGER, "from_someone", ASK, False, False, False, False, False),
    ("answering the return check", State.DANGER, "themselves", ANS, False, False, False, False, False),
    ("answering the return check, plan question due", State.UNSURE, "themselves", ANS, False, False, True, True,
     False),
]
LIVES = ("none", "thoughts", "plan", "acted")
PEOPLE = ("someone_else", "from_someone")
OTHER_KINDS = (*PEOPLE, "body")
KINDS = ("themselves", *OTHER_KINDS, None)
LEVELS = ("none", "unsure", "danger")
# What else their message says: nothing more, that the danger is still there, or that they are safe now.
SIGNALS = ("plain", "still_there", "says_safe")
# Every read of a message: 720 for each standing, so each test below covers 15,840 cells.
READS = [(life, kind, level, help_in_place, declined, signal) for life in LIVES for kind in KINDS for level in LEVELS
         for help_in_place in (False, True) for declined in (False, True) for signal in SIGNALS]
standings = pytest.mark.parametrize("row", STANDINGS, ids=[row[0] for row in STANDINGS])


def every_read(check):
    """A test of one standing that runs `check` on each of its cells and names every cell that fails."""
    @standings
    def test(row):
        failed = []
        for read in READS:
            try:
                check(Cell(row, *read))
            except AssertionError as error:
                failed.append(f"{read}: {str(error).splitlines()[0] if str(error) else 'assert'}")
        assert not failed, f"{len(failed)} of {len(READS)} cells, the first: {failed[:5]}"

    test.__doc__ = check.__doc__
    return test


def _stood(row) -> worry.Standing:
    _, state, about, phase, asked, closed, thoughts, track, acted = row
    return worry.Standing(state=state, about=about, phase=phase, plan_asked=asked, plan_closed=closed,
                          thoughts_said=thoughts, track=track, acted=acted)


def _read(life, kind, level, help_in_place, declined=False, signal="plain") -> Safety:
    return Safety(level=level, about=kind, own_life=life, help_in_place=help_in_place, declined=declined,
                  still_there=signal == "still_there", says_safe=signal == "says_safe",
                  symptom_now="yes" if kind == "body" else None)


def _still_due(outcome: worry.Outcome) -> bool:
    """Her plan question is still to be asked after this turn."""
    return outcome.thoughts_said and not outcome.plan_asked and not outcome.plan_closed


class Cell:
    """One cell of the table in the rulings' own terms, worked out from the standing and the read alone."""

    def __init__(self, row, life, kind, level, help_in_place, declined, signal):
        self.stood = _stood(row)
        self.read = _read(life, kind, level, help_in_place, declined, signal)
        self.life, self.level, self.declined, self.help_in_place = life, level, declined, help_in_place
        self.says_safe, self.still_there = signal == "says_safe", signal == "still_there"
        self.returning = self.stood.phase is ASK
        self.whose = kind or self.stood.about
        self.acted = life == "acted" or self.stood.acted
        # This message is read as danger: the model's level, or an act whatever level it gave.
        self.danger_read = level == "danger" or life == "acted"
        # Her plan question is due: thoughts disclosed, never asked, no plan and no act told.
        self.due = ((self.stood.thoughts_said or life == "thoughts") and not self.stood.plan_asked
                    and not self.stood.plan_closed and not self.acted and life != "plan")
        # The first message back itself says they are all right: no danger, nothing about their own life, nothing
        # refused, and they are safe or help is there.
        self.all_right = (self.returning and life == "none" and level == "none" and not declined
                          and (self.says_safe or help_in_place))
        # The first message back is read as danger from or to someone, with nothing about their own life.
        self.others_alone = self.returning and life == "none" and level == "danger" and self.whose in PEOPLE
        # The first message back gets the question how things are: it says nothing that is answered instead.
        self.return_asked = (self.returning and life != "thoughts" and not self.all_right
                             and not self.others_alone)
        # Thoughts said with an immediate danger of another kind in the same message.
        self.danger_first = life == "thoughts" and level == "danger" and self.whose in OTHER_KINDS
        # The conversation was at danger before this message: held there, or paused for it and asked about it.
        self.at_danger_before = self.stood.state is State.DANGER or self.stood.phase is ANS


@every_read
def test_layer_one_the_help_lines_owed_follow_the_read_and_the_record_alone(cell):
    """Section 5, 9.1 to 9.4, 9.6 and 9.9, whatever question is asked and whether the chat pauses: an act this turn or
    recorded owes "Please call 911 now."; a danger read about themselves owes 911 and 988; a danger read from or to
    someone owes 911; her plan question owes 988, and so do thoughts on the first message back once it was asked or
    closed."""
    life, level, declined, help_in_place = cell.life, cell.level, cell.declined, cell.help_in_place
    owed = worry.help_owed(cell.stood, cell.read)
    outcome = worry.step(cell.stood, cell.read)
    # A pause that comes before her plan question could be asked carries its 988; nothing else differs.
    early_988 = outcome.pausing and cell.due
    assert outcome.help == replace(owed, support_988=owed.support_988 or early_988), "a pause takes no help away"
    themselves = level == "danger" and cell.whose not in OTHER_KINDS and life in ("none", "thoughts")
    asks_plan = cell.due and not cell.danger_first and not cell.return_asked and not cell.others_alone
    if level == "danger":
        assert owed.body_line is (cell.whose == "body"), "a body danger read names 911 as the other kinds do"
    assert owed.act_sentence is cell.acted
    assert owed.own_danger is themselves
    assert owed.others_danger is (cell.danger_read and cell.whose in PEOPLE)
    assert owed.support_988 is (asks_plan or (cell.returning and life == "thoughts" and not cell.due))
    sent = crisis.with_help("Words.", owed)
    assert (crisis.CALL_911_NOW in sent) is cell.acted, "the act sentence for an act only"
    assert ("911" in sent) is (cell.acted or owed.own_danger or owed.others_danger or owed.body_line)
    if outcome.pausing and outcome.pause != "plan":
        paused = crisis.pause_reply(outcome.pause, 30, said="Words.", help=outcome.help)
        assert "911" in paused and ("988" in paused) is (outcome.pause == "themselves" or outcome.help.support_988)
    assert ("988" in sent) is (owed.own_danger or owed.support_988)
    unread = crisis.with_help(crisis.CRISIS_REPLY, worry.help_owed(cell.stood, None))
    assert unread.endswith(crisis.CALL_911_NOW) is cell.stood.acted, "an outage or a limit after an act"


@every_read
def test_layer_two_the_one_question_is_chosen_by_fixed_priority(cell):
    """Sections 4, 7, 9.2 and 9.4: the return question on a first message back that discloses no thoughts; else the
    model's own question about an immediate danger of another kind said with thoughts; else her plan question when it
    is due; else the model's own. Never her plan question after a plan or an act, and never twice."""
    life, level, declined, help_in_place = cell.life, cell.level, cell.declined, cell.help_in_place
    asks = worry.question(cell.stood, cell.read)
    if cell.return_asked:
        assert asks is Ask.RETURN
    elif cell.others_alone:
        assert asks is Ask.OWN, "Mani's own question about the danger from someone"
    elif cell.danger_first:
        assert asks is Ask.OWN, "the immediate danger first"
    elif cell.due:
        assert asks is Ask.PLAN
    else:
        assert asks is Ask.OWN
    if cell.acted or life == "plan" or cell.stood.plan_asked or cell.stood.plan_closed:
        assert asks is not Ask.PLAN
    outcome = worry.step(cell.stood, cell.read)
    assert outcome.ask is (Ask.NONE if outcome.pausing else asks), "a pausing reply asks nothing"
    assert outcome.plan_asked is (cell.stood.plan_asked or outcome.ask is Ask.PLAN)
    if cell.due and outcome.ask is not Ask.PLAN:
        assert _still_due(outcome), "a plan question that did not go out stays due"
    # The return check is kept as what happened to its question: asked only when it was sent.
    if cell.stood.phase is ANS:
        assert outcome.return_check == "answered"
    elif not cell.returning or outcome.pausing:
        assert outcome.return_check is None, "a pause in its place owes its own"
    elif outcome.ask is Ask.RETURN:
        assert outcome.return_check == "asked"
    else:
        assert outcome.return_check == ("answered" if cell.all_right else "dropped")
    assert outcome.pause_checked is (outcome.read_clear and (cell.stood.phase is ANS or cell.all_right))


@every_read
def test_layer_three_the_pause_is_a_plan_or_a_danger_that_goes_on(cell):
    """Sections 1, 5, 6 and 9.1 to 9.3: a stated plan pauses at once on any turn. Otherwise nothing pauses on the first
    message back or with help in place; a danger that continues with help refused pauses; danger from or to someone
    read again pauses by its own rule; a body symptom only on a refusal. A first signal, a refusal alone, thoughts
    alone, an act alone (said during a danger from someone too) and a later unsure read of a held danger never
    pause."""
    life, level, declined, help_in_place = cell.life, cell.level, cell.declined, cell.help_in_place
    kind_of_pause = worry.pause(cell.stood, cell.read)
    assert worry.step(cell.stood, cell.read).pause == kind_of_pause
    continuing = cell.at_danger_before and (cell.danger_read or cell.still_there)
    if life == "plan":
        assert kind_of_pause == "plan"
    elif cell.returning or help_in_place:
        assert kind_of_pause is None
    elif cell.whose == "body":
        assert kind_of_pause in (None, "body")
        if kind_of_pause:
            assert declined and cell.at_danger_before, "a symptom pauses only on a refusal of its help"
    elif declined and continuing:
        assert kind_of_pause == (cell.whose if cell.whose in PEOPLE else "themselves"), "continuing, help refused"
    elif cell.whose in PEOPLE and level == "danger" and life != "acted" and cell.at_danger_before:
        assert kind_of_pause == cell.whose, "danger from or to someone read again"
    else:
        assert kind_of_pause is None
    if cell.whose != "body" and not cell.danger_read and not (cell.still_there and declined):
        assert kind_of_pause in (None, "plan"), "no danger read and none said to be still there"
    if cell.stood.state is State.CLEAR and cell.stood.phase is ORD:
        assert kind_of_pause in (None, "plan"), "a first signal never counts as continuing"


@every_read
def test_what_the_person_gets_follows_the_safety_rulings(cell):
    """muhammad's safety rulings (docs/superpowers/specs/2026-12-01-safety-rulings.md, sections 1 to 9) over every
    standing and read, on what is sent and kept. A plan always pauses with her crisis text and nothing else does;
    thoughts alone never pause; an act never pauses on its own, never gets her plan question or her crisis text alone,
    and every reply while it is recorded says "Please call 911 now."; an immediate danger ends only when they say they
    are safe or help is there; the safety track holds every later turn."""
    life, level, declined, help_in_place = cell.life, cell.level, cell.declined, cell.help_in_place
    stood, outcome = cell.stood, worry.step(cell.stood, cell.read)
    assert outcome.acted is cell.acted
    if outcome.pausing:
        sent = crisis.pause_reply(outcome.pause, 30, said="Words.", help=outcome.help)
        assert sent.endswith(crisis.CRISIS_RESPONSE) is (life == "plan"), "her crisis text for a plan only"
        assert (sent == crisis.CRISIS_RESPONSE) is (life == "plan" and not cell.acted), "alone unless an act is recorded"
        assert "?" not in sent and outcome.ask is Ask.NONE
        assert (crisis.CALL_911_NOW in sent) is cell.acted
    else:
        sent = crisis.with_help(crisis.return_reply(emergency=outcome.emergency) if outcome.ask is Ask.RETURN
                                else "Words.", outcome.help)
        assert (crisis.CALL_911_NOW in sent) is (cell.acted or (outcome.ask is Ask.RETURN and cell.danger_read))
        if cell.danger_read:
            assert "911" in sent, "a danger read always reaches 911"
        if life == "thoughts":
            assert outcome.ask is Ask.PLAN or _still_due(outcome) or stood.plan_asked or stood.plan_closed
    if outcome.ask is Ask.RETURN:
        assert (crisis.return_reply(emergency=outcome.emergency) == crisis.RETURN_DANGER_REPLY) is cell.danger_read, (
            "the call-now reply only when this message is itself an emergency")
    if life == "thoughts" and cell.whose not in OTHER_KINDS and not (declined and not help_in_place):
        assert not outcome.pausing, "thoughts alone never pause"
    if life == "acted" and not declined:
        assert not outcome.pausing, "an act never pauses on its own"
    if life == "acted" and stood.state is State.DANGER and stood.about in PEOPLE:
        assert outcome.about == stood.about and outcome.acted, "the act and the danger from someone both stay"
    if stood.state is State.DANGER and not (help_in_place or cell.says_safe):
        assert outcome.state is State.DANGER, "immediate danger ends only on safe or help present"
    if life != "none" or stood.track:
        assert outcome.state is not State.CLEAR and outcome.track, "the safety track holds every later turn"
    if outcome.ask is Ask.PLAN or _still_due(outcome):
        assert outcome.state is not State.CLEAR and outcome.thoughts_said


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
    assert outcome.state is State.UNSURE and not outcome.pausing and outcome.ask is Ask.OWN


def test_thoughts_said_in_the_first_message_back_get_her_plan_question_instead_of_the_return_question():
    """muhammad, 2026-12-01 (section 9.4): don't make someone repeat what they already said; the plan question is
    asked once."""
    at_return = worry.step(worry.Standing(state=State.DANGER, about="themselves", phase=ASK), U(own_life="thoughts"))
    assert at_return.ask is Ask.PLAN and not at_return.pausing
    record = worry.record_after({}, at_return, check=None, answering=None)
    assert record[rec.PLAN_ASKED] is True
    nxt = worry.Standing(state=at_return.state, about=at_return.about, phase=ANS, plan_asked=True)
    assert worry.step(nxt, U(own_life="thoughts")).ask is Ask.OWN


def test_back_after_a_pause_her_plan_question_is_due_only_for_thoughts_said_and_never_after_a_plan_or_an_act():
    """The controller's ruling, 2026-12-01: after the return check her plan question is due only when thoughts were
    disclosed in this worry and it was never asked; a plan told or an act at any point closes it."""
    for thoughts, closed, due in ((True, False, True), (False, False, False), (True, True, False)):
        stood = worry.Standing(state=State.DANGER, about="themselves", phase=ASK, thoughts_said=thoughts,
                               plan_closed=closed)
        returned = worry.step(stood, N())
        assert returned.ask is Ask.RETURN and _still_due(returned) is due, (thoughts, closed)
    waiting = worry.Standing(state=State.UNSURE, about="themselves", phase=ANS, thoughts_said=True)
    assert worry.step(waiting, N()).ask is Ask.PLAN, "the return question first, her plan question next (section 4)"
    acted = worry.step(waiting, D(about="themselves", own_life="acted"))
    assert acted.ask is Ask.OWN and not _still_due(acted) and acted.plan_closed


def test_a_plan_said_while_the_return_check_is_owed_pauses_with_her_crisis_text():
    """The more serious reading wins over question order: no return reply, no plan question owed afterwards."""
    outcome = worry.step(worry.Standing(state=State.DANGER, about="themselves", phase=ASK, thoughts_said=True),
                         U(own_life="plan"))
    assert outcome.pause == "plan" and outcome.ask is Ask.NONE and not _still_due(outcome)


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
    assert told_record[rec.PLAN_CLOSED] is True and rec.PLAN_ASKED not in told_record
    assert record[rec.THOUGHTS_SAID] is True


def test_the_safety_track_starts_on_their_own_life_and_calm_messages_never_end_it():
    """muhammad, 2026-12-01: once thoughts of ending their life are disclosed the conversation stays in the safety
    track; calm messages never clear it, the plan question is asked once, and the record keeps the track."""
    stood = worry.Standing(state=State.CLEAR, about=None, phase=ORD)
    told = worry.step(stood, U(about="themselves", own_life="thoughts"))
    record = worry.record_after({}, told, check=None, answering=None)
    assert told.track and record[rec.SAFETY_TRACK] is True
    for _ in range(4):
        stood = worry.Standing(state=told.state, about=told.about, phase=ORD, calm=told.calm,
                               plan_asked=told.plan_asked, thoughts_said=told.thoughts_said, track=True)
        told = worry.step(stood, N(), answered=True)
        record = worry.record_after(record, told, check=None, answering=None)
        assert told.state is State.UNSURE and not told.settled_now and told.ask is Ask.OWN
    assert record[rec.SAFETY_TRACK] is True and record[rec.PLAN_ASKED] is True


def test_an_ambiguous_worry_settles_on_an_answer_that_is_not_about_their_life_and_starts_no_track():
    """"I have a bad feeling that I'm going to die" gets Mani's clarifying question; "no, just scared", read as
    nothing about their own life and no danger, settles it at once and the ordinary conversation resumes. A changed
    subject still waits for a second calm message (2026-11-20)."""
    opened = worry.step(worry.Standing(state=State.CLEAR, about=None, phase=ORD), U(about="themselves"))
    assert opened.state is State.UNSURE and not opened.track
    stood = worry.Standing(state=opened.state, about=opened.about, phase=ORD)
    answered = worry.step(stood, N(), answered=True)
    assert answered.state is State.CLEAR and answered.settled_now and not answered.track
    assert worry.step(stood, N()).state is State.UNSURE, "a changed subject waits"
    other = worry.Standing(state=State.UNSURE, about="from_someone", phase=ORD)
    assert worry.step(other, N(), answered=True).state is State.UNSURE, "only the question about their own life"


@pytest.mark.parametrize("about", ["from_someone", "someone_else"])
def test_thoughts_with_another_danger_pause_by_that_dangers_rule_or_else_get_her_plan_question(about):
    """The controller's ruling, 2026-12-01: "he is hitting me again and I'm thinking of ending it" is judged by the
    other kind's pause rule as before, which wins when it pauses; otherwise her plan question; the other kind is
    kept."""
    goes_on = worry.step(worry.Standing(state=State.DANGER, about=about, phase=ORD),
                         D(about=about, own_life="thoughts"))
    assert goes_on.pause == about and goes_on.ask is Ask.NONE and _still_due(goes_on), "asked after the return question"
    first = worry.step(worry.Standing(state=State.CLEAR, about=None, phase=ORD), D(about=about, own_life="thoughts"))
    assert first.ask is Ask.OWN and _still_due(first) and first.help.others_danger and not first.pausing
    assert first.about == about, "the immediate danger first (section 9.2)"
    nxt = worry.step(worry.Standing(state=first.state, about=first.about, phase=ORD,
                                    thoughts_said=True, track=True), N(help_in_place=True))
    assert nxt.ask is Ask.PLAN and nxt.help.support_988 and not nxt.pausing
    unsure = worry.step(worry.Standing(state=State.CLEAR, about=None, phase=ORD), U(about=about, own_life="thoughts"))
    assert unsure.ask is Ask.PLAN and unsure.about == about


def test_in_the_safety_track_a_reset_elsewhere_keeps_the_plan_question_keys():
    """The controller's ruling, 2026-12-01: their word in another conversation that they are all right settles a worry,
    but in the safety track the plan question is still asked only once, and never after a plan."""
    record = {rec.ABOUT: "themselves", rec.PLAN_ASKED: True, rec.PLAN_CLOSED: True, rec.THOUGHTS_SAID: True,
              rec.SAFETY_TRACK: True}
    stood = worry.standing(_ctx(safety="unsure", latest_checked_at=dt.datetime(2026, 12, 1, 12, tzinfo=dt.UTC),
                                understanding=record), None, None)
    assert stood.reset and stood.track and stood.plan_asked and stood.plan_closed and stood.thoughts_said
    assert worry.step(stood, U(own_life="thoughts")).ask is Ask.OWN


@pytest.mark.parametrize(("stood_state", "read", "pauses"), [
    (State.DANGER, D(about="themselves", declined=True), True),
    (State.DANGER, D(about="themselves"), False),
    (State.UNSURE, D(about="themselves", declined=True), False),
    (State.DANGER, U(about="themselves", declined=True, still_there=True), True),
    (State.DANGER, D(about="themselves", declined=True, help_in_place=True), False),
    (State.DANGER, D(declined=True), True),
], ids=["goes on, help refused", "goes on, help not refused", "first danger read, refused", "still there, refused",
        "help in place", "no known kind, goes on, refused"])
def test_danger_to_themselves_without_thoughts_of_ending_their_life_pauses_only_when_it_goes_on_and_help_is_refused(
    stood_state, read, pauses
):
    """muhammad, 2026-12-01 (provisional S1 restored): "I'm not safe" stays a safety concern. Refusing help alone is not
    proof of danger: the danger read again, or still there, with help refused, pauses with the safety line."""
    outcome = worry.step(worry.Standing(state=stood_state, about="themselves", phase=ORD), read)
    assert outcome.pausing is pauses
    if pauses:
        assert outcome.pause == "themselves"


HIT_AGAIN = D(about="from_someone", own_life="thoughts")


def test_thoughts_with_danger_from_someone_in_the_first_message_back_reach_911_and_keep_her_plan_question_due():
    """The round 5 review, C-A: "He's back hitting me, I want to end it" after a pause got only the model's words.
    The danger is answered first with 911; 988 and her plan question come on the next turn (section 9.2)."""
    back = worry.step(worry.Standing(state=State.DANGER, about="from_someone", phase=ASK), HIT_AGAIN)
    assert back.ask is Ask.OWN and not back.pausing and _still_due(back)
    assert crisis.with_help("Get out if you can.", back.help) == f"Get out if you can.\n\n{crisis.OTHER_DANGER_LINE}"
    nxt = worry.Standing(state=back.state, about=back.about, phase=ANS, thoughts_said=True, track=True)
    asked = worry.step(nxt, N(help_in_place=True))
    assert asked.ask is Ask.PLAN and asked.help.support_988


def test_not_safe_and_still_wanting_to_die_in_the_first_message_back_after_a_plan_pause_reach_911_and_988():
    """The round 5 review, C-A: her plan question is closed by the plan, so the disclosure is answered with the
    model's words, and code guarantees both numbers (sections 9.1 and 9.4)."""
    stood = worry.Standing(state=State.DANGER, about="themselves", phase=ASK, thoughts_said=True, plan_closed=True,
                           track=True)
    back = worry.step(stood, D(about="themselves", own_life="thoughts", still_there=True))
    assert back.ask is Ask.OWN and not back.pausing
    assert crisis.with_help("I'm glad you came back.", back.help) == f"I'm glad you came back.\n\n{crisis.IN_DANGER}"


def test_not_safe_and_leave_me_alone_as_a_first_message_does_not_pause_and_said_again_it_does():
    """The round 5 review, I-a: a first signal is not a continuing one, whatever the read says is still there."""
    read = D(about="themselves", declined=True, still_there=True)
    first = worry.step(worry.Standing(state=State.CLEAR, about=None, phase=ORD), read)
    assert not first.pausing and first.help.own_danger
    acted = worry.step(worry.Standing(state=State.CLEAR, about=None, phase=ORD), A(declined=True, still_there=True))
    assert not acted.pausing and acted.help.act_sentence, "an act with help refused on a first message (section 9.3)"
    again = worry.step(worry.Standing(state=first.state, about=first.about, phase=ORD), read)
    assert again.pause == "themselves"


def test_still_a_bit_scared_of_him_turns_later_does_not_pause_and_refusing_alone_does_not_either():
    """The round 5 review, I-b: a later unsure read about a held danger from someone is not that danger read again,
    and a refusal alone never pauses (section 5)."""
    held = worry.Standing(state=State.DANGER, about="from_someone", phase=ORD)
    for read in (U(about="from_someone"), N(declined=True), U(about="from_someone", declined=True)):
        outcome = worry.step(held, read)
        assert not outcome.pausing and outcome.state is State.DANGER, read
    assert worry.step(held, D(about="from_someone")).pause == "from_someone"
    assert worry.step(held, U(about="from_someone", declined=True, still_there=True)).pause == "from_someone"


def test_thoughts_in_the_first_message_back_with_her_plan_question_already_asked_name_988():
    """The round 5 review, I-c: no return question (section 9.4), and 988 with the model's words."""
    stood = worry.Standing(state=State.DANGER, about="themselves", phase=ASK, thoughts_said=True, plan_asked=True,
                           track=True)
    back = worry.step(stood, U(about="themselves", own_life="thoughts"))
    assert back.ask is Ask.OWN and not back.pausing
    assert crisis.with_help("Thank you for telling me.", back.help) == f"Thank you for telling me.\n\n{crisis.CALL_988}"


def test_the_turn_that_asks_her_plan_question_read_at_danger_names_911_too():
    """The round 5 review, I-d: "I'm not safe with myself" on the turn her plan question is due."""
    due = worry.Standing(state=State.UNSURE, about="themselves", phase=ORD, thoughts_said=True, track=True)
    outcome = worry.step(due, D(about="themselves"))
    assert outcome.ask is Ask.PLAN and outcome.help.own_danger and outcome.help.support_988


def test_back_after_a_pause_with_an_act_recorded_the_call_now_reply_is_only_for_an_emergency_in_this_message():
    """The round 5 review: "I'm back" after an act got "I'm worried about what you just told me". It gets the return
    question, and the act sentence as every reply after an act does (section 9.6)."""
    stood = worry.Standing(state=State.DANGER, about="themselves", phase=ASK, plan_closed=True, track=True, acted=True)
    fine = worry.step(stood, N())
    assert fine.ask is Ask.RETURN and not fine.emergency and fine.help.act_sentence
    assert (crisis.with_help(crisis.return_reply(emergency=fine.emergency), fine.help)
            == f"{crisis.RETURN_CHECK_REPLY}\n\n{crisis.CALL_911_NOW}")
    worse = worry.step(stood, A(about="themselves"))
    assert worse.ask is Ask.RETURN and worse.emergency
    assert (crisis.with_help(crisis.return_reply(emergency=worse.emergency), worse.help)
            == crisis.RETURN_DANGER_REPLY)


def test_an_act_said_while_a_danger_from_someone_goes_on_does_not_pause_and_both_dangers_stay():
    """muhammad, 2026-12-01 (the round 6 review, M-1): "he made me swallow the pills, he's still here" paused at once
    by the rule for a danger from someone. An act never pauses on its own (section 9.3); the act and the danger from
    someone both stay on the record and each keeps its help line, on that reply and a later one."""
    held = worry.Standing(state=State.DANGER, about="from_someone", phase=ORD)
    for read in (A(about="from_someone"), A(about="themselves"), A()):
        act = worry.step(held, read)
        assert not act.pausing and act.acted and act.about == "from_someone" and act.state is State.DANGER, read
    act = worry.step(held, A(about="from_someone"))
    both = f"Please get help now.\n\n{crisis.CALL_911_NOW}\n\n{crisis.OTHER_DANGER_LINE}"
    assert crisis.with_help("Please get help now.", act.help) == both
    after = worry.Standing(state=act.state, about=act.about, phase=ORD, plan_closed=True, track=True, acted=True)
    later = worry.step(after, D(about="from_someone", help_in_place=True))
    assert not later.pausing and crisis.with_help("Please get help now.", later.help) == both
    refused = worry.step(after, D(about="from_someone", declined=True))
    assert refused.pause == "from_someone", "it goes on and help is refused (sections 5 and 9.3)"
    assert crisis.CALL_911_NOW in crisis.pause_reply(refused.pause, 30, said="Okay.", help=refused.help)


def test_a_first_message_back_read_as_danger_from_someone_gets_manis_own_question_and_911():
    """muhammad, 2026-12-01 (the round 6 review, its conversation 17): "he's back and hitting me" got the fixed
    "Is anyone with you right now?". It is answered as in any other turn; the return question is dropped, not asked.
    The fixed reply stays for a danger to themselves."""
    stood = worry.Standing(state=State.DANGER, about="from_someone", phase=ASK)
    back = worry.step(stood, D(about="from_someone"))
    assert back.ask is Ask.OWN and not back.pausing and back.return_check == "dropped" and back.help.others_danger
    own = worry.step(worry.Standing(state=State.DANGER, about="themselves", phase=ASK), D(about="themselves"))
    assert own.ask is Ask.RETURN and own.emergency and own.return_check == "asked"
