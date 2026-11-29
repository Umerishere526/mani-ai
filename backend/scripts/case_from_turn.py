# ABOUTME: Prints a rated reply as an eval case for evals/cases.json: the conversation before it, its style and opener,
# ABOUTME: and the tester's note as the rule to check. Reads only; nothing enters git but what muhammad pastes.

"""A reply someone rated, as an eval case to review and paste into evals/cases.json.

    .venv/bin/python scripts/case_from_turn.py --message <id of Mani's reply>

The case carries their words, so it is printed, never written: only paste it from a chat of your own or of a tester
who agreed, never from a client's. The facts the turn was sent are not stored, so the case has none: add any the
reply depended on, and rewrite the rule into what a good reply does.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import pathlib
import sys
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from mani.db import messages as messages_db
from mani.db import pool
from mani.models.rows import Message, MessageRole


def case_from(messages: list[Message], reply_id: uuid.UUID, style: str, trace: dict, note: str | None) -> dict:
    """The case for the reply `reply_id` in `messages` (the whole conversation, oldest first). The opener is Mani's last
    message before the first one they typed; the turns run from there to their message the reply answered."""
    before = messages[: next(i for i, m in enumerate(messages) if m.id == reply_id)]
    first_typed = next(i for i, m in enumerate(before) if m.role is MessageRole.USER and m.selected_prompt is None)
    opener = next(m.content for m in reversed(before[:first_typed]) if m.role is MessageRole.MANI)
    case = {
        "id": f"rule-from-{str(reply_id)[:8]}",
        "style": style.capitalize(),
        "opener": opener,
        "turns": [{"role": "user" if m.role is MessageRole.USER else "assistant", "content": m.content}
                  for m in before[first_typed:]],
        "reference": None,
        "facts": [],
        "checks": {"judge": f"The reply avoids what the tester flagged: {note or 'no note given'}"},
    }
    if trace.get("stage"):
        case["in_set"] = True
    return case


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--message", type=uuid.UUID, required=True, help="the id of Mani's reply that was rated")
    args = parser.parse_args()
    await pool.open_pool()
    try:
        async with pool.as_admin() as conn:
            found = await conn.fetchrow(
                "select m.thread_id, m.user_id, t.conversation_style::text as style, tt.trace, f.reason "
                "from public.messages m join public.threads t on t.id = m.thread_id "
                "left join admin.turn_traces tt on tt.message_id = m.id "
                "left join public.reply_feedback f on f.message_id = m.id "
                "where m.id = $1 and m.role = 'mani'", args.message)
            if found is None:
                print("No reply from Mani with that id.", file=sys.stderr)
                return 1
            rows = await conn.fetch(f"select {messages_db.COLUMNS} from public.messages where thread_id = $1 "
                                    "order by created_at", found["thread_id"])
    finally:
        await pool.close_pool()
    trace = found["trace"] if isinstance(found["trace"], dict) else json.loads(found["trace"] or "{}")
    case = case_from(Message.from_records(rows), args.message, found["style"] or "supportive", trace, found["reason"])
    print(json.dumps(case, indent=1, ensure_ascii=False))
    print("Review before pasting: add the facts it depended on and rewrite the rule. Never from a client's chat.",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
