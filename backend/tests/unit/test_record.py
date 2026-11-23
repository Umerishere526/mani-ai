# ABOUTME: The thread record a turn keeps: their words as evidence checked against their messages, Mani's guesses apart,
# ABOUTME: challenges, answered stages and steps, the sets declined or finished, and the safety keys kept through.

from mani.chat import record as rec
from mani.chat.plan import Plan, Pushback, Safety, Said, SetMove, StageAnswer, Summary
from mani.chat.record import declined, finished


# The record stage 2 keeps: evidence checked against their messages, guesses kept apart, challenges and steps.


def turn_with(before: dict | None = None, *, theirs: list[str], step: str = "listen", challenge: dict | None = None,
              **plan_fields) -> dict:
    plan = Plan(safety=Safety(level="none"), step=step, **plan_fields)
    return rec.with_turn(before or {}, plan, theirs, declined=[], finished=[], step=step, adds=None, question=None,
                         challenge=challenge)


def test_said_is_kept_only_when_found_in_its_message():
    after = turn_with(said=[Said(message=1, text="never says good job", restates=None),
                            Said(message=1, text="invented detail entirely", restates=None)],
                      theirs=["she never says good job"])
    assert [s["text"] for s in rec.said(after)] == ["never says good job"]


def test_a_restatement_points_to_the_same_evidence():
    before = {"said": [{"id": 0, "message": 1, "text": "boss doesn't trust me", "restates": None}]}
    after = turn_with(before, said=[Said(message=2, text="doesn't believe I can do the job", restates=0)],
                      theirs=["my boss doesn't trust me", "maybe she doesn't believe I can do the job"])
    assert rec.same_evidence(after, 1) == 0


def test_a_stage_is_answered_only_when_every_cited_entry_is_kept():
    after = turn_with(said=[Said(message=1, text="I'm turning into my dad", restates=None),
                            Said(message=1, text="a thing never said", restates=None)],
                      set=SetMove(action="none", framework=None, stage=None, stages_answered=[
                          StageAnswer(stage="belief", said=[0, 1]), StageAnswer(stage="activate", said=[0])]),
                      theirs=["honestly I'm turning into my dad"])
    assert rec.stages(after) == {"activate": [0]}


def test_two_nowheres_drop_a_challenge():
    before = {"said": [{"id": 0, "message": 1, "text": "x", "restates": None}],
              "challenges": [{"point": "it's about the work", "grounded_in": [0], "used": [0], "nowhere": 1,
                              "status": "raised"}],
              "steps": [{"step": "challenge", "question": None, "adds": None, "landed": None, "challenge": 0}]}
    after = turn_with(before, landed="nowhere", theirs=["x"])
    assert rec.challenges(after)[0]["nowhere"] == 2 and rec.challenges(after)[0]["status"] == "dropped"


def test_already_said_marks_the_last_question_answered():
    before = {"steps": [{"step": "explore", "question": "what did she say?", "adds": None, "landed": None,
                         "challenge": None}]}
    after = turn_with(before, said=[Said(message=1, text="I already told you what she said", restates=None)],
                      pushback=[Pushback(about="what did she say?", kind="already_said", instead=None, said=[0])],
                      theirs=["I already told you what she said"])
    assert rec.steps(after)[0]["answered"] is True


def test_a_misread_is_kept_only_when_it_cites_their_words():
    kept_one = turn_with(said=[Said(message=1, text="not angry, I'm hurt", restates=None)],
                         pushback=[Pushback(about="angry at her", kind="misread", instead="hurt", said=[0])],
                         theirs=["no, I'm not angry, I'm hurt"])
    uncited = turn_with(pushback=[Pushback(about="angry at her", kind="misread", instead="hurt", said=[])],
                        theirs=["no, I'm not angry, I'm hurt"])
    assert rec.rejected(kept_one) == [{"reading": "angry at her", "instead": "hurt"}]
    assert rec.rejected(uncited) == []


def test_a_disagreement_holds_the_open_challenge():
    before = {"said": [{"id": 0, "message": 1, "text": "she could fix it herself", "restates": None}],
              "challenges": [{"point": "the work has to meet the standard", "grounded_in": [0], "used": [0],
                              "nowhere": 0, "status": "raised"}]}
    after = turn_with(before, said=[Said(message=2, text="that's not fair, it's personal", restates=None)],
                      pushback=[Pushback(about="the work has to meet the standard", kind="disagreed_with_point",
                                         instead=None, said=[1])],
                      theirs=["she could fix it herself", "that's not fair, it's personal"])
    assert rec.challenges(after)[0]["status"] == "held" and rec.rejected(after) == []


def test_a_goal_is_kept_only_when_it_cites_kept_evidence():
    cited = turn_with(said=[Said(message=1, text="sleep without replaying work", restates=None)],
                      goal=Summary(summary="sleep again", said=[0]),
                      theirs=["I just want to sleep without replaying work"])
    uncited = turn_with(goal=Summary(summary="sleep again", said=[]), theirs=["hi"])
    assert rec.goal(cited) == {"summary": "sleep again", "said": [0]} and rec.goal(uncited) is None


def test_each_reply_is_kept_as_a_step_and_relating_is_remembered():
    after = turn_with(step="relate", theirs=["hi"])
    assert rec.steps(after)[-1]["step"] == "relate" and rec.related(after) is True


def test_an_old_thread_keeps_its_rejected_readings_and_safety_keys():
    old = {"route": {"goal": "x"}, "notes": "n", "rejected": [{"reading": "angry", "instead": "hurt"}],
           "danger_reached": True}
    after = turn_with(old, theirs=["hello"])
    assert rec.rejected(after) == old["rejected"] and after["danger_reached"] is True
    assert "route" not in after and "notes" not in after


def test_a_record_with_nothing_declined_or_finished_reads_as_empty_lists():
    assert declined({}) == [] and finished({}) == []
    assert declined({"declined": ["abcde"]}) == ["abcde"]


def test_a_restatement_of_an_entry_not_kept_points_nowhere():
    """A restates link is mapped like a citation: to a kept entry, never to itself or to an id that doesn't exist."""
    before = {"said": [{"id": 0, "message": 1, "text": "my boss doubts me", "restates": None}]}
    theirs = ["my boss doubts me", "she still doubts me about the big account"]
    after = turn_with(before, said=[Said(message=2, text="an invented line entirely", restates=None),
                                    Said(message=2, text="still doubts me big account", restates=1),
                                    Said(message=2, text="doubts me about the big account", restates=99)],
                      theirs=theirs)
    assert [(s["id"], s["restates"]) for s in rec.said(after)] == [(0, None), (1, None), (2, None)]


def test_a_restatement_of_a_new_entry_kept_this_turn_follows_its_kept_id():
    theirs = ["she never trusts my work", "she doesn't trust anything I hand in"]
    after = turn_with(said=[Said(message=1, text="invented words entirely here", restates=None),
                            Said(message=1, text="never trusts my work", restates=None),
                            Said(message=2, text="doesn't trust anything I hand in", restates=1)], theirs=theirs)
    assert [(s["id"], s["restates"]) for s in rec.said(after)] == [(0, None), (1, 0)]
