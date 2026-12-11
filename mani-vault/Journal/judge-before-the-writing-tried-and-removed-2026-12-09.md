---
type: journal
date: 2026-12-09
tags: [journal, chat, judge, latency]
summary: "The judge call before each reply was measured, compared against two chats with it off, and removed: the ruling in phase.after_turn was what fixed the fault it was built after."
failed:
  - "Tried a judge call before the reply that decides an outright ask for help, the bar and not-a-fit (2026-12-08, behind JUDGE_ENABLED); removed 2026-12-09 because it added about 5 s to two turns in three, timed out on 7 of 93, and two chats with it off made the same decisions."
  - "Tried crediting the judge for the better chats of 2026-12-08 and 09; wrong because every chat on the branch ran with it on, and the ruling that not-a-fit settles nothing went into code for every turn on the same day."
---
2026-12-09

# The judge before the writing, tried and removed

The judge was built on 2026-12-08 (see [[practical-requests-wait-for-the-practical-phase-2026-12-08]]) after two
chats in one day where a judgment made while writing shut the framework out for good. On the same day muhammad's
ruling went into `phase.after_turn` for every turn: an answer to Mani's question is not an ask for help, and
not-a-fit settles nothing. Every chat after that ran with the judge on, so nothing could say which of the two had
fixed the fault.

## What the local logs showed (9 conversations)

- 93 typed turns asked the judge; 86 were answered and 7 timed out at the 8 s limit. Median 4.8 s, nine in ten
  under 6.6 s, slowest 7.8 s: the limit sat inside its normal range.
- A whole turn took a median 16.0 s with it; a chat call alone 10.8 s. About $0.001 a call.
- 58 of 86 verdicts changed nothing, 23 said the framework would not help now, 1 barred it, and 4 found an ask for
  help. All 4 were the same sentence, written by Claude for the automated runs.
- A timed-out judge left no row in `admin.llm_calls`; the trace showed it only as a judge time of about 8,000 ms with
  no verdict.

## The two chats with it off

- Supportive, the friend's dinner, to the words to say (`7652b1d3`): the answer to Mani's want question was taken
  as an answer, the offer came at the same point, and the outright ask at B ended the framework by the second
  writing. A typical turn took 9.0 s against 14.5 s; the one turn that wrote twice took 24.5 s against 14.0 s.
- Reflective, the company and the boss, the situation of the chat that went wrong (`488bec7e`): the want was said
  back with no advice, the framework was offered when "we will not have a company in 2027 and he does not care" was
  said, and it was not barred. On the offer turn the reply also set ready_for_steps and code refused the move.

muhammad took it out. The code is back to one read, one call, one write; the second writing for a reply that leaves
a stage for help stays.

## Lessons

- A switch that is on in every test run measures nothing. Run the off side before deciding what a change bought.
- Two fixes landed for one fault on the same day. When that happens, say at the time which one is being credited
  and how it would be told apart.
- Not covered by either run: a danger that should bar the framework, and an outright ask for help in understand
  before any offer.
- Other accounts use this local backend. A switch in `backend/.env`, a reseed or a reload reaches their chats too:
  check `admin.turn_traces` for turns that are not yours before and after.
