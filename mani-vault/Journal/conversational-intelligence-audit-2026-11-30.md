---
type: journal
date: 2026-11-30
apps: [backend]
tags: [journal, audit, evaluation, judge, safety, memory]
summary: "A read-only audit of the one-call turn against a review brief: most asked-for capabilities exist or were removed for cause; origin/main and this branch now fix the same complaints two ways (code checks vs an LLM judge); the open gaps are correction salience, step history, the judge's latency and its rewrite replacing the safety read, and no multi-turn scoring."
---

2026-11-30. The review brief asked for a full audit, a target architecture, an evaluation strategy and a roadmap.
The docs are in `docs/architecture/`, `docs/evaluation/` and `docs/implementation/`. All of them are proposals. Nothing
in code, prompts or schema changed.

## What is worth remembering

- **Check `origin/main` before auditing a branch.** Local `main` was at 11-23. `origin/main` had PR #64 merged
  today, 226 commits past the merge base `e1ca877c`. It already keeps people, events and a pending request, and
  checks replies in code (`enforce.py`) with a targeted repair call (`check.py`), with no LLM judge. This branch and
  `origin/main` fix the same complaints two ways. Run `git fetch` and compare first.

- The brief's "structured state, question engine, stage manager" is mostly the 22-field state machine that was
  removed on 2026-11-17. Read [[failure-classes-from-later-branches-2026-10-21]] before proposing any of it again.
  The audit's spine is a table of every `TurnReply` field against the code that reads it.
- `question.move` is decided every turn and read by nothing but the trace and the judge.
- `handoff.corrected` lasts one turn. Corrections, people and pending requests otherwise live only in `notes`.
- `judge.review` swaps in the rewrite's whole reply, `safety` included, and nothing judges the rewrite. A rewrite
  that reads lower than its draft lowers the state. Proposed fix: keep the higher read.
- The judge also runs on danger turns, which the client asks to be fastest (R102, R128).
- The judge on the cadence stack (58442, read-only query, test chats 2026-11-25 to 30):
  - after the routing fix (11-30 17:00 UTC), 9 judge calls ran at p50 16 s, max 62 s. Of the 9 judged turns, 2
    passed and 7 were rewritten. These are most likely `judge_effort.py` runs, which raise the deadline to 170 s;
  - the 14 earlier `skipped: failed` turns came from the Qwen provider errors and the Kimi 404, not from the judge
    as configured now;
  - split by hour before quoting any judge rate: the table mixes configurations;
  - chat calls: p50 7.6 s, p95 15.2 s.

  `judge_effort.out` holds only stream timeouts, no summary.
- `p0-baseline` (2026-11-30) ran HEAD's prompts from `.scenario-runs/snap/`, not this branch's: gate 3.44, rules
  215/250, median 6.2 s, no judge. The `p0-baseline-judged` report is empty: the database ran different prompt text.
- The main local database (54342) refused the connection. Docker is unreadable from the sandbox, so local DB queries
  need the sandbox off.
- The eval judge (`deepseek-v4-pro`) is the chat model's family.
- PORT-STATUS lines stale against this tree are listed in the audit §9.

See [[prompt-pipeline-audit-2026-11-30]], [[eval-vs-main-model-2026-11-29]].
