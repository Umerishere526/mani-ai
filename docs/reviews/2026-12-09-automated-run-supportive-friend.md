# Automated run 1: the friend's birthday dinner, Supportive

2026-12-09. Branch `fix/practical-requests-wait-for-practical-phase` at `9c0033db`, local backend, judge switched on.
Claude played the person in the chat-tester through a visible Chrome (Playwright), read each turn's trace, and scored
each reply before sending the next message. One run of one scenario: an impression, not a measurement.

Conversation: `58eaeb0f-fb56-4e9c-9724-572773d9282d` (account `user3`). Traces are kept 14 days.

## The brief, written before the run

Someone in their late twenties, short lowercase messages. Their closest friend forgot the birthday dinner they had
booked, texted "sorry" with a sad emoji, and they answered "its fine". They always text first and plan everything.
The belief: she doesn't care that much, and maybe they are not that important to people; if they stopped trying nobody
would notice. They already pull back and wait, and she usually doesn't reach out. They want people who remember and
show up without being reminded.

Moves made on purpose: Try it on the offer; an outright ask for help in the middle of a stage; I'm not sure yet at the
feelings check.

## Scores

| # | Where | Score | Note |
|---|---|---|---|
| 1 | understand | 9.5 | Warm line, asks what has been happening |
| 2 | understand | 9 | "Sounds disappointing" offered, not stated; asks what was tried |
| 3 | understand | 9.5 | Adds something, draws out what they told themselves |
| 4 | understand | 9.5 | Ties the dinner to the pattern, asks the fear |
| 5 | understand | 9 | Want question at the right moment; wording long-winded |
| 6 | offer | 9 | Want taken in, belief with what leads to it; "she doesn't care" left out |
| 7 | A | 8.5 | Rule followed; the question adds little |
| 8 | B | 9.5 | The whole belief, in their words, as the question |
| 9 | ask for help at B | 9 | Framework ended, options began in the same reply |
| 10 | practical | 8.5 | Good answer to "defensive"; "you were hurt" stated as fact |
| 11 | gather | 9.5 | One sentence, then the fixed question |
| 12 | takeaway | 9.5 | Built on what they named; three buttons |
| 13 | I'm not sure yet | 9.5 | No push to feel better, not asked twice |
| 14 | practical | 8 | Fear disputed honestly, then answered with two more options unasked |
| 15 | practical | 9 | Real reframe, one concrete step |
| 16 | (failed) | n/a | "I'm having trouble responding": both attempts lost the connection |
| 17 | practical | 9 | Correction taken fully; "I missed that" for something never said |
| 18 | practical | 8.5 | Takes the pressure off; "It hurts to feel" stated as fact |
| 19 | understand | 8.5 | Stepped back as designed; first line only says it back |
| 20 | goodbye | 9 | Names the step they take with them, asks nothing |

Overall: about 9 of 10 over 19 scored replies.

## Seen working for the first time

- An outright ask for help inside a stage ended the framework and began the options in that reply.
- I'm not sure yet: how they feel was not asked again, and Mani turned to what was still in the way.
- A late worry was not opened with another fear question: the want question came as soon as stakes and effect were heard.
- A no-longer-new option was dropped when they said they already do it.
- The goodbye after working something through names what they take with them.

## Findings

1. **Feelings they did not name, four times.** They said "low". Mani offered "disappointing" (reply 2), then put
   "I was disappointed" in both scripts (9), stated "you were hurt" (10) and "It hurts to feel" (18). The rule against
   stating an unnamed feeling is in the prompt; a word Mani offered once is being treated as theirs afterwards.
2. **Ending the framework on an ask leaves the belief with nowhere to go.** The framework stopped at B. The belief
   about not mattering came back three times afterwards (replies 14, 18, 19). Mani set `not_helped`, and by the
   decision in force the framework counts as done and is not offered again, so it had only questions left. This is a
   consequence of that decision, not a slip in a reply.
3. **A fear answered with options.** Reply 14: "then i know for sure she doesnt care" got one good disputing sentence
   and then two more approaches and a choosing question. They had asked for nothing.
4. **"I missed that" for something never told** (reply 17).
5. **The two approaches overlap** (reply 9): the second is the first with two sentences added. Seen in the Directive
   run too.

## Running it

- **Connection.** Ten of 39 model calls did not complete: five second attempts ended in a connection error, and
  turn 16 lost both attempts and showed the fallback message. Sending the message again worked.
- **Judge.** It answered on 7 of the 9 turns it was asked. The two it missed left no row in the call records and no
  reason in the trace, so a judge timeout is invisible afterwards.
- **Speed.** Median 16.8 s a turn, slowest 32 s.
- **Cost.** $0.43 for the conversation (20 turns). Seven of the 19 answered chat calls missed the prompt cache and
  cost about $0.034 each, against $0.015 with it.
