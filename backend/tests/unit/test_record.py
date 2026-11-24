# ABOUTME: The thread record a turn keeps: Mani's notes and route, the readings they rejected, and the frameworks declined
# ABOUTME: or finished, merged onto what is there so the safety keys the pause rules read are never lost.

from mani.chat.record import (declined, disagreed, feelings_asked, finished, left, redirected, rejected, route,
                              with_outcomes)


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


def test_only_a_misread_is_kept_as_rejected_never_a_point_they_disagreed_with():
    """A point they disagree with is kept apart (see the disagreed tests); only a misreading is a rejected reading."""
    after = with_outcomes({}, notes=None, route=None, declined=[], finished=[], newly_rejected=[
        {"reading": "it's about the work, not about you", "instead": "it feels personal", "kind": "disagreed_with_point"},
        {"reading": "giving 80% effort", "instead": "the bare minimum 80% of the time", "kind": "misread"}])
    assert rejected(after) == [{"reading": "giving 80% effort", "instead": "the bare minimum 80% of the time"}]


def test_a_disagreed_point_is_kept_apart_from_misreads():
    after = with_outcomes({}, notes=None, route=None, declined=[], finished=[], newly_rejected=[
        {"reading": "she meant well", "kind": "disagreed_with_point", "instead": None},
        {"reading": "angry", "kind": "misread", "instead": "hurt"}])
    assert disagreed(after) == ["she meant well"]
    assert rejected(after) == [{"reading": "angry", "instead": "hurt"}]


def test_a_disagreed_point_is_kept_once_and_only_the_five_latest():
    kept = {"disagreed": ["a", "b", "c", "d", "e"]}
    again = with_outcomes(kept, notes=None, route=None, declined=[], finished=[],
                          newly_rejected=[{"reading": "e", "kind": "disagreed_with_point", "instead": None}])
    assert disagreed(again) == ["a", "b", "c", "d", "e"]
    more = with_outcomes(kept, notes=None, route=None, declined=[], finished=[],
                         newly_rejected=[{"reading": "f", "kind": "disagreed_with_point", "instead": None}])
    assert disagreed(more) == ["b", "c", "d", "e", "f"]


def test_a_redirection_is_kept_apart_for_the_rest_of_the_conversation():
    """The client, 2026-11-23: an acknowledged correction changed one reply and then the subject came back."""
    after = with_outcomes({}, notes=None, route=None, declined=[], finished=[], newly_rejected=[
        {"reading": "her friend's needs", "instead": "Thanksgiving on Thursday", "kind": "redirected"}])
    assert redirected(after) == [{"reading": "her friend's needs", "instead": "Thanksgiving on Thursday"}]
    assert rejected(after) == []
    again = with_outcomes(after, notes=None, route=None, declined=[], finished=[], newly_rejected=[
        {"reading": "her friend's needs", "instead": None, "kind": "redirected"}])
    assert len(redirected(again)) == 1


def test_a_set_left_and_the_feelings_question_are_kept_for_the_conversation():
    after = with_outcomes({}, notes=None, route=None, declined=[], finished=[], left=["abcde"], feelings_asked=True)
    assert left(after) == ["abcde"] and feelings_asked(after)
    kept = with_outcomes(after, notes=None, route=None, declined=[], finished=[])
    assert left(kept) == ["abcde"] and feelings_asked(kept)


def test_readings_are_stored_kept_when_none_and_removed_when_empty():
    entry = {"id": "r1", "kind": "belief", "text": "t", "quote": "q", "status": "guessed", "said_back_once": False}
    stored = with_outcomes({}, notes=None, route=None, declined=[], finished=[], readings=[entry])
    assert stored["readings"] == [entry]
    assert with_outcomes(stored, notes=None, route=None, declined=[], finished=[])["readings"] == [entry]
    assert "readings" not in with_outcomes(stored, notes=None, route=None, declined=[], finished=[], readings=[])
