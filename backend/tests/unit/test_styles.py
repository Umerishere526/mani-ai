# ABOUTME: Each conversation style has its own prompt file and its own flow after a set, so a change to one style
# ABOUTME: reaches no other (muhammad, 2026-11-23).

from mani.chat.styles import flow_of, prompt_name
from mani.models.rows import SupportStyle
from mani.prompts.cache import REQUIRED_PROMPTS
from scripts.seed import PROMPTS_DIR, parse_prompt


def test_each_style_has_its_own_prompt_file_named_after_it():
    for style in SupportStyle:
        name = prompt_name(style.value)
        assert name == f"mani-{style.value}" and name in REQUIRED_PROMPTS
        assert parse_prompt(PROMPTS_DIR / f"{name}.md")["name"] == name


def test_the_single_shared_prompt_file_is_gone():
    assert not (PROMPTS_DIR / "mani.md").exists() and "mani" not in REQUIRED_PROMPTS


def test_each_style_has_its_own_flow_after_the_set():
    directive, supportive, reflective = (flow_of(s) for s in ("directive", "supportive", "reflective"))
    assert directive.next_step and directive.stock_edit
    assert directive.feelings == ("Better", "Clearer", "About the same", "Still struggling")
    for flow in (supportive, reflective):
        assert not flow.next_step and not flow.stock_edit
        assert flow.feelings == ("Stronger", "More focused", "Still a bit tired")

