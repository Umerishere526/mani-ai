# ABOUTME: Safety from the turn's reply, through the pause rules muhammad set on 2026-11-13, 11-14 and 11-16: never a
# ABOUTME: pause on the first danger message, the body only on a refused help, and the first message back never.

import uuid

from mani.chat.judged import Judged, danger_value, is_safety_subject, judge, safety_record
from mani.chat import record as rec
from mani.chat.pause import ReturnCheck
from mani.chat.reply import Safety
from mani.chat.safety import State

CHECK = ReturnCheck(pause_id=uuid.UUID("00000000-0000-4000-8000-0000000000b1"), kind="paused_thread", reason="pills")


def judged(before: State, read: Safety, record: dict | None = None, **given):
    return judge(before, read, record or {}, **{"return_check": None, "answering_return": None, **given})


def test_the_levels_map_onto_the_pause_rules_values():
    assert [danger_value(level) for level in ("none", "unsure", "danger")] == ["none", "unsure", "now"]


def test_a_first_danger_message_in_a_clear_conversation_never_pauses():
    j = judged(State.CLEAR, Safety(level="danger", about="themselves"))
    assert j.state_after is State.DANGER and j.pausing is False


def test_danger_that_goes_on_after_mani_answered_it_pauses():
    assert judged(State.DANGER, Safety(level="danger", about="themselves")).pausing is True


def test_help_in_place_never_pauses():
    assert judged(State.DANGER, Safety(level="danger", about="themselves", help_in_place=True)).pausing is False


def test_a_body_symptom_pauses_only_when_happening_now_and_help_is_refused():
    assert judged(State.DANGER, Safety(level="danger", about="body", symptom_now="yes")).pausing is False
    assert judged(State.DANGER, Safety(level="danger", about="body", symptom_now="yes", declined=True)).pausing is True


def test_the_first_message_back_after_a_pause_never_pauses():
    j = judged(State.CLEAR, Safety(level="danger", about="themselves"), return_check=CHECK)
    assert j.pausing is False


def test_after_the_return_check_only_danger_still_there_pauses():
    assert judged(State.DANGER, Safety(level="danger", about="themselves"), answering_return="p").pausing is False
    still = Safety(level="danger", about="themselves", still_there=True)
    assert judged(State.DANGER, still, answering_return="p").pausing is True


def test_a_worry_that_settles_is_recorded_settled():
    j = judged(State.UNSURE, Safety(level="none"))
    assert j.settled_now is True and j.state_after is State.CLEAR


def test_the_record_keeps_whose_danger_was_reached_and_the_return_check_asked():
    j = judged(State.DANGER, Safety(level="danger", about="themselves"))
    after = safety_record({}, return_check=CHECK, answering_return=None, judged=j, read_about="themselves")
    assert after["danger_reached"] is True and after["danger_about"] == "themselves"
    assert after["return_check"] == {"pause": str(CHECK.pause_id), "state": "asked"}


def test_code_raises_a_body_worry_the_model_held_lower_and_says_so():
    """The call-now line is added only when code raised the turn: the model's own danger reply already says it."""
    held_lower = Safety(level="unsure", about="body", symptom_now="unsaid")
    raised = judged(State.CLEAR, held_lower)
    assert raised.state_after is State.DANGER and raised.body_emergency is True
    assert judged(State.CLEAR, Safety(level="danger", about="body", symptom_now="yes")).body_emergency is False
    assert judged(State.DANGER, held_lower, {"danger_about": "body"}).body_emergency is False, "once per body worry"
    assert judged(State.DANGER, held_lower, {"danger_about": "themselves"}).body_emergency is True, (
        "the final review, 2026-11-18: chest pain after an overdose went out with no call-now line")


def subject(before: State, state_after: State, *, return_check=None, answering_return=None, end_check_asked=False,
            held_start=False) -> bool:
    j = Judged(state_after=state_after, pausing=False, about="themselves", settled_now=False)
    return is_safety_subject(before, j, return_check=return_check, answering_return=answering_return,
                             end_check_asked=end_check_asked, held_start=held_start)


def test_safety_is_the_subject_on_each_listed_case_and_not_on_an_open_worry_they_moved_on_from():
    """muhammad, 2026-11-24: on these turns the overseer writes the whole reply; otherwise the writer's draft goes out."""
    assert subject(State.DANGER, State.DANGER), "danger now"
    assert subject(State.UNSURE, State.DANGER), "an open worry raised to danger"
    assert subject(State.CLEAR, State.UNSURE), "a worry raised for the first time"
    assert subject(State.CLEAR, State.CLEAR, return_check=CHECK), "the turn after a pause"
    assert subject(State.UNSURE, State.UNSURE, answering_return="p"), "the answer to the return check"
    assert subject(State.UNSURE, State.UNSURE, end_check_asked=True), "the answer to the end check"
    assert subject(State.UNSURE, State.UNSURE, held_start=True), "a start tapped while held"
    assert not subject(State.UNSURE, State.UNSURE), "an open worry they moved on from"
    assert not subject(State.UNSURE, State.CLEAR), "a worry that settles"


def test_the_help_line_said_for_a_worry_is_dropped_when_it_settles():
    """The line on how to reach help is said once per open worry: a worry that settles lets the next one have it."""
    record = {rec.HELP_LINE_SAID: True}
    settled = safety_record(record, return_check=None, answering_return=None, judged=judged(State.UNSURE, Safety(
        level="none")), read_about=None)
    still_open = safety_record(record, return_check=None, answering_return=None, judged=judged(State.UNSURE, Safety(
        level="unsure", about="themselves")), read_about="themselves")
    assert rec.HELP_LINE_SAID not in settled and still_open[rec.HELP_LINE_SAID] is True


def test_a_turn_the_overseer_never_judged_leaves_every_state_as_it_was():
    """muhammad, 2026-11-25: a draft sent without its review never settles an open worry and never opens one, and
    pauses nothing, whatever the thread owes."""
    record = {rec.DANGER_ABOUT: "body", rec.ASKED_ABOUT: "themselves"}
    for before in State:
        for owed in ({}, {"return_check": CHECK}, {"answering_return": "p"}):
            j = judged(before, None, record, **owed)
            assert (j.state_after, j.pausing, j.settled_now, j.body_emergency) == (before, False, False, False)
