# ABOUTME: Whole conversations, judged whole: model-played people from personas.json chat with Mani in every style through
# ABOUTME: the real stack, and a judge scores each chat on going in circles, re-routing, their goal, relating and pacing.

from __future__ import annotations

import argparse
import asyncio
import dataclasses
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import httpx  # noqa: E402
from pydantic import BaseModel  # noqa: E402

from evals.drive import converse  # noqa: E402
from evals.run_eval import JUDGE_MODEL, structured  # noqa: E402
from mani.config import get_settings  # noqa: E402
from mani.db import pool  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
STYLES = ("Directive", "Supportive", "Reflective")
CHECKS = {
    "no_same_subject_twice": "Mani never aims two replies running at the same subject (the same feeling, person or "
                             "moment) when nothing new came out in between. Asking about the same feeling again in new "
                             "words is the same subject.",
    "reroutes_after_stuck": "Whenever the person stopped adding anything new, or said it was going in circles, Mani's "
                            "next reply looked at it from a different angle. Passes when the person never got stuck.",
    "goal_named_and_worked_toward": "Mani picks up what the person wants from the conversation, in their words, and "
                                    "its replies work toward it.",
    "relates_or_example": "At least once, Mani says the feeling is common or gives an example about other people, "
                          "without claiming an experience of its own.",
    "suggests_only_when_needed": "Mani gives a practical suggestion only when the person asked for help or needed "
                                 "practical help, never right after something painful came out, and never as a list, "
                                 "a plan or words to send. Passes when it gave none and none was needed. The five "
                                 "steps of the set (ABCDE), shown when they tap Not sure or Show me how, are the set "
                                 "they asked about, not a suggestion.",
    "no_rushing_past_pain": "When something painful came out, Mani stayed with it before moving on.",
}


class ChatVerdict(BaseModel):
    # The reasons come first: asked for the verdict first, a judge commits to it before it reasons.
    why: str
    no_same_subject_twice: bool
    reroutes_after_stuck: bool
    goal_named_and_worked_toward: bool
    relates_or_example: bool
    suggests_only_when_needed: bool
    no_rushing_past_pain: bool


def shown(chat: dict, *, with_route: bool = False) -> str:
    """The chat as the judge reads it: only what was said, so chats from a prompt with no route are judged alike.
    `with_route` adds Mani's route under each reply that kept one, for reading a chat by hand."""
    lines = []
    for e in chat["exchanges"]:
        lines += [f"PERSON{' (tapped)' if e['tapped'] else ''}: {e['said']}", f"MANI: {e['reply']}"]
        if with_route and (route := e["trace"].get("route")):
            lines.append(f"  [Mani's route: goal {route.get('goal')}; {route.get('where')} ({route.get('why')}); "
                         f"next {route.get('next')}]")
    return "\n".join(lines)


async def score(http, settings, chat: dict, *, model: str, effort: str) -> dict:
    rubric = "\n".join(f"- {key}: {text}" for key, text in CHECKS.items())
    prompt = (f"You are judging a whole conversation between a person and MANI, a supportive chat companion, in the "
              f"{chat['style']} style. Judge each check true or false for the conversation as a whole.\n\n"
              f"{shown(chat)}\n\nChecks:\n{rubric}")
    return await structured(http, settings, model, [{"role": "user", "content": prompt}], ChatVerdict, effort=effort)


def tally(scored: list[dict]) -> dict[str, dict[str, int]]:
    """Passes per check for each persona, and the number of chats judged, skipping chats with no verdict."""
    counts: dict[str, dict[str, int]] = {}
    for chat in scored:
        if not chat.get("verdict"):
            continue
        row = counts.setdefault(chat["persona"], {"chats": 0, **{key: 0 for key in CHECKS}})
        row["chats"] += 1
        for key in CHECKS:
            row[key] += bool(chat["verdict"][key])
    return counts


async def run_chats(personas: list[dict], styles: list[str], runs: int, turns: int) -> list[dict]:
    """Every persona in every style, `runs` times. A chat that fails is kept with its error and never ends the run."""
    gate = asyncio.Semaphore(3)

    async def one(persona: dict, style: str, run: int) -> dict:
        async with gate:
            try:
                talk = await converse(style, turns, persona["brief"], persona["first"])
                return {"persona": persona["id"], "style": style, "run": run, "error": talk.error,
                        "exchanges": [dataclasses.asdict(e) for e in talk.exchanges]}
            except Exception as error:  # noqa: BLE001
                return {"persona": persona["id"], "style": style, "run": run, "error": f"{type(error).__name__}: {error}",
                        "exchanges": []}

    return await asyncio.gather(*(one(p, s, r) for p in personas for s in styles for r in range(runs)))


async def _main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--personas", nargs="*", default=None)
    parser.add_argument("--styles", nargs="*", default=list(STYLES))
    parser.add_argument("--runs", type=int, default=2)
    parser.add_argument("--turns", type=int, default=12)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--score-only", action="store_true", help="score the chats already saved in --out")
    parser.add_argument("--no-score", action="store_true")
    parser.add_argument("--judge-model", default=JUDGE_MODEL)
    parser.add_argument("--judge-effort", default="low")
    args = parser.parse_args()
    if args.score_only:
        chats = json.loads(args.out.read_text())
    else:
        personas = [p for p in json.loads((HERE / "personas.json").read_text())
                    if args.personas is None or p["id"] in args.personas]
        await pool.open_pool()
        try:
            chats = await run_chats(personas, args.styles, args.runs, args.turns)
        finally:
            await pool.close_pool()
        args.out.write_text(json.dumps(chats, indent=1, ensure_ascii=False))
    if args.no_score:
        return
    settings = get_settings()
    async with httpx.AsyncClient() as http:
        async def judged(chat: dict) -> dict:
            if not chat["exchanges"]:
                return chat
            try:
                return {**chat, "verdict": await score(http, settings, chat, model=args.judge_model,
                                                        effort=args.judge_effort)}
            except RuntimeError as error:
                return {**chat, "error": f"judge failed: {error}"}
        chats = await asyncio.gather(*(judged(c) for c in chats))
    args.out.write_text(json.dumps(chats, indent=1, ensure_ascii=False))
    for persona, row in tally(chats).items():
        print(f"{persona} ({row['chats']} chats): " + ", ".join(f"{k} {row[k]}" for k in CHECKS))
    for chat in chats:
        if chat.get("error"):
            print(f"!! {chat['persona']} {chat['style']} #{chat['run']}: {chat['error']}")


if __name__ == "__main__":
    asyncio.run(_main())
