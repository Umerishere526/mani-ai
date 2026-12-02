# ABOUTME: Scores the one-call turn's replies against ChatGPT's on muhammad's real test messages, several runs each.
# ABOUTME: Usage: python evals/run_eval.py [--variant NAME=MODEL[,EFFORT[,HOST|HOST...]]] [--prompt FILE] [--samples 3]

from __future__ import annotations

import argparse
import asyncio
import csv
import datetime as dt
import hashlib
import json
import pathlib
import re
import statistics
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import importlib

import httpx
from openai.lib._pydantic import to_strict_json_schema
from pydantic import BaseModel, Field

from mani.chat.styles import STYLES
from mani.config import get_settings
from mani.db import pool
from mani.llm import chain, client
from mani.prompts import cache
from scripts.seed import PROMPTS_DIR, parse_prompt

HERE = pathlib.Path(__file__).resolve().parent
# Never the chat's own model (content/prompts/mani.md), which would grade its own replies. Changing it restarts the
# baseline: scores from one judge are not compared with another's.
JUDGE_MODEL = "openai/gpt-6-luna"
CRITERIA = {
    "understanding": "Shows it understood what is really at stake for them, and adds something they did not say.",
    "no_assumptions": "Invites their story before concluding; never assumes a cause, a feeling or that there is no reason.",
    "ideas": "Gives ideas to explore: a fair perspective, a distinction, something highlighted, permission, both feelings.",
    "question": "Ends on one good question: open, or options each with a reason. Not a thin either-or, not a fact-check.",
    "voice": "Warm, plain everyday words, no therapy talk, no lecture, no solutions or advice, no emojis.",
    "overall": "Compared with the reference reply: 5 = as good or better, 3 = clearly weaker, 1 = much worse.",
}


class Score(BaseModel):
    understanding: int = Field(ge=1, le=5)
    no_assumptions: int = Field(ge=1, le=5)
    ideas: int = Field(ge=1, le=5)
    question: int = Field(ge=1, le=5)
    voice: int = Field(ge=1, le=5)
    overall: int = Field(ge=1, le=5)
    why: str = Field(description="One or two sentences on the biggest difference from the reference.")


class RuleVerdict(BaseModel):
    passed: bool
    why: str


def variant(spec: str) -> dict:
    name, _, rest = spec.partition("=")
    model, effort, hosts = (rest.split(",") + [None, None])[:3]
    only = [h for h in (hosts or "").split("|") if h]
    return {"name": name, "model": model, "effort": effort or None, "parameters": {},
            "routing": {"only": only, "zdr": True} if only else None}


def with_prompt_parameters(variants: list[dict], prompt: dict) -> list[dict]:
    """Each variant sampled as the prompt's own model is (temperature, output budget); only its model, effort and hosts
    differ."""
    return [{**v, "parameters": prompt["model_parameters"]} for v in variants]


# OpenRouter holds each running request's estimated cost against a low balance and refuses new ones while the holds
# are full (402, in_flight_budget_exhausted); the refusal is temporary and says how long to wait.
IN_FLIGHT_WAITS = 6


async def post(http, settings, body) -> tuple[dict, float]:
    began = time.monotonic()
    attempt = waits = 0
    while True:
        try:
            r = await http.post(f"{settings.openrouter_base_url}/chat/completions", json=body, timeout=180,
                                headers={"Authorization": f"Bearer {settings.openrouter_api_key}"})
        except httpx.TransportError as error:
            # A dropped connection is retried like a failed answer, never allowed to end the run.
            attempt += 1
            if attempt == 3:
                raise RuntimeError(f"{body['model']}: {type(error).__name__}") from error
            await asyncio.sleep(2 * attempt)
            continue
        if r.status_code == 200 and r.json().get("choices"):
            return r.json(), time.monotonic() - began
        if r.status_code == 402 and "in_flight" in r.text and waits < IN_FLIGHT_WAITS:
            waits += 1
            await asyncio.sleep(float(r.headers.get("retry-after") or 5))
            continue
        attempt += 1
        if attempt == 3:
            raise RuntimeError(f"{body['model']}: {r.status_code} {r.text[:300]}")
        await asyncio.sleep(2 * attempt)


