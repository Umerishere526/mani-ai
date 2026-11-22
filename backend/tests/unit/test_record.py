# ABOUTME: The thread record a turn keeps: Mani's notes and route, the readings they rejected, and the frameworks declined
# ABOUTME: or finished, merged onto what is there so the safety keys the pause rules read are never lost.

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
                          newly_rejected=[{"reading": "about money", "instead": None}])
    assert rejected(after) == [{"reading": "angry at her", "instead": "hurt"}, {"reading": "about money", "instead": None}]


def test_a_reading_already_kept_is_not_added_twice():
    kept = {"rejected": [{"reading": "angry at her", "instead": "hurt"}]}
    after = with_outcomes(kept, notes=None, route=None, declined=[], finished=[],
                          newly_rejected=[{"reading": "angry at her", "instead": "sad"}])
    assert rejected(after) == [{"reading": "angry at her", "instead": "hurt"}]


def test_a_turn_with_no_rejection_keeps_the_list_and_adds_no_key():
    kept = {"rejected": [{"reading": "angry at her", "instead": "hurt"}]}
    assert rejected(with_outcomes(kept, notes="n", route=None, declined=[], finished=[])) == kept["rejected"]
    assert "rejected" not in with_outcomes({}, notes=None, route=None, declined=[], finished=[])
    assert rejected({}) == []
