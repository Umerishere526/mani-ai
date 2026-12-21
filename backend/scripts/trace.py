# ABOUTME: A conversation as a timeline of what code decided on each turn, from admin.turn_traces: the moment, the
# ABOUTME: stage before and after, what the model reported, what code applied, its notes and checks. Reads only.

"""Why each turn of a conversation went the way it did.

    .venv/bin/python scripts/trace.py --thread <uuid>           # decisions, calls and the summary
    .venv/bin/python scripts/trace.py --latest --text           # the newest conversation, with the messages
    .venv/bin/python scripts/trace.py --thread <uuid> --raw     # also the model's raw reply, while it is kept
    .venv/bin/python scripts/trace.py --latest --prompts        # also what each call was sent and answered

Decisions hold no words. --text prints the conversation itself, --raw the model's reply and --prompts each call's
whole prompt, which carry their words: use them for review on your own machine. Turns from before migration 027
have no trace, and a call made for an account not under test review has no prompt.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import pathlib
import statistics
import sys
import uuid
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from mani.db import llm_call_contents, pool  # noqa: E402

MESSAGES = """
select m.id, m.role::text as role, m.content, m.selected_prompt, m.created_at,
       t.trace, t.raw_reply
from public.messages m
left join admin.turn_traces t on t.message_id = m.id
where m.thread_id = $1
order by m.created_at
"""
LATEST = "select id from public.threads where deleted_at is null order by last_message_at desc nulls last limit 1"

# Shown in a turn's heading or its timing line, not as decisions.
_TIMINGS = (("first_token_ms", "first token"), ("read_ms", "read"), ("write_ms", "write"), ("total_ms", "whole turn"))
_HEADING = ("phase", "phased", "moment", "phase_before", "phase_after", "latency_ms", "their_message")


def _value(value) -> str:
    if isinstance(value, dict):
        return ", ".join(f"{k} {_value(v)}" for k, v in value.items())
    if isinstance(value, list):
        return " | ".join(_value(v) for v in value)
    return str(value)


def _seconds(ms: int) -> str:
    return f"{ms / 1000:.1f} s"


def _heading(number: int, trace: dict) -> str:
    """The turn's number, the phase it was in and the one code moved it to, and the model's time."""
    was = trace.get("phase") or trace.get("phase_before") or trace.get("moment", "?")
    now = (trace.get("phased") or {}).get("phase") or trace.get("phase_after")
    took = f" ({_seconds(trace['latency_ms'])})" if trace.get("latency_ms") else ""
    return f"#{number}  {was}{f' -> {now}' if now and now != was else ''}{took}"


def call_lines(call: dict, prompts: bool = False) -> list[str]:
    """One model call: what it was for, how it ended, its time, cost and tokens; with `prompts`, what it was sent
    and what it answered."""
    cost = f" ${call['cost_usd']:.4f}" if call.get("cost_usd") is not None else ""
    lines = [f"    call: {call['purpose']} {call['outcome']} {_seconds(call.get('latency_ms', 0))}{cost} "
             f"({call.get('input_tokens', 0)} in, {call.get('output_tokens', 0)} out) {call.get('model', '')}".rstrip()]
    if call.get("error_message"):
        lines.append(f"      {call['error_message']}")
    if prompts and call.get("request"):
        lines += [f"      [{m.get('role')}] {m.get('content')}" for m in call["request"].get("messages", [])]
        lines.append("      reply: " + json.dumps(call.get("reply"), ensure_ascii=False))
    return lines


def turn_lines(number: int, trace: dict, calls: list[dict], prompts: bool = False) -> list[str]:
    """One turn: its heading, a line for each decision the trace holds, its timings and its calls."""
    lines = [_heading(number, trace)]
    lines += [f"    {key.replace('_', ' ')}: {_value(value)}" for key, value in trace.items()
              if key not in _HEADING and key not in dict(_TIMINGS)]
    timings = [f"{label} {trace[key]} ms" for key, label in _TIMINGS if key in trace]
    if timings:
        lines.append("    timing: " + ", ".join(timings))
    for call in calls:
        lines += call_lines(call, prompts)
    return lines


def summary_lines(traces: list[dict], calls: list[dict]) -> list[str]:
    """The conversation at a glance: the phases it passed through, the turn each signal first showed on, how often
    code repaired or refused a reply, and what the calls cost."""
    phases: list[list] = []
    first: dict[str, int] = {}
    for number, trace in enumerate(traces, start=1):
        phase = trace.get("phase") or trace.get("moment", "?")
        if phases and phases[-1][0] == phase:
            phases[-1][1] += 1
        else:
            phases.append([phase, 1])
        for signal in trace.get("signals", []):
            first.setdefault(signal, number)
    purposes = Counter(call["purpose"] for call in calls)
    cost = sum(call.get("cost_usd") or 0 for call in calls)
    replies = [trace["latency_ms"] for trace in traces if trace.get("latency_ms")]
    median = f" · median reply {_seconds(statistics.median(replies))}" if replies else ""
    return [
        "summary",
        "    phases: " + " -> ".join(f"{phase} x{turns}" for phase, turns in phases),
        "    signals first shown: " + (", ".join(f"{name} #{number}" for name, number in first.items()) or "none"),
        f"    repaired: {sum(1 for t in traces if t.get('reply_checked'))} · "
        f"refused: {sum(1 for t in traces if t.get('refused'))}",
        f"    calls: {len(calls)} ({', '.join(f'{name} {count}' for name, count in purposes.items())}) · "
        f"${cost:.4f}{median}",
    ]


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--thread", type=uuid.UUID, help="the conversation")
    which.add_argument("--latest", action="store_true", help="the most recently active conversation")
    parser.add_argument("--text", action="store_true", help="also print the messages (their words)")
    parser.add_argument("--raw", action="store_true", help="also print the model's raw reply, while it is kept")
    parser.add_argument("--prompts", action="store_true", help="also print what each call was sent and answered")
    args = parser.parse_args()
    await pool.open_pool()
    try:
        async with pool.as_admin() as conn:
            thread_id = args.thread or await conn.fetchval(LATEST)
            if thread_id is None:
                print("No conversations.")
                return 1
            rows = [dict(r) for r in await conn.fetch(MESSAGES, thread_id)]
            calls = await llm_call_contents.calls_for_thread(conn, thread_id)
    finally:
        await pool.close_pool()
    served = llm_call_contents.by_reply(calls, [(str(r["id"]), r["created_at"]) for r in rows if r["role"] == "mani"])
    print(f"thread {thread_id}: {len(rows)} message(s)")
    traces = []
    for row in rows:
        trace = row["trace"]
        if isinstance(trace, str):
            trace = json.loads(trace)
        if args.text:
            mark = ">" if row["role"] == "user" else "<"
            said = row["selected_prompt"] and f"[tapped] {row['selected_prompt']}" or " ".join(row["content"].split())
            print(f"  {mark} {said}")
        if row["role"] != "mani" or not trace:
            continue
        traces.append(trace)
        print("\n".join(turn_lines(len(traces), trace, served.get(str(row["id"]), []), args.prompts)))
        if args.raw and row["raw_reply"]:
            raw = row["raw_reply"] if isinstance(row["raw_reply"], dict) else json.loads(row["raw_reply"])
            print("    raw reply: " + json.dumps(raw, ensure_ascii=False))
        print()
    for call in served.get(llm_call_contents.NO_REPLY, []):
        print("\n".join(["no reply followed"] + call_lines(call, args.prompts)))
    print("\n".join(summary_lines(traces, calls)))
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
