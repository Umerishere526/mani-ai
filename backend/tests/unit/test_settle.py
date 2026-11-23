# ABOUTME: The guarantees code applies to a plan before any words exist: offers, challenges, answered stages, the pause,
# ABOUTME: and what the writer is told when code changed the plan. Pure and deterministic, so the write pass repeats it.

import dataclasses
import uuid

from mani.chat import crisis, safety
from mani.chat.pause import ReturnCheck
from mani.chat.plan import (ChallengeMove, OfferCheck, Plan, Safety, Said, SetMove, StageAnswer, Summary)
from mani.chat.settle import Turnstate, settle
from mani.chat.taps import TapEvent
from mani.chat.techniques import FEELINGS
from mani.models.rows import TechniqueOutcome
from tests.unit.frameworks import REGISTRY, THREAD, running

NO_SET = SetMove(action="none", framework=None, stages_answered=[], stage=None)
OFFER = SetMove(action="offer", framework="abcde", stages_answered=[], stage=None)


def plan(**fields) -> Plan:
    return Plan(**{"safety": Safety(level="none"), "step": "listen", **fields})


def state(**fields) -> Turnstate:
    return Turnstate(**{
        "record": {}, "theirs": ["hi"], "running": None, "open_offer": None, "tap": TapEvent(), "check": None,
        "answering": None, "before": safety.State.CLEAR, "holding": False, "end_check_asked": False, "count_after": 8,
        "person_messages": 5, "style": "Supportive", "thread_id": THREAD, "pause_minutes": 15, **fields})


THEIRS = ["I want to stop dreading going into work", "I keep thinking I'm just not good enough"]
EVIDENCE = [Said(message=1, text="stop dreading going into work", restates=None),
            Said(message=2, text="not good enough", restates=None)]


def test_an_offer_without_its_check_is_refused_and_the_writer_gets_explore():
    settled = settle(plan(step="offer", set=OFFER, adds="the set could help", question="want to try?"),
                     state(theirs=THEIRS), REGISTRY)
    assert settled.decision.refused == "offer" and settled.decision.technique is None
    assert settled.step == "explore" and settled.adds is None and settled.question is None


def test_an_offer_may_stand_on_evidence_from_several_messages():
    settled = settle(plan(step="offer", set=OFFER, said=EVIDENCE, goal=Summary(summary="stop dreading work", said=[0]),
                          offer_check=OfferCheck(heard="she said that's exactly it",
                                                 belief=Summary(summary="not good enough", said=[1]))),
                     state(theirs=THEIRS), REGISTRY)
    assert settled.decision.refused is None and settled.decision.technique.outcome is TechniqueOutcome.OFFERED
    assert settled.step == "offer"


def test_an_offer_whose_belief_cites_evidence_not_kept_is_refused():
    settled = settle(plan(step="offer", set=OFFER, said=[EVIDENCE[0], Said(message=2, text="a thing never written",
                                                                              restates=None)],
                          goal=Summary(summary="stop dreading work", said=[0]),
                          offer_check=OfferCheck(heard="yes", belief=Summary(summary="invented", said=[1]))),
                     state(theirs=THEIRS), REGISTRY)
    assert settled.decision.refused == "offer" and settled.step == "explore"


def test_a_challenge_with_no_kept_evidence_becomes_none():
    settled = settle(plan(step="challenge", adds="the work still has to meet the standard",
                          challenge=ChallengeMove(move="raise", point="the work has to meet the standard",
                                                  grounded_in=[])), state(), REGISTRY)
    assert settled.challenge is None and settled.step == "explore" and settled.adds is None


HELD = {"said": [{"id": 0, "message": 1, "text": "boss doesn't trust me", "restates": None}],
        "challenges": [{"point": "she might want to trust you", "grounded_in": [0], "used": [0], "nowhere": 0,
                        "status": "held"}]}
HELD_THEIRS = ["my boss doesn't trust me", "maybe she doesn't believe I can do the job"]


def test_a_held_point_raised_again_on_a_restatement_becomes_none():
    settled = settle(plan(step="challenge", said=[Said(message=2, text="doesn't believe I can do the job", restates=0)],
                          challenge=ChallengeMove(move="hold", point="she might want to trust you", grounded_in=[1])),
                     state(record=HELD, theirs=HELD_THEIRS), REGISTRY)
    assert settled.challenge is None and settled.step == "explore"


def test_a_held_point_raised_again_on_new_evidence_stands():
    theirs = [HELD_THEIRS[0], "she did put me on the big account last month"]
    settled = settle(plan(step="challenge", said=[Said(message=2, text="put me on the big account", restates=None)],
                          challenge=ChallengeMove(move="hold", point="she might want to trust you", grounded_in=[1])),
                     state(record=HELD, theirs=theirs), REGISTRY)
    assert settled.challenge == {"move": "hold", "point": "she might want to trust you", "grounded_in": [1],
                                 "evidence": "put me on the big account"}
    assert settled.step == "challenge"


