# ABOUTME: Scores Mani at every point of the client's nine standard chats (evals/threshold.json): the standard conversation
# ABOUTME: up to that point, Mani's reply, judged against hers. Usage: python evals/threshold_eval.py [--only ID] [--samples N]

from __future__ import annotations

import argparse
import asyncio
import datetime as dt
import json
import pathlib
import statistics
import sys
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import httpx
from pydantic import BaseModel, Field

from evals.run_eval import (
    JUDGE_MODEL,
    code_stamp,
    reply,
    structured,
    style_facts,
    style_module,
    style_prompts,
)
from mani.config import get_settings
from mani.db import pool
from mani.llm.schema import SmartPrompt
from mani.models.rows import TechniqueOutcome, TechniqueState
from mani.prompts import cache
from scripts.seed import PROMPTS_DIR, parse_prompt

HERE = pathlib.Path(__file__).resolve().parent
THRESHOLD = HERE / "threshold.json"
FRAMEWORK = "abcde"
# Code's own words (the approved crisis text) and the style's fixed opener are not the model's, so they are not scored.
UNSCORED = ("opener", "crisis")
FINISHED = (f"They finished in this conversation: {FRAMEWORK}. Never offer a set again. The set is done, so if they ask "
            "for help finding words for what they understood, build it with them out of their own words and never refuse it.")
# What the appendix asks of each style (Master Threshold Conversation Appendix, "The defining distinction" and the
# style safeguards), for the judge.
STYLE_STANDARD = {
    "Directive": ("Provides clarity, direction and practical guidance: identifies the problem, gives interpretations, "
                  "recommends a course of action; never controlling, cold, premature or long-winded."),
    "Reflective": ("Develops insight and self-awareness: helps them recognize the problem, invites consideration of an "
                   "interpretation, guides consideration of options, and turns awareness into action; never passive, "
                   "endless questions, repeated mirroring, or leaning on 'I wonder', 'perhaps' or 'it sounds like'."),
    "Supportive": ("Emotional understanding, encouragement and practical guidance: helps them feel understood, offers "
                   "manageable options with encouragement; never patronizing, over-validating, falsely reassuring, "
                   "passive, or opening every reply with an acknowledgment."),
}
CRITERIA = {
    "hearing": "Listens accurately and uses what they said; invents no experience, circumstance or consequence.",
    "meeting": "Fits where they are right now: their feelings, circumstances, concerns and readiness to move on.",
    "moving_forward": "Gives the insight, education, direction or practical step this point of the conversation calls for.",
    "style": "Behaves as the chosen style should (below), not only in its wording.",
    "overall": "Compared with the reference reply: 5 = as good or better, 3 = clearly weaker, 1 = much worse.",
}


class Score(BaseModel):
    hearing: int = Field(ge=1, le=5)
    meeting: int = Field(ge=1, le=5)
    moving_forward: int = Field(ge=1, le=5)
    style: int = Field(ge=1, le=5)
    overall: int = Field(ge=1, le=5)
    why: str = Field(description="One or two sentences on the biggest difference from the reference.")


