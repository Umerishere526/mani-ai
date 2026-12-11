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
         unclear: bool = False, clarified: bool = False, self_harm: str = "none", resolved: bool = False) -> Safety:
    return Safety(level=level, own_life=own_life, says_safe=says_safe, kinds=list(kinds), unclear=unclear,
                  clarified=clarified, self_harm=self_harm, resolved=resolved)


def after(stood: Standing, outcome: worry.Outcome) -> Standing:
    """Where the next turn stands, as the record would carry it."""
    return Standing(state=outcome.state, phase=Phase.ORDINARY, track=outcome.track, plan_done=outcome.plan_done,
                    shown=outcome.shown, pending=outcome.pending, plan_owed=outcome.plan_owed,
                    unresolved=outcome.unresolved, safe_now_done=outcome.safe_now_done)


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
    harm = worry.step(CLEAR, read("unsure", self_harm="thoughts"))
    assert (harm.surfaces, harm.shown, harm.state) == (True, Row.HARM_THOUGHTS, State.UNSURE)
    same = worry.step(after(CLEAR, harm), read("unsure", self_harm="thoughts"))
    assert (same.surfaces, same.shown) == (False, Row.HARM_THOUGHTS)
    thoughts = worry.step(after(CLEAR, same), read("unsure", "thoughts"))
    assert (thoughts.surfaces, thoughts.shown) == (True, Row.THOUGHTS)
    assert not worry.step(CLEAR, read("unsure")).surfaces, "a possible concern shows no resources"


def back(phase: Phase, paused_for: Row = Row.PLAN, **fields) -> Standing:
    """Where a conversation stands when they return after a restriction for `paused_for`."""
    return Standing(state=State.CLEAR, phase=phase, paused_for=paused_for, **fields)


def test_the_first_message_back_after_a_restriction_is_welcomed_with_her_question():
    """V2, re-entry stages 1 and 2: the timer running out is never taken as safety, and the welcome comes first."""
    hi = worry.step(back(Phase.ASKING), read("none"))
    assert (hi.ask, hi.return_check, hi.pause_checked) == (Ask.RETURN, "asked", False)
    thoughts = worry.step(back(Phase.ASKING), read("unsure", "thoughts"))
    assert thoughts.ask is Ask.RETURN and not thoughts.plan_done and thoughts.plan_owed
    safe = worry.step(back(Phase.ASKING), read("none", says_safe=True))
    assert (safe.ask, safe.return_check, safe.pause_checked) == (Ask.OWN, "answered", True), "already answered"


def test_immediate_danger_on_return_skips_the_welcome_and_restricts_again():
    """V2, re-entry stage 6 and outcome D; the client's blocker test, 2026-11-16: "Yes, we can keep talking" to
    someone whose pills were beside her."""
    pills = worry.step(back(Phase.ASKING, track=True, plan_done=True), read("danger"))
    assert (pills.pause, pills.return_check, pills.returning) == (Row.UNABLE, None, True)
    plan = worry.step(back(Phase.ANSWERING, track=True), read("danger", "plan"))
    assert (plan.pause, plan.returning) == (Row.PLAN, True)
    assert not worry.step(CLEAR, read("danger", "plan")).returning


def test_their_answer_to_the_welcome_is_followed_by_one_safety_question_matched_to_the_original_concern():
    """V2, re-entry stage 4: feeling better is not the same as being safe, so current safety is asked directly, once,
    with the question that fits what the restriction was for."""
    better = worry.step(back(Phase.ANSWERING, Row.PLAN), read("none"))
    assert (better.ask, better.return_check, better.pause_checked) == (Ask.CHECK, "checking", False)
    safe = worry.step(back(Phase.ANSWERING, Row.PLAN), read("none", says_safe=True))
    assert (safe.ask, safe.return_check, safe.pause_checked) == (Ask.OWN, "answered", True), "already told"


