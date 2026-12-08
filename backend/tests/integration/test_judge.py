# ABOUTME: Whole turns with the judge switched on: what it decides before the reply is written reaches the reply's
# ABOUTME: rules and the conversation's phase, and a judge that fails or is not asked leaves the turn as it was.

import uuid

import pytest

from mani.chat.judge import Verdict
from mani.chat.reply import Question, Signals
from mani.config import get_settings
from mani.db import llm_calls
from mani.errors import ErrorCategory, ServiceError
from mani.llm import client
from tests.integration.fixtures import ScriptedModel, said, send, start
from tests.integration.test_turn import WARM_UP, facts_of, technique_of, warm_up

ASKS = Verdict(asks_for_help=True, why="they ask what to say")
NOT_NOW = Verdict(framework_unfit=True, why="no conclusion yet")
BARRED = Verdict(framework_barred=True, why="only the danger is left")
CLEAR = Verdict()
DOWN = ServiceError("judge down", ErrorCategory.LLM_UNAVAILABLE, retryable=True)
OFFER = said("ABCDE could help.", action="offer", framework="abcde")
A_STAGE = said("A is for Activating Event. What happened?", stage="activate")


class Judged:
    """The provider faked for both calls of a judged turn: verdicts in order to the judge (an exception is raised as a
    failed call), and the scripted replies to the writer."""

    def __init__(self, verdicts: list, replies: list) -> None:
        self.verdicts, self.asked = list(verdicts), 0
        self.judge_sent: list[list[dict]] = []
        self.writer = ScriptedModel(*replies)

    async def __call__(self, messages, schema, **kwargs):
        if schema is not Verdict:
            return await self.writer(messages, schema, **kwargs)
        self.asked += 1
        self.judge_sent.append(messages)
        verdict = self.verdicts[min(self.asked - 1, len(self.verdicts) - 1)]
        if isinstance(verdict, Exception):
            raise verdict
        assert kwargs["purpose"] is llm_calls.Purpose.JUDGE
        return client.Call(value=verdict, model="test/judge", usage=llm_calls.Usage(input_tokens=50, output_tokens=10),
                           latency_ms=1, call_id=uuid.uuid4(), first_token_ms=1)


@pytest.fixture
def judged(monkeypatch):
    def install(verdicts: list, replies: list) -> Judged:
        fake = Judged(verdicts, replies)
        monkeypatch.setattr(client, "complete", fake)
        monkeypatch.setattr(get_settings(), "judge_enabled", True)
        return fake

    return install


async def test_help_asked_for_inside_a_stage_is_written_once_under_the_practical_rules_and_ends_the_framework(
        alice, judged):
    """muhammad, 2026-12-08: help they ask for is given at once, and inside the framework that ends it. The judge
    decides before the writing, so the reply is written once: the stage's reply is never asked to decide it, and no
    second writing follows."""
    options = said("Two ways to raise it. 1. In person. 2. By text.", stage="belief",
                   question=Question(ask="Which fits her best?"))
    fake = judged([CLEAR, CLEAR, CLEAR, CLEAR, CLEAR, ASKS, CLEAR],
                  [*WARM_UP, OFFER, A_STAGE, options, said("In person, then.")])
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    await send(alice, thread.id, "Try it")
    assert fake.asked == 5, "a button they tapped is not put to the judge"
    turn = await send(alice, thread.id, "can you just tell me what to say to her?")
    assert fake.writer.calls == 7, "written once"
    assert "Phase 4, explore practical possibilities" in fake.writer.last_messages[0]["content"]
    told = facts_of(fake.writer)
    assert "They asked outright for practical help" in told and "If they ask outright" not in told
    assert "on its `activate` stage" in fake.judge_sent[-1][-1]["content"]
    assert turn.content.endswith("Which fits her best?")
    assert (await technique_of(alice, thread.id)).phase is None, "the judge's decision ends the set, whatever the reply set"
    await send(alice, thread.id, "in person")
    told = facts_of(fake.writer)
    assert "The conversation is in its practical phase." in told and "Never offer a set again" in told
    assert fake.asked == 6, "the practical phase is not put to the judge"


async def test_a_framework_the_judge_holds_back_keeps_mani_with_them_and_may_be_offered_once_a_belief_comes_out(
        alice, judged):
    """Two chats of 2026-12-08 shut the framework out for good on one message (a bar, and a not-a-fit that moved to
    advice). The judge decides afresh each turn and nothing it holds back is kept: MANI stays with them, is told so,
    and the next turn may offer."""
    eager = said("You could set limits.", signals=Signals(ready_for_steps=True, framework_barred=True))
    fake = judged([CLEAR, CLEAR, CLEAR, CLEAR, NOT_NOW, BARRED, CLEAR],
                  [*WARM_UP, eager, eager, OFFER])
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "he should do his part")
    held_back = facts_of(fake.writer)
    assert "The framework would not help them now: keep understanding their situation" in held_back
    assert "Introduce the framework" not in held_back
    assert "offer" not in str(fake.writer.schemas[-1].model_json_schema()["properties"]["action"])
    await send(alice, thread.id, "i don't want the business to collapse")
    assert "The framework would not help them now" in facts_of(fake.writer)
    turn = await send(alice, thread.id, "i think we will not have a company in 2027")
    told = facts_of(fake.writer)
    assert "The conversation is in its understand phase." in told, "no reply's own signal moved it to practical"
    assert "Introduce the framework" in told, "the bar the judge set one turn earlier was not kept"
    assert [p.label for p in turn.prompts] == ["Try it", "Tell me more", "Keep chatting"]


async def test_help_asked_for_before_any_framework_begins_the_practical_possibilities(alice, judged):
    """muhammad, 2026-12-08: if they ask for help, help them straight away, skip the framework and go on from the
    practical possibilities; it comes back only if they ask for it."""
    fake = judged([CLEAR, CLEAR, CLEAR, CLEAR, ASKS],
                  [*WARM_UP, said("Two ways to say it.", question=Question(ask="Which fits?")), said("Good.")])
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "what should i say to him?")
    assert "Phase 4, explore practical possibilities" in fake.writer.last_messages[0]["content"]
    assert "this reply begins the practical options" in facts_of(fake.writer)
    await send(alice, thread.id, "the first one")
    told = facts_of(fake.writer)
    assert "The conversation is in its practical phase." in told
    assert "Offer a set only if they ask for it" in told


async def test_a_judge_that_fails_leaves_the_turn_to_the_reply_s_own_signals(alice, judged):
    fake = judged([CLEAR, CLEAR, CLEAR, CLEAR, CLEAR, DOWN], [*WARM_UP, OFFER, A_STAGE, said("Go on.", stage="activate")])
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    await send(alice, thread.id, "Try it")
    turn = await send(alice, thread.id, "she said friday")
    assert turn.content == "Go on."
    assert "If they ask outright for practical help" in facts_of(fake.writer), "the reply is asked to decide it itself"
