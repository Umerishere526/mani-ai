# ABOUTME: The thread record a turn keeps: Mani's notes and route, the readings they rejected, and the frameworks declined
# ABOUTME: or finished, merged onto what is there so the safety keys the pause rules read are never lost.

from mani.chat import record as rec
from mani.chat.plan import Plan, Pushback, Safety, Said, SetMove, StageAnswer, Summary
from mani.chat.record import declined, finished, rejected, route, with_outcomes


def test_outcomes_merge_onto_the_record_and_keep_the_safety_keys():
    record = {"notes": "a", "danger_reached": True}
    after = with_outcomes(record, notes=None, route=None, declined=["abcde"], finished=[])
    assert after == {"notes": "a", "danger_reached": True, "declined": ["abcde"], "finished": []}


def test_new_notes_replace_the_old_ones():
    assert with_outcomes({"notes": "a"}, notes="b", route=None, declined=[], finished=[])["notes"] == "b"


def test_a_record_with_nothing_declined_or_finished_reads_as_empty_lists():
    assert declined({}) == [] and finished({}) == []
    assert declined({"declined": ["abcde"]}) == ["abcde"]


def test_the_route_is_stored_and_replaced_whole():
    first = with_outcomes({}, notes=None, route={"goal": "sleep again", "tried": [{"angle": "a"}]}, declined=[],
                          finished=[])
    second = with_outcomes(first, notes=None, route={"goal": "talk to him"}, declined=[], finished=[])
    assert route(second) == {"goal": "talk to him"}
    assert route(with_outcomes(second, notes=None, route=None, declined=[], finished=[])) == {"goal": "talk to him"}
    assert route({}) is None


def test_rejected_readings_are_added_to_the_ones_kept():
    kept = {"rejected": [{"reading": "angry at her", "instead": "hurt"}]}
    after = with_outcomes(kept, notes=None, route=None, declined=[], finished=[],
                          newly_rejected=[{"reading": "about money", "instead": None, "kind": "misread"}])
    assert rejected(after) == [{"reading": "angry at her", "instead": "hurt"}, {"reading": "about money", "instead": None}]


def test_a_reading_already_kept_is_not_added_twice():
    kept = {"rejected": [{"reading": "angry at her", "instead": "hurt"}]}
    after = with_outcomes(kept, notes=None, route=None, declined=[], finished=[],
                          newly_rejected=[{"reading": "angry at her", "instead": "sad", "kind": "misread"}])
    assert rejected(after) == [{"reading": "angry at her", "instead": "hurt"}]


def test_a_turn_with_no_rejection_keeps_the_list_and_adds_no_key():
    kept = {"rejected": [{"reading": "angry at her", "instead": "hurt"}]}
    assert rejected(with_outcomes(kept, notes="n", route=None, declined=[], finished=[])) == kept["rejected"]
    assert "rejected" not in with_outcomes({}, notes=None, route=None, declined=[], finished=[])
    assert rejected({}) == []


def test_only_a_misread_is_kept_never_a_point_they_disagreed_with():
    """A point they disagree with stays open to raise again from another angle; only a misreading is kept."""
    after = with_outcomes({}, notes=None, route=None, declined=[], finished=[], newly_rejected=[
        {"reading": "it's about the work, not about you", "instead": "it feels personal", "kind": "disagreed_with_point"},
        {"reading": "giving 80% effort", "instead": "the bare minimum 80% of the time", "kind": "misread"}])
    assert rejected(after) == [{"reading": "giving 80% effort", "instead": "the bare minimum 80% of the time"}]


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
