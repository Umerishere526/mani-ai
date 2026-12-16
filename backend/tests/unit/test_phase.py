# ABOUTME: The conversation's phase as code keeps it: which phase a turn is in from the framework row and the record,
# ABOUTME: and where each reply moves it, with practical steps held until the offer was made or the framework is barred.

import pytest

from mani.chat import phase
from mani.chat.reply import Signals
from tests.unit.frameworks import offered, running


@pytest.fixture
def running_row():
    return running("abcde", "belief")


def test_current_phase_comes_from_the_row_first(running_row):
    assert phase.current({"phase": "practical"}, running_row, None) == phase.FRAMEWORK


def test_current_phase_from_the_offer_and_the_record():
    assert phase.current({}, None, offered("abcde", "offering")) == phase.OFFER
    assert phase.current({}, None, offered("abcde", "steps")) == phase.EXPLAIN
    assert phase.current({"phase": "practical"}, None, None) == phase.PRACTICAL
    assert phase.current({}, None, None) == phase.UNDERSTAND


def after(record: dict, now: str, *, guarded: bool = False, finished_set: bool = False, none_active: bool = False,
          stopping: bool = False, gathers: bool = False, asks_feeling: bool = False, **signals) -> dict:
    return phase.after_turn(record, now=now, signals=Signals(**signals), finished_set=finished_set, guarded=guarded,
                            gathers=gathers, none_active=none_active, stopping=stopping, asks_feeling=asks_feeling)


def test_a_stored_phase_that_is_not_one_of_the_record_phases_is_understand():
    """A stored value never becomes a state: threads from the live test hold "free", a phase that no longer exists."""
    for stored in ("free", "nonsense"):
        assert phase.current({"phase": stored}, None, None) == phase.UNDERSTAND, stored
    assert phase.current({"phase": "after"}, None, None) == phase.AFTER


def test_with_no_active_framework_the_offer_counts_as_barred_and_understand_moves_on():
    """Nothing can ever be offered, so understand is never a dead end."""
    assert after({"phase": "understand"}, "understand", none_active=True, ready_for_steps=True)["phase"] == "practical"
    assert after({"phase": "understand"}, "understand", none_active=True, gathers=True)["phase"] == "takeaway"
    assert not phase.steps_refused({}, phase.UNDERSTAND, Signals(ready_for_steps=True), none_active=True)
    assert "offer_barred" not in after({}, "understand", none_active=True, ready_for_steps=True), "nothing is stored"


def test_ready_to_conclude_in_understand_after_the_offer_asks_what_helped_first():
    """Spec 8: honoured from understand once the offer was made, never skipping what helped and how they feel about
    the plan; settled with no plan agreed moves nothing."""
    made = {"phase": "understand", "offer_made": True, "set_aside": True}
    moved = after(made, "understand", ready_to_conclude=True, gathers=True)
    assert moved["phase"] == "takeaway" and not moved.get("concluded")
    assert after(made, "understand", ready_to_conclude=True) == made


def test_a_turn_held_for_safety_leaves_the_record_as_it_was():
    """Review Focus 2: a safety disclosure during the practical phase or on the reply that ends a set moves nothing."""
    practical = {"phase": "practical", "finished": ["abcde"]}
    assert after(practical, "practical", guarded=True, gathers=True, not_helped=True) == practical
    assert after({}, "framework", guarded=True, finished_set=True) == {}


def test_a_set_that_ends_moves_to_the_options_they_agreed_to_what_helped_or_steps_back_to_understand_once():
    """muhammad, 2026-12-15: how they feel is asked once, at the end. A set that ends with no options wanted goes to
    her question on what helped, and their answer to it brings the question about how they feel."""
    assert after({}, "framework", finished_set=True, ready_for_steps=True) == {"phase": "practical"}
    assert after({}, "framework", finished_set=True, asks_for="practical_help") == {"phase": "practical"}
    helped = after({}, "framework", finished_set=True)
    assert helped == {"phase": "takeaway"}
    assert after(helped, "takeaway", asks_feeling=True) == {"phase": "effectiveness"}
    assert after({}, "framework", finished_set=True, not_helped=True) == {"phase": "understand", "stepped_back": True}
    assert after({"stepped_back": True}, "framework", finished_set=True, not_helped=True)["phase"] == "practical"


