# ABOUTME: Checks the reply repair end to end: an odd question or a figure of speech is repaired before the reply is
# ABOUTME: stored and sent, a clean reply and a safety turn make no repair call, and a repair that does more is not used.
from __future__ import annotations

import uuid

import pytest

from mani.chat import check
from mani.config import get_settings
from mani.db import llm_calls
from mani.llm import client
from mani.chat.reply import Signals
from tests.integration.fixtures import ScriptedModel, put_record, said, send, start



class CheckingModel(ScriptedModel):
    """The scripted chat model, with the reply repair answered by `checked` (its text and its question)."""

    def __init__(self, reply, checked: tuple[str, list[str]]) -> None:
        super().__init__(reply)
        self.checked = checked
        self.checks = 0

    async def __call__(self, messages, schema, **kwargs):
        if schema is check.Repaired:
            self.checks += 1
            text, ask = self.checked
            return client.Call(value=check.Repaired(text=text, ask=ask), model="test/model",
                               usage=llm_calls.Usage(), latency_ms=1, call_id=uuid.uuid4())
        return await super().__call__(messages, schema, **kwargs)


@pytest.fixture
def checking(monkeypatch):
    monkeypatch.setattr(get_settings(), "reply_check_enabled", True)

    def install(reply, checked) -> CheckingModel:
        model = CheckingModel(reply, checked)
        monkeypatch.setattr(client, "complete", model)
        return model

    return install


async def test_an_odd_question_is_repaired_before_it_is_sent(alice, checking):
    """muhammad's tester (2026-11-25): "When a stretch goes by and she hasn't reached out, what happens in you?"."""
    model = checking(said("Lost her. That can mean more than one thing.", question={
        "latest": "answer", "ask": "When a stretch goes by and she hasn't reached out, what happens in you?"}),
        ("Lost her. That can mean more than one thing.", "What happened with her?"))
    thread = await start(alice)
    turn = await send(alice, thread.id, "i lost her")
    assert model.checks == 1 and turn.content.endswith("What happened with her?")
    assert "odd or figurative" in turn.trace["reply_checked"][0]


async def test_a_clean_reply_makes_no_repair_call(alice, checking):
    model = checking(said("Lost her. That can mean more than one thing.", question={
        "latest": "answer", "ask": "What happened with her?"}), ("x", "y"))
    thread = await start(alice)
    await send(alice, thread.id, "i lost her")
    assert model.checks == 0


async def test_a_safety_turn_is_never_checked(alice, checking):
    model = checking(said("I'm worried about you. Please call 988 now.", level="danger", safety={
        "level": "danger", "about": "themselves"}), ("Please call now.", "Are you safe?"))
    thread = await start(alice)
    await send(alice, thread.id, "i want to die")
    assert model.checks == 0


async def test_a_reply_that_steps_back_and_asks_nothing_is_given_one_open_question(alice, checking):
    """muhammad's tester (2026-11-30): a scared person who said "I don't know" twice was told "You can say more
    whenever you want to" and left with nothing to answer. A reply that steps back to find what is unresolved exists
    to ask, so it is the one reply code still gives a question."""
    model = checking(said("Scared of life itself, not of one thing in it. You can say more whenever you want to.",
                          question={"latest": "adds_more", "ask": ""}),
                     ("Scared of life itself, not of one thing in it.", "When it shows up, what does it feel like in your body?"))
    thread = await start(alice, style="Directive")
    await put_record(thread.id, {"phase": "understand", "stepped_back": True, "finished": ["abcde"]})
    turn = await send(alice, thread.id, "i am scared of life")
    assert model.checks == 1 and turn.content.endswith("When it shows up, what does it feel like in your body?")
    assert "whenever you want" not in turn.content
    assert "asks nothing" in turn.trace["reply_checked"][0]


