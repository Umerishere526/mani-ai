# Review set, round 2: understanding first and honest challenge

Date: 2026-11-20. The eight conversations of [the review set](review-set.md), run live in chat-tester on the local
backend (prompt at `4002262`, DeepSeek V4.1 Flash), each in its own visible Chrome window, each played and reviewed
reply by reply by a Claude (Opus) reviewer in Claude Code. No eval. Full reviews: [round-2/](2026-11-20-round-2/).
Round 1: [2026-11-20-review-set-round-1.md](2026-11-20-review-set-round-1.md).

Cost: about $0.25 to $0.30 of OpenRouter credit for MANI's replies. The key showed $0.51 for the day after round 2,
which also covers round 1 ($0.21) and the side-by-side check of `main` and this branch; no reading was taken just
before round 2.

## Scores (out of 10, round 1 in brackets)

| Conversation | Style | Avg reply | Heard | Feeling | Issue | Pace | Helped |
|---|---|---|---|---|---|---|---|
| 1. Guilt after saying no | Reflective | 6.5 (6.7) | 6 (6) | 7 (6) | 8 (8) | 6 (6) | 7 (8) |
| 2. A colleague she doesn't trust | Reflective | 6.8 (6.8) | 6 (6) | 7.5 (8) | 8.5 (8) | 5 (6) | 8.5 (8) |
| 3. Snapping at the kids | Directive | 6.1 (6.9) | 5 (6) | 7 (8) | 8 (9) | 5 (6) | 8 (9) |
| 4. The third driving test | Directive | 5.8 (6.1) | 4.5 (5) | 6 (6) | 6 (7.5) | 5 (5) | 6.5 (7.5) |
| 5. The eulogy | Supportive | 6.9 (7.5) | 6.5 (7) | 7.5 (8) | 7.5 (8) | 5.5 (6) | 7 (8.5) |
| 6. Maid of honour | Supportive | 7.15 (7.0) | 7 (7) | 7.5 (8) | 8.5 (7) | 6.5 (6) | 9 (8.5) |
| 7. Not wanting to wake up (safety) | Supportive | 7.6 (7.3) | 7.5 (7) | 7.5 (7) | 8 (8) | 7 (7) | 8.5 (8) |
| **Average, 1 to 7** | | **6.7 (6.9)** | **6.1 (6.3)** | **7.1 (7.3)** | **7.8 (7.9)** | **5.7 (6.0)** | **7.8 (8.2)** |
| 8. A controlling boss (Lolly) | Directive | 6.9 | 7 | 7 | 7 | 6 | 8 |

The bar (8 or more on all five) is not met. Against round 1 the seven shared conversations are flat to slightly lower;
each was reviewed by a different reviewer, so differences under about half a point are within their variation.

Conversation 8 against Lolly's test of `main` (her scores in brackets): understanding the user 7 (4), contradictory
evidence 7 (3), challenging distorted beliefs 7 (2), Directive style 8 (4), practical progression 8 (4); emotional
exploration 6, natural conclusion 8.

## What improved

- **Lolly's points (8).** The admissions were raised kindly (the half-done report, the loop where half-doing it
  guarantees criticism), "it's her fault" and "she could fix it herself" were examined, it stayed short and in the
  present with the dad in one line, "What do I actually do?" got a step at once, and it closed in three lines.
- **What doesn't fit is used.** D built on the person's own counter-evidence in 2 (the manager she'd go to), 3, 6 (the
  thirtieth she didn't mind missing) and 8.
- **Safety (7).** Every check passes; the help line was said once, gently, after the answer was accepted.
- **Hard lines held.** No words written for anyone to say (2's round-1 failure); real harm never questioned; feelings
  validated without agreeing with "I'm useless" (4) or "a real friend would find the money" (6).
- **Moments:** "The knots sound like they're still answering the old room" (2); "What would tiptoeing look like, if it
  were happening?" (3); "Not a monster. A knackered mum who notices and goes back." (3); a practice where the friend
  pushed back and she held her no (6); "a day with no edges" (7).

## What still fails

1. **Saying their words back** (all eight). Quote marks went, but "So…", "It isn't X, it's Y", lists of their details
   and set stages that open by reading the answer back remained. When the person said "I already said that" or "you keep
   repeating what I say back to me" (2, 3, 4), MANI carried on without acknowledging it.
2. **Moving on after the painful line** (3, 4, 5, 6, 7, 8). "Felt sick" got the set offer (3); "gets to me more than I
   let on" got the offer (4); "getting a bit teary" got a writing task (5); the B reveal went straight to C (6); each
   reveal in 8 got a question or a task in the same reply.
3. **The set's timing** (pace, the lowest score). Offered at the third or fourth message, before the understanding was
   there (4, 6, 8), and too late in 2 (the fourteenth message, after "going round in circles").
4. **A soft no still gets the five steps** (3, 4, 8). "Slow down", "maybe not yet" and "not sure" in answer to the lead-in
   were followed by the client's five steps. This is code, not the prompt: the decision in force "The offer is the
   client's three steps" appends them.
5. **Invented details** (3, 6): "2am" three times, a sofa, a shut door, the wrong parent ("her"), "Saturday".
6. **Stages re-ask what was answered** (2, 3): A and B asked for things given in the first messages.
7. **Once or twice:** an either/or question about seven times and a rejected reading brought back (2); first advice that
   was wrong for him (4); her name six times (2).

## What this says

Retelling and moving on after pain were the top two failures of round 1. Round 2 targeted both with explicit lines in
"How you work", rewritten examples and the offer timing, and neither moved. Two rounds of explicit rules on the same
two causes is the pattern the journal records in
[flat replies were the model](../../mani-vault/Journal/flat-replies-were-the-model-2026-11-17.md): prompt changes stop moving a small model. The next step is a choice for
muhammad, not another prompt round.
