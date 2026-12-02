# ABOUTME: Holding a reply to one question: the question it chose goes after its text, and what it asked is known
# ABOUTME: exactly, so the next reply can be told; the text's own words are kept whole.

from mani.chat.questions import held_to_one, silenced_by


def test_the_chosen_question_goes_after_the_text_on_its_own_line_whatever_its_form():
    assert held_to_one("Your sister leans on you a lot.", "Tell me about the last time she asked.",
                       silenced=None) == (
        "Your sister leans on you a lot.\n\nTell me about the last time she asked.",
        "Tell me about the last time she asked.", None)


def test_text_that_asks_nothing_goes_out_exactly_as_written():
    text = "That sounds tiring.\n\nYou said \"why me?\" and left it there."
    assert held_to_one(text, "", silenced=None) == (text, "", None)


def test_a_question_the_text_asks_beside_the_chosen_one_is_taken_out_and_the_layout_kept():
    text = "You keep saying yes. What happens then?\n\nYou're running on empty."
    assert held_to_one(text, "What would change if you said no once?", silenced=None) == (
        "You keep saying yes.\n\nYou're running on empty.\n\nWhat would change if you said no once?",
        "What would change if you said no once?", "question in the text")


def test_with_no_chosen_question_the_text_keeps_its_last_one_where_it_stands():
    text = "You keep saying yes. What happens then?\n\nWhat would change if you said\nno once? It's a lot."
    assert held_to_one(text, "", silenced=None) == (
        "You keep saying yes.\n\nWhat would change if you said\nno once? It's a lot.",
        "What would change if you said no once?", "more than one question")


def test_a_frustrated_message_keeps_the_question_that_turns_back_to_what_is_unresolved():
    """The arc design, 5.5: her benchmark answers "this isn't helping" with the question that opens what is still
    unresolved; the live test cut it and left the person nothing to answer (Personal T18, every style)."""
    text = "You're right. We focused on relationships when the real issue is how you measure your worth against others."
    ask = "When did you first start feeling that you didn't measure up?"
    assert silenced_by("frustrated") is None
    assert held_to_one(text, ask, silenced=silenced_by("frustrated")) == (f"{text}\n\n{ask}", ask, None)


def test_a_wish_to_stop_gets_no_question_traced_under_its_own_reason():
    """R95: "Yes, I'm done for now." got "Would you like to come back to this another time?"."""
    text = "Of course. Take good care tonight. Would you like to come back to this another time?"
    assert held_to_one(text, "", silenced="wants_to_stop") == (
        "Of course. Take good care tonight.", "", "question after a wish to stop")


def test_only_a_wish_to_stop_silences_a_reply():
    assert silenced_by(" Wants_to_stop ") == "wants_to_stop"
    assert silenced_by("answer") is None and silenced_by("frustrated") is None