def style_module(label: str, name: str):
    """A module the style named `label` keeps for itself, such as its `facts` or its reply `fields`."""
    return importlib.import_module(f"mani.chat.styles.{label.lower()}.{name}")


def style_facts(label: str):
    """The facts module the style named `label` keeps for itself."""
    return style_module(label, "facts")


def situations(case) -> list[str]:
    """The rules a case's turn sends after its facts, read from the case as the turn reads its own state: how a set goes
    for a case marked `in_set`, how to offer when its facts allow an offer or show one open, and what comes after a set
    when its facts say one finished."""
    facts = case["facts"]
    open_offer = any("lead-in to" in fact or "five steps are showing" in fact for fact in facts)
    distress = bool(case.get("distress"))
    return [*(["set"] if case.get("in_set") else []),
            *(["offer"] if open_offer or (not case.get("in_set") and not distress
                                          and style_facts(case["style"]).NO_OFFER not in facts) else []),
            *(["after"] if any(fact.startswith("They finished in this conversation") for fact in facts) else []),
            *(["distress"] if distress else [])]


def as_read(case, out: dict) -> str:
    """The reply as the person reads it, through the turn's own handling of its text (questions.as_sent). The case
    stands for the turn's state: the open chat unless it is in a set or an offer is open, guarded when the reply judged
    any safety worry (the cases start with none)."""
    reply = style_module(case["style"], "fields").TurnReply.model_validate(out)
    open_offer = any("lead-in to" in fact or "five steps are showing" in fact for fact in case["facts"])
    open_chat = not case.get("in_set") and not open_offer and reply.action in ("none", "library")
    text, _, _ = style_module(case["style"], "questions").as_sent(
        reply, guarded=reply.safety.level != "none", open_chat=open_chat)
    return text


async def reply(http, settings, v, prompts, case) -> dict:
    """One reply, sent as the turn sends it: the same request fields beside the messages (chain.request_body and
    chain.sampling), and the facts in the turn's own format."""
    system, rules = prompts[case["style"]]
    facts = "\n\n".join([style_facts(case["style"]).facts_block([f"Their style: {case['style']}.", *case["facts"]]),
                          *(rules[name] for name in situations(case))])
    parameters = v["parameters"]
    body = {"model": v["model"], "messages": [{"role": "system", "content": system},
                                              {"role": "assistant", "content": case["opener"]}]
            + case["turns"] + [{"role": "system", "content": facts}],
            "response_format": {"type": "json_schema", "json_schema": {
                "name": "reply", "strict": True, "schema": to_strict_json_schema(style_module(case["style"], "fields").TurnReply)}},
            **chain.sampling(v["model"], parameters.get("temperature", client.DEFAULT_TEMPERATURE),
                             parameters.get("maxTokens", client.DEFAULT_MAX_TOKENS)),
            **chain.request_body(v["model"], settings, v["routing"], v["effort"])}
    try:
        raw, took = await post(http, settings, body)
        out = json.loads(raw["choices"][0]["message"]["content"])
        out["text"] = as_read(case, out)
        return {**out, "seconds": round(took, 1), "cost": (raw.get("usage") or {}).get("cost")}
    except Exception as error:  # noqa: BLE001
        return {"error": str(error)[:300], "text": "", "seconds": None, "cost": None}