def test_an_agreed_plan_asks_what_helped_and_their_answer_brings_how_they_feel():
    """Lolly's email of 2026-12-02 and her Personal conversations: "Of everything we discussed today, what feels most
    helpful to you?" comes before how they feel; after Feel the same it is not asked again."""
    assert after({"phase": "practical"}, "practical") == {"phase": "practical"}
    assert after({"phase": "practical"}, "practical", gathers=True) == {"phase": "takeaway"}
    assert after({"phase": "takeaway"}, "takeaway", asks_feeling=True) == {"phase": "effectiveness"}
    assert after({"phase": "takeaway"}, "takeaway", not_helped=True)["phase"] == "understand"
    assert after({"phase": "takeaway"}, "takeaway", stopping=True) == {"phase": "takeaway"}
    again = after({"phase": "practical", "unsettled": True}, "practical", gathers=True)
    assert again == {"phase": "effectiveness", "unsettled": False}


def test_effectiveness_concludes_only_when_they_are_settled_and_helped():
    record = {"phase": "effectiveness"}
    assert after(record, "effectiveness", ready_to_conclude=True) == {"phase": "conclusion", "concluded": True}
    assert after(record, "effectiveness", ready_to_conclude=True, not_helped=True)["phase"] == "understand"


def test_not_helped_twice_goes_back_to_understand_then_to_practical_never_a_loop():
    """Review Focus 3: her Personal conversation steps back once; a second "not helping" goes on to practical."""
    first = after({"phase": "effectiveness"}, "effectiveness", not_helped=True)
    assert first == {"phase": "understand", "stepped_back": True}
    second = after({**first, "phase": "effectiveness"}, "effectiveness", not_helped=True)
    assert second == {"phase": "practical", "stepped_back": True, "unsettled": True}


def test_options_that_keep_meeting_the_same_objection_step_back_from_practical_once():
    """The friends chat of 2026-12-02 (Reflective): nine options in eighteen practical turns, each refused because
    being asked would not count, and no plan could ever be agreed. Her appendix: recognize the resistance, adjust and
    determine what remains unresolved."""
    first = after({"phase": "practical", "finished": ["abcde"]}, "practical", not_helped=True)
    assert first == {"phase": "understand", "stepped_back": True, "finished": ["abcde"]}
    assert after({**first, "phase": "practical"}, "practical", not_helped=True)["phase"] == "practical"
    assert after({"phase": "practical"}, "practical", not_helped=True, gathers=True)["phase"] == "understand"


def test_a_person_settled_in_practical_is_asked_what_helped_once_the_reply_gathers_what_they_have():
    """The Personal conversations of the 2026-12-02 rerun: "I feel better" in the practical phase brought another step
    in every style and no conclusion. Being settled is a reason for Mani to gather, and the gathering reply is what
    moves on; what helped and how they feel are never skipped on the way to the conclusion."""
    assert after({"phase": "practical"}, "practical", ready_to_conclude=True, gathers=True) == {"phase": "takeaway"}
    unsettled = after({"phase": "practical", "unsettled": True}, "practical", ready_to_conclude=True, gathers=True)
    assert unsettled == {"phase": "effectiveness", "unsettled": False}


def test_practical_is_left_by_the_reply_that_gathers_the_plan_never_by_what_their_words_show_alone():
    """The Supportive work chat (2026-12-03): "i can do both", their choice between two approaches, ended the practical
    phase in one exchange, where her benchmark works the chosen approach through first (R225). No signal about the
    person leaves practical: only Mani's own reply that gathers what was worked through does."""
    for signals in (dict(ready_for_steps=True), dict(ready_to_conclude=True)):
        assert after({"phase": "practical"}, "practical", **signals) == {"phase": "practical"}, signals
    assert after({"phase": "practical"}, "practical", gathers=True) == {"phase": "takeaway"}
    assert after({"phase": "practical"}, "practical", ready_to_conclude=True, stopping=True)["phase"] == "practical"


