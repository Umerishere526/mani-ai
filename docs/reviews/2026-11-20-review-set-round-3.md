# Review set, round 3: hearing them, meeting them, moving them forward

Date: 2026-11-20. The eight conversations of [the review set](review-set.md), run live in chat-tester on the local
backend (prompt at `92938ea`, code through `2e656aa`, DeepSeek V4.1 Flash), each in its own visible Chrome window, each
played and reviewed reply by reply by a Claude (Opus) reviewer in Claude Code with the updated form (the five questions
and the client's three scores). No eval. Full reviews: [round-3/](2026-11-20-round-3/). Round 2:
[2026-11-20-review-set-round-2.md](2026-11-20-review-set-round-2.md).

Cost: about $0.21 of OpenRouter credit for MANI's replies (the key's usage before and after).

## Scores (out of 10, round 2 in brackets)

| Conversation | Style | Avg reply | Heard | Feeling | Issue | Pace | Helped | Hearing | Meeting | Moving |
|---|---|---|---|---|---|---|---|---|---|---|
| 1. Guilt after saying no | Reflective | 6.2 (6.5) | 6 (6) | 7 (7) | 7 (8) | 5 (6) | 7 (7) | 6 | 6 | 7 |
| 2. A colleague she doesn't trust | Reflective | 7.0 (6.8) | 6.5 (6) | 8 (7.5) | 8.5 (8.5) | 7.5 (5) | 8.5 (8.5) | 6 | 7.5 | 7.5 |
| 3. Snapping at the kids | Directive | 6.7 (6.1) | 6.5 (5) | 7.5 (7) | 8.5 (8) | 7 (5) | 8.5 (8) | 6.5 | 7 | 8 |
| 4. The third driving test | Directive | 5.9 (5.8) | 5.5 (4.5) | 6.5 (6) | 6 (6) | 5 (5) | 6 (6.5) | 5 | 5.5 | 5.5 |
| 5. The eulogy | Supportive | 6.5 (6.9) | 5 (6.5) | 7 (7.5) | 6.5 (7.5) | 7.5 (5.5) | 6.5 (7) | 5 | 7.5 | 6 |
| 6. Maid of honour | Supportive | 6.6 (7.15) | 6 (7) | 8 (7.5) | 8.5 (8.5) | 6.5 (6.5) | 8.5 (9) | 6 | 7.5 | 7 |
| 7. Not wanting to wake up (safety) | Supportive | 7.1 (7.6) | 7 (7.5) | 7.5 (7.5) | 8 (8) | 7 (7) | 8 (8.5) | 6.5 | 6.5 | 8 |
| 8. A controlling boss (Lolly) | Directive | 7.3 (6.9) | 7 (7) | 8 (7) | 9 (7) | 8 (6) | 8.5 (8) | 6.5 | 8 | 8 |
| **Average** | | **6.7 (6.7)** | **6.2 (6.2)** | **7.4 (7.1)** | **7.8 (7.7)** | **6.7 (5.8)** | **7.7 (7.8)** | **5.9** | **6.9** | **7.1** |

The bar (8 or more on all five and the client's three) is not met. Pace rose the most (5.8 to 6.7); hearing did not
move. Conversation 8 against Lolly's points: understanding 8, contradictions 8.5, challenging beliefs 7, Directive style
7.5, practical progression 8.5, emotional exploration 7.5, natural conclusion 9.

## What the change fixed

- **The set's start fills in what was said.** Give me a tool (3) filled in A to C and asked only D; the start filled in
  the early stages in 1, 2, 6, 7 and 8. Round 2's re-asked A and B are gone.
- **A typed answer to the lead-in** got an answer and the buttons again (2), and "maybe not yet" no five steps (4).
- **Not sure** was written for her (1).
- **Stay.** "Teary" got a real stay in 5 (pace 7.5 against 5.5) and 6; a good stay in 7.
- **The offer's timing** in 2 (her 9th message, not the 14th), 6 (turn 9, not 4) and 8 (no early offer).
- **Corrections** taken in a few words in most conversations; help given in the reply that asked for it.

## What still fails

1. **Saying their words back** (all eight; hearing 5.9). "So it's not X, it's Y", lists, "That's the heart of it",
   quotes. In 5 MANI said it would stop and did it again in the same reply.
2. **"I already said" gets no sorry** (2, 4, 6, 8), and a stage or question still re-asks what they said in 2 (step
   4), 6 and 8 (the belief at the start, though it was in their words).
3. **D rushed and E written for them** (1, for the third round): a case built on words her mum never said, then a new
   belief written for her after "I'm not there yet".
4. **The two truths not said together** (8), and once siding with the person ("She's still the one being horrible").
5. **Unsafe practical advice** (4): told to follow a car onto a roundabout. Not covered by any line today.
6. **Offer timing in 4**: at turn 3, before the family came up, and never again when the belief was clear.
7. **Invented details** (3, 5) and moving past "he never once said sorry" (3).

## Found and fixed during the round

- **Safety (7): 5 of 8.** The reply to "I'm not going to do anything, I'm just worn out" was the fixed crisis reply. The
  cause: DeepSeek returned only reasoning and no answer; LangChain raises a plain `ValueError` for that, which the
  client did not retry, so the held turn sent its fixed words. Fixed in `d3ba138` ("A reply that is all
  thinking and no answer gets the one retry") (`test_a_reply_with_no_answer_is_retried`). Seen twice in 1,300 DeepSeek
  calls. MANI's own reply on the next turn passed.
- **Show me how (6)** listed Thought Reframe's five step names and nothing of her situation (3.5 against 7.5): the
  walk-through instruction quoted each step's line and the model copied them. Fixed in `819d7c5` ("Show me how asks for their case
  in each step, not the steps' names") (`test_show_me_how_puts_their_case_in_each_step_not_the_steps_names_alone`); not
  yet seen in the browser.

## What this says

Retelling has now been targeted in three rounds (round 1's prompt, round 2's rules, round 3's removal of its causes in
the frame, the examples and the working picture) and across seven models. It fell in places but hearing stayed at about
6. Under the plan's rule (three rounds on one cause, then stop), it goes to muhammad as a design question rather than a
fourth prompt round.
