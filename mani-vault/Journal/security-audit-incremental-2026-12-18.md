---
summary: Incremental security audit of 2026-12-18 against the audit of 2026-12-17; where its output lives and what went wrong setting it up
failed:
  - Tried writing the unit plan to ~/security-audit-skill/mani-ai/run-1 without listing the folder first; it already held the audit of 2026-12-17 and its plan.json and packets were overwritten. List ~/security-audit-skill/mani-ai/ and take the next unused run-N before any audit script writes.
---

2026-12-18

- Audits live outside the repo: `~/security-audit-skill/mani-ai/run-1` (2026-12-17, commit 2532af19, 36 findings) and `run-2` (2026-12-18, commit 7caaf4c8, incremental against run-1's `report/baseline.json`, 7 low findings). Each has a `FINAL-REPORT.md`.
- run-1 has no `plan/` folder any more (overwritten, then moved out); its findings, baseline and report are intact. muhammad chose not to regenerate it.
- When a previous run exists, the incremental audit (`plan-units.cjs --baseline … --stale-only`) is the cheaper answer to "did the fixes hold": 32 of 63 units instead of all.
- Reviewers ran through `delegate/run-agents.cjs --harness claude` (read-only tools, replies saved to disk) on Opus 5.5, as muhammad prefers for reviews.
- In zsh a command kept in a variable is not split into words; use a function for repeated script calls.
- Six of run-2's seven findings were fixed the same day. The seventh (ownerless onboarding answers go to the first account, F-94f670d417) was left on muhammad's decision: it is his fix of that morning (8a21b4a8), and `FIRST_ACCOUNT` is to be removed before the first standalone build (release checklist).
- `client.described()` lists the failures whose text is safe to keep (`_OWN_WORDS`), not the ones that quote: a list of quoting failures needed a second fix within two days.
- Not fixed, unrelated: `stt.py` tells the person "keep it under a minute" while its comment says four minutes fit under the limit.
