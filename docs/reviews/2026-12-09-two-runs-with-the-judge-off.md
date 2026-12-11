# Two runs with the judge off: Supportive friend and Reflective company

2026-12-09. Branch `fix/practical-requests-wait-for-practical-phase` at `a110d290`, local backend, `JUDGE_ENABLED`
off for the length of each run. Claude played the person in the chat-tester through a visible Chrome and read each
turn's trace before the next message. One run of each scenario: impressions, not measurements.

Conversations: `7652b1d3-ca50-4ee8-885e-daa40ba98e7c` (Supportive) and `488bec7e-0e13-411e-a953-fc8fdc34b475`
(Reflective), account `user3`. Traces are kept 14 days.

## Why

Every chat on the branch had run with the judge on, so nothing showed what it bought. The question was whether the
reply's own judgment, with the ruling in `phase.after_turn`, makes the same three decisions: an outright ask for
help, whether the framework would help now, and whether it is barred.

## Run 1: Supportive, the friend's birthday dinner, to the words to say

Same brief and messages as automated run 4, which had the judge on with the same prompt.

| | Judge on (run 4) | Judge off |
|---|---|---|
| Turns | 10 | 9 |
| Typical turn | 14.5 s | 9.0 s |
| The words-to-say turn | 14.0 s | 24.5 s (written twice) |
| Cost | $0.23 | $0.22 |

- "idk. just someone remembering stuff without me reminding them. her showing up i guess", in answer to Mani's want
  question, was taken as an answer; the offer followed, naming the want and the whole belief.
- "yeah thats it. can you just tell me what to say to her" at B was read as an ask for help; the framework ended in
  that reply and two approaches with scripts came back from the second writing.
- Both scripts said "I've been feeling low", their own word.
- On the Try it tap the reply set ready_for_steps, which the judged run did not; code did nothing with it.

## Run 2: Reflective, the company and the boss

The brief was taken from the tester's chat of 2026-12-08 (`de8171ad`), where the fault happened. The want and the
belief were sent as the tester wrote them; two other messages were reworded to answer what Mani asked.

| Moment | 2026-12-08 | Judge off, today |
|---|---|---|
| "Boss need to do his part of the work…" in answer to what they would like to change | Not a fit and ready for steps; advice followed | Not a fit, stayed in understand: "You want him to take responsibility for leading the business, not just help with a busy period." |
| "i think we will not have a company in 2027 and he does not care" | Already in practical; two options, and the framework could not come back | The framework offered in that reply, naming the want, the forecast and "he doesn't care" |
| The company's future as a bar | Not reached | Not barred |

7 turns, $0.13, a typical turn 9.6 s. On the offer turn the reply also set ready_for_steps and code refused the
move. Mani never suggested raising it with the boss again.

## What these do not show

- A danger that should bar the framework: neither run had one.
- An outright ask for help in understand, before any offer.
- Directive.

## Outcome

muhammad took the judge out the same day. See the journal note
`judge-before-the-writing-tried-and-removed-2026-12-09`.
