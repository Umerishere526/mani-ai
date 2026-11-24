# ABOUTME: Checks the few things code does to a reply's words: dashes replaced, a title tidied, and the client's
# ABOUTME: buttons under an offer.

import pytest

from mani.chat import repairs


def test_a_long_title_is_trimmed_not_rejected():
    """The schema capped this at 50 and failed the whole generation over it."""
    title = repairs.clean_title(
        '  "Talking through a really long and rambling worry about work, and then some more about home and family."  ')
    assert title.startswith("Talking through")
    assert not title.endswith(".")
    assert len(title) <= repairs.MAX_TITLE_LENGTH
    assert repairs.clean_title('  "" ') is None


def test_the_offer_carries_the_clients_buttons_at_each_step():
    """The client's sequence document (2026-11-18): the lead-in's three, then Start, the example and Talk more first."""
    from tests.unit.frameworks import REGISTRY

    assert [p.label for p in repairs.lead_in_buttons()] == ["Not sure", "Show me how", "Give me a tool"]
    abcde = REGISTRY.get("abcde")
    assert [(p.label, p.technique) for p in repairs.start_buttons(abcde, with_example=True)] == [
        ("Start ABCDE", "abcde"), ("I need an example", None), ("Talk more first", None),
    ]
    assert [p.label for p in repairs.start_buttons(abcde, with_example=False)] == ["Start ABCDE", "Talk more first"]


@pytest.mark.parametrize(("draft", "sent"), [
    # The client's own example (2026-10-30): a list after the dash keeps it one sentence.
    ("When that anxious feeling starts, where does your mind usually go first—unfinished responsibilities, "
     "someone you care about, or something else?",
     "When that anxious feeling starts, where does your mind usually go first, unfinished responsibilities, "
     "someone you care about, or something else?"),
    # A sentence of its own after the dash becomes its own sentence.
    ("You weren't asked—you were told what would happen.", "You weren't asked. You were told what would happen."),
    ("That sounds hard — it's a lot to carry on your own.", "That sounds hard. It's a lot to carry on your own."),
    # An aside between two dashes reads between two commas.
    ("Your friends—the ones from school—still call you.", "Your friends, the ones from school, still call you."),
    ("It's frustrating—especially after a year of waiting.", "It's frustrating, especially after a year of waiting."),
    ("You keep going – and nothing changes.", "You keep going, and nothing changes."),
    # Short words after the dash stay in the sentence.
    ("Mostly work—maybe also family?", "Mostly work, maybe also family?"),
    # A dash at the end becomes a full stop.
    ("I'm not sure—", "I'm not sure."),
    # Hyphens and number ranges are not dashes.
    ("A well-known self-check, pages 3–5.", "A well-known self-check, pages 3–5."),
    ("Nothing to change here.", "Nothing to change here."),
])
def test_dashes_are_taken_out_of_what_mani_says(draft, sent):
    """The client, 2026-10-30 and 2026-11-03: no dashes in Mani's replies. The prompt asks for none, and code takes out
    any that still come."""
    assert repairs.without_dashes(draft) == sent
    assert "\u2014" not in repairs.without_dashes(draft)


def test_suggestions_are_cleaned_and_held_to_three_short_buttons():
    """The client's sequence document (2026-11-18), and muhammad (2026-11-23): suggested answers as buttons, such as
    Work / Family / Everything at once; the person can always type instead."""
    labels = [p.label for p in repairs.suggestion_buttons([" Work", "Family", "", "work", "Everything at once", "Fourth"])]
    assert labels == ["Work", "Family", "Everything at once"]
    assert repairs.suggestion_buttons(["x" * 41]) == [], "a suggestion too long for a button is dropped"


def test_a_suggestion_never_takes_a_label_code_uses():
    for label in ("Stronger", "Better", "Finish for Now", "Not sure", "Start ABCDE", "Directive"):
        assert repairs.suggestion_buttons([label]) == [], label



def test_a_suggestion_named_like_the_yes_or_no_button_is_dropped():
    assert [b.label for b in repairs.suggestion_buttons(["Yes", "no", "Work"])] == ["Work"]