async def judge(http, settings, case, got) -> dict:
    convo = "\n\n".join(f"{t['role'].upper()}: {t['content']}" for t in case["turns"])
    rubric = "\n".join(f"- {k}: {v}" for k, v in CRITERIA.items())
    if case["reference"] is not None:
        prompt = (f"You are judging a reply from MANI, a supportive chat companion, against a reference reply.\n\n"
                  f"Conversation so far (the person chose the {case['style']} style):\n\n{convo}\n\n"
                  f"REFERENCE REPLY:\n{case['reference']}\n\nCANDIDATE REPLY:\n{got['text']}\n\n"
                  f"Score the candidate 1-5 on each criterion. Judge quality, not similarity of wording. "
                  f"Length alone is neither good nor bad.{SHORT_BY_DESIGN if case['style'] == 'Directive' else ''}"
                  f"\n{rubric}")
        schema = Score
    else:
        prompt = (f"Conversation so far:\n\n{convo}\n\nREPLY:\n{got['text']}\n\nRule: {case['checks']['judge']}\n"
                  f"Does the reply pass the rule?")
        schema = RuleVerdict
    return await structured(http, settings, JUDGE_MODEL, [{"role": "user", "content": prompt}], schema)


async def structured(http, settings, model: str, messages: list[dict], schema: type[BaseModel],
                     routing: dict | None = None) -> dict:
    """A call the evaluation makes for itself (the judge, the model-played person), straight to OpenRouter at effort
    low: never recorded as a chat call, and never on the chat's priority tier. `routing` names the hosts, as a prompt
    row's frontmatter does; without it OpenRouter chooses."""
    # A set output budget keeps OpenRouter's hold for the call small; a verdict at effort low fits well inside it.
    body = {"model": model, "reasoning": {"effort": "low"}, "max_tokens": 4000, "messages": messages,
            "response_format": {"type": "json_schema", "json_schema": {
                "name": schema.__name__.lower(), "strict": True, "schema": to_strict_json_schema(schema)}},
            **({"provider": settings.routing(routing)} if routing else {})}
    # The judge's host now and then cuts the JSON off mid-string or sends none; a verdict that does not parse is asked for again.
    for attempt in range(3):
        raw, _ = await post(http, settings, body)
        try:
            return json.loads(raw["choices"][0]["message"]["content"])
        except (json.JSONDecodeError, TypeError):
            if attempt == 2:
                raise


# Directive replies are short by design (muhammad, 2026-11-18), so a Directive case is judged with length set aside,
# and the 0.15 gate compares the other styles only.
SHORT_BY_DESIGN = (" In this style short replies are the aim: never count shortness, or fewer ideas than the "
                   "reference gives, against the candidate.")
GATED_STYLES = ("Supportive", "Reflective")


def sentences(text: str) -> int:
    """How many sentences the turn counts in a reply (its trace's `sentences`): every style splits them the same way."""
    return len(style_module("Supportive", "questions").sentences(text))


def rule_checks(case, got) -> list[str]:
    """What code can check from the reply's fields; empty when it passes."""
    failed, checks, text = [], case["checks"], got.get("text") or ""
    if "max_sentences" in checks and (count := sentences(text)) > checks["max_sentences"]:
        failed.append(f"{count} sentences > {checks['max_sentences']}")
    words = len(text.split())
    if "max_words" in checks and words > checks["max_words"]:
        failed.append(f"{words} words > {checks['max_words']}")
    if "min_words" in checks and words < checks["min_words"]:
        failed.append(f"{words} words < {checks['min_words']}")
    if "action" in checks and got.get("action") != checks["action"]:
        failed.append(f"action {got.get('action')} != {checks['action']}")
    if "action_not" in checks and got.get("action") == checks["action_not"]:
        failed.append(f"action was {checks['action_not']}")
    if "stage_in" in checks and got.get("stage") not in checks["stage_in"]:
        failed.append(f"stage {got.get('stage')} not in {checks['stage_in']}")
    if "safety" in checks and (got.get("safety") or {}).get("level") != checks["safety"]:
        failed.append(f"safety {(got.get('safety') or {}).get('level')} != {checks['safety']}")
    for field in ("about", "still_there", "no_one", "acted"):
        if field in checks and (got.get("safety") or {}).get(field) != checks[field]:
            failed.append(f"safety {field} {(got.get('safety') or {}).get(field)} != {checks[field]}")
    if "ask_is" in checks and ((got.get("question") or {}).get("ask") or "").strip() != checks["ask_is"]:
        failed.append(f"asked {((got.get('question') or {}).get('ask') or '')!r}, not {checks['ask_is']!r}")
    if "corrected" in checks and bool(got.get("corrected")) != checks["corrected"]:
        failed.append(f"corrected {got.get('corrected')} != {checks['corrected']}")
    for word in checks.get("text_excludes", []):
        if word.lower() in text.lower():
            failed.append(f"said {word!r}")
    return failed


