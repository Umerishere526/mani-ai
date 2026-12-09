# ABOUTME: Checks Mani's opening line and the style choice it offers, against the client spec.
# ABOUTME: docs/specs/conversational-styles.md "Conversation opening" is the wording source.

import pytest

from mani.chat import greeting
from tests.unit.frameworks import REGISTRY


@pytest.fixture
def abcde():
    return REGISTRY.get("abcde")


def test_a_returning_person_is_welcomed_back():
    assert greeting.greeting("Sam", returning=True) == (
        "Hi Sam, good to see you again. How would you like me to speak with you today?"
    )


def test_the_greeting_offers_exactly_the_three_styles():
    assert [o["label"] for o in greeting.STYLE_OPTIONS] == ["Directive", "Supportive", "Reflective"]
    assert [o["style"] for o in greeting.STYLE_OPTIONS] == ["directive", "supportive", "reflective"]


def test_each_style_opens_with_its_own_question():
    assert greeting.OPENERS == {
        "directive": "How can I help you today?",
        "supportive": "How can I support you today?",
        "reflective": "What's on your mind today?",
    }


def test_directive_explanation_is_her_text(abcde):
    text = greeting.explanation(abcde, "directive", "stop turning other people's experiences into evidence")
    assert text.startswith("Let me explain how it works and why I think it could be helpful for you.")
    assert "ABCDE is a five-step framework:" in text
    assert "D: Dispute. Challenge the accuracy of that belief." in text
    assert "The goal is to help you stop turning other people's experiences into evidence." in text
    assert text.endswith("I'll guide you through each step.")
    assert "technique" not in text


def test_the_explanation_has_no_goal_line_until_a_purpose_is_given(abcde):
    text = greeting.explanation(abcde, "supportive", None)
    assert "The goal" not in text and text.endswith("You don't need to have all the answers.")
    assert text.startswith("That's okay. Let me explain how it could help.")
    reflective = greeting.explanation(abcde, "reflective", "see the difference")
    assert reflective.endswith("We can explore each step together.")
    assert "The goal is to help you see the difference.\n\nWe can explore" in reflective


def test_tell_me_more_for_a_style_with_no_steps_gives_the_frameworks_summary(abcde):
    """PR 65 review 4: a framework row with no explanation for the style raised."""
    bare = abcde.model_copy(update={"stages": {**abcde.stages, "offering": {}}})
    assert greeting.explanation(bare, "directive", "say no") == abcde.summary


def test_the_library_section_line_names_the_section_as_her_conclusions_do():
    assert greeting.section_line("Boundaries") == "I recommend the Boundaries section of our Library."
    assert greeting.section_line("BuildingHabits") == "I recommend the Building Habits section of our Library."


def test_a_new_person_is_greeted_by_name_in_her_words_and_one_with_no_name_is_still_greeted():
    """Lolly, 2026-12-04: always by name in the first greeting, for new and returning users."""
    assert greeting.greeting("Sam", returning=False) == (
        "Hi there, Sam. It's Mani. How would you like me to speak with you today?")
    assert greeting.greeting(None, returning=False) == (
        "Hi there. It's Mani. How would you like me to speak with you today?")
    assert greeting.greeting("Sam", returning=True).startswith("Hi Sam, good to see you again.")
    assert greeting.greeting(None, returning=True).startswith("Hi there, good to see you again.")