def test_the_conversation_is_turning_back_only_in_understand_after_a_step_back_from_a_finished_set():
    back = {"phase": "understand", "stepped_back": True, "finished": ["abcde"]}
    assert phase.turning_back(back, phase.UNDERSTAND)
    assert not phase.turning_back(back, phase.PRACTICAL)
    assert not phase.turning_back({"phase": "understand", "stepped_back": True}, phase.UNDERSTAND)
    assert not phase.turning_back({"phase": "understand", "finished": ["abcde"]}, phase.UNDERSTAND)


def test_not_helped_said_earlier_never_holds_back_the_plan_the_feelings_check_or_the_conclusion():
    """The relationship chat of 2026-12-02: signals say what their words show so far, so not_helped stayed true from
    the step back out of ABCDE to the end, and the agreed plan (three "yes") never reached her question, the feelings
    buttons or the conclusion. Once the conversation has stepped back, not_helped moves nothing by itself."""
    back = {"phase": "practical", "stepped_back": True, "finished": ["abcde"]}
    assert after(back, "practical", not_helped=True, gathers=True)["phase"] == "takeaway"
    assert after({**back, "phase": "takeaway"}, "takeaway", not_helped=True, asks_feeling=True)["phase"] == "effectiveness"
    done = after({**back, "phase": "effectiveness"}, "effectiveness", not_helped=True, ready_to_conclude=True)
    assert done["phase"] == "conclusion" and done["concluded"]
    assert after({**back, "phase": "understand"}, "understand", not_helped=True)["phase"] == "understand"


def test_a_concluded_conversation_that_goes_on_is_after_and_never_concludes_again():
    """Review Focus 5: the conclusion fires once per conversation."""
    assert after({"phase": "conclusion"}, "conclusion") == {"phase": "after", "concluded": True}
    again = after({"phase": "effectiveness", "concluded": True}, "effectiveness", ready_to_conclude=True)
    assert again == {"phase": "after", "concluded": True}


def test_not_helped_in_understand_or_after_a_set_steps_back():
    done = {"finished": ["abcde"]}
    assert after({**done, "phase": "after"}, "after", not_helped=True)["phase"] == "understand"
    assert after({**done, "phase": "understand", "stepped_back": True}, "understand",
                 not_helped=True)["phase"] == "understand"
    assert after({"phase": "after"}, "after", not_helped=True) == {"phase": "after"}


def test_after_the_step_back_their_wish_to_move_on_goes_to_practical():
    """Her Personal conversation: "Is that the change you want to make?" "yes that is what i want", then practical."""
    back = {"phase": "understand", "stepped_back": True, "finished": ["abcde"], "offer_made": True,
            "unresolved_heard": True}
    assert after(back, "understand", ready_for_steps=True)["phase"] == "practical"
    assert after(back, "understand") == back


def test_the_first_reply_after_a_step_back_stays_with_their_answer_whatever_the_signals_say():
    """The family chat of 2026-12-02: asked what they would need, they said "that's much easier to say than actually
    believe", and the next reply handed out a step, because ready_for_steps had been true since the offer. The reply to
    their answer stays in understand; the one after may move on."""
    back = {"phase": "understand", "stepped_back": True, "finished": ["abcde"], "offer_made": True}
    heard = after(back, "understand", ready_for_steps=True, gathers=True)
    assert heard == {**back, "unresolved_heard": True}
    assert after(heard, "understand", ready_for_steps=True)["phase"] == "practical"


