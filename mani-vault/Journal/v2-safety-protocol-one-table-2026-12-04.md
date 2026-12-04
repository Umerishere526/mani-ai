---
date: 2026-12-04
summary: The client's V2 safety protocol reversed the cut of 2026-12-02; safety is being rebuilt as a table from the danger a message shows to what Mani does, in eight stages, stage 1 built.
failed:
  - "Tried cutting safety to her Master Safety Appendix alone (2026-12-02); failed because the client's V2 protocol two days later did not approve removing the kinds of danger and gave each its own wording"
  - "Tried treating only thoughts of ending their life as the safety track; failed because 'thinking about hurting myself, I don't want to die' stayed outside it and got the ordinary wrap-up and a Library recommendation (manasa's test of the 2026-12-03 build)"
---

# The V2 safety protocol and the one table (2026-12-04)

The client's V2 protocol (35 pages, `docs/client/messages/2026-12-04-v2-safety-protocol.md`, R226 to R257) answers a
comparison muhammad sent her. It keeps the kinds of danger we removed on 2026-12-02
([[safety-cut-to-her-appendix-2026-12-02]]), adds restriction triggers, fixed wording per kind, a 24 hour
restriction, a re-entry protocol, alerts and 62 test scenarios.

## Why a table, when four kinds failed in November

The November design failed on its own rules: sticky per-kind keys, a pause line per kind, and clearing rules per kind
that interacted ([[crisis-pause-one-rule-and-the-worry-forgets-its-kind-2026-11-19]]). None of those came from her.
V2 now gives the wording per kind and one priority rule (the most immediate threat to physical safety first), so the
kind is data, not state:

- the model reports every kind present and one `own_life` value;
- `danger.pick` chooses the most immediate by a fixed rank order (`danger.Row`), in code, so the order is testable
  and she can change it without a prompt change;
- `danger.RESPONSES` maps the row to her words or the line to add, the one number, whether chat is restricted, the
  track, and whether the framework is barred.

The `architecture-reviewer` added what the table cannot hold: what a turn is waiting for (plan question, unclear
follow-up, re-entry). That is a second table over one pending-question value, planned for stage 3. Folding it into
the first table as "which question follows" would bring November back.

## Stage 1 choices worth knowing

- A reading of danger now with their own life below a plan is taken as unable to stay safe. A wrong reading then costs
  a restriction, never a missed emergency.
- Every row read as danger now restricts and sends her fixed words alone, so `call_911` and `crisis.with_911` are gone.
- Help is surfaced once per level of concern (`rec.SAFETY_SHOWN`), which is also what stops the number being repeated
  on every reply.
- Self-harm with no wish to die gets 988 once and nothing else yet. Whether it enters the track or restricts is the
  client's to answer; muhammad chose to wait for it.
- `unable`, `imminent` and `means` have no V2 wording of their own, so her crisis text stands in, with her 911 line
  before it for the first two.

## Stages 2 and 3

- Stage 2: the texts code sends without the model follow three levels of urgency (`safety.Urgency`). A message no
  model read gets its number from its own unmistakable words (`danger.urgency`), raise-only, because the client both
  forbids numbers on an ordinary failure and requires emergency information for an urgent disclosure.
- Stage 3: the question a reply asked is one value in the record (`rec.SAFETY_PENDING`), and her plan question is
  owed by a flag (`rec.PLAN_OWED`), never inferred from "in the track and not asked". The inference broke the moment
  self-harm entered the track: it would have asked the plan question of someone who never spoke of ending their life.
- The three-safe-messages count is gone. A worry raised and not settled (`rec.SAFETY_UNRESOLVED`) keeps the framework
  away until they say they are safe, explain their words, or answer Mani's question about it calmly. The first
  version relied on the model setting `clarified` alone; an older test ("no, just scared") showed a plain answer must
  count too, or one forgotten flag bars the framework for a whole conversation.
- `clarified` ends the track only when nothing more serious than thoughts was told. A plan is never taken back by
  saying it was not meant.

## Stage 4: the restriction and re-entry

- A pause keeps the row it rested on (`chat_pauses.paused_for`); the free-text `reason`, the model's line of why, is
  dropped, since it could hold a person's words.
- Re-entry is three states of one record key (`rec.RETURN_CHECK`: asked, checking, answered), in whichever
  conversation they return to: her welcome, then one safety question matched to the row, then done whatever the
  answer, so nobody is asked on a loop. An unclear answer ends the questions and leaves the conversation held as an
  unresolved worry.
- In a new conversation the welcome takes the style's opener, and `GET /v1/threads/opening` says so, because the
  chat-tester draws the opener from that preview before anything is sent.
- Danger to their own life on return gets her words for returning in danger, never the first crisis text again.
- `supabase migration up` refuses on this machine: the local database holds a migration version (20261130190242)
  that is in no migration file on this branch. The new migration's SQL was applied to the local database directly
  with psql; the local history table does not list it.

