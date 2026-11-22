---
type: journal
date: 2026-11-22
tags: [journal, architecture, corrections, memory, review, research]
summary: "Rejected readings kept by code came back once in eight live conversations, but the overall experience tied round 4 (6.6 each); the one-call turn still retells, re-asks and lets a challenge go."
failed:
  - "Tried telling the model in the field description that a fair challenge they disagree with is not a rejected reading; failed because it stored one anyway (conversation 8), and that conversation's Dispute step then gave in"
  - "Tried a word-overlap check to count made-up links; failed as a measure because it cannot see a paraphrase, so its count is a rough signal only"
---

2026-11-22

# Corrections stick when code keeps them

muhammad suspended past decisions and requirements as constraints for this work (2026-11-22) and asked what the
research on emotional-support dialogue could do for MANI. Three readers went through the papers (HierINT EMNLP 2026,
ESCoT ACL 2024, IntentionESC ACL 2025 Findings, ESConv ACL 2021, Kang et al. ACL 2024, Svikhnushina et al. ACL 2022,
straQ* ACL 2025 Industry, MIBot/Kumar et al. JMIR Mental Health 2024, Wysa 2022, Rasa CALM, MultiAgentESC EMNLP 2025).
An independent architecture review then found the turn's design behind the failures. Design:
`docs/superpowers/specs/2026-11-22-plan-then-write-design.md`; review: `docs/reviews/2026-11-22-stage-1-review.md`.

## What the research said that held up

- Single-call models over-use one strategy (reassurance ~60% for GPT-4, reflection of feelings >70%); thinking harder
  in the same call deepened the bias; an outside planner or retrieved examples reduced it (Kang et al.).
- Replies often ignore their own hidden plan (IntentionESC).
- The pasted summary muhammad brought said LLMs over-ask questions; the papers say the opposite for declared strategy
  (GPT-4 chose Question 1.4% against 16.6% for humans). Read the papers, not summaries of them.
- Evidence is thin for our setup: small fine-tuned models, single-reply judges, same-lab baselines.

## What the design was doing

- The last turn's guesses (`feeling`, `underneath`) were handed back after the person's newest message as "Facts for
  this reply", so on the turn after a correction the last thing the model read was the reading they had rejected.
- Corrections lived only in `notes`, rewritten whole each turn; the `corrected` flag was read by nothing.

## Stage 1 and what it showed

- Code keeps rejected readings (`threads.understanding.rejected`), never drops one, reads them last; the old guesses are
  no longer handed back; a reply may link one earlier point.
- A corrected reading came back once in eight conversations. That part works.
- Blind against round 4: 6.6 each. Stage 1 won 1, 3, 4, 5 (where it reached the deeper thread), lost 2, 6, 8 (set
  offered early, stages re-asked, and in 8 the Dispute agreed the belief "holds up"). Both orders agreed every time.
- The model logs re-asks as rejected readings (about half the entries); harmless.
- Retelling and re-asking did not move, as expected: they belong to stage 2 (a planner that decides, a writer that only
  writes).

## Lessons

- **Memory the model rewrites is memory it can lose.** Anything that must hold for the whole conversation belongs in a
  list code appends to, like `declined` and `finished`.
- **Mark infrastructure failures before a blind comparison.** Five host timeouts showed a fixed reply in the
  transcripts; unmarked, a reviewer would have scored them as MANI.
- **Running eight conversations at once causes host timeouts** (5 of 163 calls). Earlier rounds saw fewer.

## Reliability: host timeouts (open)

Five of 163 chat calls failed with a host timeout, all while eight review conversations ran at once. Unknown yet:
whether one host or the silence cut caused them, and the rate under real traffic. A separate item from the fixed
reply's wording; recorded in PORT-STATUS, "Open engineering".

## Fixed the same day

- `crisis.TROUBLE_REPLY` and every other line of ours named 911 and 988, so UK people with no risk saw US numbers
  after a timeout. They now name the local emergency number and findahelpline.com; the client's pop-up (R99) is
  unchanged and goes to her.
- A rejected entry now carries `kind` (`misread` or `disagreed_with_point`) and code keeps only misreads, after the
  boss conversation's fair challenge was kept as a rejected reading.

## Found, not fixed

- Every model call logs a Pydantic `PydanticSerializationUnexpectedValue` warning on the `parsed` field; it predates
  this branch.

## Related

- [[a-therapist-reading-found-what-the-eval-missed-2026-11-19]]: why the test is a browser conversation read by Claude.
- [[mani-circled-one-subject-and-had-no-route-2026-11-19]]: the route this work builds on.
- [[loops-came-from-the-host-the-guard-and-memory-2026-11-18]]: the earlier lesson that one reply never shows a whole
  chat.
