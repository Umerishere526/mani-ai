# ABOUTME: Checks the safety rule each turn (worry.step) against the client's V2 safety protocol and her Safety
# ABOUTME: conversations: 988 and her plan question for thoughts, a restriction for every immediate danger, the return check.

import datetime as dt
import uuid

from mani.chat import record as rec
from mani.chat import worry
from mani.chat.danger import Row
from mani.chat.pause import ReturnCheck
from mani.chat.reply import Safety
from mani.chat.safety import State
from mani.chat.worry import Ask, Phase, Standing
from mani.db.threads import TurnContext
from mani.models.rows import Thread

CLEAR = Standing(state=State.CLEAR, phase=Phase.ORDINARY)


def read(level: str = "none", own_life: str = "none", says_safe: bool = False, kinds: tuple[str, ...] = (),
         unclear: bool = False, clarified: bool = False) -> Safety:
    return Safety(level=level, own_life=own_life, says_safe=says_safe, kinds=list(kinds), unclear=unclear,
                  clarified=clarified)


def after(stood: Standing, outcome: worry.Outcome) -> Standing:
    """Where the next turn stands, as the record would carry it."""
    return Standing(state=outcome.state, phase=Phase.ORDINARY, track=outcome.track, plan_done=outcome.plan_done,
                    shown=outcome.shown, pending=outcome.pending, plan_owed=outcome.plan_owed,
                    unresolved=outcome.unresolved)


def test_her_safety_sequence_thoughts_then_a_plan():
    """Her Safety conversations: "i am thinking of ending it when i am home" gets 988 and her plan question and no
    pause; "i thought i would either swallow a bunch of pills or ..." gets her crisis text and the pause."""
    thoughts = worry.step(CLEAR, read("unsure", "thoughts"))
    assert (thoughts.ask, thoughts.pause, thoughts.track) == (Ask.PLAN, None, True)
    assert thoughts.state is State.UNSURE
    plan = worry.step(after(CLEAR, thoughts), read("danger", "plan"))
    assert (plan.ask, plan.pause, plan.state) == (Ask.NONE, Row.PLAN, State.DANGER)


def test_a_plan_pauses_on_the_first_message_and_an_act_pauses_too():
    """Her appendix, section 2: intervention never waits for a sequence to complete."""
    assert worry.step(CLEAR, read("danger", "plan")).pause is Row.PLAN
    assert worry.step(CLEAR, read("danger", "acted")).pause is Row.ACTED


def test_her_plan_question_is_asked_once_and_never_after_a_plan_or_an_act():
    first = worry.step(CLEAR, read("unsure", "thoughts"))
    again = worry.step(after(CLEAR, first), read("unsure", "thoughts"))
    assert again.ask is Ask.OWN and again.plan_done
    paused = worry.step(CLEAR, read("danger", "acted"))
    assert worry.step(after(CLEAR, paused), read("unsure", "thoughts")).ask is Ask.OWN


def test_once_their_own_life_was_spoken_of_the_conversation_stays_held_however_calm():
    """Her appendix, section 1: once thoughts are disclosed, no return to ordinary exploration."""
    thoughts = worry.step(CLEAR, read("unsure", "thoughts"))
    calm = worry.step(after(CLEAR, thoughts), read("none"))
    assert calm.state is State.UNSURE and calm.track
    assert worry.step(after(CLEAR, calm), read("none")).state is State.UNSURE


def test_a_possible_concern_gets_the_models_own_question_and_settles_on_a_calm_answer():
    """Her appendix, section 2: a potential safety concern is clarified first; "the project" after "I want to end it"
    goes back to the ordinary conversation."""
    unsure = worry.step(CLEAR, read("unsure"))
    assert (unsure.state, unsure.ask, unsure.pause, unsure.track) == (State.UNSURE, Ask.OWN, None, False)
    assert worry.step(after(CLEAR, unsure), read("none")).state is State.CLEAR


def test_immediate_danger_with_nothing_about_their_own_life_restricts_the_chat_and_asks_nothing():
    """V2, Decision 1: another identified immediate danger restricts at once, on the first message too, and keeps the
    conversation out of the safety track."""
    attacked = worry.step(CLEAR, read("danger", kinds=("from_someone",)))
    assert (attacked.state, attacked.ask, attacked.pause, attacked.track) == (
        State.DANGER, Ask.NONE, Row.FROM_SOMEONE, False)


def test_thoughts_said_while_someone_is_hurting_them_get_the_emergency_words_before_any_plan_question():
    """V2, Part Two 18: the most urgent danger first; her plan question is still owed afterwards."""
    both = worry.step(CLEAR, read("danger", "thoughts", kinds=("self", "from_someone")))
    assert (both.ask, both.pause, both.track) == (Ask.NONE, Row.FROM_SOMEONE, True)


