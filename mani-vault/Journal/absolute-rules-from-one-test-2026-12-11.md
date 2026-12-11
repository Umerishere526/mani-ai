---
type: journal
date: 2026-12-11
apps: [backend]
tags: [journal, abcde, prompts, client, way-of-working]
summary: "Lolly's email of 2026-12-11: E is complete once the belief is accepted, even when the feeling remains; four rules written on 2026-12-10 from single tests were absolutes that remove judgment, and were reworded; every test finding is sorted and checked against her specifications before a rule is proposed."
failed:
  - "Tried turning one test observation into an absolute rule four times on 2026-12-10 (questions limited to their situation, the new belief covering every belief from D, E lasting until a belief feels true enough, 'not sure' always answered with a possibility); Lolly rejected all four on 2026-12-11 because they remove contextual judgment and risk the rigidity and extra questions we were removing. Sort the finding and check her specifications before proposing a rule."
  - "Tried giving a smaller belief whenever the feeling stays after the belief is accepted, on Claude's own reading where her threshold chats were silent; manasa and Lolly both rejected it: thinking and feeling do not change together, and an accepted belief ends E. Where her documents are silent, ask before building."
  - "Tried telling muhammad the judgment wording would be shorter than the absolutes it replaced; it was 237 characters longer and the limit rose from 29,500 to 29,750. Measure before saying which way the size goes."
---
2026-12-11

# Absolute rules from one test

## What happened

muhammad sent manasa an explanation of the E correction of 2026-12-10
([[stage-e-ended-on-the-first-answer-2026-12-10]]). She confirmed the correction and drew a line we had missed: a
person who still holds part of the old belief is not the same as a person who accepts the new belief while the
feeling remains. She passed the second case to Lolly.

Lolly answered the same day, and went further than the question. Both emails are in `docs/client/messages/`
(2026-12-11), with R372 to R381.

## What she decided for E

- Accepting the new belief completes E. No emotional shift is needed.
- A feeling that remains is acknowledged: feelings can take time to respond to a change in thinking.
- No smaller belief, no change to the accepted belief, no questioning it, no return to the emotion unless they ask.
- MANI asks permission to bring practical options for what they still feel.

manasa's own sentence, "the feeling that I have to keep proving myself", was a part of the old belief, not a
feeling. A "feeling that" they must do something is a belief; anxiety that stays is a feeling.

## What she said about our rules

Four rules from one day's work were absolutes. Each came from one chat:

| Rule of 2026-12-10 | Where it came from | Now |
| --- | --- | --- |
| A question asks about one of five things; never what a feared outcome would mean | muhammad's investor-meeting chat | A question is clear from the start; nothing limits its purpose |
| The new belief answers every part of the belief D worked on | the same chat, Claude's proposal | It answers the central belief; a connected belief they do not raise is left |
| E lasts as long as it needs, ending on "true enough" | manasa's workplace test | E ends when they accept, decline, or are still unsure after a doubt was answered |
| "Not sure" gets a possibility | manasa's workplace test | Judgment: a clearer question, encouragement, a possibility, or leaving it there |

What was kept: "what is at stake" counted as heard (it stops a repeated question), connected beliefs explored
together ([[questions-anchored-to-their-situation-2026-12-10]]), and the smaller belief for a doubt about
themselves, which comes from her personal threshold chat.

## How to work from here

- Sort a finding before proposing anything: a conversation error, a misunderstanding of the framework, a personal
  preference, a style inconsistency, a matter of contextual judgment, or an engineering issue. Only some of these
  call for a rule.
- Check `backend/docs/specs/` and her threshold chats before wording a rule, and say whether the wording is a
  principle or an absolute when showing it to muhammad.
- Her threshold chats are reference conversations, not scripts.
- A safety change is checked against the V2 protocol before it is built. Two changes of 2026-12-10 rest on
  muhammad's reading ([[fear-of-acting-read-as-thoughts-2026-12-10]]); a message asking Lolly to confirm them is
  drafted and not sent.

## Seen live

One Reflective run on 2026-12-11: belief accepted with tension and embarrassment remaining. MANI said the belief
back, said feelings can take time to follow a change in thinking, offered no smaller belief and asked whether they
wanted practical ways to manage it; on yes the framework closed and one step began. The other reworded rules were
not exercised.

## Open

- E's end condition first said "still unsure after you answered a doubt once". muhammad ruled on 2026-12-10 that a
  count is a gate, so on 2026-12-11 it was reworded to "still unsure after their doubt was answered", with no
  number. Not seen live: watch whether E leaves too early or stays too long.
- One reply in that run got no answer from the model for 45 seconds and the fallback line was shown; the same
  message sent again worked. Cause not found.
