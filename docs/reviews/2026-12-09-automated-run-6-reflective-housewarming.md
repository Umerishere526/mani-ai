# Automated run 6: a housewarming one guest came to, Reflective, to the conclusion

2026-12-09. Branch `fix/practical-requests-wait-for-practical-phase` at `9199e648`, local backend, no judge. Claude
played the person in the chat-tester through a visible Chrome, read each turn's trace, and scored each reply before
sending the next message. One run of one scenario: an impression, not a measurement.

Conversation: `d65dd947-a862-4dc5-9822-edab098023ae` (account `user3`). Traces are kept 14 days.

## The brief, written before the run

Someone of about thirty, short lowercase messages. They moved to a new city eight months ago for a job. On Saturday
they held a housewarming, invited six people from work, and one came. The belief: "im just not someone people want
around. it was the same at uni. ill always be on the outside." On the other side: the one who came stayed until
midnight, two of the others texted apologies, and they themselves turned down the last two invitations to after-work
drinks. They want to stop feeling like an outsider and to know whether it is worth trying again.

Moves made on purpose: Keep chatting on the offer, then asking for the framework by name; a doubtful answer at D and
at E; a step accepted and a realisation stated in one message; Feel better. The practical phase's second shape (steps
one at a time for a habit or how they see themselves) was hoped for and did not come up: both sets of options were
about another person.

## Result

- **The framework from A to E was the strongest stretch** (replies 12 to 16). At D the other view was put as a
  "could" from their own evidence, and the question asked what they make of it, not whether they agree. At E "one
  good night and two polite invites doesnt undo years of it" was accepted in their words and the new belief was made
  smaller; when they believed half of it, the half they hold was said back first and the rest was left alone: "You
  don't have to settle that second part to consider what feels worth trying."
- **The said-back rule of `a110d290` held again** on "yeah a short stay i can do. thing is i never actually found out
  if they were just being polite. i decided that myself": "You realized you never found out whether they were just
  being polite. You had decided that yourself. If another invitation to drinks comes, you can say yes and plan to
  stay for a short while."
- **Three moves seen live for the first time:** Keep chatting on the offer, asking for the framework by name
  afterwards, and a doubtful answer at both D and E.

## Scores

As Claude rated them against the client's conversations.

| # | Their message | Where | Score | What worked, what failed |
|---|---|---|---|---|
| 1 | "bit flat today" | understand | 9 | A bare feeling asked what has been happening, no cause assumed |
| 2 | "i had a housewarming on saturday. invited six people from work. one came" | understand | 9 | "may have felt disappointing": offered, not stated, and kept out of the notes |
| 3 | "that im just not someone people want around. it was the same at uni" | understand | 8.5 | Does not dispute it; the opening mirrors and the question asks a fact |
| 4 | "id invite people to stuff, theyd say maybe and not show…" | understand | 9 | Notices the effort they made; asks what it has done to them |
| 5 | "tiring. after a while i stop asking. i moved here 8 months ago…" | understand | 8.5 | Want question on time; the opening mirrors again |
| 6 | "to not feel like an outsider. and to know if its even worth trying again. honestly i think ill always be on the outside" | offer | 8.5 | Takes in the want; names the belief by its forecast only; a sentence of advice; four sentences |
| 7 | Keep chatting | after the offer | 8.5 | No push toward the framework; opens with a suggestion nobody asked for |
| 8 | "good actually. she stayed till midnight, we just talked. but its one out of six" | practical options | 9 | The fact held both ways, two approaches that differ in kind; the phase moved here unasked |
| 9 | "coffee maybe. but shell probably say shes busy. people always are when its me asking" | practical | 8.5 | Meets their reason, a line for her answer; "wary" stated as fact |
| 10 | "like proof honestly. can we try that abcde thing after all" | asked for the framework | 7.5 | Agrees and names the starting thought; a question and the offer's buttons in one reply |
| 11 | Try it | A | 8.5 | Event and pattern, one useful new thing; "What, if anything,"; the last question dropped |
| 12 | "two texted sorry on the day… the other three said nothing" | B | 9 | The whole belief as one question; the opening ignores what they just said |
| 13 | "yeah. thats it" | C | 9.5 | Their feeling, their behaviour, an insight as a "can", one specific new thing |
| 14 | "i said no to the last two after work drinks. figured they were only asking to be polite" | D | 9.5 | C's link opens it; "could", their own evidence, all parts taken up |
| 15 | "idk. one good night and two polite invites doesnt undo years of it" | E | 9.5 | Doubt accepted in their words; a smaller belief in quotes; room for a no |
| 16 | "some people may want me around, ok maybe. the not always on the outside part i dont buy yet" | E | 9.5 | The held part said back first; the doubt not pressed |
| 17 | "ok yeah" | practical options | 9.5 | Builds on the doubt they kept; the second approach comes from stage C |
| 18 | "the drinks one. less exposed in a group. but ill probably talk myself out of it on the day" | practical | 9 | A small step for the exact obstacle; the opening mirrors |
| 19 | "yeah a short stay i can do. thing is i never actually found out…" | gather | 9.5 | What they now see first, then the plan in one sentence |
| 20 | "noticing that i say no first and then call it proof" | takeaway | 9.5 | Built on what helped; "trying again" in the feelings question |
| 21 | Feel better | conclusion | 8.5 | What they recognised, one exercise by title; no agreed step and not what they said helped |

Overall about 8.9 of 10.

## Findings

1. **Asking for the framework by name got a question and the offer's buttons in one reply** (reply 10): "Yes, we
   can try the framework, starting with that thought. How do you feel when you think about her saying she's busy?"
   with Try it, Tell me more and Keep chatting under it. They had already asked, and had to tap past a question that
   the next reply dropped. The reply also marked itself as stage "C" with no framework running. The reply check
   rewrote the question's wording once; that is the only reply it touched.
2. **Practical options came two messages after Keep chatting, unasked** (reply 8). `phase.after_turn` moves
   understand on to practical once the offer has been made and the reply sets `ready_for_steps`. The reply had set
   that signal from the want message (reply 6, where code refused the move because the offer had not been made). In
   run 5 the same loose signal changed nothing; here it changed the phase.
   **Corrected the same day: this is not a fault.** Lolly's email of 2026-12-02, point 2 (R221), asks that after
   Keep chatting MANI "work toward practical options and next steps", and muhammad's decision of 2026-12-08 says the
   conversation moves to the practical possibilities. Claude had flagged it, and recommended waiting for an ask,
   without reading either. What the run does show is in reply 9: "people always are when its me asking" was the
   belief coming back, and it was left alone. muhammad decided the same day that a belief which returns after Keep
   chatting is taken up in conversation, as it is after an ask for help stopped the framework.
3. **The offer named half the belief** (reply 6): the forecast, and not "not someone people want around". It also
   answered "is it worth trying" with a sentence of advice and ran to four sentences.
4. **Mirroring** in understand (replies 3 and 5) and once in practical (reply 18), against Reflective's own rule.
5. **The conclusion left out the step they agreed and what they said helped** (reply 21). Run 5's conclusion had
   both.
6. **"What, if anything,"** opened stage A's question in Reflective too (reply 11), so it is not a Directive habit.
   It appeared once here against four times in run 5.

## What this run does not show

- The practical phase's shape for a habit or how they see themselves.
- An outright ask for help in understand, a frustrated "I'm done", and anything that should bar the framework.

## Running it

21 chat calls answered; one more timed out and was asked again by the backend. One reply-check call. $0.54. A
typical turn took 10.8 s, the slowest 17.0 s. No other account chatted on the backend during the run.
