# ABOUTME: The readings the overseer makes of the person and how code keeps them: quotes verified, guesses settled by
# ABOUTME: a reflection they take up, corrections handed on, the cap, and a short "what?" recognized.

from mani.chat.reading import MAX_KEPT, apply, confused, quoted, settled_belief
from mani.chat.reply import Reading, Underneath

THEIRS = ["we haven't talked in months", "I’m scared we’ll just stop being friends."]
LAST = "Maybe part of you wonders whether the friendship is already ending."


def reading(*entries, said="they have not talked in months") -> Reading:
    return Reading(said=said, underneath=list(entries))


def stored(number: int, status="guessed", kind="belief", text=None) -> dict:
    return {"id": f"r{number}", "kind": kind, "text": text or f"t{number}", "quote": "q", "status": status,
            "said_back_once": False}


def test_a_new_guess_resting_on_their_words_is_kept_as_guessed():
    applied = apply({}, reading(Underneath(kind="belief", text="the friendships will end", quote="haven't talked in months")),
                    their_messages=THEIRS, last_reply=None)
    assert applied.readings == [{"id": "r1", "kind": "belief", "text": "the friendships will end",
                                 "quote": "haven't talked in months", "status": "guessed", "said_back_once": False}]


def test_a_guess_with_a_made_up_quote_is_dropped():
    applied = apply({}, reading(Underneath(kind="other", text="x", quote="they never call me")), their_messages=THEIRS,
                    last_reply=None)
    assert applied.readings == [] and applied.trace[0]["outcome"] == "dropped_quote"


def test_a_quote_verifies_through_case_curly_quotes_and_punctuation():
    assert quoted("i'm scared we'll just stop being friends", THEIRS)
    assert quoted("“we haven’t talked in months.”", THEIRS)
    assert not quoted("", THEIRS)


def test_a_belief_their_own_words_state_fits_at_once():
    entry = Underneath(kind="belief", text="we'll stop being friends", quote="scared we'll just stop being friends",
                       in_their_words=True)
    assert apply({}, reading(entry), their_messages=THEIRS, last_reply=None).readings[0]["status"] == "fits"


def test_a_guess_said_back_and_taken_up_fits():
    entry = Underneath(kind="belief", text="the friendship is ending", quote="haven't talked in months",
                       said_back="whether the friendship is already ending", answer="fits")
    assert apply({}, reading(entry), their_messages=THEIRS, last_reply=LAST).readings[0]["status"] == "fits"


def test_fits_without_the_said_back_words_in_manis_last_reply_stays_guessed():
    entry = Underneath(kind="belief", text="t", quote="haven't talked in months", said_back="you feel abandoned",
                       answer="fits")
    assert apply({}, reading(entry), their_messages=THEIRS, last_reply=LAST).readings[0]["status"] == "guessed"


def test_a_stored_guess_is_settled_when_the_words_said_back_are_in_the_last_reply():
    entry = Underneath(id="r1", kind="belief", text="t1", quote="q", said_back="the friendship is already ending",
                       answer="fits")
    applied = apply({"readings": [stored(1)]}, reading(entry), their_messages=THEIRS, last_reply=LAST)
    assert applied.readings[0]["status"] == "fits" and applied.trace == [{"text": "t1", "outcome": "fits"}]


def test_a_corrected_reading_leaves_the_list_and_is_handed_to_the_rejected_list():
    record = {"readings": [{"id": "r1", "kind": "belief", "text": "t", "quote": "q", "status": "fits",
                            "said_back_once": True}]}
    applied = apply(record, reading(Underneath(id="r1", kind="belief", text="t", quote="haven't talked in months",
                                               answer="corrected", instead="it's just the hours I work")),
                    their_messages=THEIRS, last_reply=LAST)
    assert applied.readings == [] and applied.corrected == [
        {"reading": "t", "kind": "misread", "instead": "it's just the hours I work"}]