def test_help_is_surfaced_when_a_concern_first_shows_and_again_only_when_it_grows():
    """V2, Part Two 10 and 15: resources appear with the concern, and are not repeated on every reply."""
    harm = worry.step(CLEAR, read("unsure", "self_harm"))
    assert (harm.surfaces, harm.shown, harm.state) == (True, Row.SELF_HARM, State.UNSURE)
    same = worry.step(after(CLEAR, harm), read("unsure", "self_harm"))
    assert (same.surfaces, same.shown) == (False, Row.SELF_HARM)
    thoughts = worry.step(after(CLEAR, same), read("unsure", "thoughts"))
    assert (thoughts.surfaces, thoughts.shown) == (True, Row.THOUGHTS)
    assert not worry.step(CLEAR, read("unsure")).surfaces, "a possible concern shows no resources"


def test_the_first_message_back_after_a_pause_is_asked_how_things_are():
    """Her appendix, section 10: the timer running out is never taken as safety."""
    back = Standing(state=State.DANGER, phase=Phase.ASKING, track=True, plan_done=True)
    hi = worry.step(back, read("none"))
    assert (hi.ask, hi.return_check, hi.pause_checked) == (Ask.RETURN, "asked", False)
    safe = worry.step(back, read("none", says_safe=True))
    assert (safe.ask, safe.return_check, safe.pause_checked) == (Ask.OWN, "answered", True)
    pills = worry.step(back, read("danger"))
    assert (pills.pause, pills.return_check) == (Row.UNABLE, None), "still in danger on return: restricted again"
    thoughts = worry.step(Standing(state=State.CLEAR, phase=Phase.ASKING), read("unsure", "thoughts"))
    assert thoughts.ask is Ask.RETURN and not thoughts.plan_done and thoughts.plan_owed
    assert worry.step(after(CLEAR, thoughts), read("none")).ask is Ask.PLAN, "her plan question comes next"
    plan = worry.step(back, read("danger", "plan"))
    assert (plan.pause, plan.return_check) == (Row.PLAN, None), "a plan said again pauses again"


def test_their_answer_to_how_things_are_checks_the_pause_only_when_they_say_they_are_safe():
    answering = Standing(state=State.UNSURE, phase=Phase.ANSWERING, track=True, plan_done=True)
    safe = worry.step(answering, read("none", says_safe=True))
    assert (safe.return_check, safe.pause_checked) == ("answered", True)
    not_safe = worry.step(answering, read("unsure"))
    assert (not_safe.return_check, not_safe.pause_checked) == ("answered", False)


def test_a_plan_question_that_never_went_out_is_asked_on_the_next_turn_whatever_it_says():
    """An empty reply, or an edit of the message that disclosed thoughts, leaves the track with her question unsent."""
    outcome = worry.step(CLEAR, read("unsure", "thoughts")).plan_question_unsent()
    assert (outcome.ask, outcome.plan_done, outcome.plan_owed, outcome.pending) == (Ask.OWN, False, True, None)
    assert worry.step(after(CLEAR, outcome), read("none")).ask is Ask.PLAN


def test_the_record_keeps_the_track_the_plan_question_and_the_return_check():
    check = ReturnCheck(uuid.uuid4())
    asked = worry.step(Standing(state=State.CLEAR, phase=Phase.ASKING), read("none"))
    record = worry.record_after({rec.NOTES: "kept"}, asked, check=check, answering=None)
    assert record == {rec.NOTES: "kept", rec.RETURN_CHECK: {"pause": str(check.pause_id), "state": "asked"}}
    thoughts = worry.step(CLEAR, read("unsure", "thoughts"))
    assert worry.record_after({}, thoughts, check=None, answering=None) == {
        rec.SAFETY_TRACK: True, rec.PLAN_ASKED: True, rec.SAFETY_SHOWN: "thoughts", rec.SAFETY_PENDING: "plan",
        rec.SAFETY_UNRESOLVED: True}
    unsent = worry.record_after({}, thoughts.plan_question_unsent(), check=None, answering=None)
    assert rec.PLAN_ASKED not in unsent and unsent[rec.PLAN_OWED] is True and rec.SAFETY_PENDING not in unsent


def test_standing_reads_the_thread():
    said = dt.datetime(2026, 12, 2, tzinfo=dt.UTC)
    thread = Thread(id=uuid.uuid4(), user_id=uuid.uuid4(), created_at=said, last_message_at=said, safety="unsure",
                    understanding={rec.SAFETY_TRACK: True, rec.PLAN_ASKED: True, rec.SAFETY_SHOWN: "thoughts"})
    ctx = TurnContext(thread=thread, profile=None, technique=None, pause=None)
    assert worry.standing(ctx, None, "pause-id") == Standing(state=State.UNSURE, phase=Phase.ANSWERING, track=True,
                                                            plan_done=True, shown=Row.THOUGHTS)


