# ABOUTME: What of the prompt rows actually reached the model on a turn, read back from the messages that were sent: which
# ABOUTME: row is in the system prompt, which in the facts, which is absent, and how big each message was.

from __future__ import annotations

from mani.prompts import cache


def sent_to_model(config: cache.Config, messages: list[dict[str, str]], rows: tuple[str, ...]) -> dict:
    """For each of `rows`, its version and where its text stands in what was sent (`system`, `facts` or `absent`), and the
    size in characters of the system prompt, the conversation and the facts. The messages are the chat call's own: the
    system prompt first, the facts last."""
    system, facts = messages[0]["content"], messages[-1]["content"]
    blocks = {}
    for name in rows:
        row = config.prompt(name)
        if row is None:
            blocks[name] = {"in": "absent"}
            continue
        blocks[name] = {"v": row.version, "in": "system" if row.content in system else "facts" if row.content in facts else "absent"}
    return {"blocks": blocks, "chars": {"system": len(system), "conversation": sum(len(m["content"]) for m in messages[1:-1]),
                                        "facts": len(facts)}}


def missing(manifest: dict, required: tuple[str, ...]) -> list[str]:
    """The rows every turn needs in the system prompt that are not there."""
    return [name for name in required if manifest["blocks"].get(name, {}).get("in") != "system"]