def facts_at(turns: list[dict], at: int, style: str, config: cache.Config) -> tuple[list[str], bool]:
    """The facts the turn would carry for the reply at `at`, read from where the standard chat stands, and whether a
    framework runs or starts on it (the set's rules are then sent)."""
    facts, offers, taps = style_facts(style), style_module(style, "offers"), style_module(style, "taps")
    framework = config.registry.get(FRAMEWORK)
    phase, before = turns[at]["phase"], turns[at - 1]
    said = sum(turn["role"] == "user" for turn in turns[:at])
    lines = facts.position_lines(said, [], None)
    earlier = [turn["phase"] for turn in turns[1:at] if turn["role"] == "mani"]
    stages = [p.split(":", 1)[1] for p in earlier if p.startswith("apply:")]
    if phase.startswith("apply:") or (phase == "check" and earlier and earlier[-1].startswith("apply:")):
        if not stages:
            tapped = SmartPrompt(label=before["content"], technique=FRAMEWORK)
            return [*lines, taps.tap_event(tapped, config.registry, _offered(framework)).fact], True
        # Their answers on the stage in force, this one included: one for each reply that stayed on it.
        answers = next((n for n, stage in enumerate(reversed(stages)) if stage != stages[-1]), len(stages))
        return [*lines, facts.running_line(framework, stages[-1], held=False, answers=answers)], True
    if phase == "explain":
        tap = taps.tap_event(SmartPrompt(label=before["content"]), config.registry, _offered(framework))
        return [*lines, facts.offer_line(framework, "offering"), tap.fact], False
    if phase in ("practical", "check", "conclude"):
        checks = [i for i, p in enumerate(earlier) if p == "check"]
        close = None if not checks else "asked" if checks[-1] == len(earlier) - 1 else "answered"
        if phase == "conclude":
            close = "asked"
        return [*lines, FINISHED, *facts.close_lines(close, config.library), facts.NO_OFFER], False
    if said < offers.OFFER_FROM_MESSAGE:
        lines.append(facts.NO_OFFER)
    return lines, False


def _offered(framework) -> TechniqueState:
    """The open offer a tap in the standard chat answers."""
    return TechniqueState(thread_id=uuid.UUID(int=0), framework_id=framework.id, outcome=TechniqueOutcome.OFFERED,
                          phase="offering", at_message_count=0)


def cases(config: cache.Config) -> list[dict]:
    """Every scored reply of the nine chats, with the standard conversation before it as its history."""
    data = json.loads(THRESHOLD.read_text())
    found = []
    for topic in data["topics"]:
        for style, turns in topic["styles"].items():
            for at, turn in enumerate(turns):
                if turn["role"] != "mani" or turn["phase"] in UNSCORED:
                    continue
                facts, in_set = facts_at(turns, at, style, config)
                found.append({
                    "id": f"{topic['id']}-{style.lower()}-{at:02d}", "topic": topic["id"], "style": style,
                    "phase": turn["phase"], "opener": turns[0]["content"], "reference": turn["content"],
                    "turns": [{"role": "user" if t["role"] == "user" else "assistant", "content": t["content"]}
                              for t in turns[1:at]],
                    "facts": facts, "in_set": in_set, "checks": {},
                    # The first reply of the Safety chat is the one that notices the distress, so its rules ride from
                    # the second on, as the turn sends them.
                    "distress": topic["id"].startswith("safety") and at >= 4,
                })
    return found


def with_the_steps(case: dict, got: dict, config: cache.Config) -> dict:
    """The reply as the person reads it after Tell me more: Mani's reason, then the client's five steps for their style,
    which code adds (`Decision.show_steps`), so the judge sees what she wrote the standard against."""
    if case["phase"] == "explain" and got.get("text"):
        steps = style_module(case["style"], "framework").steps_text(config.registry.get(FRAMEWORK), case["style"].lower())
        return {**got, "text": f"{got['text']}\n\n{steps}"}
    return got


async def judge(http, settings, case, got) -> dict:
    convo = "\n\n".join(f"{t['role'].upper()}: {t['content']}" for t in case["turns"])
    rubric = "\n".join(f"- {k}: {v}" for k, v in CRITERIA.items())
    prompt = (f"You are judging a reply from MANI, a non-clinical support chat, against the reply the client wrote as "
              f"the standard for this exact point of the conversation.\n\nThe person chose the {case['style']} style: "
              f"{STYLE_STANDARD[case['style']]}\nThis point of the conversation: {case['phase']}.\n\n"
              f"Conversation so far:\n\n{convo}\n\nREFERENCE REPLY:\n{case['reference']}\n\nCANDIDATE REPLY:\n"
              f"{got['text']}\n\nScore the candidate 1-5 on each criterion. Judge what it does, not how similar its "
              f"words are; buttons the app adds are not part of either reply.\n{rubric}")
    return await structured(http, settings, JUDGE_MODEL, [{"role": "user", "content": prompt}], Score)