def test_understand_moves_to_practical_once_the_offer_was_made_and_they_want_to_move_on():
    """Keep chatting skips the framework, not the arc: practical comes once the offer was made (spec 5.1)."""
    made = {"phase": "understand", "offer_made": True, "set_aside": True}
    assert after(made, "understand", ready_for_steps=True)["phase"] == "practical"
    assert after(made, "understand") == made


def test_no_practical_steps_before_the_offer_and_the_hold_is_a_refusal():
    for signals in (dict(ready_for_steps=True), dict(gathers=True)):
        assert after({"phase": "understand"}, "understand", **signals) == {"phase": "understand"}, signals
    assert phase.steps_refused({}, phase.UNDERSTAND, Signals(ready_for_steps=True))
    assert phase.steps_refused({}, phase.UNDERSTAND, Signals(), gathers=True)
    made = {"offer_made": True}
    assert not phase.steps_refused(made, phase.UNDERSTAND, Signals(ready_for_steps=True))
    assert not phase.steps_refused({}, phase.UNDERSTAND, Signals())
    assert not phase.steps_refused({}, phase.PRACTICAL, Signals(), gathers=True)


def test_a_plan_agreed_in_understand_after_the_offer_opens_the_effectiveness_check():
    """Review Focus 5: the model never sets ready_for_steps after Keep chatting, and the plan is agreed anyway."""
    made = {"phase": "understand", "offer_made": True, "set_aside": True}
    assert after(made, "understand", gathers=True)["phase"] == "takeaway"
    assert after(made, "understand", gathers=True, ready_for_steps=True)["phase"] == "takeaway"


def test_a_barred_framework_lets_understand_move_on_without_an_offer():
    """Her ABCDE document bars it where the reality of abuse or danger would be the thing examined (spec 5.1)."""
    barred = after({"phase": "understand"}, "understand", framework_barred=True)
    assert barred == {"phase": "understand", "offer_barred": True}
    assert after(barred, "understand", ready_for_steps=True)["phase"] == "practical"
    assert after({}, "understand", framework_barred=True, ready_for_steps=True) == {
        "phase": "practical", "offer_barred": True}
    assert not phase.steps_refused({}, phase.UNDERSTAND, Signals(framework_barred=True, ready_for_steps=True))
    assert after({}, "understand", guarded=True, framework_barred=True) == {}


def test_a_framework_that_would_not_help_keeps_mani_with_them_until_they_ask_for_help():
    """muhammad, 2026-12-08, after a Reflective chat moved to advice on the person's answer to MANI's own question:
    not a fit settles nothing, so understand holds and a later belief can still bring the offer; with no offer coming,
    an outright ask for practical help begins the practical possibilities, and the framework is set aside so it comes
    only if they ask for it, never in the middle of the practical options."""
    unfit = dict(framework_unfit="needs_hearing")
    assert after({"phase": "understand"}, "understand", **unfit, ready_for_steps=True) == {"phase": "understand"}
    assert phase.steps_refused({}, phase.UNDERSTAND, Signals(**unfit, ready_for_steps=True))
    asked = after({"phase": "understand"}, "understand", **unfit, asks_for="practical_help", ready_for_steps=True)
    assert asked == {"phase": "practical", "set_aside": True}
    assert not phase.steps_refused({}, phase.UNDERSTAND,
                                   Signals(**unfit, asks_for="practical_help", ready_for_steps=True))
    assert after({}, "understand", guarded=True, **unfit, asks_for="practical_help") == {}


