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


def test_every_style_describes_the_reply_s_fields():
    for prompt in PROMPTS.values():
        for field in ("situation", "core", "core_confirmed", "wants", "came_for", "on_now", "options", "rejected",
                      "feelings"):
            assert f"`{field}`" in prompt["content"], field


def test_every_style_says_the_anchors_and_never_skips_a_stage():
    """muhammad, 2026-11-23."""
    for prompt in PROMPTS.values():
        assert "say its line" in prompt["content"] and "Never skip a stage" in prompt["content"]


def test_each_style_opens_with_the_client_s_definition_of_it():
    assert "Directive style: clear, concise, and focused" in PROMPTS["directive"]["content"]
    assert "Supportive style: warm, understanding, and encouraging" in PROMPTS["supportive"]["content"]
    assert "Reflective style: thoughtful, curious, and exploratory" in PROMPTS["reflective"]["content"]


def test_every_style_suggests_and_none_forbids_solutions_in_the_chat():
    """muhammad, 2026-11-23: suggestions in every style."""
    for prompt in PROMPTS.values():
        assert "Suggest, in every style." in prompt["content"]
        assert "words they could use with someone, as an option they can change" in prompt["content"]
        assert "You never give solutions in the chat" not in prompt["content"]


def test_directive_works_out_a_next_step_before_how_they_feel():
    assert "begin working out one concrete next step" in MANI and "Better, Clearer, About the same" in MANI
    for style in ("supportive", "reflective"):
        assert "Stronger, More focused and Still a bit tired" in PROMPTS[style]["content"]


def test_the_chat_runs_on_one_host_with_no_fallback():
    """Live runs of 2026-11-23: 9 conversations went to Crusoe and 2 to Together, which were sent about 2,000 fewer
    tokens, so runs of the same opening differed by host (muhammad: one host, 2026-11-23)."""
    for prompt in PROMPTS.values():
        assert prompt["routing"]["only"] == ["crusoe"] and prompt["routing"]["allow_fallbacks"] is False
