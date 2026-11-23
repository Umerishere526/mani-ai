# Design: MANI uses the conversation to decide what to say next

Date: 2026-11-23. Approved by muhammad ("yes go ahead with your recommendations"). On `feat/framework-as-chat`.
Evidence: the client's three Directive tests of 2026-11-23 (`docs/client/messages/2026-11-23-*.md`), run on the
hosted version, before any of this branch.

## Why

Her words: "MANI does not simply have a memory problem. She has a problem with using the conversation's history to
decide what to say next." Thanksgiving had not happened yet and was asked about as past; after she returned to
Thanksgiving MANI went back to her friend; "we went off topic" changed one reply; "About her stronger. About
Thanksgiving really scared" was not picked up; the set kept disputing what she thought of her boss after she said it
missed the point; a decision was called a new belief; "Still a bit tired" was offered to someone who never said tired.

Code carries from turn to turn: MANI's notes, its reading of the moment, the readings they rejected. Nothing holds
what they came for, what they are on now, or a redirection.

## What changes

### Code

1. **What they came for and what they are on now.** The reply's `route` gains `came_for` (what they came to talk
   about, a few words, kept unless they change it, with `came_for_when`: `past`, `now` or `ahead`) and `on_now` (what
   they are talking about in their latest message). Code stores them with the route and hands them back in the route
   line before every reply. Code acts on neither.
2. **A redirection holds.** `rejected` gains the kind `redirected`: they told MANI to leave a subject or come back to
   one ("we went off topic", "that's not what I asked"). Code keeps it for the rest of the conversation with the
   misreads and reads it last before every reply: leave that subject unless they return to it.
3. **The answer to how they feel.** Their answer always retires the set. The closing buttons show only when the reply
   sets `finish`; when their answer says something is still hard, the reply says what improved and what is still open,
   picks that up, and no closing buttons show.
4. **The feeling buttons** become Better / Clearer / About the same / Still struggling (muhammad, 2026-11-23, after the
   client's point 14: fit the question, add no state they did not mention, a way to say it has not helped).
5. **I need an example** is answered by the model for someone in a situation like theirs, in the shape of the client's
   own example, which stays in `abcde.md` as that shape. It never writes the person's own answers for them.
6. **ABCDE's first stage, for something still ahead,** asks what goes through their mind when they picture it, never
   for a past time; for something that has happened it stays one specific recent time.

### Prompt (Fable writes, Opus reviews)

- The two route fields and the `redirected` kind; what happened, what is happening and what is still ahead are kept
  apart.
- Step out of a set that is not helping: when they say a question misses the point, or what matters is something the
  set does not fit, leave it (`stop`) and stay with what matters.
- A decision is not a new belief: recognise it and help them think it through.
- Wanting to do better is not self-criticism to dispute.
- When they say they are leaving, a short goodbye that asks nothing.
- After the set, name what improved and what is still open, and return to what they came for.
- American spelling in rules and examples.

### Outside the code

Developer mode is switched off on the hosted chat-tester, so the "Why" panel does not show (a setting; muhammad).

## What does not change

One model call per turn (the example tap becomes a model turn), the safety section, the offer conditions, one stage
per reply.

## Testing

Unit and integration tests first for each code change. Then her three openings run live on the branch, three times
each, read against her points (spend approved by muhammad first).

## Approaches considered

- **Prompt lines only:** the faults are about what MANI knows when it writes; a rule cannot hold a redirection or the
  original concern across twenty turns. Rejected.
- **A second model tracking the conversation:** doubles the calls; not needed to carry three short facts. Not now.
- **Three small things code carries and hands back (chosen).** Risk: they rest on fields the model fills, so code acts
  on none of them; they are memory, not guarantees.

## Not fixed by this

Consistency from chat to chat. The live runs measure it.