def test_help_asked_for_before_the_offer_is_given_and_the_framework_stays_ahead():
    """Lolly's chats of 2026-12-12: an ask for help at her fourth message ended the framework for the conversation,
    twice, before an offer was allowed. Manasa, 2026-12-13: MANI responds to the request when it has enough context,
    and the invitation is not a prerequisite for that help. So the ask moves nothing before the offer, the help is
    not held against the reply, and it begins the practical possibilities once the offer is behind them."""
    asking = dict(asks_for="practical_help")
    assert after({"phase": "understand"}, "understand", **asking) == {"phase": "understand"}
    assert after({"phase": "understand"}, "understand", ready_for_steps=True, **asking) == {"phase": "understand"}
    assert not phase.steps_refused({}, phase.UNDERSTAND, Signals(**asking, ready_for_steps=True))
    assert phase.steps_refused({}, phase.UNDERSTAND, Signals(ready_for_steps=True))
    assert phase.steps_refused({}, phase.UNDERSTAND, Signals(**asking), gathers=True)
    kept_chatting = {"phase": "understand", "offer_made": True, "set_aside": True}
    assert after(kept_chatting, "understand", **asking)["phase"] == "practical"
    assert after({"phase": "understand"}, "understand", none_active=True, **asking)["phase"] == "practical"


def test_not_helped_while_a_set_runs_steps_back():
    assert after({}, "abcde", finished_set=True, not_helped=True) == {"phase": "understand", "stepped_back": True}


def test_feel_the_same_or_not_sure_yet_returns_to_practical_and_a_wish_to_stop_moves_nothing():
    """The controller's ruling on Task 3: her appendix adapts rather than assumes improvement, so an answer that is
    neither settled nor not helped goes back to practical, where only a further plan agreed asks again. A wish to stop
    there is no answer: the conclusion still comes if they carry on."""
    record = {"phase": "effectiveness"}
    returned = after(record, "effectiveness")
    assert returned == {"phase": "practical", "unsettled": True}
    assert after(record, "effectiveness", stopping=True) == record
    assert after(returned, "practical", gathers=True) == {"phase": "effectiveness", "unsettled": False}


def test_a_plan_agreed_with_a_wish_to_stop_is_remembered_and_its_check_comes_with_their_next_message():
    """PR 65 review 1: the close replaces the feelings buttons on a stop, so the phase holds with the plan remembered,
    and their next reply that is not held for safety asks how they feel, whatever it signals."""
    for now, record in (("practical", {"phase": "practical"}),
                        ("understand", {"phase": "understand", "offer_made": True})):
        waiting = after(record, now, gathers=True, stopping=True)
        assert waiting == {**record, "plan_agreed": True}, now
        assert after(waiting, now) == {**record, "phase": "takeaway", "plan_agreed": False}, now
        assert after(waiting, now, ready_to_conclude=True)["phase"] == "takeaway", now
        assert after(waiting, now, guarded=True) == waiting, now
        assert after(waiting, now, stopping=True) == waiting, now
    assert after({"phase": "practical"}, "practical", stopping=True) == {"phase": "practical"}


def test_a_conversation_in_the_safety_track_moves_no_phase_however_calm():
    """muhammad, 2026-12-01: once thoughts of ending their life were disclosed, no phase move for the rest of the
    conversation, even on a turn code did not hold."""
    record = {"phase": "practical", "offer_made": True, "safety_track": True}
    assert after(record, "practical", gathers=True, ready_to_conclude=True) == record


def test_takeaway_waits_for_the_reply_that_asks_how_they_feel():
    """Her three buttons answer how they feel, so only the reply that asks it moves on to them: one that asks about
    something else, or asks nothing, leaves the conversation where it is."""
    assert after({"phase": "takeaway"}, "takeaway") == {"phase": "takeaway"}
    assert after({"phase": "takeaway"}, "takeaway", asks_feeling=True) == {"phase": "effectiveness"}


def test_a_set_that_ends_enters_takeaway_even_after_an_answer_that_did_not_settle_them():
    """The reply that ends a set asks nothing and code asks what helped under it, so the feelings buttons never
    follow it; a plan gathered after an unsettled answer still goes straight to how they feel."""
    unsettled = {"phase": "practical", "finished": ["abcde"], "unsettled": True}
    ended = after(unsettled, "framework", finished_set=True)
    assert ended == {"phase": "takeaway", "finished": ["abcde"], "unsettled": False}
    assert after(unsettled, "practical", gathers=True)["phase"] == "effectiveness"