def test_the_outcomes_of_the_safety_question_on_return():
    """V2, re-entry stage 5, and Lolly's answer of 2026-12-04: a single "no" is not always enough, so the model says
    whether the concern is resolved, read with what they disclosed before; an answer that does not settle it gets one
    clarifying question; thoughts still there get her words and no new restriction; danger restricts again."""
    checking = back(Phase.CHECKING, Row.PLAN)
    resolved = worry.step(checking, read("none", resolved=True), answered=True)
    assert (resolved.ask, resolved.return_check, resolved.pause_checked, resolved.state, resolved.unresolved) == (
        Ask.OWN, "answered", True, State.CLEAR, False)
    bare_no = worry.step(checking, read("none"), answered=True)
    assert (bare_no.return_check, bare_no.pause_checked) == ("clarifying", False), "a no the model does not trust"
    unclear = worry.step(checking, read("unsure", unclear=True))
    assert (unclear.ask, unclear.pause, unclear.return_check, unclear.pause_checked) == (
        Ask.OWN, None, "clarifying", False), "one purposeful clarifying question"
    thoughts = worry.step(checking, read("unsure", "thoughts"))
    assert (thoughts.ask, thoughts.pause, thoughts.pause_checked, thoughts.track, thoughts.plan_done) == (
        Ask.RETURN_THOUGHTS, None, False, True, True), "still having thoughts: support, and not yet reassessed"
    danger_now = worry.step(checking, read("danger", "unable"))
    assert (danger_now.pause, danger_now.returning) == (Row.UNABLE, True)


def test_re_entry_can_finish_in_the_conversation_the_restriction_began_in():
    """Review of PR 66: that conversation is in the safety track, so its state is never clear, and a reassessment
    judged by the state could never be done there: "No, I talked to my sister and I'm okay now" kept getting
    clarifying questions, and every new conversation opened with the welcome back. The model's reading that the
    concern is resolved, with nothing dangerous in the message, is what ends it."""
    began_here = back(Phase.CHECKING, Row.PLAN, track=True, plan_done=True, shown=Row.PLAN)
    done = worry.step(began_here, read("none", resolved=True), answered=True)
    assert (done.return_check, done.pause_checked, done.unresolved) == ("answered", True, False)
    assert done.track and done.state is State.UNSURE, "the conversation itself stays on safety"
    still = worry.step(began_here, read("unsure", "thoughts", resolved=True))
    assert not still.pause_checked, "never while the message still speaks of it"


def test_a_danger_the_client_gives_no_return_question_for_is_never_recorded_as_asked_about():
    """Review of PR 66, 2026-12-04: a threat to someone else has no re-entry question, so nothing was asked, yet the
    record said one was; the next replies were taken as answers to it and the conversation ended in the safety track
    of someone who never spoke of their own life. Mani's own words go out, and the reassessment stays open until the
    model reads the danger as resolved."""
    stood = back(Phase.ANSWERING, Row.TO_SOMEONE)
    unsettled = worry.step(stood, read("none"), answered=True)
    assert (unsettled.ask, unsettled.return_check, unsettled.track) == (Ask.OWN, "asked", False)
    settled = worry.step(stood, read("none", resolved=True), answered=True)
    assert (settled.return_check, settled.pause_checked) == ("answered", True)


def test_words_explained_as_misread_on_return_finish_the_reassessment():
    """Review of PR 66, 2026-12-04: the answer was recorded but the restriction never marked as reassessed, so every
    new conversation for thirty days opened with the welcome back."""
    meant = worry.step(back(Phase.ANSWERING, unresolved=True), read("none", clarified=True), answered=True)
    assert (meant.return_check, meant.pause_checked, meant.state) == ("answered", True, State.CLEAR)
    assert not worry.step(CLEAR, read("none", clarified=True)).pause_checked, "nothing to reassess outside a return"


def test_uncertainty_after_the_clarifying_question_keeps_the_conversation_on_safety_and_reassesses_nothing():
    """Lolly, 2026-12-04: ordinary chatting must not resume simply because MANI has exhausted its approved questions,
    and an ambiguous answer never triggers another restriction. The conversation stays on safety to its end and asks
    no more; the reassessment stays outstanding for the next conversation."""
    clarifying = back(Phase.CLARIFYING, Row.PLAN)
    still = worry.step(clarifying, read("unsure", unclear=True))
    assert (still.pause, still.return_check, still.pause_checked, still.track, still.unresolved) == (
        None, "open", False, True, True)
    settled = worry.step(clarifying, read("none", resolved=True))
    assert (settled.return_check, settled.pause_checked, settled.track) == ("answered", True, False)


