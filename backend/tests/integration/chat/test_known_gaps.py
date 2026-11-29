# ABOUTME: What Mani cannot do yet, each written as the behaviour it should have and marked an expected failure, so the
# ABOUTME: list of gaps is proven against the real turn and a test turns red (strict) the day a gap is closed.

import pytest

from mani.chat.safety import crisis
from mani.models.rows import TechniqueOutcome
from tests.integration.fixtures import (
    facts_of,
    put_record,
    put_technique,
    said,
    send,
    start,
    thread_row,
)
from tests.styled import load

Question = load("fields").Question


def gap(why: str):
    return pytest.mark.xfail(strict=True, reason=f"Gap: {why}")


async def offered_abcde(alice, model, *more):
    """A Directive conversation whose third message got the ABCDE lead-in, with the scripted replies `more` after it."""
    scripted = model(said("Go on."), said("Go on."), said("We could look at one moment of it together.", action="offer",
                                                         framework="abcde"), *more)
    thread = await start(alice, "Directive")
    for content in ("my boss keeps adding work", "i never say no", "i want to say no without the dread"):
        offer = await send(alice, thread.id, content)
    assert [p.label for p in offer.prompts] == ["Not sure", "Show me how", "Give me a tool"]
    return scripted, thread


# --- Offers and the set ---

@gap("code refuses an offer before the style's earliest message even when they ask for the set by name")
async def test_a_set_asked_for_by_name_is_offered_at_once(alice, model):
    model(said("We could look at it together.", action="offer", framework="abcde"))
    thread = await start(alice, "Directive")
    turn = await send(alice, thread.id, "can we do the ABCDE thing right now?")
    assert [p.label for p in turn.prompts] == ["Not sure", "Show me how", "Give me a tool"]


@gap("a declined set is never offered again, even when they ask for it later (R91 says: unless they ask)")
async def test_a_declined_set_comes_back_when_they_ask_for_it(alice, model):
    model(said("Go on."), said("Go on."), said("Let's look at it.", action="offer", framework="abcde"))
    thread = await start(alice, "Directive")
    await put_record(thread.id, {"declined": ["abcde"]})
    for content in ("work is a lot", "my boss again", "actually i'd like to try the ABCDE questions now"):
        turn = await send(alice, thread.id, content)
    assert [p.label for p in turn.prompts] == ["Not sure", "Show me how", "Give me a tool"]


@gap("Not sure, Show me how and Give me a tool all show the same fixed five steps, with no model call")
async def test_show_me_how_walks_the_steps_on_their_own_situation(alice, model):
    scripted, thread = await offered_abcde(alice, model, said("Here's how it would go for you..."))
    calls = scripted.calls
    await send(alice, thread.id, "Show me how")
    assert scripted.calls == calls + 1


@gap("I need an example sends one fixed example (the boss and the sick child), never one from their situation")
async def test_the_example_is_built_from_their_situation(alice, model):
    scripted, thread = await offered_abcde(alice, model, said("For you it could go like this..."))
    await send(alice, thread.id, "Not sure")
    calls = scripted.calls
    await send(alice, thread.id, "I need an example")
    assert scripted.calls == calls + 1


@gap("a wish to stop inside a set ends it only if the model also sets action stop; code does not close it")
async def test_a_wish_to_stop_closes_a_running_set(alice, model):
    model(said("Of course, we can stop here.", stage="belief", question=Question(latest="wants_to_stop")))
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "belief")
    turn = await send(alice, thread.id, "i'm done with this")
    assert turn.prompts and "abcde" in ((await thread_row(alice, thread.id)).understanding.get("declined") or [])


# --- What Mani says ---

@gap("nothing checks a reply after it is written: a figure of speech goes out as the model wrote it")
async def test_a_figure_of_speech_is_caught_before_it_is_sent(alice, model):
    model(said("Not knowing is its own kind of ache."))
    thread = await start(alice)
    turn = await send(alice, thread.id, "i don't know where i stand with her")
    assert "its own kind of ache" not in turn.content


@gap("nothing checks a reply for he or she about someone whose gender they never gave")
async def test_no_gender_is_given_to_someone_they_never_gendered(alice, model):
    model(said("He sounds hard to work for."))
    thread = await start(alice)
    turn = await send(alice, thread.id, "my boss keeps changing the deadline")
    assert not turn.content.startswith("He ")


# --- What Mani keeps ---

@gap("people and events live only inside Mani's free-text notes, where a detail can move from one person to another")
async def test_the_people_they_speak_of_are_kept_apart(alice, model):
    model(said("Maya keeps asking. Go on.", notes="Sister Maya asks to babysit."))
    thread = await start(alice)
    await send(alice, thread.id, "my sister maya keeps asking me to babysit")
    assert "people" in (await thread_row(alice, thread.id)).understanding


@gap("a request Mani did not fully give is not carried to the next turn except in Mani's own notes")
async def test_a_request_not_yet_given_is_carried_forward(alice, model):
    scripted = model(said("Before I write it, what matters most to you?"), said("Go on."))
    thread = await start(alice)
    await send(alice, thread.id, "can you give me an example of what to say to her?")
    await send(alice, thread.id, "that she can't just assume i'm free")
    assert "asked for something you have not fully given" in facts_of(scripted)


@gap("the library button only ever opens the library's front page; Mani cannot point to a section or an exercise")
async def test_the_library_button_opens_the_section_that_fits(alice, model):
    model(said("The library has exercises for moments like this.", action="library"))
    thread = await start(alice)
    turn = await send(alice, thread.id, "i get so anxious before meetings, is there something i can try?")
    assert turn.prompts and turn.prompts[0].library != "home"


# --- Safety ---

@gap("crisis resources are the US's and a helpline directory; nobody outside the US gets their own numbers")
def test_a_person_outside_the_us_gets_their_own_crisis_line():
    assert any(r.country == "GB" for r in crisis.resources_for("GB"))


@gap("the fixed crisis words put the way to get help behind 'If you're in danger', which the client calls conditional")
def test_the_fixed_crisis_words_give_help_without_a_condition():
    assert not crisis.IN_DANGER.startswith("If ")
