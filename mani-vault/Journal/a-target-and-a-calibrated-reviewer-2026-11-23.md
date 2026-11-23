---
type: journal
date: 2026-11-23
tags: [journal, review, prompt, model, target]
summary: "Six rounds sat at 6.5 because there was no written target and the reviewers scored 2 to 3 points above muhammad; with his example conversations as the target, an example-led prompt took DeepSeek to 6.8 blind and Claude to 7.6."
failed:
  - "Tried judging rounds with reviewers checked against nothing; failed because they scored 2 to 3 points above muhammad (Pibi: 6 against his 3.6), so six rounds looked like 6.5 and could not tell what helped"
  - "Tried improving each round from the last round's list of failures; failed because with no picture of a 9 the average never moved (rounds 1 to 4, stage 1, stage 2, four models: 6.1 to 6.7)"
  - "Tried a per-reply recipe (notice one thing, add one meaning, one question) and brakes after pain; failed because Pibi stayed 12 turns of 16 and never reached a step (progression 2)"
  - "Tried filling in the stages the chat already answered at the start of a set; failed because steps 1 to 3 arrive in one message with MANI stating the thought, which muhammad's target forbids"
---

2026-11-23

# A target and a calibrated reviewer

What we were missing: a written picture of a 9, and a reviewer who scores like muhammad. He gave both on 2026-11-22:
36 example conversations (`docs/reviews/target-conversations/`) and his scores for a live stage 2 chat. A reviewer
given his targets and the rubric scored that chat 3.4 blind against his 3.6. That is the check every reviewer passes
before a round counts.

The trial (`docs/reviews/2026-11-23-example-led-trial.md`): a prompt built on the path and five moments, taught by
examples, scored 6.8 on DeepSeek and 7.6 on Claude Sonnet, blind. Pibi alone went 3.4 to 5.8 on the same model. So the
prompt was most of it; the model is the rest.

What neither model fixed is the design: the set's stage labels read like a form in 8 of 8 runs, the start of the set
fills in stages for them, replies keep one shape, and feelings get one line inside the set.

The 2026-10-29 lesson held again: the model copies examples more than it follows rules
([[a-session-not-a-set-of-rules-2026-10-29]]). Related: [[the-planner-declares-little-2026-11-22]].
