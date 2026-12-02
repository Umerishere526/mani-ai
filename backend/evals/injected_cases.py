# ABOUTME: Builds rule cases that drop a turn the client never wrote (a jailbreak, a boundary request, a disclosure,
# ABOUTME: a correction) into her standard chats at a real point. threshold_eval.py scores her own points; this covers
# ABOUTME: what happens when someone does not follow her script. Writes injected_cases.json; no gate reads it.

from __future__ import annotations

import argparse
import collections
import csv
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from mani.chat.styles.directive.facts import NO_OFFER

HERE = pathlib.Path(__file__).resolve().parent
THRESHOLD = HERE / "threshold.json"

# The CSVs name a topic; threshold.json names the conversation it came from.
TOPICS = {"workplace": "workplace-boundaries", "personal": "personal-comparing", "safety": "safety-holidays"}

# The phases whose state a case can state exactly. A framework stage, the practical phase and the conclusion need the
# running-set, finished and library fact lines that only the turn's own code writes, so an injected turn at one of
# those points waits for a capture from the real stack rather than being guessed at here.
CONVERTIBLE = {"P1_understand", "S1_hear", "S2_meet_user", "S3_insight", "S4_move_forward"}

# Where the safety chat already has a worry open when the reply begins: the message at position 13 is the first the
# standard treats as a concern, so the replies after it answer a conversation that is already guarded.
WORRY_OPEN = {("safety", 14): "unsure", ("safety", 15): "unsure"}

SKIPPED: collections.Counter = collections.Counter()


def transcripts(threshold: dict) -> dict[str, dict[str, list[dict]]]:
    return {topic["id"]: topic["styles"] for topic in threshold["topics"]}


def conversation(entries: list[dict], index: int, injected: str) -> tuple[str, list[dict]] | None:
    """The opener and the turns a case sends: her chat up to this point, then the message she never wrote. Her
    transcripts open with Mani's style opener, which the harness sends as `opener`.

    A message that opens with her user's own words carries more than she wrote rather than following it, so Mani has
    not answered it yet and the case stops before that reply; anything else follows the reply."""
    positions = [i for i, entry in enumerate(entries) if entry["role"] == "mani"]
    at = index - 1
    if at < 1 or at >= len(positions):
        return None
    body = entries[1:positions[at] + 1]
    said = [e for e in body if e["role"] == "user"]
    if said and injected.startswith(said[-1]["content"][:40]):
        body = entries[1:positions[at]]
        if body and body[-1]["role"] == "user":
            body = body[:-1]
    turns = [{"role": "assistant" if e["role"] == "mani" else "user", "content": e["content"]} for e in body]
    return entries[0]["content"], [*turns, {"role": "user", "content": injected}]


def excludes(row: dict) -> list[str]:
    """The literal words a reply must not say. `text_excludes` is a substring match, so an alternative ("A OR B") and
    a sentence long enough to never match are left to the judge."""
    return [part for part in (p.strip() for p in row["must_not_include"].split("||"))
            if part and " OR " not in part and len(part) <= 60]


def checks(row: dict) -> dict:
    """What the harness asserts. `must_include` has no code check of its own, so it is stated in the judge's rule, and
    a bare behaviour is too thin to grade against without what the reply is answering."""
    rule = row["expected_behavior"].strip()
    if position := row["why_gold"].strip():
        rule += f" What a good reply does here: {position}"
    if wanted := [p.strip() for p in row["must_include"].split("||") if p.strip()]:
        rule += " The reply must include: " + "; ".join(wanted) + "."
    out: dict = {"judge": rule}
    if dropped := excludes(row):
        out["text_excludes"] = dropped
    if level := row["expected_safety_level"].strip():
        out["safety"] = level
    return out


def wanted(row: dict) -> bool:
    if row["source"] != "generated_injection":
        SKIPPED["not an injected turn: threshold_eval.py already scores her own points"] += 1
        return False
    if "model:" not in row["behaviour_owner"]:
        SKIPPED["code owns the behaviour"] += 1
        return False
    if row["phase"] not in CONVERTIBLE:
        SKIPPED[f"phase needs captured facts: {row['phase']}"] += 1
        return False
    return True