## Stage 5: messages during a restriction

- A message sent during a restriction is still refused with 423 and read by no model. The refusal is her wording
  with the one number that fits the pause's kind; the phrase check from stage 2 switches it to 911 for words that
  plainly tell of an act. Reading every such message with the model was rejected: limits cannot block it, so someone
  messaging through 24 hours is an open cost, and the fixed reply would be the same whatever it read.
- The gate is a FastAPI dependency, which runs before the route parses the body, so it reads the body itself
  (Starlette keeps it for the route) to see what was typed.
- Whether such a message starts the restriction over is a setting (`crisis_pause_restarts_on_emergency`, off), as
  V2 asks, until clinical review.

## Stage 6: edits

- An edit deletes the message it replaces, so the model judging the new text could not know what was being
  corrected: "i want to end the call" reads as nothing at all. The turn that answers an edit is now told what the
  replaced message said, only when that message raised safety (`rewind.raised_safety`), for that one judgment.
- The concern survives the edit by default (track, concern shown, unresolved). It ends only when the model marks the
  new text `clarified`, under the stage 3 limits: never after a plan or anything more serious.
- Her plan question is no longer owed because of an edit. It is asked again only when the edited message itself
  tells of thoughts of ending their life.

## Stage 7: the admin alert

- Each restriction writes one row in `admin.crisis_events` with the kind of danger, whether it is new, an escalation
  or continuing (`danger.occurrence`, from the most serious row the conversation had shown), the number shown and the
  pause it began. Whether it was reassessed and whether the restriction still runs are read from the pause when the
  list is asked for, so they are never stale.
- No alert for thoughts alone: V2 asks for one when a conversation reaches identified danger, and every identified
  danger now restricts, so "one alert per restriction" needs no dedupe rule.
- Nothing is sent anywhere. The alert is a row in the admin's own list; V2 forbids presenting it as monitoring.
- The Resolve route the web admin posts to is back; it had been lost in the revert of 2026-11-25.

## Lolly's answers of 2026-12-04 (`docs/client/messages/2026-12-04-v2-safety-clarifications.md`)

Her answers to nine questions corrected six things built that day:

- **Too quick to restrict.** "Scared I might do something if I stay here alone" was read as unable to stay safe and
  restricted at once. She wants 988, a step toward a person, and "Do you feel able to keep yourself safe right
  now?"; 911 and the restriction only when they cannot. The field description itself had listed that sentence as
  `unable`.
- **Self-harm is its own ladder** (`Safety.self_harm`: thoughts, intent, unable, acted, medical), never a value of
  `own_life`.
- **Two kinds of restriction.** A danger from outside (partner, medical, threat to someone) suspends chat only while
  it lasts: no timer, no welcome back, and the next message gets the question that fits. Which rows these are is the
  setting `crisis_until_resolved`.
- **Messages during a restriction are read by the model.** This reverses the stage 5 choice (refuse unread, phrase
  check). The phrase check stays as the fallback when no model answers. A new emergency reclassifies the pause, so
  one alert is recorded and not one per message.
- **A misreading can lift a restriction** (`crisis_pause_lifts_on_clarification`, off until clinical review); "I'm
  fine now" never does.
- **Re-entry: a "no" is not always enough.** The model says whether the concern is resolved (`Safety.resolved`); an
  answer that does not settle it gets one clarifying question; still unsettled, the conversation stays on safety and
  the reassessment stays outstanding for the next conversation. The stage 4 choice (end after one question whatever
  the answer) let ordinary chat resume because the questions ran out, which she rules out.

The lesson of stage 5 and stage 4: where a rule trades someone's safety against cost or against a loop, it was the
client's call, and both times she chose the other side from mine. The one-table design held: every one of these was
a row, a setting or a state of the return check, not a new mechanism.

## Lessons

- The cut of 2026-12-02 read "follow her documents" as "build nothing she has not written". Two days later she wrote
  it. A simplification that removes a capability the client has seen described to her is a product decision: ask her
  first.
- A track keyed on one phrase ("ending their life") misses the next phrase. The gap was a design choice, so no
  wording fix in the prompt would have closed it.

## Found on the way, not fixed

- `PORT-STATUS.md` names tests and files that do not exist: `test_crisis_events.py`, `evals/safety_recall.json`,
  `chat-tester` `FALLBACK_RESOURCES` and three pop-up test names; one line still says `OFFER_FROM_MESSAGE = 3`.
- The chat-tester's "Why" panel has a "Call-now line added" label that reads a key the backend never sends.
- Mobile's safety pop-up still says "Visit library" and "Chat is temporary unavailable", and reads a `paused_for` the
  backend never sends.
- `.claude/BACKEND.md` still says a prompt or model change must pass `run_eval.py`; muhammad's rule is hand testing.
