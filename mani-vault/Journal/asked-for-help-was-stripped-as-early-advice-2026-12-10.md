---
type: journal
date: 2026-12-10
tags: [journal, chat, reply-repair, check, practical-requests]
summary: "In the understand phase the early-advice repair removed help the person had asked for outright, because a reply that gives a request in full records none open; the check now also reads signals.asks_for_help."
failed:
  - "Tried telling asked-for help from unasked advice by request_open alone (the early-advice check of 2026-12-03); failed once request_open was defined as empty when the reply gives the request (2026-12-08): a full answer to an outright ask looked the same as advice nobody asked for, and the repair removed it."
  - "Tried reading the miss as a slip by the model, from the reply and its why_now alone; wrong because the trace's reply_checked showed the model had written the words and code removed them. Read the whole trace, reply_checked included, before blaming the model."
  - "Tried the rule 'when a question changes direction, begin it with a few words on what it is for'; not followed in two short chats (eight replies, two clear changes of direction). Her own lead-ins all hold back something the person expects ('Before we work on a strategy, ...'), which is a narrower trigger. Not reworded yet."
---
2026-12-10

# Help they asked for outright was taken out as early advice

Found while testing something else: two short Reflective chats run over Playwright
([[automated-chat-run-in-visible-chrome-2026-12-09]]) to see whether MANI would lead into a question that changes
direction ([[questions-anchored-to-their-situation-2026-12-10]]). It did not, in either chat.

## What the first chat showed

"Can you just tell me what to say to him next time?", in the understand phase, got one sentence and another
question. The reply's `why_now` said "After giving the requested words". Asked again, MANI said "I should have given
you the words" and gave three options.

The trace had `reply_checked` set to the early-advice instruction: the model had written the words, and the repair
call removed them. `check._advises_too_early` named a reply as unasked advice when its move was `help` and
`request_open` was empty. `request_open` is empty when the reply gives the request, so the exemption held only when
MANI answered an outright ask incompletely. Nothing kept the request either, because the original reply had given
it.

It bites only on the first reply after an outright ask in the understand phase. Inside the framework the check does
not run, which is why the client's relationship chat (the text message asked for at B) never showed it.

## The fix

The check also reads `signals.asks_for_help`, the model's own reading that the latest message asks outright for
practical help. No phrase is matched in code. `decide` already trusts the same signal to end a framework early.
`test_help_they_asked_for_outright_is_never_taken_out_as_early_advice` in `test_check.py`.

Seen once after the fix: the same message got the words in that reply, with words for when he pushes back, and
`reply_checked` was empty.

## Lesson

Two fields written five days apart disagreed about what an empty value means. When a check reads a field the model
fills in, read that field's description as the model is given it, and again whenever the description changes.

## The lead-in, reworded the same day

The rule now reads: when your question holds back something they are expecting next, begin it with a few words that
say so. Two attempts to see it: "I want to work out how to deal with him" was read as an outright ask and answered at
once, so nothing was held back; "I think I should just quit my job. Should I?" got "I can't tell you whether it's the
right choice without knowing what's behind it", a sentence before the question, not a clause inside it. The purpose
was met once; whether the rule caused it is not known.

That landlord reply passed the early-advice check because of the fix above: the model marked it an outright ask.
Fair here, and the case to watch.

## Open

- The lead-in has not been seen in her "Before we..." form.
- Pressed twice for a decision, a Reflective reply ran two bullet points together on one line.
- A model that marks a message as an outright ask when it is not would now pass unasked advice. Not seen.
