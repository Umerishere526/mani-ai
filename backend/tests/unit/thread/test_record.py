# ABOUTME: The thread record a turn keeps: Mani's notes and the frameworks declined or finished, merged onto what is
# ABOUTME: there so the safety keys the pause rules read are never lost.

from mani.chat.thread.record import declined, finished, with_outcomes


def test_outcomes_merge_onto_the_record_and_keep_the_safety_keys():
    record = {"notes": "a", "danger_reached": True}
    after = with_outcomes(record, notes=None, declined=["abcde"], finished=[])
    assert after == {"notes": "a", "danger_reached": True, "declined": ["abcde"], "finished": []}


def test_new_notes_replace_the_old_ones():
    assert with_outcomes({"notes": "a"}, notes="b", declined=[], finished=[])["notes"] == "b"


def test_a_record_with_nothing_declined_or_finished_reads_as_empty_lists():
    assert declined({}) == [] and finished({}) == []
    assert declined({"declined": ["abcde"]}) == ["abcde"]


def test_a_point_is_kept_once_said_and_an_empty_one_adds_nothing():
    """muhammad, 2026-11-25: a point made once is never made again, so the record keeps what was said."""
    from mani.chat.thread import record as rec

    after = rec.with_point({}, "  the reaction he fears is one he imagines ")
    assert rec.points(after) == ["the reaction he fears is one he imagines"]
    assert rec.with_point(after, "   ") == after
    many = {}
    for n in range(rec.POINTS_KEPT + 2):
        many = rec.with_point(many, f"point {n}")
    assert rec.points(many)[0] == "point 2" and len(rec.points(many)) == rec.POINTS_KEPT


def test_the_step_a_reply_judged_is_kept_and_an_unknown_one_keeps_the_last():
    from mani.chat.thread import record as rec

    kept = rec.with_where({}, " What_It_Means ")
    assert rec.where(kept) == "what_it_means"
    assert rec.where(rec.with_where(kept, "somewhere else")) == "what_it_means"
    assert rec.where(rec.with_where(kept, "")) == "what_it_means"
