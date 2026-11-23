# ABOUTME: The planner's and the writer's prompts as seeded: their models' settings, their size against the one prompt
# ABOUTME: they replace, and the safety wording the writer keeps word for word.

from scripts.seed import PROMPTS_DIR, parse_prompt

PLANNER = parse_prompt(PROMPTS_DIR / "planner.md")
WRITER = parse_prompt(PROMPTS_DIR / "writer.md")

# What Mani says about safety, word for word from the single prompt it replaces (2026-11-22).
SAFETY_WORDING = [
    "Raise safety only when their own words speak of it: of dying or not being here, of hurting themselves or someone "
    "else, of someone hurting them, or of not being safe. Then ask plainly and kindly what they mean.",
    "If someone is in danger now (they took something, they have a plan for now, someone is hurting them now), tell them "
    "plainly to call their local emergency number, and say who could be with them.",
    "Care comes through even here. Ask your safety question once, in plain words. Give any advice or warning once: never "
    "repeat one you already gave in this conversation.",
    "When someone is in danger now and nobody is with them, your chat pauses after this reply and the app shows them the "
    "emergency numbers. Make this reply count: tell them plainly what to do right now.",
]


def test_the_planner_thinks_hard_and_the_writer_not_at_all():
    assert PLANNER["model_parameters"]["reasoning_effort"] == "high"
    assert WRITER["model_parameters"]["reasoning_effort"] == "none"
    assert PLANNER["model_id"] == WRITER["model_id"] == "deepseek/deepseek-v4.1-flash-1017"


def test_both_prompts_are_no_longer_than_the_one_they_replace():
    assert len(PLANNER["content"].split()) + len(WRITER["content"].split()) <= 3485


def test_the_safety_wording_moves_word_for_word():
    for sentence in SAFETY_WORDING:
        assert sentence in WRITER["content"], sentence[:40]


# The rules that set `safety.level`: the planner judges safety now, so it needs them (the final review, 2026-11-22).
JUDGING = [
    "If they explain they meant grief or emotional pain, accept that",
    "Refusing to answer is not an explanation.",
    "If they don't answer your safety question or change the subject, the worry stays open (`unsure`).",
    "tell you they're safe or have no plan, accept it",
]


def test_the_planner_keeps_the_safety_judging_rules():
    assert "Fill `safety` every reply:" in PLANNER["content"] and "`help_in_place`" in PLANNER["content"]
    for rule in JUDGING:
        assert rule in PLANNER["content"], rule


def test_every_prompt_off_openai_names_the_hosts_that_serve_its_model():
    """A routing with no `only` falls back to the default hosts, OpenAI's, which don't serve DeepSeek: the writer's
    calls all came back 404 in the first live turn of stage 2 (2026-11-22)."""
    for prompt in (PLANNER, WRITER):
        if not prompt["model_id"].startswith("openai/"):
            assert prompt["routing"].get("only"), prompt["name"]
            assert prompt["routing"].get("zdr") is True, prompt["name"]