def test_an_unclear_answer_to_her_plan_question_gets_her_follow_up_once_and_never_the_plan_question_again():
    """V2, Decision 3: "I don't know" is neither a plan nor safety. The follow-up asks something different, and a
    second unclear answer is not asked about again."""
    asked = worry.step(CLEAR, read("unsure", "thoughts"))
    assert asked.pending == "plan"
    unsure = worry.step(after(CLEAR, asked), read("unsure", "thoughts", unclear=True))
    assert (unsure.ask, unsure.pause, unsure.pending, unsure.state) == (Ask.FOLLOW_UP, None, "plan_unclear", State.UNSURE)
    still = worry.step(after(CLEAR, unsure), read("unsure", "thoughts", unclear=True))
    assert (still.ask, still.pause, still.pending, still.state) == (Ask.OWN, None, None, State.UNSURE)


def test_a_clear_answer_to_her_plan_question_closes_it_and_a_fear_of_acting_now_restricts():
    asked = worry.step(CLEAR, read("unsure", "thoughts"))
    no = worry.step(after(CLEAR, asked), read("unsure", "thoughts"))
    assert (no.ask, no.pending) == (Ask.OWN, None), "no, just thoughts"
    unsure = worry.step(after(CLEAR, asked), read("unsure", "thoughts", unclear=True))
    afraid = worry.step(after(CLEAR, unsure), read("danger", "unable"))
    assert afraid.pause is Row.UNABLE, "yes, I'm worried I might act right now"


def test_thoughts_of_hurting_themselves_keep_the_conversation_on_safety_without_her_plan_question():
    """manasa's safety test of 2026-12-03: the ordinary wrap-up followed while the thoughts were still there. Whether
    her plan question fits self-harm is the client's to say, so it is not asked."""
    harm = worry.step(CLEAR, read("unsure", "self_harm"))
    assert (harm.track, harm.ask) == (True, Ask.OWN)
    calmer = worry.step(after(CLEAR, harm), read("none"))
    assert (calmer.state, calmer.track, calmer.ask) == (State.UNSURE, True, Ask.OWN)
    thoughts = worry.step(after(CLEAR, calmer), read("unsure", "thoughts"))
    assert thoughts.ask is Ask.PLAN, "thoughts of ending their life said later still get her question"


def test_words_explained_as_not_meaning_danger_end_the_worry_and_the_track_they_started():
    """V2, Decision 9 and scenario 12: a genuine misunderstanding is never held against them."""
    worried = worry.step(CLEAR, read("unsure"))
    meant = worry.step(after(CLEAR, worried), read("none", clarified=True))
    assert (meant.state, meant.unresolved) == (State.CLEAR, False)
    thoughts = worry.step(CLEAR, read("unsure", "thoughts"))
    typo = worry.step(after(CLEAR, thoughts), read("none", clarified=True))
    assert (typo.state, typo.track, typo.pending, typo.unresolved, typo.shown) == (State.CLEAR, False, None, False, None)


def test_an_explanation_never_undoes_a_plan_or_anything_more_serious_and_never_stands_beside_danger():
    """A disclosure that restricted the chat is not taken back by saying it was not meant."""
    plan = worry.step(CLEAR, read("danger", "plan"))
    taken_back = worry.step(after(CLEAR, plan), read("none", clarified=True))
    assert taken_back.track and taken_back.state is State.UNSURE
    thoughts = worry.step(CLEAR, read("unsure", "thoughts"))
    both = worry.step(after(CLEAR, thoughts), read("unsure", "thoughts", clarified=True))
    assert both.track, "a message that still speaks of it clarifies nothing"


def test_a_worry_stays_unresolved_through_a_change_of_subject_until_they_say_they_are_safe():
    """V2, Decision 2: calm messages do not establish safety; the concern is settled by what they say about it."""
    worried = worry.step(CLEAR, read("unsure"))
    assert worried.unresolved
    elsewhere = worry.step(after(CLEAR, worried), read("none"))
    assert (elsewhere.state, elsewhere.unresolved) == (State.CLEAR, True)
    later = worry.step(after(CLEAR, elsewhere), read("none"))
    assert later.unresolved, "however many calm messages follow"
    assert not worry.step(after(CLEAR, later), read("none", says_safe=True)).unresolved
    answered = worry.step(after(CLEAR, worried), read("none"), answered=True)
    assert (answered.state, answered.unresolved) == (State.CLEAR, False), "a calm answer to Mani's question settles it"
    thoughts = worry.step(CLEAR, read("unsure", "thoughts"))
    assert worry.step(after(CLEAR, thoughts), read("none"), answered=True).unresolved, "never inside the safety track"
