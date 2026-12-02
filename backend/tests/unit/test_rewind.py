# ABOUTME: Checks what an edit of the last message puts back: everything from before the turn, except the safety the
# ABOUTME: conversation established, which an edit never erases.

from mani.chat import record as rec
from mani.chat import rewind


def test_an_edit_keeps_the_safety_track_an_act_the_worry_and_what_was_disclosed():
    """muhammad, 2026-12-01 (section 9.7): editing a message must not erase previously established safety
    information. Everything else returns to how it was before the turn."""
    before = {"understanding": {rec.NOTES: "before", "phase": "understand"}, "safety": "clear"}
    after = {"understanding": {rec.NOTES: "after", rec.SAFETY_TRACK: True, rec.ACTED: True, rec.PLAN_ASKED: True,
                               rec.THOUGHTS_SAID: True, rec.ABOUT: "themselves", rec.DANGER_REACHED: True},
             "safety": "danger"}
    understanding, safety = rewind.kept_safety(before, after)
    assert safety == "danger"
    assert understanding == {rec.NOTES: "before", "phase": "understand", rec.SAFETY_TRACK: True, rec.ACTED: True,
                             rec.THOUGHTS_SAID: True, rec.ABOUT: "themselves", rec.DANGER_REACHED: True}, (
        "her plan question was asked by the reply the edit deleted, so it is not kept as asked")


def test_an_edit_keeps_her_plan_question_as_asked_when_an_earlier_reply_asked_it():
    """The round 5 review, I-e: only the deleted reply's question is forgotten; one asked before it stays asked."""
    before = {"understanding": {rec.PLAN_ASKED: True, rec.THOUGHTS_SAID: True, rec.SAFETY_TRACK: True},
              "safety": "unsure"}
    after = {"understanding": {rec.PLAN_ASKED: True, rec.THOUGHTS_SAID: True, rec.SAFETY_TRACK: True,
                               rec.PLAN_CLOSED: True}, "safety": "danger"}
    understanding, _ = rewind.kept_safety(before, after)
    assert understanding[rec.PLAN_ASKED] is True and understanding[rec.PLAN_CLOSED] is True


def test_an_edit_after_a_turn_that_settled_a_worry_puts_the_worry_back():
    before = {"understanding": {rec.ABOUT: "from_someone"}, "safety": "danger"}
    after = {"understanding": {rec.SAFETY_SETTLED: True}, "safety": "clear"}
    understanding, safety = rewind.kept_safety(before, after)
    assert safety == "danger" and understanding[rec.ABOUT] == "from_someone"
