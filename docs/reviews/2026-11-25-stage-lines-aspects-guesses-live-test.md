# Live test: one stage line, questions from another aspect, feelings named back

2026-11-25. Branch `feat/overseer-and-style-writers` at 7ece218, prompts seeded, backend restarted. Six chats: muhammad's two Reflective chats of the morning (a friend at work breaking a policy he enforces; a brother who keeps asking for money), each replayed in Directive, Supportive and Reflective. Tester agents sent his messages in order through the chat-tester's own client (the endpoints the page calls), adapting a message only where Mani's reply made it not fit (4 to 7 of 16 per chat) and keeping his reactions ("haven't I told u", "what?") for when Mani gave cause. Transcripts: `2026-11-25-stage-lines-live-test/`. The full blind reading (a reviewer who saw only the transcripts, scoring strictly): [2026-11-25-stage-lines-blind-reading.md](2026-11-25-stage-lines-blind-reading.md).

## Numbers from the turn records (106 turns)

| Chat | More than one stage line | A stage line twice | "I wonder" | Sent back by code | Redrafts | Verifier findings | Median turn |
|---|---|---|---|---|---|---|---|
| friend, Directive | 0 | 0 | 0 | 1 | 5 | 1 | 7.6 s |
| friend, Supportive | 0 | 0 | 0 | 5 | 9 | 3 | 12.2 s |
| friend, Reflective | 0 | 0 | 2 | 1 | 5 | 5 | 15.8 s |
| brother, Directive | 0 | 0 | 0 | 1 | 5 | 7 | 10.6 s |
| brother, Supportive | 0 | 0 | 1 | 4 | 7 | 5 | 16.3 s |
| brother, Reflective | 0 | 0 | 0 | 5 | 8 | 2 | 18.7 s |

- Turn time (sum of a turn's call times): median 12.8 s, p90 22.5 s, longest 38.9 s. No fixed "trouble" reply.
- 39 of 106 turns were redrafted; 17 of those were sent back by code.

## Blind reading, in brief

Scores: friend Directive 6, friend Supportive 4, friend Reflective 4, brother Directive 5, brother Supportive 5, brother Reflective 4.

**The three fixes:**
- **Stage lines: fixed.** Every reply carries at most one step line and none is said twice (also in the numbers above).
- **Asking for what he already told: not fixed.** Nine questions asked for known things; he complained seven times, four of them MANI's fault (brother Directive 2, friend Reflective 1, brother Supportive 1). Most are in A and B: MANI names what he said, then asks for it.
- **Feelings: partly.** "I wonder" is not a formula in the counts, but friend Reflective runs five tentative readings in a row. MANI still adds feelings or facts he didn't name: 11 across the six, mostly Supportive (3 and 3) and Reflective (3). "Confused", the first word of the friend chats, is acknowledged in 0 of 3 first replies; "heavy" in 3 of 3.

**New, and now the largest problem:**
- **The set works on the wrong belief.** Both friend chats in Supportive and Reflective misread "I have always done that" (always done his work completely) as a self-criticism, and question that. Brother Reflective takes his sound reason for saying no as the belief. Only Directive targeted the belief that keeps him stuck, in both stories.
- **E is written by MANI** in Supportive and Reflective (0 of 4 found by the person); Directive's two get there with a short "Finish this for yourself…".
- **The styles differ in substance, not only wording:** different advice for the same friend situation, a different belief chosen, a different start to the set, a different author of E.
- Threads he raised and MANI dropped (his family's trust in all three brother chats); stock lines in every set offer ("look at that thought … next to what's actually happened"); the next step said three or four times at the end.

**Kept:** "How are you feeling now?" asked once in all six, calm closes, D asks rather than tells in most, real insights joining two things he said, and practical words he was glad of ("thats actually a very nice suggestion" in all three friend chats).

## Caveats

- One strict reviewer and six chats: a direction, not a measurement.
- Baseline: the same blind reading of muhammad's two original Reflective chats ([2026-11-25-baseline-blind-reading.md](2026-11-25-baseline-blind-reading.md); transcripts `*-original.txt` beside the replays) scored friend 4, brother 5, against 4 and 4 here. In Reflective, re-asks fell from 7 to 1, step lines from three in one reply to none, readings stated as fact from about 12 to a few. The wrong belief taken through the set, E written by MANI and the "What do you make of X next to Y" formula were already in the originals.
- The testers adapted 4 to 7 of his 16 messages per chat, and three of the seven "don't you already know" complaints were not MANI's fault.