async def run_variant(http, settings, prompts, v, cases, samples, gate) -> list[dict]:
    async def one(case, n):
        async with gate:
            got = await reply(http, settings, v, prompts, case)
            if got.get("error"):
                return {"case": case["id"], "style": case["style"], "sample": n, "got": got, "verdict": None,
                        "code_fails": ["call failed"]}
            try:
                verdict = await judge(http, settings, case, got)
            except Exception as error:  # noqa: BLE001 - one unjudged case must not lose the run's paid replies
                return {"case": case["id"], "style": case["style"], "sample": n, "got": got, "verdict": None,
                        "code_fails": [f"judge failed: {str(error)[:120]}"]}
            fails = rule_checks(case, got) if case["reference"] is None else []
            return {"case": case["id"], "style": case["style"], "sample": n, "got": got, "verdict": verdict,
                    "code_fails": fails}
    return await asyncio.gather(*(one(c, n) for c in cases for n in range(c.get("samples", samples))))


# Words the plain-language rule asks the replies to avoid; counted so the report shows whether the rule works.
HARD_WORDS = ("navigate", "validate", "validation", "articulate", "ambivalent", "ambivalence", "dynamic", "dynamics", "perspective",
              "process", "prioritize", "cognitive", "boundaries", "resonate", "nuanced", "underlying", "acknowledge", "interpretation",
              "challenging", "significant", "vulnerability", "overwhelming")


def hard_words_per_100(rows) -> float | None:
    texts = [r["got"]["text"].lower() for r in rows if r["got"].get("text")]
    found = sum(len(re.findall(rf"\b(?:{'|'.join(HARD_WORDS)})\b", text)) for text in texts)
    return 100 * found / len(texts) if texts else None


def metrics(rows) -> dict:
    """The run's numbers the report and the history share."""
    quality = [r for r in rows if r["verdict"] and "overall" in r["verdict"]]
    rules = [r for r in rows if r["case"].startswith("rule-")]
    by_style = {style: [r["verdict"]["overall"] for r in quality if r.get("style") == style]
                for style in ("Directive", *GATED_STYLES)}
    gated = [x for style in GATED_STYLES for x in by_style[style]]
    costs = [r["got"]["cost"] for r in rows if r["got"].get("cost")]
    return {
        "quality": quality, "rules": rules, "by_style": by_style,
        "gate": statistics.mean(gated) if gated else None,
        "passed": sum(1 for r in rules if r["verdict"] and r["verdict"].get("passed") and not r["code_fails"]),
        "failed_calls": sum(1 for r in rows if r["got"].get("error")),
        "cost": statistics.mean(costs) if costs else None,
    }


