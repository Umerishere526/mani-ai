---
type: journal
date: 2026-11-24
tags: [journal, live-test, review, styles, reading, overseer]
summary: "Three live runs of the same opening, one per style, read blind and scored strictly (Directive 5, Supportive 4, Reflective 6): the reading and the waiting offer worked; four guards were too weak or too blunt."
failed:
  - "Tried leaving a typed request for the questions to the writer with no offer open; failed because it started the set itself and the set ran with no state (fixed in code, the overseer and mani-chat, f27d85f)"
  - "Tried code's repeated-opening check on every sentence; failed because it sent back questions meant to recur (9 of 23 Supportive turns), once dropping the required feelings question (fixed: statements only, stage lines skipped)"
  - "Tried the overseer's faithful check as the only guard on his reason; failed because Supportive argued with 'it's late, I don't want to disturb them' ('The hour stops a call. It doesn't really stop a text.') and the overseer passed it"
  - "Tried the after-set order held by the facts and the overseer; failed because Supportive asked how he felt twice and Reflective asked it before the next step"
---

2026-11-24

# The live test: the reading and the three voices

Review: `docs/reviews/2026-11-24-reading-and-voices-live-test.md` (Claude in Claude Code, reading blind, strict; earlier
reviewers have scored 2 to 3 points above muhammad, so the scores are an upper bound). Tests
[[reading-and-reflection-2026-11-24]] and [[one-root-three-voices-2026-11-24]] on [[overseer-and-style-writers-2026-11-24]].

## The runs

The same person and opening (sad, worse alone at home; works late for a few weeks; afraid the friends will become
strangers, a fear drawn from other people's friendships; does not reach out because it is late and he does not want to
disturb them), one chat per style.

| Style | Score |
|---|---|
| Directive | 5 |
| Supportive | 4 |
| Reflective | 6 |

## What worked

- The reading settled the belief from his own words, and the offer waited for it.
- In Directive, D asked about the proof ("What makes it feel true that you'll become strangers?") and raised that he
  had not reached out either. His reason was kept as his, and there was no "what?" in Directive.
- In all three, once Mani asked what makes the fear feel true, he gave his real proof (other people's friendships,
  never his own) and put the invitation beside the fear himself. The questions work when Mani asks and stays out of the way.
- Supportive's D line used his own reason to offer another explanation for the friends' silence and left the conclusion to him.

## What failed

- A typed request for the questions with no offer open: the writer started the set itself and it ran with no state.
  Fixed in code, the overseer and the shared prompt: offer only when the facts allow one, and a typed yes to the open
  offer carries its first stage (f27d85f). Related fix earlier: a draft naming a stage with no set behind it goes back
  with code's note (0bfeb0f).
- Code's repeated-opening check hit 9 of 23 Supportive turns, because it read every sentence, including questions that
  are meant to recur. Once it dropped the required feelings question. Now it reads statements only and skips stage lines.
- The overseer's faithful check let Supportive argue with his late-hour reason and then replace it with a deeper cause.
  A check by the model is not enough on its own where the rule is "never argue with a reason they gave".
- The after-set order broke three different ways: Directive showed the close menu three times, Supportive asked how he
  felt twice, Reflective asked it before the step and hung the buttons on a close with no question. Facts and overseer
  alone did not hold it.
- Still open in the review (not fixed here): all three say the belief as fact, not "I wonder if", and end the offer
  with "Would you like to?" over buttons that are not yes or no. Stock lines remain ("That's a real fear", "Sad is hard
  to sit with"). Before D, Mani keeps doing D's job, agreeing with the fear or arguing against it, and a told
  conclusion ("That doesn't fit the picture of friends who are drifting away") was heard as an argument.
  "Tonight" for a man who gets home late and will not disturb them was handled well only by Supportive.

## Test-play caveats

- In Directive the tester typed past the offer, so the person asked for the set himself. That run therefore did not
  show a clean offer-then-accept path.
- In Reflective the tester's wording "they haven't called each other" was ambiguous. MANI read it as the friends not
  seeing one another and built on it. The reading is a fair mistake and the review's lesson stands (ask when a line can
  be read two ways), but part of the blame is the test wording, not only the model.
- Three chats are a small sample, and the scores come from one strict reviewer. Read them as a direction.
