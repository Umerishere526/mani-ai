---
type: journal
date: 2026-11-23
tags: [journal, prompt, examples, review, framework]
summary: "A live Directive chat reused the prompt's own example lines almost word for word, faults included; reviewing every example line, replaying a real chat, and checking the lines code sends is what caught it."
failed:
  - "Tried reviewing the prompt three times by its rules; failed because the faults sat in example lines, which the reviews read less closely than the rules, and the model follows the examples"
  - "Tried asking how they feel straight after the new belief; failed because the person had just said how they felt and wanted a step, so the step waited a turn behind a question they did not need"
  - "Tried saying back each stage the chat already answered and checking it fits; failed because the offer already requires the belief, the cost and the want, so the set opened on recaps of what they had just confirmed"
---

2026-11-23

# The model copies the examples

The 2026-10-29 lesson, a third time ([[a-session-not-a-set-of-rules-2026-10-29]],
[[a-target-and-a-calibrated-reviewer-2026-11-23]]): the model follows the prompt's examples more than its rules, and
it copies their faults with them.

## What happened

muhammad ran a live Directive chat on the prompt of that morning
(`docs/reviews/2026-11-23-presentation-freeze-directive.md`, 6.0 by the reviewer, who says its per-turn scores are
likely generous). The replies reused example lines from `mani.md` and from the lines code sends:

- The Directive example had "Fair to you, and true to what happened". MANI said "That's fair to you, and it's what
  happened". That grades the person.
- The example offer stated a reading as fact; so did the live offer.
- ABCDE's question bank for the last stage had "how do you feel now" as an example question. MANI asked it right
  after the person said "still scared about thursday tho".

The prompt had been reviewed three times by Opus before its commit (`1ed099d`). Those lines passed, because the
reviews checked the rules more than each example line.

## What worked

- Reviewing every example line against every fault on the list, not only the rules.
- Replaying a real chat against the prompt and tracing each bad reply to the line it came from.
- Checking the lines code sends beside the prompt (the facts, the framework guide's example questions). They come
  last in what the model reads, and they win over the prompt.

`a012e27` cleaned the example lines; the design is
`docs/superpowers/specs/2026-11-23-step-before-feelings-design.md`.

## Two design lessons from the same chat

- **The step comes before the feelings question.** The person said three times what they wanted (to do Thursday
  without dread). After the new belief they were asked how they feel, and the step would only have come a turn later.
  The order is the new belief, a next step worked out together, how they feel, the close.
- **The offer's conditions already answer the first stages.** A set is offered only once the chat holds the belief
  or fear, what it costs and what they want. So when the set starts, its first three stages are mostly answered, and
  "say it back and check it fits" gave a recap per stage of what they had just confirmed. A stage the chat answered
  gets one short line and the reply goes to what is missing; nothing they confirmed is checked again
  (`docs/superpowers/specs/2026-11-23-works-as-a-therapist-design.md`). That the recaps came three in a row is this
  session's account; no review file records the count.

## Limits

- No browser round and no scoring was run on the final prompt. The framework-as-chat design's round, with its pass
  mark, was not run.
- muhammad tests the chats live himself. The two live chats on record both came before the last prompt changes.
- Whether the cleaned examples stop the copying is not shown yet.

## 2026-11-23: the route measurements that left PORT-STATUS

The Decision in force on the route was rewritten for the reading of the moment (`situation`, `core`,
`core_confirmed`, `wants`), and the measurements of the earlier route with its many fields left the entry. They are
kept in [[mani-circled-one-subject-and-had-no-route-2026-11-19]] under "Numbers": on its final prompt against
`4d10562`, judged by Sonnet 5.5 at medium, rule cases 159 to 174 of 210 and Supportive and Reflective quality 3.08 to
3.05; driven chats judged blind, 12 against 11: circling 6 to 8, re-routes 8 to 12, goal 10 to 12, relating 5 to 3,
suggestions only when needed 10 to 9, pace 10 to 12.

The entry also listed known gaps, which that note holds only in part: relating; the circling left, mostly inside the
set and around the offer; Directive saying the belief back inside the set; Directive stating readings as fact.

These figures describe a route that no longer runs. They are history, not a baseline for the route of today.
