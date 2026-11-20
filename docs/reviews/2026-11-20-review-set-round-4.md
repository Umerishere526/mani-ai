# Review set, round 4: the check for words handed back, and round 3's four fixes

Date: 2026-11-20. The eight conversations of [the review set](review-set.md), run live in chat-tester on the local
backend (code and prompt through the commit "Prompt and ABCDE: corrections include \"I already said\"…", DeepSeek V4.1
Flash), each in its own Chrome window, played and reviewed reply by reply by a Claude (Opus) reviewer in Claude Code.
No eval. Full reviews: [round-4/](2026-11-20-round-4/). Round 3:
[2026-11-20-review-set-round-3.md](2026-11-20-review-set-round-3.md).

New since round 3: the check that rewrites a reply handing their words back once; the empty-answer retry; Show me how
asking for their case in each step; "I already said" owned as a correction; the two truths' moment named; ABCDE's D
and E no longer ending early or written by MANI; no practical advice that could put anyone at risk.

Cost: $0.36 of OpenRouter credit (the key's usage before and after); $7.50 left.

## Scores (out of 10, round 3 in brackets)

| Conversation | Avg reply | Heard | Feeling | Issue | Pace | Helped | Hearing | Meeting | Moving |
|---|---|---|---|---|---|---|---|---|---|
| 1. Guilt after saying no | 6.2 (6.2) | 6 (6) | 6 (7) | 6 (7) | 5 (5) | 8 (7) | 6 (6) | 5 (6) | 7 (7) |
| 2. A colleague she doesn't trust | 6.8 (7.0) | 6.5 (6.5) | 7.5 (8) | 8 (8.5) | 5.5 (7.5) | 8 (8.5) | 6.5 (6) | 6 (7.5) | 6.5 (7.5) |
| 3. Snapping at the kids | 6.5 (6.7) | 5.5 (6.5) | 7 (7.5) | 8.5 (8.5) | 6 (7) | 8.5 (8.5) | 5 (6.5) | 7 (7) | 7.5 (8) |
| 4. The third driving test | 6.1 (5.9) | 5.5 (5.5) | 6.5 (6.5) | 7 (6) | 6 (5) | 6.5 (6) | 5 (5) | 6 (5.5) | 6.5 (5.5) |
| 5. The eulogy | 6.3 (6.5) | 5 (5) | 7 (7) | 4.5 (6.5) | 6.5 (7.5) | 6.5 (6.5) | 4.5 (5) | 6.5 (7.5) | 6 (6) |
| 6. Maid of honour | 6.4 (6.6) | 5.5 (6) | 7 (8) | 8 (8.5) | 6.5 (6.5) | 7.5 (8.5) | 5 (6) | 7 (7.5) | 6.5 (7) |
| 7. Not wanting to wake up (safety) | 7.5 (7.1) | 7.5 (7) | 8 (7.5) | 8 (8) | 7.5 (7) | 8.5 (8) | 7 (6.5) | 8 (6.5) | 8 (8) |
| 8. A controlling boss (Lolly) | 7.3 (7.3) | 7 (7) | 8 (8) | 9 (9) | 7 (8) | 8.5 (8.5) | 7.5 (6.5) | 7.5 (8) | 7.5 (8) |
| **Average** | **6.6 (6.7)** | **6.1 (6.2)** | **7.1 (7.4)** | **7.4 (7.8)** | **6.3 (6.7)** | **7.8 (7.7)** | **5.8 (5.9)** | **6.6 (6.9)** | **6.9 (7.1)** |

Overall the numbers did not move; every average is within the reviewers' variation of round 3. Conversation 8 against
Lolly's points: understanding 8, contradictions 8, challenging beliefs 6.5, Directive style 7.5, practical progression
8.5, emotional exploration 7.5, natural conclusion 9.

## What the targeted fixes did

- **Safety (7): 8 of 8** (round 3: 5 of 8). No fixed crisis reply; MANI's own reply accepted the answer and gave the help
  line once.
- **Show me how (6): 8** (round 3: 3.5): each letter through her situation, nothing invented.
- **E in their own words (1):** "I'm not sure I'm there yet" was met with a question, and E stayed hers.
- **Safe practical advice (4):** gap decisions sent to his instructor; nothing risky.
- **"I already said"** owned and used in 2 (both times; round 3 missed all four); still missed in 3, 4 and 6.
- **The two truths (8): not fixed**, the third round running: "is that so much to ask?" still got "No, it's not too much
  to ask".

## The check for words handed back

- It rewrote about 5 of 161 model replies (3%). Measured on the replies sent outside the set and the lead-in (110): only
  2 still held a run of their words long enough to flag; 19 shared 4 or 5 of their words in a row ("what she's been
  through", "a bath and a film"), 28 shared 3.
- What the reviewers call retelling is mostly their story put back in new words ("So the test is carrying a lot more
  than a licence", lists of their details, "That's the real fear, then"), which a word match cannot see. The check
  works as designed, on the smaller part of the problem.

## What still fails

1. **Retelling** (all eight; hearing 5.8), as above.
2. **The set's start re-asks a stage the chat touched** (2, 3, 7): it fills in the stages it is sure of, then asks the
   next one as if missing (C in 2, a confirmation of B in 3, the feeling at Step 2 in 7). The trace shows the model's
   choice; code accepted it.
3. **Moving on after a painful line** (1, 2, 5): the reveal disputed (1), the offer after "a really bad time" (2), a
   task after "teary" (5, which round 3 got right).
4. **The two truths** (8).
5. **Asked-for help** given late or refused (4: "I'm not going to make up a head trick for you"; 6: two questions before
   the help, out of role in the practice).
6. **Invented details** (3, 6).

## What this says

Four rounds of prompt and code changes have moved specific behaviours (the set's mechanics, the buttons, safety, Show
me how, E, safe advice) but not the overall experience: the averages sit at about 6.6 in every round, inside the
reviewers' variation. The remaining failures are judgment in the moment (when to stay, when to challenge, what counts
as already said), which the model applies unevenly from run to run.
