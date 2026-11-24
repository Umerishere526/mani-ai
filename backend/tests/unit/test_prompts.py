# ABOUTME: What each style's prompt file must hold for the code it works with: the safety section word for word, the
# ABOUTME: reply's fields, one host. Read from the files, no model.

from pathlib import Path

from scripts.seed import PROMPTS_DIR, parse_prompt

STYLES = ("directive", "supportive", "reflective")
PROMPTS = {style: parse_prompt(PROMPTS_DIR / f"mani-{style}.md") for style in STYLES}
MANI = PROMPTS["directive"]["content"]
FIXTURES = Path(__file__).parent.parent / "fixtures"


def section(text: str, heading: str) -> str:
    """The text from `heading` to the next line that starts a top-level heading."""
    start = text.index(heading)
    end = text.find("\n# ", start + len(heading))
    return text[start:end if end != -1 else len(text)].strip()


def test_the_safety_section_is_kept_word_for_word_in_every_style():
    for prompt in PROMPTS.values():
        assert section(prompt["content"], "# Safety") == (FIXTURES / "safety_section.md").read_text().strip()


def test_the_prompt_never_names_a_stage_line():
    """No stage's name, letter or number is said inside a set (muhammad, 2026-11-23)."""
    for text in ("A is for", "B is for", "E is for Effective", "Step 1 is", "say its line"):
        assert text not in MANI


def test_the_prompt_describes_the_reading_of_the_moment():
    for field in ("situation", "core", "core_confirmed", "wants"):
        assert f"`{field}`" in MANI


def test_the_prompt_allows_suggested_words_and_drops_the_never_cross_rule():
    assert "Never write words for them to send" not in MANI
    assert "suggest words they could use with someone, as an option they can change" in MANI


def test_the_prompt_works_with_the_next_step_after_a_set():
    assert "next step" in MANI and "`finish`" in MANI


def test_the_chat_runs_on_one_host_with_no_fallback():
    """Live runs of 2026-11-23: 9 conversations went to Crusoe and 2 to Together, which were sent about 2,000 fewer
    tokens, so runs of the same opening differed by host (muhammad: one host, 2026-11-23)."""
    for prompt in PROMPTS.values():
        assert prompt["routing"]["only"] == ["crusoe"] and prompt["routing"]["allow_fallbacks"] is False
