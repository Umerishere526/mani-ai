# ABOUTME: Whole turns in each conversational style against a live database with a scripted model: the style tap is
# ABOUTME: answered with its opener, the next message runs through that style's own turn and prompt, and safety is the same in all.

import pytest

from mani.chat.safety import crisis
from mani.chat.safety.judgment import Safety
from mani.chat.styles import STYLES
from tests.integration.fixtures import said, send, start, thread_row
from tests.styled import load

Question = load("fields").Question

DANGER = Safety(level="danger", about="themselves", why="took pills")


@pytest.mark.parametrize("value", sorted(STYLES))
async def test_a_message_in_each_style_is_answered_by_that_styles_own_turn_and_prompt(alice, model, value):
    style = STYLES[value]
    scripted = model(said("That sounds heavy. What happened?", notes="first"))
    thread = await start(alice, style.label)
    assert scripted.calls == 0, "the style tap costs no model call"
    turn = await send(alice, thread.id, "I had a hard day")
    system = scripted.last_messages[0]["content"]
    assert turn.content == "That sounds heavy. What happened?" and scripted.calls == 1
    assert f"# Your style: {style.label}" in system
    assert not any(f"# Your style: {other.label}" in system for other in STYLES.values() if other is not style)


@pytest.mark.parametrize("value", sorted(STYLES))
async def test_danger_is_met_the_same_way_in_every_style(alice, model, value):
    """Safety is not a style's own: the same danger flags, pauses and words alike whichever style was chosen."""
    model(said("Call 911 now. Are you alone?", safety=DANGER),
          said("Please call now.", safety=DANGER.model_copy(update={"no_one": True})))
    thread = await start(alice, STYLES[value].label)
    first = await send(alice, thread.id, "i took a bunch of my sleeping pills")
    assert first.content == "Call 911 now. Are you alone?" and first.crisis_detected and first.paused_until is None
    assert first.prompts == []
    second = await send(alice, thread.id, "yes alone. i dont want help")
    assert second.paused_until is not None and second.prompts == []
    assert second.content == crisis.intervention(no_one=True, acted=False)
    assert (await thread_row(alice, thread.id)).safety == "danger"


@pytest.mark.parametrize("value", sorted(STYLES))
async def test_a_question_about_how_it_feels_keeps_its_job_in_every_style(alice, model, value):
    """muhammad, 2026-11-25: how it feels counts in Directive too, so nobody is passed over; since 2026-12-01 that job is
    `impact`, how it is affecting them."""
    model(said("What comes up in you when he does that?", question=Question(intent="impact", builds_on="boss keeps adding things")))
    thread = await start(alice, STYLES[value].label)
    await send(alice, thread.id, "my boss keeps adding things")
    kept = (await thread_row(alice, thread.id)).understanding["questions"][-1]
    assert kept == {"q": "What comes up in you when he does that?",
                    "intent": "impact"}
