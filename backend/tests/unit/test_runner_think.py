# ABOUTME: The think phase of a turn: the planner, then code's settle, then the writer with its reserved retry, inside
# ABOUTME: the turn's budget. A fake client stands in for OpenRouter and a fake clock for time; no database.

import uuid

import pytest

from mani.chat import runner
from mani.chat.plan import Plan, Safety, Writing
from mani.config import get_settings
from mani.errors import ErrorCategory, ServiceError
from mani.db import llm_calls
from mani.llm import client


class Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


class FakeClient:
    """Answers the planner with a plan and the writer with each scripted text in turn; a scripted exception fails that
    writer attempt. `planner_seconds` is how long the planner takes on the fake clock."""

    def __init__(self, clock: Clock, *, writer: list, planner_fails: bool = False, planner_seconds: float = 5.0):
        self.clock, self.writer, self.planner_fails, self.planner_seconds = clock, list(writer), planner_fails, planner_seconds
        self.writer_calls: list[dict] = []

    async def __call__(self, messages, schema, **kwargs):
        if schema is Plan:
            self.clock.now += self.planner_seconds
            if self.planner_fails:
                raise ServiceError("no host", ErrorCategory.LLM_UNAVAILABLE, retryable=True)
            return self._call(Plan(safety=Safety(level="none"), step="listen"))
        self.writer_calls.append({"messages": messages, **kwargs})
        answer = self.writer.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return self._call(Writing(text=answer))

    @staticmethod
    def _call(value):
        return client.Call(value=value, model="test/model", usage=llm_calls.Usage(), latency_ms=1, call_id=uuid.uuid4())


WRITER_MESSAGES = [{"role": "system", "content": "WRITER"}]


def request(fixed: bool = False, danger: bool = False) -> runner._Request:
    def then(plan: Plan) -> runner.Next:
        writer = None if fixed else runner.WriterAsk(messages=WRITER_MESSAGES, kwargs={})
        return runner.Next(fingerprint="settled-fp", danger=danger, writer=writer)

    return runner._Request(messages=[{"role": "system", "content": "PLANNER"}], schema=Plan, kwargs={}, version=(1, None),
                           then=then, turnstate="turnstate-fp")


@pytest.fixture
def clock():
    return Clock()


def fail():
    return ServiceError("no host", ErrorCategory.LLM_UNAVAILABLE, retryable=True)


async def think(fake, clock, req=None, answer_failure=True):
    return await runner.think(req or request(), settings=get_settings(), answer_failure=answer_failure, clock=clock,
                              complete=fake)


async def test_the_writer_retry_uses_the_same_plan_and_messages(clock):
    fake = FakeClient(clock, writer=[fail(), "That sounds heavy."])
    thought = await think(fake, clock)
    assert thought.text == "That sounds heavy." and thought.writer_calls == 2
    assert fake.writer_calls[0]["messages"] == fake.writer_calls[1]["messages"] == WRITER_MESSAGES
    assert thought.fingerprint == "settled-fp" and thought.turnstate == "turnstate-fp"


async def test_a_writer_that_fails_twice_leaves_no_text_and_keeps_the_plan(clock):
    thought = await think(FakeClient(clock, writer=[fail(), fail()]), clock)
    assert thought.text is None and thought.plan is not None and thought.writer_calls == 2


async def test_an_empty_writer_text_is_a_failed_attempt(clock):
    thought = await think(FakeClient(clock, writer=["  ", "Go on."]), clock)
    assert thought.text == "Go on." and thought.writer_calls == 2


async def test_with_under_24_seconds_left_the_writer_gets_one_attempt(clock):
    settings = get_settings()
    planner = settings.chat_budget_seconds - settings.turn_reserve_seconds - 20
    thought = await think(FakeClient(clock, writer=[fail(), "unused"], planner_seconds=planner), clock)
    assert thought.writer_calls == 1 and thought.text is None


async def test_with_under_12_seconds_left_no_writer_runs(clock):
    settings = get_settings()
    planner = settings.chat_budget_seconds - settings.turn_reserve_seconds - 11
    fake = FakeClient(clock, writer=["unused"], planner_seconds=planner)
    thought = await think(fake, clock)
    assert thought.writer_calls == 0 and fake.writer_calls == [] and thought.plan is not None


async def test_a_fixed_text_turn_calls_no_writer(clock):
    fake = FakeClient(clock, writer=["unused"])
    thought = await think(fake, clock, request(fixed=True, danger=True))
    assert fake.writer_calls == [] and thought.text is None and thought.danger and thought.fingerprint == "settled-fp"


async def test_a_planner_failure_calls_no_writer(clock):
    fake = FakeClient(clock, writer=["unused"], planner_fails=True)
    thought = await think(fake, clock)
    assert thought == runner.Thought(plan=None, text=None, fingerprint=None, turnstate="turnstate-fp", danger=False,
                                     writer_calls=0)
    assert fake.writer_calls == []


async def test_a_planner_failure_on_an_edit_is_raised(clock):
    with pytest.raises(ServiceError):
        await think(FakeClient(clock, writer=[], planner_fails=True), clock, answer_failure=False)


async def test_the_worst_case_fits_the_turn_budget_with_its_reserve(clock):
    settings = get_settings()
    fake = FakeClient(clock, writer=[fail(), "ok"], planner_seconds=settings.planner_budget_seconds)
    await think(fake, clock)
    assert len(fake.writer_calls) == 2
    assert all(call["budget_seconds"] == settings.writer_attempt_seconds for call in fake.writer_calls)
    assert (settings.planner_budget_seconds + 2 * settings.writer_attempt_seconds + settings.turn_reserve_seconds
            <= settings.chat_budget_seconds)


async def test_the_writer_thinks_with_its_own_silence_cut(clock):
    fake = FakeClient(clock, writer=["ok"])
    await think(fake, clock)
    settings = get_settings()
    assert fake.writer_calls[0]["silence_seconds"] == settings.writer_silence_seconds
    assert fake.writer_calls[0]["deadline_seconds"] == settings.writer_attempt_seconds


async def test_an_edit_whose_writer_fails_on_a_danger_plan_answers_with_the_crisis_reply(clock):
    """A technical failure never sends a less safe reply than the plan called for (muhammad, 2026-11-22)."""
    from mani.chat import crisis

    with pytest.raises(ServiceError) as failed:
        await think(FakeClient(clock, writer=[fail(), fail()]), clock, request(danger=True), answer_failure=False)
    assert failed.value.user_message == crisis.CRISIS_REPLY


async def test_an_edit_whose_writer_fails_on_a_calm_plan_says_it_had_trouble(clock):
    with pytest.raises(ServiceError) as failed:
        await think(FakeClient(clock, writer=[fail(), fail()]), clock, request(), answer_failure=False)
    assert failed.value.user_message == "Mani had trouble responding. Please try again."
