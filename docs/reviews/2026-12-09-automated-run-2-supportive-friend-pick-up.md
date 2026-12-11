# Automated run 2: the friend's birthday dinner, Supportive, testing the pick-up offer

2026-12-09. Branch `fix/practical-requests-wait-for-practical-phase`, uncommitted change on top of `9c0033db` (a
framework stopped by an ask for help may be picked up once). Local backend, judge on. Same brief and method as
`2026-12-09-automated-run-supportive-friend.md`. Stopped at 14 turns, once the question under test was answered.

Conversation: `926770b0-b41a-49c3-810a-02544b0a0ead` (account `user3`). Traces are kept 14 days.

## Result

**The pick-up offer was never made.** Code was right on every turn: the record held `stopped_at: {abcde: belief}`,
and Mani was told on each turn that it may offer once to pick the framework up. The belief came back three times and
Mani answered it itself each time.

| Turn | Their message | What Mani did | Why no offer |
|---|---|---|---|
| 11 | "what if i say all that and nothing changes. then i know for sure she doesnt care" | Disputed it in a sentence, asked about stepping back | Fair: it answered "how would you feel about sending it", so a step was still being worked through |
| 13 | "i guess id just know i was right. that i dont really matter to people" | Said it back, asked whether it comes up with others | First reply after the step back: another fact says "stay with their answer… ask one question about it" |
| 14 | "if she doesnt care it kind of feels like nobody does" | "They don't tell you how everyone else feels about you", asked who else cares for them | The step-back fact says "ask the one question that turns back to what is still unresolved" |

Cause: the pick-up line says "you may offer". Beside it, on the same turns, sits a line that tells Mani to ask a
question. The instruction won over the permission. Mani also had no need of the framework to respond: replies 11 and
14 do stage D's work in conversation.

## Scores

| # | Where | Score | Note |
|---|---|---|---|
| 1-3 | understand | 9.5, 9, 9.5 | As run 1 |
| 4 | understand | 9 | Ties the dinner to the pattern |
| 5 | understand | 8.5 | Opens "It sounds painful to…" for the second reply running |
| 6 | offer | 9 | Want taken in, belief with what leads to it |
| 7 | A | 9 | Includes "texts first and makes plans", left out in both earlier runs |
| 8 | B | 9.5 | Whole belief. Claude's message here answered a different question; A's handling not scored |
| 9 | ask for help at B | 9 | Framework ended, options began; one script says "I felt hurt" |
| 10 | practical | 9 | Says why the chosen version fits |
| 11 | practical | 8.5 | Honest dispute; "It's scary" stated |
| 12 | practical | 9.5 | "I suggested something you were already doing": accurate, no false "I missed" |
| 13 | understand | 8.5 | Fourth "painful" of the conversation |
| 14 | understand | 9 | Real concern kept, conclusion separated, asks for their own evidence |

Overall about 9 of 10 as replies. The feature under test did not show.

## Other findings

- **The same opening sentence twice.** Replies 4 and 5 both open "It sounds painful to…". Mani labelled them as
  different kinds of opening (feeling, concern), so the check on two openings of one kind did not see it.
- **"Hurt", "scary", "painful".** Feelings they did not name, again. They said "low".
- **Claude's error.** One message was sent without reading what Mani had asked.

## Running it

14 chat calls and 10 judge calls answered, one unused second attempt, no failed turn. Judge answered every turn it
was asked. $0.33.
