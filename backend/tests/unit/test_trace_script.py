# ABOUTME: Checks the trace script's reading of a conversation: each turn's phase, signals and calls, and the
# ABOUTME: summary of where the conversation went and what it cost. Pure lines, no database.
from __future__ import annotations

from scripts import trace

UNDERSTAND = {"phase": "understand", "safety": {"level": "none"}, "latency_ms": 12000}
MOVED = {"phase": "understand", "phased": {"phase": "practical"}, "signals": ["ready_for_steps", "framework_unfit"],
         "latency_ms": 19062, "first_token_ms": 4562, "reply_checked": ["a reply that asks nothing"]}
AGREED = {"phase": "practical", "phased": {"phase": "measure"}, "signals": ["ready_for_steps", "ready_to_conclude"],
          "latency_ms": 8000, "refused": "offer"}
CHAT = {"purpose": "chat", "outcome": "ok", "latency_ms": 19062, "cost_usd": 0.0261, "input_tokens": 9000,
        "output_tokens": 1200, "model": "openai/gpt-6.1-terra",
        "request": {"messages": [{"role": "system", "content": "You are MANI."}, {"role": "user", "content": "hi"}]},
        "reply": {"text": "Hello."}}
REPAIR = {"purpose": "reply_check", "outcome": "ok", "latency_ms": 5485, "cost_usd": 0.0012, "input_tokens": 400,
          "output_tokens": 60, "model": "openai/gpt-6.1-terra"}


def test_a_turn_shows_where_the_phase_went_what_the_model_signalled_and_each_call_it_paid_for():
    shown = "\n".join(trace.turn_lines(5, MOVED, [CHAT, REPAIR]))

    assert shown.startswith("#5  understand -> practical (19.1 s)")
    assert "signals: ready_for_steps | framework_unfit" in shown
    assert "chat ok 19.1 s $0.0261 (9000 in, 1200 out)" in shown and "reply_check ok 5.5 s $0.0012" in shown
    assert "You are MANI." not in shown


def test_the_prompt_and_the_reply_are_printed_only_when_asked_for():
    shown = "\n".join(trace.turn_lines(5, MOVED, [CHAT], prompts=True))

    assert "[system] You are MANI." in shown and "[user] hi" in shown and '{"text": "Hello."}' in shown


def test_a_turn_stored_with_other_keys_still_shows_every_one_of_them():
    """Turns stored before the one-call turn keep their own trace keys."""
    shown = "\n".join(trace.turn_lines(1, {"moment": "chatting", "walk": ["held"]}, []))

    assert shown.startswith("#1  chatting") and "walk: held" in shown


def test_the_summary_says_where_the_conversation_went_when_each_signal_first_showed_and_what_it_cost():
    shown = "\n".join(trace.summary_lines([UNDERSTAND, MOVED, AGREED], [CHAT, CHAT, REPAIR]))

    assert "phases: understand x2 -> practical x1" in shown
    assert "ready_for_steps #2" in shown and "framework_unfit #2" in shown and "ready_to_conclude #3" in shown
    assert "repaired: 1" in shown and "refused: 1" in shown
    assert "calls: 3 (chat 2, reply_check 1)" in shown and "$0.0534" in shown
    assert "median reply 12.0 s" in shown
