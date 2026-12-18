# ABOUTME: Checks the "Why" panel shows every decision the backend writes into a turn's trace.
# ABOUTME: Pure lines, no Streamlit session needed.

from __future__ import annotations

import trace_view


def test_every_decision_the_turn_writes_gets_a_labelled_line():
    trace = {
        "phase": "understand", "phased": {"phase": "practical"}, "signals": ["framework_unfit"],
        "action": "offer", "framework": "abcde", "stage": "belief", "safety": {"level": "none"}, "paused": True,
        "refused": "offer", "unanswered": True, "buttons": ["Try it"], "latency_ms": 900, "notes": "pushover",
        "question": {"latest": "answer", "intent": "belief", "answer_changes": "feeling known"},
        "question_cut": "more than one question",
    }
    shown = "\n".join(trace_view.lines(trace))
    for label in ("Phase", "Code moved to", "Signals", "Action", "Framework", "Stage", "Safety", "Chat paused", "Code refused", "No host answered",
                  "Question plan", "Question cut",
                  "Buttons", "Model time (ms)", "Mani's notes"):
        assert f"**{label}:**" in shown, label
    assert "**Safety:** level none" in shown


def test_a_key_the_panel_does_not_know_is_still_shown_under_its_own_name():
    """Turns stored before the one-call turn keep their own trace keys, and an admin reading one sees them all."""
    shown = trace_view.lines({"moment": "chatting", "action": "none"})
    assert shown[0] == "**Action:** none"
    assert "**moment:** chatting" in shown


def test_a_model_call_shows_what_it_was_for_how_it_ended_and_what_it_cost():
    shown = trace_view.call_line({"purpose": "reply_check", "outcome": "ok", "latency_ms": 5485, "cost_usd": 0.0012,
                                  "input_tokens": 400, "output_tokens": 60, "model": "openai/gpt-6.1-terra"})
    assert shown == "**reply_check** · ok · 5.5 s · $0.0012 · 400 in, 60 out · openai/gpt-6.1-terra"


def test_a_failed_call_says_why():
    shown = trace_view.call_line({"purpose": "chat", "outcome": "timeout", "error_message": "attempt 1 of 2 retrying"})
    assert shown.endswith("attempt 1 of 2 retrying") and "$" not in shown


def test_why_a_call_failed_is_shown_as_text_and_never_loads_an_image():
    """The audit of 2026-12-18: a failure's text can come from the model, which the person's message can steer."""
    shown = trace_view.call_line({"purpose": "chat", "outcome": "provider_error",
                                  "error_message": "refused ![x](https://example.test/seen.png)"})
    assert "![" not in shown and "](" not in shown