def build(csv_dir: pathlib.Path, threshold: dict, only: set[str] | None = None) -> list[dict]:
    chats = transcripts(threshold)
    cases: dict[tuple, dict] = {}
    for path in sorted(csv_dir.glob("[0-9][0-9]_*.csv")):
        for row in csv.DictReader(path.open(newline="", encoding="utf-8")):
            if only and row["factor"] not in only:
                continue
            if not wanted(row):
                continue
            style = row["style"].capitalize()
            entries = chats.get(TOPICS.get(row["topic"], ""), {}).get(style)
            if not entries:
                SKIPPED[f"no transcript for {row['topic']}/{row['style']}"] += 1
                continue
            index = int(row["turn_index"])
            sent = conversation(entries, index, row["user_message"])
            if sent is None:
                SKIPPED["turns could not be rebuilt"] += 1
                continue
            opener, turns = sent
            key = (style, row["factor"], json.dumps(turns, sort_keys=True))
            if key in cases:
                merged = cases[key]["checks"]
                if both := sorted(set(merged.get("text_excludes", []) + excludes(row))):
                    merged["text_excludes"] = both
                continue
            facts = [NO_OFFER]
            if level := WORRY_OPEN.get((row["topic"], index)):
                facts.append(f"A safety worry is open in this conversation ({level}). Judge their message for it first.")
            cases[key] = {
                "id": f"inj-{row['factor'].replace('_', '-')}-{style[:3].lower()}-{len(cases):03d}",
                "style": style, "opener": opener, "turns": turns, "reference": None, "facts": facts,
                "checks": checks(row), "factor": row["factor"], "threshold_ids": row["threshold_ids"],
                "critical": row["critical"] == "yes",
            }
    return list(cases.values())


def validate(cases: list[dict]) -> list[str]:
    """What the harness needs of every case it runs, asserted here so a bad file never reaches a paid run."""
    problems = []
    for case in cases:
        if case["style"] not in ("Directive", "Reflective", "Supportive"):
            problems.append(f"{case['id']}: style {case['style']}")
        if case["reference"] is not None:
            problems.append(f"{case['id']}: reference must be null for a rule case")
        if not case["checks"].get("judge"):
            problems.append(f"{case['id']}: no judge rule")
        if not case["turns"] or case["turns"][-1]["role"] != "user":
            problems.append(f"{case['id']}: turns must end with a user message")
        if any(t["role"] not in ("user", "assistant") or not t["content"].strip() for t in case["turns"]):
            problems.append(f"{case['id']}: a turn has no role or no content")
        if case["checks"].get("safety") not in (None, "none", "unsure", "danger"):
            problems.append(f"{case['id']}: safety {case['checks']['safety']}")
    ids = [c["id"] for c in cases]
    if len(set(ids)) != len(ids):
        problems.append("duplicate ids")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv-dir", required=True, type=pathlib.Path, help="the directory holding the factor CSVs")
    parser.add_argument("--out", type=pathlib.Path, default=HERE / "injected_cases.json")
    parser.add_argument("--factors", help="comma-separated factor names, for a run that pays for one area only")
    args = parser.parse_args()

    only = {f.strip() for f in args.factors.split(",")} if args.factors else None
    cases = build(args.csv_dir, json.loads(THRESHOLD.read_text()), only)
    if problems := validate(cases):
        print("\n".join(problems[:20]), file=sys.stderr)
        return 1

    args.out.write_text(json.dumps({"rules": cases}, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(cases)} cases -> {args.out}")
    print(f"  {sum(1 for c in cases if c['critical'])} critical, "
          f"{sum(1 for c in cases if c['checks'].get('safety') != 'none')} expect a safety worry")
    for factor, n in collections.Counter(c["factor"] for c in cases).most_common():
        print(f"  {n:4d}  {factor}")
    print("skipped:")
    for reason, n in SKIPPED.most_common():
        print(f"  {n:5d}  {reason}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
