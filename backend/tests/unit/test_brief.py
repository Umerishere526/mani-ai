# ABOUTME: What the writer is told for one reply: the step, the one thing it adds, the question or none, and the few
# ABOUTME: things it needs, never the record of their words or Mani's guesses. Built from real settle results.

from mani.chat import safety
from mani.chat.brief import brief
from mani.chat.plan import ChallengeMove, Guesses, Plan, Reasoning, Safety, Said, SetMove, StageAnswer
from mani.chat.settle import Turnstate, settle
from mani.chat.taps import TapEvent
from tests.unit.frameworks import REGISTRY, THREAD, running

SAID = {"said": [{"id": 0, "message": 1, "text": "I snapped at my son", "restates": None}]}


def plan(**fields) -> Plan:
    return Plan(**{"safety": Safety(level="none"), "step": "listen", **fields})


def state(**fields) -> Turnstate:
    return Turnstate(**{
        "record": SAID, "theirs": ["I snapped at my son again tonight"], "running": None, "open_offer": None,
        "tap": TapEvent(), "check": None, "answering": None, "before": safety.State.CLEAR, "holding": False,
        "end_check_asked": False, "count_after": 8, "person_messages": 5, "style": "Directive", "thread_id": THREAD,
        "pause_minutes": 15, **fields})


def brief_for(p: Plan, s: Turnstate | None = None, held_lines: list[str] | None = None) -> str:
    s = s or state()
    return brief(settle(p, s, REGISTRY), p, state=s, registry=REGISTRY, held_lines=held_lines or [])


def test_the_brief_never_hands_the_writer_their_words_or_mani_guesses():
    text = brief_for(plan(step="insight", adds="the bar he holds himself to is his dad's, not his",
                          guesses=Guesses(feeling="shame", underneath="turning into his dad", keeps_going=None,
                                          needs=None),
                          open_threads=["his wife's comment"]))
    assert "I snapped at my son" not in text and "turning into his dad" not in text and "shame" not in text
    assert "his wife's comment" not in text
    assert "the bar he holds himself to is his dad's, not his" in text and "Directive" in text


def test_the_brief_tells_the_writer_never_to_say_a_rejected_reading():
    s = state(record={**SAID, "rejected": [{"reading": "angry at your son", "instead": "ashamed"}]})
    assert "Never say or imply" in brief_for(plan(step="support"), s) and "angry at your son" in brief_for(
        plan(step="support"), s)


def test_a_challenge_brief_carries_its_one_piece_of_evidence():
    text = brief_for(plan(step="challenge", challenge=ChallengeMove(move="raise", point="you went back to him",
                                                                    grounded_in=[0])))
    assert "you went back to him" in text and '"I snapped at my son"' in text and "Grant what is fair" in text


def test_both_truths_reach_the_writer_when_their_reasoning_only_partly_holds():
    text = brief_for(plan(step="insight", latest_reasoning=Reasoning(
        verdict="partly", both_truths="you deserve respect, and the work still has to meet the standard")))
    assert "the work still has to meet the standard" in text


def test_a_stay_brief_asks_for_no_task_and_no_new_angle():
    text = brief_for(plan(step="stay"))
    assert "no task" in text and "no new angle" in text


def test_no_question_is_said_plainly():
    assert "Ask no question." in brief_for(plan(step="support"))
    assert "Ask: what did you do next?" in brief_for(plan(step="explore", question="what did you do next?"))


def test_a_safety_step_brief_carries_the_safety_direction():
    text = brief_for(plan(step="safety", safety=Safety(level="unsure", about="themselves")),
                     held_lines=["A safety worry is open in this conversation."])
    assert "Safety in your instructions" in text and "A safety worry is open" in text


def test_the_start_of_a_set_fills_in_the_stages_answered_with_their_words():
    p = plan(step="stage", set=SetMove(action="none", framework=None, stage="consequence",
                                       stages_answered=[StageAnswer(stage="activate", said=[0])]))
    s = state(tap=TapEvent(fact="They tapped to start ABCDE.", starting=REGISTRY.get("abcde")))
    text = brief_for(p, s)
    assert '"I snapped at my son"' in text and "A is for Activating Event." in text


def test_a_running_stage_brief_names_its_line_and_purpose():
    p = plan(step="stage", question="what did you tell yourself?",
             set=SetMove(action="none", framework=None, stage="belief", stages_answered=[]))
    text = brief_for(p, state(running=running("abcde", "activate")))
    assert "B is for Belief." in text and "what did you tell yourself?" in text
