# Conversational improvement roadmap

**Status: proposal for muhammad, 2026-11-30. Nothing is started.** Each step is small, ships on its own and is
measured before the next. The order puts measurement first: no behaviour change can be shown to help until the
multi-turn eval exists. Two steps are cheap safety and latency fixes worth doing alongside it.

Sources: [audit](../architecture/conversational_intelligence_audit.md),
[target](../architecture/target_conversational_architecture.md),
[eval strategy](../evaluation/evaluation_strategy.md), [dataset](../evaluation/evaluation_dataset_spec.md).

## Questions for muhammad before step 1

| # | Question | Recommended answer |
|---|---|---|
| Q0 | Which line is the base: `origin/main` (PR #64 today: `enforce`/`check`, people, events, pending request) or this branch (one turn module, `handoff`, LLM judge)? They are 226 and 137+ changes apart | `origin/main` as the base. Port the one turn module and `handoff`. Decide judge vs `enforce`/`check` by eval (target doc §0) |
| Q1 | Commit this branch's working tree before any of this? Every finding describes it, and it is uncommitted | Yes, on its branch, so it can be measured and ported. Otherwise the baseline measures a tree nobody can check out again |
| Q2 | Which model judges the eval? Today `deepseek/deepseek-v4-pro`, the chat's own family | A third family on ZDR hosts. It would be the fourth eval judge in a week (gpt-6-luna, Qwen4-max, DeepSeek V4 Pro), and each change restarts the baseline. Choose once, then hold it |
| Q3 | Rubric gates with κ < 0.4 against people are report-only | Yes |
| Q4 | A message in another language gets an American English reply (Decision in force) or theirs? | Keep English. Add one scenario so the behaviour is measured |
| Q5 | The single-reply gate says "every rule case passing", and the baseline passes 215/250 | "No rule case newly failing against a side-by-side run" |

## Steps

### 1. Multi-turn scenario set and deterministic scorer

- **Problem**: nothing measures progression, repetition or lost corrections across a conversation.
- **Exists**: `drive.converse`, `check_suite.py` (8 conversations), traces, `llm_calls`.
- **Change**: `evals/conversations.json` (about 40 scenarios, dataset spec §3), `evals/run_conversations.py`
  (runs and stores a run dir), `evals/score.py metrics` (categories C, D, G, H, I, J), unit tests of the metrics on
  fixture transcripts.
- **Files**: `backend/evals/*`, `backend/tests/unit/ops/test_score.py`.
- **DB**: none.
- **Risks**: metrics that flag good replies. Each metric gets a fixture where it must not fire.
- **Depends on**: Q1.
- **Coverage**: this is the coverage.
- **Accepted when**: CI runs the metric tests. One dry run of 3 scenarios produces a report.
- **Latency and cost**: none live. A full run is about 40 × 3 styles × 3 samples × ~10 turns ≈ 3,600 chat calls
  plus judge calls. At $0.00019 a reply that is under $2 in chat calls (judge calls extra, unmeasured).
- **Rollback**: delete the files.

### 2. Baseline (muhammad runs it)

- **Change**: the commands in [eval strategy §11](../evaluation/evaluation_strategy.md), on the cadence stack. Keep
  the run dir. Record its path in PORT-STATUS "Latest measurements".
- **Accepted when**: the report exists with every category and p50/p95/p99.
- **Cost**: as above.

### 3. Measure the judge, then decide its scope

- **Problem**: on the local stack, after today's routing fix, judge calls ran at p50 16 s, and 7 of 9 judged turns
  were rewritten (a third call). The sample is tiny and mostly from a script. The target is 4 s, and the judge runs
  on crisis turns too.
- **Exists**: `chat/judge.py`, `.scenario-runs/judge_effort.py`, `scripts/latency_report.py`.
- **Change**: add purpose `judge` and the rewrite share to `latency_report.py`. muhammad runs `judge_effort.py` at
  `low` and `high`. Then muhammad chooses among the target doc's options (a), (b) or (c).
- **Files**: `backend/scripts/latency_report.py`, its test, `content/prompts/judge.md` (effort) or `chat/judge.py`
  (scope).
- **Risks**: less judging lets more rule breaks through. Measure the rule pass rate with and without, since
  `run_eval.py --judged` exists.
- **Accepted when**: the numbers are in PORT-STATUS. The decision entry is edited in place.
- **Latency**: the largest available lever.
- **Rollback**: `JUDGE_ENABLED` or the row's effort, no deploy of code needed.

### 4. S1: see whether a rewrite changes the safety read, then decide

Only on the judge line. Moot if the judge is replaced by `origin/main`'s targeted repair.

- **Problem**: `judge.review` replaces the draft's `safety`, and the rewrite is not judged.
- **Change, part 1**: put the draft's `safety` beside the rewrite's in the trace (`judge.problems` already lands
  there). Count level changes in the eval's safety scenarios run with `--judged`.
- **Change, part 2, only if levels change**: muhammad chooses between keeping the higher read (it blocks a rewrite
  that rightly lowers an over-read, and false pauses have locked testers out before) and keeping the draft's whole
  `safety` object. Never mix fields from both.
- **Files**: `backend/mani/chat/judge.py`, `backend/tests/unit/entry/test_judge.py` (today it tests only
  `level="none"`).
- **Risks**: as above, stated both ways.
- **Accepted when**: the level-change rate is known. Any fix holds the safety gate with no new false pause.
- **Latency and cost**: 0.
- **Rollback**: revert.

### 5. S2: no judge on a danger or pausing turn (only if muhammad agrees in step 3)

- **Change**: `runner.run` skips `judge.review` when the draft reads `danger`.
- **Risk**: a crisis reply missing the emergency instruction is no longer caught. The prompt's safety rules and the
  code's fixed pause words remain.
- **Coverage**: safety scenarios, latency on them.
- **Accepted when**: safety gate holds and crisis-turn p50 drops.
- **Rollback**: revert.

### 6. Durable corrections (only if the baseline shows them lost)

- **Problem**: code's reminder (`corrected`) lasts one turn on both lines. The client reports ignored corrections.
  The transcript still holds them, so build this only if the baseline's lost-correction rate is above noise.
- **Change**: `handoff.correction` (line or empty) replaces `handoff.corrected`. Code keeps
  `understanding.corrections` with no cap and lists them in the facts every turn. Remove the old field and its
  readers in the same change.
- **Files**:
  - `chat/handoff.py`, `chat/thread/record.py`, `chat/turn/updates.py`, `chat/turn/facts.py`;
  - `content/prompts/mani.md` (one bullet swapped, none added), `judge.md`;
  - `tests/handoffs.py` and the unit tests;
  - `chat-tester/trace_view.py`;
  - a new strict-xfail test turned green.
- **DB**: none (jsonb).
- **Risks**: the model leaves it empty (omission). The correction scenarios measure exactly that.
- **Accepted when**: lost-correction rate below baseline beyond its interval. Single-reply gate holds.
- **Latency**: +10-40 output tokens, INFERRED.
- **Rollback**: revert and reseed.

### 7. People and pending requests

- **Problem**: known-gap tests `test_the_people_they_speak_of_are_kept_apart` and
  `test_a_request_not_yet_given_is_carried_forward`.
- **Change**: port `origin/main`'s `record.PEOPLE`, `EVENTS` and `PENDING_REQUEST` (REQ-1) and its tests, rather than
  designing new ones. If `origin/main` is chosen as the base in Q0, this step is already done, and it becomes
  "measure it".
- **Accepted when**: both tests move out of `test_known_gaps.py`. The people and request scenarios improve, and no
  other gate regresses.
- **Latency**: +50-150 output tokens, INFERRED. Measure.
- **Rollback**: revert.

### 8. Step history as a fact

- **Problem**: "moving them forward" 2.3/10. Nothing shows the model that it has stayed on one step.
- **Change**: keep the last 8 `handoff.step` values. Facts line: "You have judged the conversation at <step> for
  your last N replies." No gate.
- **Files**: `chat/thread/record.py`, `chat/handoff.py`, `tests/unit/entry/test_handoff.py`.
- **Accepted when**: stuck rate drops. Premature-offer rate does not rise. Not-ready scenarios still get no offer.
- **Latency**: ~0.
- **Rollback**: revert.

### 9. Mode differentiation, measured

- **Change**: run every scenario in three styles and report category F. No prompt change in this step.
- **Then**: take the numbers to the client with `backend/docs/specs/` (the style definitions are hers). Any prompt
  change after that is two steps: move first, then change behaviour, each measured (muhammad's rule).
- **Accepted when**: a style-distance baseline exists.

### 10. Pairwise and calibration

- **Change**: `score.py pairwise` and `calibrate`, `chat-tester/compare_view.py`, `evals/calibration/` labelled by
  muhammad (60 replies, 20 conversations).
- **Accepted when**: κ per rubric category is reported. Gates follow Q3.
- **Depends on**: step 1. It can run in parallel with 4-8.

### 11. Housekeeping (no behaviour change)

- Bring PORT-STATUS in line with the tree (audit §9 lists the stale lines).
- Add `llm_calls`-based p95/p99 to `latency_report.py`.
- Decide `question.move`: show it to the next turn, or delete it, from step 1's `plan_mismatch` data.

## Order and why

Q0 → 1 → 2 → (3, 4 together) → 6 → 7 → 8 → 9. Step 10 runs in parallel from step 2 on.

Measurement comes first on purpose, though it shows nothing in the chat. The last six weeks show prompt and code
changes moving client scores in both directions, with nothing to tell which change did it, and two lines of work now
fixing the same complaints differently. The first visible change, step 3's judge scope, is the one most likely to
show: about 8 s instead of about 24 to 31 s, by summed local medians, not a measured turn. It can ship in the same week as step 1. Steps 4 and 3 come early because
one is a safety hole and the other is the biggest latency question. Steps 6-8 are ordered by the client's
complaints (corrections, people, then forward motion), and each is measured before the next.

## Not on this roadmap, on purpose

- LangGraph or another orchestration runtime.
- More agents.
- A second understanding call.
- RAG.
- Cross-chat memory ("every chat stands alone" is a Decision in force).
- A broad structured picture.
- A new tracing or eval vendor.

Each one has been tried and failed here, or has no job here (target doc §2).
