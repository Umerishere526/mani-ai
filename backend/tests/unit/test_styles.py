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
    assert directive.next_step
    assert directive.feelings == ("Better", "Clearer", "About the same", "Still struggling")
    for flow in (supportive, reflective):
        assert not flow.next_step
        assert flow.feelings == ("Stronger", "More focused", "Still a bit tired")


def test_every_style_has_the_stock_phrase_edit():
    """A fault of every style in the live chats of 2026-11-23, not of Directive alone."""
    assert all(flow_of(style).stock_edit for style in ("directive", "supportive", "reflective"))