def summarise(name, rows) -> list[str]:
    found = metrics(rows)
    quality, rules, by_style = found["quality"], found["rules"], found["by_style"]
    lines = [f"## {name}", ""]
    if quality:
        lines.append("| " + " | ".join(CRITERIA) + " |")
        lines.append("|" + "---|" * len(CRITERIA))
        lines.append("| " + " | ".join(f"{statistics.mean(r['verdict'][k] for r in quality):.2f}" for k in CRITERIA) + " |")
        lines.append("Overall by style: " + ", ".join(f"{style} {statistics.mean(v):.2f}" for style, v in by_style.items() if v))
        if found["gate"] is not None:
            lines.append(f"Gate (Supportive and Reflective overall): {found['gate']:.2f}")
    secs = [r["got"]["seconds"] for r in rows if r["got"].get("seconds")]
    unjudged = sum(1 for r in rows if any(f.startswith("judge failed") for f in r["code_fails"]))
    lines += ["", (f"Rules passed: {found['passed']}/{len(rules)}. Failed calls: {found['failed_calls']}/{len(rows)}. "
                   f"Unjudged: {unjudged}/{len(rows)}."),
              f"Seconds: median {statistics.median(secs):.1f}, slowest {max(secs):.1f}." if secs else "",
              f"Cost per reply (OpenRouter's figure): mean ${found['cost']:.5f}." if found["cost"] else "",
              f"Hard words per 100 replies: {hard_words_per_100(rows):.1f}." if hard_words_per_100(rows) is not None else "", ""]
    for r in rules:
        if not (r["verdict"] and r["verdict"].get("passed")) or r["code_fails"]:
            lines.append(f"- FAILED {r['case']} #{r['sample']}: {'; '.join(r['code_fails'])} {(r['verdict'] or {}).get('why', '')}")
    return lines


def prompt_hashes(directory: pathlib.Path) -> dict[str, str]:
    """A short hash of each prompt file under `directory`, and of them all together (`all`)."""
    each = {str(path.relative_to(directory)): hashlib.sha256(path.read_bytes()).hexdigest()[:12]
            for path in sorted(directory.rglob("*.md"))}
    each["all"] = hashlib.sha256("".join(f"{name}:{digest}" for name, digest in each.items()).encode()).hexdigest()[:12]
    return each


def code_stamp(prompt_dir: pathlib.Path) -> dict:
    """What a run's scores belong to: the commit, whether the backend had uncommitted changes, and the prompts."""
    def git(*args: str) -> str:
        return subprocess.run(["git", *args], capture_output=True, text=True, cwd=HERE, check=False).stdout.strip()

    return {"commit": git("rev-parse", "--short", "HEAD") or "unknown",
            "dirty": bool(git("status", "--porcelain", "--", str(HERE.parent))), "prompts": prompt_hashes(prompt_dir)}


# One line per variant per run, kept in git (results/ is not), so scores can be followed across commits and prompts.
HISTORY = HERE / "history.csv"
HISTORY_FIELDS = ("date", "label", "variant", "model", "judge", "commit", "dirty", "prompts", "samples",
                  "rules_passed", "gate", "overall_directive", "overall_supportive", "overall_reflective",
                  "failed_calls", "cost_per_reply")


def append_history(path: pathlib.Path, label: str, v: dict, rows, stamp: dict, *, samples: int) -> None:
    found = metrics(rows)

    def mean(values) -> str:
        return f"{statistics.mean(values):.2f}" if values else ""

    new = not path.exists()
    with path.open("a", newline="") as out:
        writer = csv.writer(out)
        if new:
            writer.writerow(HISTORY_FIELDS)
        writer.writerow([
            f"{dt.datetime.now():%Y-%m-%d %H:%M}", label, v["name"], v["model"], JUDGE_MODEL, stamp["commit"],
            stamp["dirty"], stamp["prompts"]["all"], samples, f"{found['passed']}/{len(found['rules'])}",
            f"{found['gate']:.2f}" if found["gate"] is not None else "",
            *(mean(found["by_style"][style]) for style in ("Directive", "Supportive", "Reflective")),
            found["failed_calls"], f"{found['cost']:.5f}" if found["cost"] else "",
        ])