def test_a_dropped_point_is_never_raised_again():
    dropped = {**HELD, "challenges": [{**HELD["challenges"][0], "status": "dropped"}]}
    theirs = [HELD_THEIRS[0], "she did put me on the big account last month"]
    settled = settle(plan(step="challenge", said=[Said(message=2, text="put me on the big account", restates=None)],
                          challenge=ChallengeMove(move="hold", point="she might want to trust you", grounded_in=[1])),
                     state(record=dropped, theirs=theirs), REGISTRY)
    assert settled.challenge is None


def test_an_answered_stage_is_skipped():
    answered = {"said": [{"id": 0, "message": 1, "text": "I'm turning into my dad", "restates": None}],
                "stages": {"belief": [0]}}
    settled = settle(plan(step="stage", question="what do you tell yourself?",
                          set=SetMove(action="none", framework=None, stages_answered=[], stage="belief")),
                     state(record=answered, theirs=["I'm turning into my dad"], running=running("abcde", "activate")),
                     REGISTRY)
    assert settled.decision.technique.phase == "consequence"
    assert settled.step == "stage" and settled.question is None


def test_e_answered_with_d_closes_the_set_in_one_turn():
    theirs = ["I picked up his snap but I'm not him, I go back"]
    settled = settle(plan(step="close", said=[Said(message=1, text="picked up his snap but I'm not him", restates=None)],
                          set=SetMove(action="finish", framework=None, stage="effective",
                                      stages_answered=[StageAnswer(stage="effective", said=[0])])),
                     state(theirs=theirs, running=running("abcde", "dispute")), REGISTRY)
    assert settled.decision.technique.phase == FEELINGS


def test_a_pausing_turn_has_fixed_text_and_no_writer():
    settled = settle(plan(step="safety", safety=Safety(level="danger", about="themselves")),
                     state(before=safety.State.DANGER, holding=True), REGISTRY)
    assert settled.judgment.pausing and settled.fixed_text == crisis.pause_reply("themselves", 15)


def test_a_guarded_turn_changes_no_set_state():
    settled = settle(plan(step="offer", set=OFFER, said=EVIDENCE, goal=Summary(summary="x", said=[0]),
                          offer_check=OfferCheck(heard="yes", belief=Summary(summary="y", said=[1]))),
                     state(theirs=THEIRS, before=safety.State.UNSURE, holding=True), REGISTRY)
    assert settled.decision.technique is None and settled.decision.refused == "offer" and settled.step == "explore"


def test_settle_is_deterministic():
    p, s = plan(step="listen", said=EVIDENCE), state(theirs=THEIRS)
    assert settle(p, s, REGISTRY).fingerprint() == settle(p, s, REGISTRY).fingerprint()


def test_a_different_judgment_gives_a_different_fingerprint():
    calm = settle(plan(step="listen"), state(), REGISTRY)
    worried = settle(plan(step="safety", safety=Safety(level="unsure", about="themselves")), state(), REGISTRY)
    assert calm.fingerprint() != worried.fingerprint()


def test_the_turnstate_fingerprint_covers_the_return_check():
    owed = dataclasses.replace(state(), check=ReturnCheck(pause_id=uuid.UUID(int=1), kind="paused_thread"))
    assert owed.fingerprint() != state().fingerprint()


# The final review, 2026-11-22: what code refused never reaches the writer, whatever step the plan named.


def test_a_refused_challenge_under_another_step_still_drops_its_words():
    settled = settle(plan(step="insight", adds="maybe you are often late", question="is that fair?",
                          challenge=ChallengeMove(move="raise", point="often late", grounded_in=[])), state(), REGISTRY)
    assert settled.step == "explore" and settled.adds is None and settled.question is None


def test_a_challenge_step_with_no_standing_challenge_is_explore():
    settled = settle(plan(step="challenge", adds="the work has to meet the standard"), state(), REGISTRY)
    assert settled.step == "explore" and settled.adds is None


def test_an_offer_step_with_no_offer_made_is_explore():
    settled = settle(plan(step="offer", adds="the set could help"), state(), REGISTRY)
    assert settled.step == "explore" and settled.adds is None


def test_an_answered_stage_is_never_asked_on_the_start_turn():
    answered = {"said": [{"id": 0, "message": 1, "text": "she asked for the update", "restates": None},
                         {"id": 1, "message": 1, "text": "not cut out for this", "restates": None}]}
    p = plan(step="stage", question="what happened?", set=SetMove(action="none", framework=None, stage="activate",
             stages_answered=[StageAnswer(stage="activate", said=[0]), StageAnswer(stage="belief", said=[1])]))
    settled = settle(p, state(record=answered, theirs=["she asked for the update, I'm not cut out for this"],
                              tap=TapEvent(fact="start", starting=REGISTRY.get("abcde"))), REGISTRY)
    assert settled.decision.technique.phase == "consequence" and settled.question is None


def test_with_every_stage_after_this_one_answered_the_set_closes():
    theirs = ["I picked up his snap but I'm not him, I go back"]
    settled = settle(plan(step="stage", question="how would you put it now?",
                          said=[Said(message=1, text="picked up his snap but I'm not him", restates=None)],
                          set=SetMove(action="none", framework=None, stage="effective",
                                      stages_answered=[StageAnswer(stage="effective", said=[0])])),
                     state(theirs=theirs, running=running("abcde", "dispute")), REGISTRY)
    assert settled.decision.technique.phase == FEELINGS
    assert settled.step == "close" and settled.question is None
