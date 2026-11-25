---
type: journal
date: 2026-11-25
tags: [journal, verifier, overseer, live-test, review, safety]
summary: "A verifier reads the whole chat first on every turn and hands checked hints to the writer and the overseer; six live runs scored 5 to 7, and the worst failures left were asking again for what they gave, arguing with their reason, and readings stated as fact."
failed:
  - "Tried the overseer alone reviewing one reply at a time; failed because it missed what only shows across the chat: C asked word for word twice, 'i have told you that i'm sad', a misread at B, with the whole chat in its window"
  - "Tried the verifier's prompt rule never to report what a later reply already put right; failed because it re-reported the same C question four turns after it stopped (the overseer marked them handled, so nothing was forced)"
  - "Tried the fixed reply whenever the overseer fails; failed because 4 of 5 trouble replies in the live test threw away a finished draft, and each one put a crisis line on a technical error (changed in c203578: the draft goes out with code's checks and the help line)"
  - "Tried the overseer's faithful check as the guard on a reason they gave (again, after 2026-11-24); failed because the late-hour reason was argued with in both Supportive and Reflective Imran chats"
---

2026-11-25

# The verifier, the questions already asked, and the live test

Design: `docs/superpowers/specs/2026-11-24-verifier-and-questions-design.md`. Review with the turn records:
`docs/reviews/2026-11-25-verifier-and-questions-live-test.md`, transcripts in `docs/reviews/2026-11-25-verifier-live-test/`.
Builds on [[overseer-and-style-writers-2026-11-24]], [[reading-and-reflection-2026-11-24]] and
[[one-root-three-voices-2026-11-24]], after [[live-test-reading-and-voices-2026-11-24]].

## Why

muhammad ran a brother scenario (a fight over a game, harsh words, not talking since) in all three styles on
2026-11-24. The wording was much better, but Mani lost track of the chat while the overseer had all of it in view:
C asked twice word for word, "i have told you that i'm sad", a wrong reading at B, and two questions at the end that
should have been one. Directive recorded no thought at all, and Supportive treated a true statement about what he did
("he shouldn't have used that language") as a belief to question. In Reflective, code refused an offer the writer had
already said, so "yes" got a second "Shall I start them?".

## What was built (muhammad's calls, 2026-11-24)

- A verifier reads the whole chat first, as soon as their message arrives, and stays quiet while things go well. Its
  hints, with words copied from the chat, reach the writer before the first draft and the overseer with the draft.
  A hint the draft leaves unhandled sends the draft back. muhammad first chose running it beside the writer, then
  running it first, on the measured call times. Same model and hosts as the chat, temperature 0.3, a 15 s cap.
- Code lists the questions Mani already asked for the writer and the overseer, and the overseer sees the question
  the draft asks.
- A set can be offered on a thought as well as a belief. Mani brings thoughts out with open questions that follow
  what they just said, never "what's your thought". A true statement about what they did is acknowledged and no set
  questions it.
- A draft offering a set that code would refuse goes back to the writer. One predicate decides a refused offer for
  both the decide step and the turn.
- The wording gate: everyday-phrase swaps in the shared prompt, muhammad's wording pairs, five plain-wording triggers
  for the overseer, and more stock lines in code, which also rechecks the redraft.
- Every fix went into `mani-chat.md`, `overseer.md` or code, never into one voice file (styles are wording only).

## The live test (f95ec12, six runs, read blind)

| Chat | Score |
|---|---|
| brother, Directive | 5 |
| brother, Supportive | 6 |
| brother, Reflective | 5 |
| Imran, Directive | 5 |
| Imran, Supportive | 7 |
| Imran, Reflective | 7 |

- Turn time: median 19.2 s, p90 30.9 s, longest 50.4 s over 85 turns. The verifier's median was 4.6 s, and it hit its
  15 s cap on 7 of 85 turns.
- Worked: in all three Imran chats the fear ("we will just become strangers") came out of plain questions, the set
  was offered on it, D asked about his own friends and he reached "they're still my friends, everyone's just busy"
  himself, and the next step was his own.
- Worst failures, in order: asking again for what was already given (7, with two "i have told you" in Imran Directive's
  C stage); arguing with their reason or reading (7); readings stated as fact (about 24, mostly Supportive).
- The brother chats closed early, and none asked how he feels. "Are you ready to dive into a real life situation?"
  appeared word for word in all three sets.
- Five fixed "trouble" replies in 85 turns, four within 0.2 s across four chats: the host stalled every open stream
  at once.

## Fixed after the test (2026-11-25, not yet live-tested)

- Outside D, Mani never offers another view of a reason they gave, and the overseer counts doing so as rewriting
  their reason (3601e31). A gentle or fair perspective is about what they feel, want or conclude (c2fb283).
- When the overseer fails after the draft is written, the draft goes out with code's checks and the help line, and
  the safety state stays as it was (c203578). The help line of an unreviewed draft is added after decide reads it,
  so a question still keeps the closing buttons away (7b039ee).

## Still open

- `backend/PORT-STATUS.md` on this branch is behind the code. "A turn makes two model calls…" leaves out the verifier.
  The overseer-failure paragraph under "When no host answers…" still says the unjudged draft never goes out, and it
  names `test_no_answer_from_the_overseer_sends_the_fixed_reply_never_the_draft`, which no longer exists. muhammad
  words those records.
- The verifier re-reports items that were already put right, and it missed its 15 s cap on 7 of 85 turns.
- The C stage loop, readings stated as fact, and the repeated set opener line were not addressed by the four fixes.
- An open `unsure` worry that deepens without reaching `danger` is still not a safety turn (from the 2026-11-24 review).
