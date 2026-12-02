# ABOUTME: Checks the few things code does to a reply's words: dashes replaced, a title tidied, and the client's
# ABOUTME: buttons under an offer.

import pytest

from tests.styled import load

repairs = load("repairs")


def test_a_long_title_is_trimmed_not_rejected():
    """The schema capped this at 50 and failed the whole generation over it."""
    title = repairs.clean_title(
        '  "Talking through a really long and rambling worry about work, and then some more about home and family."  ')
    assert title.startswith("Talking through")
    assert not title.endswith(".")
    assert len(title) <= repairs.MAX_TITLE_LENGTH
    assert repairs.clean_title('  "" ') is None


def test_the_offer_carries_the_clients_buttons_at_each_step():
    """The Master Threshold Conversation Appendix (2026-12-01): Try it, Tell me more and Keep chatting under the lead-in,
    then Start ABCDE and Keep chatting after the five steps; Try it and Start start the set, Keep chatting declines."""
    from tests.unit.framework.frameworks import REGISTRY

    abcde = REGISTRY.get("abcde")
    assert [(p.label, p.technique, p.decline) for p in repairs.lead_in_buttons(abcde)] == [
        ("Try it", "abcde", None), ("Tell me more", None, None), ("Keep chatting", None, True),
    ]
    assert [(p.label, p.technique, p.decline) for p in repairs.start_buttons(abcde)] == [
        ("Start ABCDE", "abcde", None), ("Keep chatting", None, True),
    ]


@pytest.mark.parametrize(("draft", "sent"), [
    # The client's own example (2026-10-30): a list after the dash keeps it one sentence.
    (("When that anxious feeling starts, where does your mind usually go first—unfinished responsibilities, "
     "someone you care about, or something else?"),
     ("When that anxious feeling starts, where does your mind usually go first, unfinished responsibilities, "
     "someone you care about, or something else?")),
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


def test_a_stage_line_in_the_answer_to_the_lead_in_is_dropped_before_the_five_steps():
    """The model started the set inside the lead-in's answer, and code then added the steps, so Step 1 showed twice
    (Manasa, 2026-11-25). Only the paragraph that opens a stage goes."""
    from tests.unit.framework.frameworks import REGISTRY

    framework = REGISTRY.get("thought_reframe")
    text = ("That's clearer. It's that you'd like her to reach first.\n\n"
            "Step 1 is Identify the Thought. What goes through your head as you're about to message her?")
    assert repairs.without_stage_opening(text, framework) == "That's clearer. It's that you'd like her to reach first."
    plain = "That's clearer.\n\nLet's look at one moment."
    assert repairs.without_stage_opening(plain, framework) == plain
