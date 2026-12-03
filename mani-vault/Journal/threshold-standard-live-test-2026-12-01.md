---
date: 2026-12-01
summary: "First live run of the threshold-standard rebuild: fixed texts and the overdose probe held, scripted chats scored 1.5–3.7, natural Directive topics 3.9; safety pause interplay, offer timing and the frustration question cut are the main gaps."
failed:
  - "Tried gating the plan question on ending_life alone; failed because worry.step's older rule paused the disclosure as the answer to an unanswered safety question in Reflective and Supportive, so no 988 and no plan question went out"
  - "Tried letting the model's three understand signals time the offer; failed because they fired at turn 3–5 before cost or want was asked in most chats, and ten turns late in one"
---
> Superseded 2026-12-02 (the safety pause interplay it found: the rules that caused it are gone) — see [[safety-cut-to-her-appendix-2026-12-02]]

2026-12-01

# Live test of the threshold standard

Run and ratings: `docs/reviews/2026-12-01-threshold-standard-live-test.md`. Related: [[lolly-threshold-standard-2026-12-01]].

Scripted chats (her exact lines, sent whatever MANI said) judge timing harshly; a person who answers what MANI asks
reached the conclusion in four of five topics. Read both before judging a change.

The safety path now has two rules that can both claim the disclosure message: the plan question (hers) and the
"answer to an open safety question pauses" rule (ours, older). Which one wins depends on one model read. That is a
design question for muhammad, not a patch.

The question cut after frustration (`questions.py`) contradicts her benchmark at the exact turn where the
conversation turns back to the real issue.
