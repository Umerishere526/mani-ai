# ABOUTME: The "Why" under a Mani reply: what code decided on that turn (admin.turn_traces), one line per decision,
# ABOUTME: and in the admin transcript each model call the turn paid for, with its prompt and reply while they are kept.

from __future__ import annotations

import json
from typing import Any

import streamlit as st

from shown_text import plain

# Each decision the turn writes, in the order a review asks them.
_ORDER = (
    ("phase", "Phase"), ("phased", "Code moved to"), ("signals", "Signals"), ("action", "Action"), ("framework", "Framework"), ("stage", "Stage"), ("acknowledgement", "Acknowledgement"), ("safety", "Safety"),
    ("paused", "Chat paused"), ("refused", "Code refused"), ("unanswered", "No host answered"),
    ("question", "Question plan"), ("question_cut", "Question cut"), ("buttons", "Buttons"), ("latency_ms", "Model time (ms)"), ("notes", "Mani's notes"),
)
_LABELS = dict(_ORDER)


def _line(label: str, value: Any) -> str:
    if isinstance(value, dict):
        value = ", ".join(f"{k} {v}" for k, v in value.items())
    elif isinstance(value, list):
        value = " | ".join(json.dumps(v) if isinstance(v, dict) else str(v) for v in value)
    return f"**{label}:** {plain(str(value))}"


def lines(trace: dict[str, Any]) -> list[str]:
    """One line per decision the trace holds: the known ones in order, then any other under its own name."""
    return ([_line(label, trace[key]) for key, label in _ORDER if key in trace]
            + [_line(key, value) for key, value in trace.items() if key not in _LABELS])


def call_line(call: dict[str, Any]) -> str:
    """One model call: what it was for, how it ended, its time, cost and tokens."""
    cost = f" · ${call['cost_usd']:.4f}" if call.get("cost_usd") is not None else ""
    failed = f" · {plain(call['error_message'])}" if call.get("error_message") else ""
    return (f"**{call['purpose']}** · {call['outcome']} · {call.get('latency_ms', 0) / 1000:.1f} s{cost} · "
            f"{call.get('input_tokens', 0)} in, {call.get('output_tokens', 0)} out · {call.get('model', '')}{failed}")


def render(trace: dict[str, Any] | None, raw_reply: dict[str, Any] | None = None,
           calls: list[dict[str, Any]] | None = None) -> None:
    """An expander with the turn's trace, the model's raw reply when it was kept, and each model call given."""
    if not trace:
        return
    with st.expander("Why", expanded=False):
        st.markdown("  \n".join(lines(trace)))
        if raw_reply:
            st.caption("The model's raw reply (debug, kept 14 days)")
            st.json(raw_reply, expanded=False)
        for call in calls or []:
            st.markdown(call_line(call))
            if call.get("request"):
                st.caption("What this call was sent and answered (debug, kept 14 days)")
                st.json({"request": call["request"], "reply": call.get("reply")}, expanded=False)
