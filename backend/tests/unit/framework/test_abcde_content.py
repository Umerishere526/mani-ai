# ABOUTME: Checks the seeded frameworks carry what the turn reads from them: the letters in order, each letter's line,
# ABOUTME: the five steps in every style, and when each stage counts as answered. No database needed.

import pytest

from tests.styled import load

framework_guide = load("facts").framework_guide
from mani.chat.framework.techniques import Registry
from mani.models.rows import Framework
from scripts.seed import FRAMEWORKS_DIR, parse_framework

STYLES = ("directive", "supportive", "reflective")


@pytest.fixture(scope="module")
def abcde() -> dict:
    return parse_framework(FRAMEWORKS_DIR / "abcde.md")


def as_framework(parsed: dict) -> Framework:
    return Framework(
        id=parsed["id"], name=parsed["name"], summary=parsed["summary"], body="b",
        phases=parsed["phases"], activation=parsed["activation"], stages=parsed["stages"],
    )


def test_abcde_and_thought_reframe_are_the_frameworks_seeded():
    assert sorted(p.stem for p in FRAMEWORKS_DIR.glob("*.md")) == ["abcde", "thought_reframe"]


def test_abcde_runs_a_to_e(abcde):
    assert abcde["phases"] == ["offering", "activate", "belief", "consequence", "dispute", "effective"]


def test_each_letter_line_reaches_the_guide_in_order(abcde):
    """The client asked for each letter to be named as it is reached, so the person knows which step they are on;
    the model says the line, and the guide is where it reads it."""
    guide = framework_guide(Registry([as_framework(abcde)]))
    lines = ["A is for Activating Event.", "B is for Belief.", "C is for Consequences.", "D is for Dispute.",
             "E is for Effective New Belief."]
    positions = [guide.index(line) for line in lines]
    assert positions == sorted(positions)


def test_the_five_steps_are_the_clients_in_every_style(abcde):
    """The Master Threshold Conversation Appendix and her Personal threshold chats (2026-12-01): each style's own words
    for each step, always "framework", never "technique"."""
    steps_text = load("framework").steps_text
    wording = {"directive": ("Identify what happened.", "I'll guide you through each step."),
               "reflective": ("Explore what happened.", "We can explore each step together."),
               "supportive": ("Understand what happened.", "You don't need to have all the answers.")}
    for style, (step_a, closing) in wording.items():
        text = steps_text(as_framework(abcde), style)
        assert text.startswith("ABCDE is a five-step framework:") and "technique" not in text, style
        assert f"- A: Activating Event. {step_a}" in text and text.endswith(closing), style
        assert [line[:4] for line in text.splitlines() if line.startswith("- ")] == [
            "- A:", "- B:", "- C:", "- D:", "- E:"], style


def test_when_a_stage_counts_as_answered_keeps_the_clients_reading(abcde):
    """Lolly, 2026-10-22: A counts only what happened as the event. E is the new belief alone (2026-11-18)."""
    stages = abcde["stages"]
    assert "rather than as their interpretation of it" in stages["activate"]["ready_when"]
    assert "is not the new belief" in stages["effective"]["ready_when"], (
        "muhammad, 2026-11-18: E ends on the new belief, as the client's sequence document does")
    assert "path" not in stages["effective"]["ready_when"]
