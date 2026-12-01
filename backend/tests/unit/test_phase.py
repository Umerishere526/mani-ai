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
