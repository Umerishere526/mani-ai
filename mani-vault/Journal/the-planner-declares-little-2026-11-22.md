---
type: journal
date: 2026-11-22
tags: [journal, architecture, planner, writer, review, safety]
summary: "Stage 2 (plan, then write) did not beat round 4 or stage 1 blind; code's challenge guarantees rested on fields the planner rarely filled, and the brief lost the safety help line."
failed:
  - "Tried code-enforced challenge grounding and drop-after-two on the planner's declared fields; failed because the planner reported every challenge as 'opened' and made many through `adds`, so the counters never moved"
  - "Tried giving the writer safety direction only on the safety step or a held turn; failed because the turn that settles a worry is neither, and the help line was never said"
  - "Tried a writer prompt with zdr routing and no host list; failed because routing falls back to the OpenAI-only default, so every writer call came back 404"
---

> Superseded 2026-11-23 — see [[a-target-and-a-calibrated-reviewer-2026-11-23]] (stage 2's planner and writer are removed; its lessons stand).

2026-11-22

# The planner declares little

Stage 2 split each turn into a planner and a writer with code's guarantees between them
(`docs/superpowers/specs/2026-11-22-stage-2-plan-then-write-design.md`). Review:
`docs/reviews/2026-11-22-stage-2-review.md`.

## What happened

- Blind, stage 2 averaged 6.2 against round 4's 6.7 and 6.3 against stage 1's 6.7 (6.5 and 6.6 without the safety
  cap on conversation 7). It won conversations 4 and 8 against both, and lost the colleague conversation against both.
- Inside the set it did what it was built for: stages filled from the chat, almost none asked again, fewer early offers.
- Retelling did not move (43 replies flagged), invented details rose (15 against 12).
- $0.4638 for 136 turns, about $0.0034 a turn; planner median 6.2 s, writer 1.6 s.

## Lessons

- **A guarantee built on what the model declares is only as strong as the declaring.** The drop-after-two rule needs
  the planner to say a challenge went nowhere; it said `opened` 15 times out of 15. Challenges made through `adds`
  never entered the record. Evidence checked against the person's words held up because code can check text; whether
  a point landed is a judgment code can't check.
- **A writer only does what its brief points at.** The safety wording moved into the writer's prompt word for word,
  but the turn that settles a worry carried no line pointing at it, so the help line went unsaid. Moving a rule to the
  writer means every turn that needs it must say so in the brief.
- **Smoke-test a live turn before a paid round.** Every unit and integration test passed with the writer routed to
  hosts that don't serve the model; one real message found it.
- **The scripted writer hides the brief.** Tests that script the writer's text can't see what it was told; assert on
  the writer's messages.

## Related

- [[corrections-stick-when-code-keeps-them-2026-11-22]]: stage 1, which this builds on.
- [[a-therapist-reading-found-what-the-eval-missed-2026-11-19]]: why the test is a browser conversation read by Claude.
