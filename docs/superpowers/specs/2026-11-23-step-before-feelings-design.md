# Design: the next step comes before how they feel

Date: 2026-11-23. Approved by muhammad ("A, please go ahead"). On `feat/framework-as-chat`. Evidence:
[the presentation-freeze review](../../reviews/2026-11-23-presentation-freeze-directive.md) (live Directive chat, 6.0).

## Why

The person said three times what they wanted (to do Thursday without dread). After the new belief MANI asked "How do
you feel now", because code required that question there; the step would only have come a turn later. The person had
just said "still scared about thursday tho". Other findings traced to their causes:

- Readings stated as fact, grading the person, recycled phrases: copied almost word for word from the prompt's own
  Directive example ("Fair to you, and true to what happened"; "You want back in, and the thought… is keeping you out").
- Feelings skipped: the path's layers go from what happened to what they tell themselves, with no layer for what it
  felt like, and no example shows a named feeling answered.
- The offer with no word on what it is: the buttons were there, but the person typed "try what exactly".

## What changes

**The order after the last stage (code).** New belief → next step → how they feel → close.

1. The reply to the new belief acknowledges it and begins the next step. Code opens `next_step`, records the set as
   finished, shows no buttons. The safety question, when one is due, still comes first.
2. The next step is worked out over as many turns as it takes, aimed at what they said they want.
3. When the reply sets `finish` (step agreed, none wanted, or they moved on), or on their fourth message there, code
   opens `feelings_check` and shows the client's three buttons; the reply asks how they feel now.
4. Their answer, tapped or typed, gets a warm reply that asks nothing; code retires the set and shows the closing
   buttons.

A held turn changes nothing, as before. An edit restores the phase before the edited turn, as before.

**The prompt (Fable writes, Opus reviews).** The rules and all three example conversations follow the new order. A
feeling layer between what bothers them and what it makes them think; a named feeling is answered before anything
else. Every example line is cleaned of the faults the model copied: no reading as fact, no grading, the event never
made bigger or smaller, no recycled images. The offer says in a few plain words what it is, still without a name.

## Conflict with the client

R111 (2026-11-18): "E ends on the new belief; then MANI asks how they feel now… before the close." The question and
her three buttons stay, and still come before the close; the next step now sits between E and the question. Recorded in
`docs/client/requirements.md` as muhammad's call (text shown to him first). She has not been told.

## Testing

Unit and integration tests for each move of the new order, written first. muhammad tests live in the chat-tester with
the review's scenario, including its turn 17 ("what do I actually do").

## Approaches considered

- **Keep the order, fix only the wording** (never ask how they feel when they just said): the step still waits a
  turn behind a question the person did not need. Rejected by muhammad.
- **A second model checking each reply:** not yet. The faults in this chat trace to example lines the model copied;
  removing them is the direct fix. Revisit if the same faults appear with no example to copy from.
- **Step first, feelings last (chosen):** matches the "invisible at work" target, and the feelings question becomes the
  natural end of the session.