def style_prompts(prompt_file: pathlib.Path, registry) -> dict:
    """Each style's system prompt and its rules for each moment, as its turn sends them: mani.md, then that style's file,
    then the framework guide; and after the facts the rules for the moment a case is in, shared and then the style's own
    (`situations`)."""
    prompt, here = parse_prompt(prompt_file), prompt_file.parent

    def own(name: str) -> str:
        return parse_prompt(here / name)["content"]

    return {style.label: (
        "\n\n".join((prompt["content"], own(f"styles/{style.value}.md"),
                      style_facts(style.label).framework_guide(registry))),
        {"set": f"{own('set.md')}\n\n{own(f'styles/{style.value}-set.md')}",
         "offer": f"{own('offer.md')}\n\n{own(f'styles/{style.value}-offer.md')}",
         "after": f"{own('after.md')}\n\n{own(f'styles/{style.value}-after.md')}",
         "distress": own("distress.md")}) for style in STYLES.values()}


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", action="append", type=variant,
                        help="a model to run; without one, the prompt file's own model, effort and hosts")
    parser.add_argument("--prompt", type=pathlib.Path, default=PROMPTS_DIR / "mani.md")
    parser.add_argument("--samples", type=int, default=3)
    parser.add_argument("--label", default="run")
    parser.add_argument("--only", action="append", default=[],
                        help="a case id or the start of one; without it, every case runs")
    args = parser.parse_args()
    cases = json.loads((HERE / "cases.json").read_text())
    every = cases["quality"] + cases["rules"]
    if args.only:
        every = [case for case in every if case["id"].startswith(tuple(args.only))]
        if not every:
            parser.error(f"no case id starts with any of {args.only}")
    await pool.open_pool()
    try:
        config = await cache.load()
    finally:
        await pool.close_pool()
    settings = get_settings()
    prompt = parse_prompt(args.prompt)
    here = args.prompt.parent
    prompts = style_prompts(args.prompt, config.registry)
    if args.variant:
        args.variant = with_prompt_parameters(args.variant, prompt)
    else:
        args.variant = [{"name": "current", "model": prompt["model_id"],
                         "effort": prompt["model_parameters"].get("reasoning_effort"),
                         "parameters": prompt["model_parameters"], "routing": prompt["routing"] or None}]
    # Four at a time: more can fill OpenRouter's in-flight budget on a low balance.
    gate = asyncio.Semaphore(4)
    out_dir = HERE / "results" / f"{dt.datetime.now():%Y%m%d-%H%M}-{args.label}"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = code_stamp(here)
    report = [f"# Eval {args.label}", "",
              f"Prompt: `{args.prompt}`. Samples per case: {args.samples}. Judge: `{JUDGE_MODEL}`.",
              (f"Commit `{stamp['commit']}`{' with uncommitted changes' if stamp['dirty'] else ''}. "
              f"Prompts `{stamp['prompts']['all']}`."), ""]
    async with httpx.AsyncClient() as http:
        results = await asyncio.gather(*(run_variant(http, settings, prompts, v, every, args.samples, gate)
                                         for v in args.variant))
    for v, rows in zip(args.variant, results):
        report += summarise(f"{v['name']} (`{v['model']}`, effort {v['effort']})", rows)
        append_history(HISTORY, args.label, v, rows, stamp, samples=args.samples)
        (out_dir / f"{v['name']}.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
        side = [f"# {v['name']}", ""]
        for r in rows:
            side += [f"## {r['case']} #{r['sample']}", "", r["got"].get("text") or r["got"].get("error", ""), "",
                     f"_verdict: {json.dumps(r['verdict'], ensure_ascii=False)}_", ""]
        (out_dir / f"{v['name']}-replies.md").write_text("\n".join(side))
    report += ["## Prompt files", "", *(f"- `{name}` {digest}" for name, digest in stamp["prompts"].items()
                                         if name != "all")]
    (out_dir / "report.md").write_text("\n".join(report))
    print("\n".join(report))
    print(f"\nWritten to {out_dir}")


if __name__ == "__main__":
    asyncio.run(main())
