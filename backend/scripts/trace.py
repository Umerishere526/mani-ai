# ABOUTME: A conversation as a timeline of what each turn decided, from admin.turn_traces: the step it judged, its action
# ABOUTME: and stage, what code refused or cut, safety, buttons and the prompt versions behind it. Reads only.

"""Why each turn of a conversation went the way it did.

    .venv/bin/python scripts/trace.py --thread <uuid>           # decisions only
    .venv/bin/python scripts/trace.py --latest --text           # the newest conversation, with the messages
    .venv/bin/python scripts/trace.py --thread <uuid> --raw     # also the model's raw reply, while it is kept

Decisions hold no words. --text prints the conversation itself and --raw the model's reply, which carries their
words: use them for review on your own machine. Turns from before migration 027 have no trace.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import pathlib
import sys
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from mani.db import pool

MESSAGES = """
select m.id, m.role::text as role, m.content, m.selected_prompt, m.created_at,
       t.trace, t.raw_reply
from public.messages m
left join admin.turn_traces t on t.message_id = m.id
where m.thread_id = $1
order by m.created_at
"""
LATEST = "select id from public.threads where deleted_at is null order by last_message_at desc nulls last limit 1"


def _value(value) -> str:
    if isinstance(value, dict):
        return ", ".join(f"{k} {_value(v)}" for k, v in value.items())
    if isinstance(value, list):
        return " | ".join(_value(v) for v in value)
    return str(value)


# Labels for the trace keys a turn writes (chat/styles/*/apply.py); a key not named here is printed under its own name.
LABELS = {
    "safety": "safety", "paused": "paused", "body_emergency": "body emergency", "refused": "refused",
    "question_cut": "question cut", "plan_mismatch": "plan mismatch", "sentences": "sentences", "buttons": "buttons",
    "prompts": "prompts", "question": "question plan", "notes": "notes", "unanswered": "no reply from the model",
    "judge": "judge", "question_off_topic": "question off their words", "prompt_manifest": "reached the model",
    "prompt_missing": "MISSING from the prompt",
}
# The keys the heading shows.
HEADING = ("where", "action", "framework", "stage", "latency_ms")


def turn_lines(number: int, trace: dict) -> list[str]:
    """One turn's decisions: a heading with the step, action and stage, then a line for every other key present."""
    parts = [trace.get("where") or "?"]
    if trace.get("action") and trace["action"] != "none":
        parts.append(" ".join(str(p) for p in (trace["action"], trace.get("framework")) if p))
    if trace.get("stage"):
        parts.append(f"stage {trace['stage']}")
    took = f" ({trace['latency_ms'] / 1000:.1f} s)" if trace.get("latency_ms") else ""
    lines = [f"#{number}  {' · '.join(parts)}{took}"]
    for key, value in trace.items():
        if key not in HEADING:
            lines.append(f"    {LABELS.get(key, key)}: {_value(value)}")
    return lines


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--thread", type=uuid.UUID, help="the conversation")
    which.add_argument("--latest", action="store_true", help="the most recently active conversation")
    parser.add_argument("--text", action="store_true", help="also print the messages (their words)")
    parser.add_argument("--raw", action="store_true", help="also print the model's raw reply, while it is kept")
    args = parser.parse_args()
    await pool.open_pool()
    try:
        async with pool.as_admin() as conn:
            thread_id = args.thread or await conn.fetchval(LATEST)
            if thread_id is None:
                print("No conversations.")
                return 1
            rows = [dict(r) for r in await conn.fetch(MESSAGES, thread_id)]
    finally:
        await pool.close_pool()
    print(f"thread {thread_id}: {len(rows)} message(s)")
    number = 0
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
        number += 1
        print("\n".join(turn_lines(number, trace)))
        if args.raw and row["raw_reply"]:
            raw = row["raw_reply"] if isinstance(row["raw_reply"], dict) else json.loads(row["raw_reply"])
            print("    raw reply: " + json.dumps(raw, ensure_ascii=False))
        print()
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
