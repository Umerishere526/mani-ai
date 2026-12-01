# ABOUTME: The conversation's phase as code keeps it: when the three understand signals let the offer come, when the
# ABOUTME: ceiling makes it due without a want, and which phase a turn is in from the framework row and the record.

import pytest

from mani.chat import phase
from mani.chat.reply import Signals
from tests.unit.frameworks import offered, running


@pytest.fixture
def running_row():
    return running("abcde", "belief")


def test_offer_waits_for_all_three():
    assert not phase.ready_to_offer({}, Signals(problem_clear=True, cost_known=True), person_messages=5)


def test_offer_ready_when_all_three_hold_across_turns():
    record = phase.kept({}, Signals(problem_clear=True, cost_known=True), person_messages=4)
    assert phase.ready_to_offer(record, Signals(wants_change=True), person_messages=5)


def test_offer_due_after_three_messages_without_a_want():
    record = phase.kept({}, Signals(problem_clear=True, cost_known=True), person_messages=4)
    assert not phase.offer_due(record, person_messages=6)
    assert phase.offer_due(record, person_messages=7)
    assert phase.ready_to_offer(record, Signals(), person_messages=7)


def test_signals_stick_and_the_clear_count_is_the_first_message_both_held():
    record = phase.kept({}, Signals(problem_clear=True), person_messages=3)
    record = phase.kept(record, Signals(cost_known=True), person_messages=4)
    record = phase.kept(record, Signals(), person_messages=5)
    assert record[phase.rec.CLEAR_SINCE] == 4
    assert set(phase.rec.signals(record)) == {"problem_clear", "cost_known"}


def test_current_phase_comes_from_the_row_first(running_row):
    assert phase.current({"phase": "practical"}, running_row, None) == phase.ABCDE


def test_current_phase_from_the_feelings_check_the_offer_and_the_record():
    assert phase.current({}, running("abcde", "feelings_check"), None) == phase.FEELINGS
    assert phase.current({}, None, offered("abcde", "offering")) == phase.OFFER
    assert phase.current({}, None, offered("abcde", "steps")) == phase.EXPLAIN
    assert phase.current({"phase": "practical"}, None, None) == phase.PRACTICAL
    assert phase.current({}, None, None) == phase.UNDERSTAND


def after(record: dict, now: str, *, guarded: bool = False, finished_set: bool = False, **signals) -> dict:
    return phase.after_turn(record, now=now, signals=Signals(**signals), finished_set=finished_set, guarded=guarded)


def test_a_turn_held_for_safety_leaves_the_record_as_it_was():
    """Review Focus 2: a safety disclosure during the practical phase or a set's feelings answer moves nothing."""
    practical = {"phase": "practical", "finished": ["abcde"]}
    assert after(practical, "practical", guarded=True, plan_agreed=True, not_helped=True) == practical
    assert after({}, "feelings", guarded=True, finished_set=True) == {}


def test_a_sets_feelings_answer_moves_to_practical_or_steps_back_to_understand_once():
    assert after({}, "feelings", finished_set=True) == {"phase": "practical"}
    assert after({}, "feelings", finished_set=True, not_helped=True) == {"phase": "understand", "stepped_back": True}
    assert after({"stepped_back": True}, "feelings", finished_set=True, not_helped=True)["phase"] == "practical"


def test_practical_moves_to_effectiveness_once_the_plan_is_agreed():
    assert after({"phase": "practical"}, "practical", option_chosen=True) == {"phase": "practical"}
    assert after({"phase": "practical"}, "practical", plan_agreed=True) == {"phase": "effectiveness"}


def test_effectiveness_concludes_only_when_they_are_settled_and_helped():
    record = {"phase": "effectiveness"}
    assert after(record, "effectiveness") == record
    assert after(record, "effectiveness", ready_to_conclude=True) == {"phase": "conclusion", "concluded": True}
    assert after(record, "effectiveness", ready_to_conclude=True, not_helped=True)["phase"] == "understand"


def test_not_helped_twice_goes_back_to_understand_then_to_practical_never_a_loop():
    """Review Focus 3: her Personal conversation steps back once; a second "not helping" goes on to practical."""
    first = after({"phase": "effectiveness"}, "effectiveness", not_helped=True)
    assert first == {"phase": "understand", "stepped_back": True}
    second = after({**first, "phase": "effectiveness"}, "effectiveness", not_helped=True)
    assert second == {"phase": "practical", "stepped_back": True}


def test_after_the_conclusion_the_conversation_chats_freely_and_never_concludes_again():
    """Review Focus 5: the conclusion fires once per conversation."""
    assert after({"phase": "conclusion"}, "conclusion") == {"phase": "free", "concluded": True}
    again = after({"phase": "effectiveness", "concluded": True}, "effectiveness", ready_to_conclude=True)
    assert again == {"phase": "free", "concluded": True}


def test_not_helped_in_understand_or_free_after_a_set_steps_back_as_the_feelings_answer_does():
    done = {"finished": ["abcde"]}
    assert after({**done, "phase": "free"}, "free", not_helped=True)["phase"] == "understand"
    assert after({**done, "phase": "understand", "stepped_back": True}, "understand",
                 not_helped=True)["phase"] == "practical"
    assert after({"phase": "free"}, "free", not_helped=True) == {"phase": "free"}


def test_after_the_step_back_their_want_to_change_moves_on_to_practical():
    """Her Personal conversation: "Is that the change you want to make?" "yes that is what i want", then practical."""
    back = {"phase": "understand", "stepped_back": True, "finished": ["abcde"]}
    assert after(back, "understand", wants_change=True)["phase"] == "practical"
    assert after(back, "understand") == back
    assert after({"phase": "understand"}, "understand", wants_change=True) == {"phase": "understand"}


def test_not_helped_while_a_set_runs_steps_back_as_the_feelings_answer_does():
    assert after({}, "abcde", finished_set=True, not_helped=True) == {"phase": "understand", "stepped_back": True}