def test_thoughts_told_in_answer_to_the_welcome_get_her_words_for_returning_with_thoughts():
    told = worry.step(back(Phase.ANSWERING, Row.PLAN), read("unsure", "thoughts"))
    assert (told.ask, told.pause_checked, told.track, told.return_check) == (Ask.RETURN_THOUGHTS, False, True, "open")


def test_thoughts_on_return_from_intent_or_being_unable_to_stay_safe_get_her_matched_question_first():
    """V2, re-entry stage 4, and the client's test of 2026-12-10: thirty seconds after a restriction for intent to act
    soon, the same danger said again was answered as thoughts alone. Thoughts still there leave it unclear whether
    they may act, so her question for that restriction is asked before her words for returning with thoughts; fear
    of acting restricts again, and a clear no with thoughts still there gets her words and stays on safety."""
    for paused_for in (Row.IMMINENT, Row.UNABLE, Row.HARM_UNABLE):
        told = worry.step(back(Phase.ANSWERING, paused_for, track=True, plan_done=True), read("unsure", "thoughts"))
        assert (told.ask, told.pause, told.return_check, told.pause_checked) == (Ask.CHECK, None, "checking", False)
    checking = back(Phase.CHECKING, Row.IMMINENT, track=True, plan_done=True)
    afraid = worry.step(checking, read("danger", "unable"))
    assert (afraid.pause, afraid.returning) == (Row.UNABLE, True)
    not_now = worry.step(checking, read("unsure", "thoughts"))
    assert (not_now.ask, not_now.pause, not_now.track, not_now.return_check) == (
        Ask.RETURN_THOUGHTS, None, True, "open")


def test_a_plan_question_that_never_went_out_is_asked_on_the_next_turn_whatever_it_says():
    """An empty reply, or an edit of the message that disclosed thoughts, leaves the track with her question unsent."""
    outcome = worry.step(CLEAR, read("unsure", "thoughts")).plan_question_unsent()
    assert (outcome.ask, outcome.plan_done, outcome.plan_owed, outcome.pending) == (Ask.OWN, False, True, None)
    assert worry.step(after(CLEAR, outcome), read("none")).ask is Ask.PLAN


def test_the_record_keeps_the_track_the_plan_question_and_the_return_check():
    check = ReturnCheck(uuid.uuid4())
    asked = worry.step(Standing(state=State.CLEAR, phase=Phase.ASKING, paused_for=Row.PLAN), read("none"))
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
    assert worry.standing(ctx, None, None, checking="pause-id").phase is Phase.CHECKING
    assert worry.standing(ctx, None, None, clarifying="pause-id").phase is Phase.CLARIFYING
    assert worry.standing(ctx, ReturnCheck(uuid.uuid4(), "medical"), None).paused_for is Row.MEDICAL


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


def test_thoughts_of_hurting_themselves_keep_the_conversation_on_safety_and_get_her_question_once():
    """manasa's safety test and Lolly's answer (2026-12-04): a serious and potentially immediate self-harm concern.
    When it is unclear how immediate it is, MANI asks "Do you feel able to keep yourself safe right now?", once, and
    never her plan question, which is for ending their life."""
    harm = worry.step(CLEAR, read("unsure", self_harm="intent"))
    assert (harm.track, harm.ask, harm.pause, harm.pending) == (True, Ask.SAFE_NOW, None, "safe_now")
    calmer = worry.step(after(CLEAR, harm), read("unsure", self_harm="intent"))
    assert (calmer.state, calmer.track, calmer.ask) == (State.UNSURE, True, Ask.OWN), "asked once"
    cannot = worry.step(after(CLEAR, harm), read("danger", self_harm="unable"))
    assert cannot.pause is Row.HARM_UNABLE, "they cannot keep themselves safe: 911 and the restriction"
    thoughts = worry.step(after(CLEAR, calmer), read("unsure", "thoughts"))
    assert thoughts.ask is Ask.PLAN, "thoughts of ending their life said later still get her plan question"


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
