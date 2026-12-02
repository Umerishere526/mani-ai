# ABOUTME: Checks the judge's place in a turn: a reply it passes is sent as it was, one it fails is written again with
# ABOUTME: its findings, and a judge that fails, is absent or comes too late never costs the person their reply.

import time
import uuid

import pytest

from mani.chat import judge
from mani.chat.runner import _Request
from mani.config import Settings
from mani.db import llm_calls
from mani.llm import client
from mani.models.rows import Prompt
from mani.prompts.cache import Config
from tests.styled import load

TurnReply = load("fields").TurnReply
Safety = load("fields").Safety
MESSAGES = [{"role": "system", "content": "Mani's rules."}, {"role": "user", "content": "i feel stuck"},
            {"role": "system", "content": "Their style: Supportive."}]
REQUEST = _Request(MESSAGES, TurnReply, {"model": "chat/model", "purpose": llm_calls.Purpose.CHAT, "user_id": "u",
                                         "thread_id": "t"}, version=(1, None))


def settings(**given) -> Settings:
    return Settings(database_url="postgresql://localhost/none", supabase_url="https://example.supabase.co",
                    supabase_jwt_secret="secret", openrouter_api_key="sk-test-not-a-real-key", **given)


def config(*, with_judge: bool = True) -> Config:
    prompts = {judge.PROMPT: Prompt(id=uuid.uuid4(), name=judge.PROMPT, content="Review one reply.", model_id="judge/model",
                                    model_parameters={"reasoning_effort": "high"})} if with_judge else {}
    return Config(prompts=prompts, registry=None, loaded_at=0.0)


def reply(text: str, ask: str = "") -> TurnReply:
    return TurnReply(text=text, safety=Safety(level="none"), notes="",
                     question={"ask": ask} if ask else {})


def call_of(value) -> client.Call:
    return client.Call(value=value, model="chat/model", usage=llm_calls.Usage(), latency_ms=1, call_id=uuid.uuid4())


class Model:
    """Stands in for client.complete: the judge answers from `verdicts`, the chat from `rewrites`."""

    def __init__(self, *, verdicts=(), rewrites=(), judge_fails=False, rewrite_fails=False) -> None:
        self.verdicts, self.rewrites = list(verdicts), list(rewrites)
        self.judge_fails, self.rewrite_fails = judge_fails, rewrite_fails
        self.sent = []

    async def __call__(self, messages, schema, **kwargs):
        self.sent.append((kwargs["purpose"], messages))
        if kwargs["purpose"] is llm_calls.Purpose.JUDGE:
            if self.judge_fails:
                raise RuntimeError("down")
            return call_of(self.verdicts.pop(0))
        if self.rewrite_fails:
            raise RuntimeError("down")
        return call_of(self.rewrites.pop(0))


async def review(monkeypatch, model, *, cfg=None, elapsed=0.0, **given):
    monkeypatch.setattr(client, "complete", model)
    first = call_of(reply("Hello there.", "What happened?"))
    got = await judge.review(REQUEST, first, config=cfg or config(), settings=settings(**given),
                             began=time.monotonic() - elapsed)
    return first, got


@pytest.mark.asyncio
async def test_a_reply_the_judge_passes_is_sent_as_it_was(monkeypatch):
    model = Model(verdicts=[judge.Verdict(passes=True)])
    first, got = await review(monkeypatch, model)
    assert got.value is first.value and got.call_id == first.call_id and got.judged == {"passed": True}
    assert [purpose for purpose, _ in model.sent] == [llm_calls.Purpose.JUDGE]


@pytest.mark.asyncio
async def test_a_reply_the_judge_fails_is_written_again_with_what_to_fix(monkeypatch):
    better = reply("A better one.")
    model = Model(verdicts=[judge.Verdict(passes=False, problems=["Asks two questions: ask one."])], rewrites=[better])
    _, got = await review(monkeypatch, model)
    assert got.value.text == "A better one."
    assert got.judged == {"passed": False, "rewritten": True, "problems": ["Asks two questions: ask one."]}
    asked = model.sent[-1][1]
    assert asked[:3] == MESSAGES and "Asks two questions: ask one." in asked[3]["content"]
    assert "Hello there.\n\nWhat happened?" in asked[3]["content"]


@pytest.mark.asyncio
async def test_the_judge_reads_exactly_what_mani_was_sent_then_the_checklist_and_the_draft(monkeypatch):
    """So Mani's rules have one home and the judge's input shares the chat call's prefix in the cache."""
    model = Model(verdicts=[judge.Verdict(passes=True)])
    await review(monkeypatch, model)
    sent = model.sent[0][1]
    assert sent[:3] == MESSAGES
    assert sent[3]["role"] == "user" and sent[3]["content"].startswith("Review one reply.")
    assert "Hello there.\n\nWhat happened?" in sent[3]["content"]
    assert "'level': 'none'" in sent[3]["content"] and "builds_on" in sent[3]["content"]


@pytest.mark.asyncio
async def test_a_judge_that_fails_or_is_absent_or_too_late_sends_the_reply_as_it_was(monkeypatch):
    first, got = await review(monkeypatch, Model(judge_fails=True))
    assert got.value is first.value and got.judged == {"skipped": "failed"}
    first, got = await review(monkeypatch, Model(), cfg=config(with_judge=False))
    assert got is first
    first, got = await review(monkeypatch, Model(), judge_enabled=False)
    assert got is first
    model = Model()
    first, got = await review(monkeypatch, model, elapsed=60.0)
    assert got.value is first.value and got.judged == {"skipped": "late"} and model.sent == []


@pytest.mark.asyncio
async def test_a_rewrite_that_fails_sends_the_first_reply_with_the_findings_kept(monkeypatch):
    model = Model(verdicts=[judge.Verdict(passes=False, problems=["Breaks a rule: fix it."])], rewrite_fails=True)
    first, got = await review(monkeypatch, model)
    assert got.value is first.value
    assert got.judged == {"passed": False, "rewritten": False, "problems": ["Breaks a rule: fix it."]}