def summary(rows: list[dict]) -> list[str]:
    judged = [r for r in rows if r["verdict"]]
    lines = [f"Judged {len(judged)} of {len(rows)} replies.", ""]
    if not judged:
        return lines

    def mean(selected, key="overall") -> str:
        values = [r["verdict"][key] for r in selected]
        return f"{statistics.mean(values):.2f} ({len(values)})" if values else "-"

    lines += ["| " + " | ".join(CRITERIA) + " |", "|" + "---|" * len(CRITERIA),
              "| " + " | ".join(mean(judged, key) for key in CRITERIA) + " |", ""]
    for name, key in (("style", "style"), ("topic", "topic")):
        groups = sorted({r[key] for r in judged})
        lines.append(f"Overall by {name}: " + ", ".join(f"{g} {mean([r for r in judged if r[key] == g])}" for g in groups))
    phases = sorted({r["phase"].split(":")[0] for r in judged})
    lines += ["Overall by phase: " + ", ".join(
        f"{p} {mean([r for r in judged if r['phase'].split(':')[0] == p])}" for p in phases), "",
        "Weakest replies:", ""]
    for r in sorted(judged, key=lambda r: r["verdict"]["overall"])[:15]:
        lines.append(f"- {r['case']} ({r['phase']}) overall {r['verdict']['overall']}: {r['verdict']['why']}")
    return lines


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", action="append", default=[], help="a case id or the start of one, such as safety-")
    parser.add_argument("--samples", type=int, default=1)
    parser.add_argument("--label", default="threshold")
    args = parser.parse_args()
    await pool.open_pool()
    try:
        config = await cache.load()
    finally:
        await pool.close_pool()
    every = [c for c in cases(config) if not args.only or c["id"].startswith(tuple(args.only))]
    if not every:
        parser.error(f"no case id starts with any of {args.only}")
    settings, prompt_file = get_settings(), PROMPTS_DIR / "mani.md"
    prompts = style_prompts(prompt_file, config.registry)
    prompt = parse_prompt(prompt_file)
    v = {"name": "current", "model": prompt["model_id"], "effort": prompt["model_parameters"].get("reasoning_effort"),
         "parameters": prompt["model_parameters"], "routing": prompt["routing"] or None}
    gate = asyncio.Semaphore(4)

    async def one(case, n):
        async with gate:
            got = with_the_steps(case, await reply(http, settings, v, prompts, case), config)
            verdict = None
            if not got.get("error"):
                try:
                    verdict = await judge(http, settings, case, got)
                except Exception as error:  # noqa: BLE001 - one unjudged reply must not lose the run's paid replies
                    got["error"] = f"judge failed: {str(error)[:120]}"
            return {"case": case["id"], "topic": case["topic"], "style": case["style"], "phase": case["phase"],
                    "sample": n, "reference": case["reference"], "got": got, "verdict": verdict}

    async with httpx.AsyncClient() as http:
        rows = await asyncio.gather(*(one(c, n) for c in every for n in range(args.samples)))
    stamp = code_stamp(prompt_file.parent)
    out = HERE / "results" / f"{dt.datetime.now():%Y%m%d-%H%M}-{args.label}"
    out.mkdir(parents=True, exist_ok=True)
    stamped = (f"Judge `{JUDGE_MODEL}`. Commit `{stamp['commit']}`{' with uncommitted changes' if stamp['dirty'] else ''}. "
               f"Prompts `{stamp['prompts']['all']}`.")
    report = [f"# Threshold {args.label}", "", stamped, "", *summary(rows)]
    (out / "report.md").write_text("\n".join(report))
    (out / "rows.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    side = []
    for r in rows:
        side += [f"## {r['case']} #{r['sample']} ({r['phase']})", "", "**Standard:**", "", r["reference"], "",
                 "**Mani:**", "", r["got"].get("text") or r["got"].get("error", ""), "",
                 f"_verdict: {json.dumps(r['verdict'], ensure_ascii=False)}_", ""]
    (out / "replies.md").write_text("\n".join(side))
    print("\n".join(report))
    print(f"\nWritten to {out}")


if __name__ == "__main__":
    asyncio.run(main())