def test_a_correction_is_kept_even_when_its_quote_is_not_in_their_messages():
    entry = Underneath(kind="other", text="you feel abandoned", quote="not something they said", answer="corrected",
                       instead="I'm just tired")
    applied = apply({}, reading(entry), their_messages=THEIRS, last_reply=LAST)
    assert applied.readings == [] and applied.trace == [{"text": "you feel abandoned", "outcome": "corrected"}]
    assert applied.corrected == [{"reading": "you feel abandoned", "kind": "misread", "instead": "I'm just tired"}]


def test_a_guess_matching_a_rejected_reading_is_dropped():
    record = {"rejected": [{"reading": "You feel abandoned.", "instead": None}]}
    applied = apply(record, reading(Underneath(kind="other", text="you feel ABANDONED", quote="haven't talked in months")),
                    their_messages=THEIRS, last_reply=None)
    assert applied.readings == [] and applied.trace[0]["outcome"] == "dropped_rejected"


def test_an_unanswered_reflection_stays_guessed_and_is_marked_said_back_once():
    entry = Underneath(id="r1", kind="belief", text="t1", quote="q", said_back="already ending", answer="unanswered")
    applied = apply({"readings": [stored(1)]}, reading(entry), their_messages=THEIRS, last_reply=LAST)
    assert applied.readings[0]["status"] == "guessed" and applied.readings[0]["said_back_once"] is True
    assert applied.trace == [{"text": "t1", "outcome": "unanswered"}]


def test_an_unknown_id_is_dropped():
    entry = Underneath(id="r9", kind="belief", text="t", quote="haven't talked in months")
    applied = apply({"readings": [stored(1)]}, reading(entry), their_messages=THEIRS, last_reply=None)
    assert applied.readings == [stored(1)] and applied.trace == [{"text": "t", "outcome": "dropped_unknown_id"}]


def test_past_the_cap_the_oldest_guess_goes_first():
    record = {"readings": [stored(1, "fits"), *[stored(number) for number in range(2, MAX_KEPT + 1)]]}
    entry = Underneath(kind="other", text="new", quote="haven't talked in months")
    applied = apply(record, reading(entry), their_messages=THEIRS, last_reply=None)
    assert [item["id"] for item in applied.readings] == ["r1", "r3", "r4", "r5", "r6", "r7"]
    assert {"text": "t2", "outcome": "dropped_cap"} in applied.trace


def test_settled_belief_is_the_most_recent_belief_that_fits():
    readings = [stored(1, "fits", text="a"), stored(2, "fits", "other", "b"), stored(3, "fits", text="c"),
                stored(4, "guessed", text="d")]
    assert settled_belief(readings) == "c"
    assert settled_belief([stored(1), stored(2, "fits", "other")]) is None


def test_only_a_short_what_fires():
    for said in ("what?", "What", "huh?", "what do you mean?", "I don't understand", "i dont get it", "Sorry?",
                 "what does that mean", "come again?", "I'm confused"):
        assert confused(said), said
    for said in ("What should I do about it?", "what happened was he left", "I don't understand why she left",
                 "what do you mean by that, I told you I work late every night"):
        assert not confused(said), said


def test_a_stored_belief_their_latest_words_state_fits():
    entry = Underneath(id="r1", kind="belief", text="t1", quote="scared we'll just stop being friends",
                       in_their_words=True)
    applied = apply({"readings": [stored(1)]}, reading(entry), their_messages=THEIRS, last_reply=None)
    assert applied.readings[0]["status"] == "fits" and applied.trace == [{"text": "t1", "outcome": "fits"}]


def test_a_stored_belief_restated_in_their_words_without_a_true_quote_stays_guessed():
    entry = Underneath(id="r1", kind="belief", text="t1", quote="they will all leave me", in_their_words=True)
    applied = apply({"readings": [stored(1)]}, reading(entry), their_messages=THEIRS, last_reply=None)
    assert applied.readings[0]["status"] == "guessed" and applied.trace == [{"text": "t1", "outcome": "kept"}]
