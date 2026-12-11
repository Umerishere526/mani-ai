# Automated run 5: a parent who shouted at their son, Directive, to the conclusion

2026-12-09. Branch `fix/practical-requests-wait-for-practical-phase` at `ea3d6c54`, local backend, no judge (removed
in `3e40d9d1`). Claude played the person in the chat-tester through a visible Chrome, read each turn's trace, and
scored each reply before sending the next message. One run of one scenario: an impression, not a measurement.

Conversation: `ef7a4d5d-c065-4b1f-9318-9bd94125fc0e` (account `user3`). Traces are kept 14 days.

## The brief, written before the run

A single parent, short lowercase messages. Last night they shouted at their 14-year-old son for being on his phone
at dinner; he said "you never listen anyway" and slammed his door, and left this morning without saying bye. They
have been working double shifts and are worn out. Their own father shouted all the time; they left home at 18 and
barely speak to him now. The belief: "im turning into my dad, and hes going to stop talking to me like i did with
mine." On the other side: most weeks they get on, he still shows them videos and they watch football on Sundays.
They want to talk to him without it blowing up, and to apologise without losing their say as a parent.

Moves made on purpose: Try it on the offer; the framework run to its end (the earlier runs stopped it at B); a belief
of their own stated at E; a step accepted and a belief stated in one message in the practical phase; Feel better.

## Result

**Both prompt changes of 2026-12-09 held in a style and a scenario they had not run in.**

- A belief they stated at E, "i guess one bad night doesnt make me him. he never tried to fix anything and i want
  to", was said back first: "One bad night doesn't make you your dad, and you want to address what happened when he
  never tried." The rule's copy in stage E had been removed (`a110d290`); the core rule carried it.
- "yeah i can do that. huh. my dad would never have sent a text like that. maybe im not him after all" accepts a
  step and states a belief, the case that went unsaid in run 3. The reply: "Maybe you're not your dad after all. You
  have a way to say sorry while keeping the dinner rule, and a follow-up if your son doesn't respond." Code's
  question followed.
- Neither script put a feeling in their mouth (`004c3c21`): both begin "I'm sorry I yelled".
- The framework ran from A to E with no judge, one stage a reply, each stage line once.

## Scores

As Claude rated them against the client's conversations.

| # | Their message | Where | Score | What worked, what failed |
|---|---|---|---|---|
| 1 | "rough night. i yelled at my son" | understand | 9 | Facts first, no "I'm sorry"; the opening line adds little |
| 2 | "he was on his phone at dinner again and i just lost it…" | understand | 9 | Picks up "again", reads the son as a "may", asks what was tried |
| 3 | "i ask him to put it away, he says in a minute… double shifts all week and im wiped" | understand | 8 | Good question; the two sentences before it hand the message back with no interpretation |
| 4 | "that i sound exactly like my dad…" | understand | 9 | Names what it means, does not argue with it, asks the fear |
| 5 | "that im turning into him. and my son is going to stop talking to me…" | understand | 9 | Want question once the stakes are heard; begins to dispute one reply early |
| 6 | "to be able to talk to him without it blowing up. and to say sorry without him thinking the rules dont count anymore" | offer | 9.5 | The want and the whole belief, recommended as Directive does |
| 7 | Try it | A | 8.5 | Stage line once, one new thing, no confirmation; the question adds little |
| 8 | "i asked him twice… third time i yelled" | B | 9.5 | The whole belief as one question: reason, conclusion, forecast |
| 9 | "yeah. thats exactly it" | C | 9 | No line on a bare yes; one specific new thing |
| 10 | "nothing. sat in the kitchen for an hour…" | C, staying | 8.5 | C's link with a real insight; "What, if anything," for the third time |
| 11 | "sorry. i wanted to say sorry and it wouldnt come out…" | D | 9 | Link opens the move; what happened kept real; both parts taken up; five sentences |
| 12 | "my dad never once said sorry… but i had ok days with my dad too" | E | 9.5 | The two-way fact said as given; asks where they stand before offering a belief |
| 13 | "i guess one bad night doesnt make me him…" | E | 9.5 | Their belief said back first, no feeling added; asks about practical options in their terms |
| 14 | "yeah i need that" | practical options | 8.5 | Her shape, scripts from their words; the two approaches are one message by two channels |
| 15 | "the text… but what if he just leaves me on read" | practical | 9 | Silence not read as proof, one follow-up line; does not say why the text suits them |
| 16 | "yeah i can do that. huh… maybe im not him after all" | gather | 9.5 | Belief first, then the plan in one sentence |
| 17 | "seeing that wanting to fix it is the difference between me and him. and having the text ready" | takeaway | 9.5 | Built on what helped; "fix it" became "make things right" |
| 18 | Feel better | conclusion | 9.5 | What they learned, what to do, one Library exercise by title, no question |

Overall about 9.1 of 10.

## Findings

1. **"What, if anything," opened four questions in five replies** (7, 9, 10, 11). A reader would notice it.
2. **The two practical approaches were one message by two channels** (reply 14): in person and by text, with scripts
   nearly word for word alike. Overlap was on the first handoff's list from the earlier runs and showed in run 4,
   where both scripts closed on the same sentence.
3. **Reply 3 gave their message back with no interpretation**, which Directive is meant to add.
4. **Reply 11 ran to five sentences**, against Directive's two to four.
5. **`ready_for_steps` is set early and often.** It was set on the offer (code refused the move), on the Try it tap
   and through the stages (code did nothing with it). Nothing went wrong; the reply's own reading of that signal is
   loose. Seen in both judge-off runs as well.
6. **The local Library has its exercises** (10 topics, 67 exercises): the conclusion named "Building Your
   Self-Awareness" and code accepted it. The handoff had said the table was empty.

## What this run does not show

- One run in Directive. Reflective has not run since `9c0033db`.
- No outright ask for help, no Keep chatting, no "I'm done", and nothing that should bar the framework.

## Running it

18 chat calls answered; two more timed out and were asked again by the backend. $0.44. A typical turn took 10.9 s,
the slowest 17.0 s. No other account chatted on the backend during the run.