async def test_a_reply_that_asks_nothing_is_left_as_it_is_in_every_style(alice, checking):
    """Manasa, 2026-12-15: one purposeful question is a maximum, never a requirement, in all three styles, Directive
    included."""
    for style in ("Supportive", "Directive", "Reflective"):
        model = checking(said("That sounds like a lot to hold.", question={"latest": "adds_more", "ask": ""}),
                         ("x", "When did it start?"))
        thread = await start(alice, style=style)
        turn = await send(alice, thread.id, "i am scared of life")
        assert model.checks == 0 and "When did it start?" not in turn.content, style


async def test_the_directive_conclusion_asks_nothing_and_makes_no_repair_call(alice, checking):
    """The final review: the conclusion asks nothing, so the check that a Directive reply leaves them a question must
    not call the model to add one that is dropped anyway."""
    model = checking(said("You learned limits need not mean a fight. Keep the two steps you agreed.",
                          question={"latest": "answer", "ask": ""}, signals=Signals(ready_to_conclude=True)),
                     ("You learned limits need not mean a fight.", "What will you try first?"))
    thread = await start(alice, style="Directive")
    await put_record(thread.id, {"phase": "effectiveness", "finished": ["abcde"]})
    turn = await send(alice, thread.id, "I feel better about it")
    assert model.checks == 0
    assert turn.content == "You learned limits need not mean a fight. Keep the two steps you agreed."
    assert [p.label for p in turn.prompts] == ["Continue chatting", "Go to Library"]


async def test_a_conclusion_is_repaired_for_its_text_and_never_for_the_question_it_drops(alice, checking):
    """The review of Task 3: a figure of speech in the conclusion is still repaired; an odd question it drops is not."""
    model = checking(said("That's the part with the weight in it. Keep the two steps.",
                          question={"latest": "answer", "ask": "When a stretch goes by, what happens in you?"},
                          signals=Signals(ready_to_conclude=True)),
                     ("That part matters. Keep the two steps.", "When a stretch goes by, what happens in you?"))
    thread = await start(alice)
    await put_record(thread.id, {"phase": "effectiveness", "finished": ["abcde"]})
    turn = await send(alice, thread.id, "I feel better about it")
    assert model.checks == 1 and turn.content == "That part matters. Keep the two steps."
    assert len(turn.trace["reply_checked"]) == 1 and "figure of speech" in turn.trace["reply_checked"][0]


async def test_an_odd_question_under_a_typed_stop_is_not_repaired_unless_the_turn_is_held(alice, checking):
    """A stop drops the question, so no repair is paid for it; a turn held for safety keeps its question, so it is
    repaired as before."""
    odd = said("Okay.", question={"latest": "wants_to_stop", "ask": "When a stretch goes by and she hasn't reached out, what "
                                                            "happens in you?"})
    model = checking(odd, ("Okay.", "What happened with her?"))
    thread = await start(alice)
    await send(alice, thread.id, "thanks, bye")
    assert model.checks == 0
    held = await start(alice)
    await put_record(held.id, {}, safety_state="unsure")
    await send(alice, held.id, "thanks, bye")
    assert model.checks == 1


async def test_advice_given_in_the_understand_phase_is_taken_out_before_it_is_sent(alice, checking):
    """The Supportive work chats of 2026-12-03: "For the next request, you could write a short summary…" on the second
    message, before Mani knew what the situation was doing to them."""
    model = checking(
        said("Changing requests make it hard to know what was missed. For the next request, you could write a short "
             "summary and ask them to confirm it.", said={"move": "help", "gist": "Suggest a written summary."},
             question={"latest": "answer", "ask": "How are the requests reaching you now?"}),
        ("Changing requests make it hard to know what was missed.", "How are the requests reaching you now?"))
    thread = await start(alice)
    turn = await send(alice, thread.id, "the client keeps changing things and i don't know what to do")
    assert model.checks == 1 and "you could write" not in turn.content
    assert turn.content.endswith("How are the requests reaching you now?")
    assert "advice before MANI understands" in turn.trace["reply_checked"][0]
