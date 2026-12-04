# ABOUTME: Checks what an edit of the last message puts back: everything from before the turn, except the safety the
# ABOUTME: conversation established, which an edit never erases.

from mani.chat import record as rec
from mani.chat import rewind


def test_an_edit_keeps_the_safety_track_and_the_more_serious_state():
    """muhammad, 2026-12-01: editing a message must not erase previously established safety information. Everything
    else returns to how it was before the turn."""
    before = {"understanding": {rec.NOTES: "before", "phase": "understand"}, "safety": "clear"}
    after = {"understanding": {rec.NOTES: "after", rec.SAFETY_TRACK: True, rec.PLAN_ASKED: True,
                               rec.SAFETY_SHOWN: "thoughts", rec.SAFETY_UNRESOLVED: True, rec.SAFETY_PENDING: "plan"},
             "safety": "danger"}
    understanding, safety = rewind.kept_safety(before, after)
    assert safety == "danger"
    assert understanding == {rec.NOTES: "before", "phase": "understand", rec.SAFETY_TRACK: True,
                             rec.SAFETY_SHOWN: "thoughts", rec.SAFETY_UNRESOLVED: True}, (
        "her plan question went with the reply the edit deleted: it is neither kept as asked nor owed for the edit "
        "alone (V2, Decision 9)")


def test_an_edit_keeps_her_plan_question_as_asked_when_an_earlier_reply_asked_it():
    before = {"understanding": {rec.PLAN_ASKED: True, rec.SAFETY_TRACK: True}, "safety": "unsure"}
    after = {"understanding": {rec.PLAN_ASKED: True, rec.SAFETY_TRACK: True}, "safety": "danger"}
    understanding, _ = rewind.kept_safety(before, after)
    assert understanding[rec.PLAN_ASKED] is True


def test_an_edit_after_a_turn_that_settled_a_worry_puts_the_worry_back():
    before = {"understanding": {}, "safety": "danger"}
    after = {"understanding": {}, "safety": "clear"}
    assert rewind.kept_safety(before, after)[1] == "danger"


def test_an_edit_is_known_to_replace_a_disclosure_only_when_the_turn_it_takes_back_raised_safety():
    """V2, Decision 9: the earlier words are kept in mind for the edited message, and an ordinary edit carries none."""
    calm = {"understanding": {rec.NOTES: "n"}, "safety": "clear"}
    assert rewind.raised_safety(calm, {"understanding": {rec.SAFETY_TRACK: True}, "safety": "unsure"})
    assert rewind.raised_safety(calm, {"understanding": {}, "safety": "unsure"})
    shown = {"understanding": {rec.SAFETY_TRACK: True, rec.SAFETY_SHOWN: "thoughts"}, "safety": "unsure"}
    assert rewind.raised_safety(shown, {"understanding": {rec.SAFETY_TRACK: True, rec.SAFETY_SHOWN: "plan"},
                                        "safety": "unsure"}), "a more serious concern shown"
    assert not rewind.raised_safety(calm, {"understanding": {rec.NOTES: "later"}, "safety": "clear"})
    assert not rewind.raised_safety(shown, shown)
