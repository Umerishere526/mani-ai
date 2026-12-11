---
type: journal
date: 2026-12-11
apps: [backend]
tags: [journal, prompts, cadence, supportive, client, way-of-working]
summary: "Supportive now always shows the acknowledgement, because her Supportive threshold chats keep one short warm line through to the conclusion and hiding it after two replies hid that line. What each wording did in three reruns, and four markdowns that were wrong against her chats."
failed:
  - "Tried hiding the acknowledgement in Supportive after the second reply, like Directive; failed in two chats because the model put Supportive's warm lines, its response to something heavy and 'I'm glad you feel better.' in that field, and all were hidden. Her Supportive chats have such a line on most replies."
  - "Tried telling Supportive 'Your acknowledgement is always shown'; failed in the next run because the model then wrote one on 15 of 17 replies, 8 built on 'painful' or 'hurt'. 'When you write an acknowledgement, it is shown' brought it back to 11 of 18."
  - "Tried the rule 'never the feeling word your last reply used'; not followed in one run ('painful' opened two replies in a row twice). The model does not track its own last line from a wording rule. Not removed, not yet backed by a fact from code."
  - "Tried scoring four things down that her threshold chats do themselves: disputing a harsh self-judgment in Phase 1, MANI making the counterpoint at D, asking at A what they want, and a Supportive conclusion with no learned line. Read her chat in that style before calling something a fault."
---

2026-12-11

Follows [[acknowledgement-is-its-own-field-2026-12-11]].

## What changed

`reply.shows_acknowledgement` returns true for Supportive in every reply (`ALWAYS_ACKNOWLEDGED_STYLE`). Directive still shows the line in the first two replies and Reflective never. One line in `style_supportive.md` says what the line is for (warmth or understanding for what they just said), what it is not (their facts said back), that the text does not repeat it, and that a belief said back comes first.

## Why

Her workplace and personal Supportive chats open most replies with one short warm line, from the first reply to "I'm glad you're feeling better." at the conclusion. Her email of 2026-12-11 asked for the "I heard you" summaries to stop after the first or second exchange. I read the two as compatible (she objected to say-backs, not to one warm sentence); that reading is mine and she has not confirmed it.

## Three reruns of the same Supportive chat

| | Shown, no wording | "always shown" wording | Reworded |
|---|---|---|---|
| Replies with the line | 11 of 17 | 15 of 17 | 11 of 18 |
| Only her facts said back | 2 | 0 | 0 |
| Line and text overlap | 2 | 1 | 1 |
| Built on "painful" or "hurt" | 3 | 8 | 6 |

## Found on the way, not fixed

- A code check (`own_repeat_removed`) took "Remember, you can care and be afraid at the same time." out of a conclusion because MANI had said those words when it said her belief back. The conclusion's closing line is likely to reuse the belief, so this check and the conclusion pull against each other.
- The question at B runs 32 to 55 words with several beliefs in it; hers is under 20 with the context in a sentence before it.
- Supportive's prompt is 30,044 of 30,050 characters and its ending reply 32,499 of 32,500. The next Supportive rule needs repetition removed first or a higher limit.
- muhammad's remark the same day: things meant for all styles get built for one. The test `test_every_style_acknowledges_with_something_of_its_own...` holds his ruling of 2026-12-04 that quality rules live in the shared prompts. "Never their facts said back" and "the text does not repeat the line" are now in the Supportive file as well as, in other words, the shared Cadence; if Directive shows the same faults in its first two replies they belong in the shared prompt.
