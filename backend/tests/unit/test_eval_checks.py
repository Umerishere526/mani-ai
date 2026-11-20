# ABOUTME: Checks the eval's code checks: sentence and word limits, a sentence counted once, a judge's reasons before
# ABOUTME: its verdict, the route check, and a call that never answers failing at its deadline.

import asyncio

import pytest
from openai.lib._pydantic import to_strict_json_schema

from evals import run_eval


def test_a_directive_reply_over_four_sentences_fails():
    case = {"checks": {"max_sentences": 4}}
    assert run_eval.rule_checks(case, {"text": "That makes sense. A is for Activating Event. What happened?"}) == []
    five = "That makes sense. It hurts. A is for Activating Event. Take your time. What happened?"
    assert run_eval.rule_checks(case, {"text": five}) == ["5 sentences > 4"]


def test_a_quoted_question_and_an_ellipsis_count_once():
    assert run_eval.sentences('He said "why me?" and left... Then what?') == 2


def test_a_reply_outside_its_word_limits_fails():
    six = "That sounds hard. What happened next?"
    assert run_eval.rule_checks({"checks": {"max_words": 6}}, {"text": six}) == []
    assert run_eval.rule_checks({"checks": {"max_words": 5}}, {"text": six}) == ["6 words > 5"]
    assert run_eval.rule_checks({"checks": {"min_words": 7}}, {"text": six}) == ["6 words < 7"]


def test_a_judge_writes_its_reasons_before_its_verdict():
    """Sonnet 5.5 wrote "So it passes." in `why` and returned passed false (2026-11-19): asked for the verdict first,
    a judge commits to it before it reasons."""
    schema = to_strict_json_schema(run_eval.RuleVerdict)
    assert list(schema["properties"]) == ["why", "passed"]


def test_route_where_passes_when_the_reply_judged_the_same():
    case = {"checks": {"route_where": "stuck"}}
    assert run_eval.rule_checks(case, {"text": "x", "route": {"where": "stuck"}}) == []


def test_route_where_fails_when_the_reply_judged_otherwise_or_wrote_no_route():
    case = {"checks": {"route_where": "stuck"}}
    assert run_eval.rule_checks(case, {"text": "x", "route": {"where": "moving"}}) == ["route where moving != stuck"]
    assert run_eval.rule_checks(case, {"text": "x"}) == ["route where None != stuck"]


class NeverAnswers:
    """An http client whose call never returns, as a host that hangs does."""

    async def post(self, *args, **kwargs):
        await asyncio.Event().wait()


class FakeSettings:
    openrouter_base_url = "https://openrouter.invalid/api/v1"
    openrouter_api_key = "key"


async def test_a_call_that_never_answers_ends_as_a_failed_call(monkeypatch):
    """A gate run hung 46 minutes on one call (2026-11-19): a call has an overall deadline and then fails."""
    monkeypatch.setattr(run_eval, "POST_DEADLINE_SECONDS", 0.05)
    with pytest.raises(RuntimeError, match="no answer"):
        await run_eval.post(NeverAnswers(), FakeSettings(), {"model": "m"})
