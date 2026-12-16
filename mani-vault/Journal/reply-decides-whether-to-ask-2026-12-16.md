---
type: journal
date: 2026-12-16
tags: [journal, cadence, questions, client-feedback, design]
summary: "Manasa, 2026-12-16 (R443): MANI decides first whether a reply needs a question. Traces showed it asked on 101 of 101 free replies before the framework; the reply now states what the answer would change (answer_changes) before any question. First live run: no change, 9 of 9 free replies still asked."
failed:
  - "Tried allowing a reply to end without a question by a sentence in mani.md alone (2026-12-15); in 320 local replies of 2026-12-15 every reply before the framework that was free to ask still asked, because the reply's fields were built around a question and why_now only ever justified the one chosen."
  - "Tried a field the reply fills before any question (answer_changes: what is unclear and what the answer would change); in three chats up to the offer on 2026-12-16 all 9 replies free to ask still asked, and the field was filled with a justification each time ('would clarify what is at stake'), as why_now was. The questions come from the areas to understand before the offer, not from the field's wording."
  - "Tried verifying with the three scripted chats up to the offer; they hold neither of her cases (a direct request, a concern already made clear), so the run could not show the change working. Pick the test from the behaviour asked for, not from the scripts on hand."
  - "Tried rewording the understand phase's own sentences to her test (the areas 'guide your judgment', ask only when it could change the understanding of the belief or the fit, a named fear 'taken up' not 'asked about'); in two chats the same replies still asked, one with nearly the same question. Two wording changes in one day did not move a question before the offer; a direct request was the only case that changed. Stop rewording: the patch limit is reached."
  - "Tried recommending that 'still gives them somewhere to go' be dropped as our own addition; wrong, it is Manasa's (email 2 of 2026-12-15: not 'leaving the individual responsible for moving the conversation forward'). Grep her messages before calling a clause ours."
  - "Tried telling muhammad the run-of-questions line was the only push against asking; the code showed it applies only after the conclusion and was off in Directive, so it appeared in 0 of 393 calls. Read where a fact is sent before saying what it does."
---

2026-12-16

# The reply decides whether to ask before it writes a question

## What she asked

Manasa's message of 2026-12-16 ([[2026-12-16-manasa-how-a-reply-ends]] in `docs/client/messages/`, R443 and R444):
the change is in how MANI decides whether a reply needs a question at all. Ask one focused question only when
something is still unclear and the answer would change how MANI helps. She will mark two or three turns herself.

The rule that a reply may end without a question was already a decision (2026-12-15). The behaviour did not follow it.

## What the traces showed

320 replies from the local chats since 2026-12-15 13:30 (which prompt version each ran on was not checked):

- Understand: 130 replies, 101 asked. The 29 that did not are all the framework offer, where code forbids a
  question. So MANI never chose, by its own judgment, to end without one.
- In all 7 replies to a direct request (wording, what to say) it gave the help and still added a question.
- `why_now` always justified the question picked; no entry weighed leaving it out.
- Most questions walked the areas the offer needs (what they fear, what is at stake, what they tried, what they
  want), one per reply.
- Inside the framework 106 of 108 asked, which is the design and matches her threshold conversations.

## What changed

- `reply.Question.answer_changes` replaces `why_now`: what is still unclear and what their answer would change,
  written before any question; empty means the reply asks nothing. Code does not read it.
- `mani.md`: the question paragraph opens on the decision; "never stop asking" became "never by itself a reason to
  ask nothing".
- The three style files no longer say "and one question" in the Length line.
- The run-of-questions line after the conclusion now counts in Directive too.

The run line was not extended to before the framework: that was tried on 2026-12-03 and gave advice in understand
and a reply that left them nowhere (`test_while_the_conversation_works_through_her_phases…`). It counts replies and
ignores what the person said.

## First live run (same day)

Three chats up to the offer, the scripts of 2026-12-15, $0.40. Offer at their 4th message in each, as before. All 9
replies before it asked, and `answer_changes` read "would clarify what is at stake", "will shape how to help". Each
question went to an area the understand phase lists (what happened, what is at stake, what they want). The fallback
proposed to muhammad, code dropping a question when the field names no change, cannot work: the field is never empty
and code cannot judge its text.

## Second live run: her two cases (same day)

Two chats, $0.24, one each: an impression, not a measurement.

- **A direct request (Directive, a text for a landlord):** three replies, each gave what was asked and asked nothing.
  On 2026-12-15 all 7 such replies added a question. Which part of the change did it (the field, or the reworded
  paragraph and Length line) is not known.
- **The worry laid out in two messages (Supportive, a mother's nightly calls):** four replies, none asked. But none
  moved the conversation either. Reply 1 was one sentence, because the early-advice repair removed what MANI wrote.
  From reply 2 the framework was set aside (`declines_examining`), read from the script's own line "I'm not asking for
  a plan right now", so no offer came even when she stated "a good daughter is always available". Reply 3 only said
  her message back. With no question and no offer, nothing gave her somewhere to go, which is the fault her email of
  2026-12-15 names ("leaving the individual responsible for moving the conversation forward").

The script's line confounded the second chat: whether MANI goes passive when the framework is still available is not
known from it.

## Third live run: the second chat without the script's line (same day)

$0.12, one chat. With the framework available MANI was not passive: reply 2 asked one question and reply 3 offered
ABCDE at her third message. So the passivity in the second run came from the framework being set aside on the
script's own sentence.

Reply 2 is the case in her first example (the worry about a boundary already explained) and MANI still asked: "What
do you worry might happen for your mum if she became lonelier?", with `answer_changes` "would help clarify the
concern" and `at_stake` reported unknown. The line sent on that turn was `OFFER_WHEN_IT_FITS`, so the question came
from the understand phase's list of areas, not from `OFFER_CONSIDERS`. Reply 1 gave wording she had not asked for,
and this time the early-advice repair did not fire (it did on the same message in the second run).

The fourth message failed on a provider error and a timeout, after the offer; it was not resent.

## The understand phase's own sentences (same day, muhammad approved)

The same symptom was reported on 2026-12-11, 2026-12-13 and 2026-12-15 (see
[[no-framework-in-four-client-chats-2026-12-13-reruns]]), and each fix left the sentences that cause it. Changed:

- The list's opening sentence said MANI "understands these" before the framework, against the bullet below it (the
  offer needs what happened and the belief). It now says they guide its judgment.
- "Ask about one of them only when what they just said leads to it, or leaves nothing of its own to take up" made a
  list question the default. It now carries her test: only when knowing it could change the understanding of the
  belief or whether the framework fits. `OFFER_CONSIDERS` says the same.
- "A fear they name themselves is asked about" made a question mandatory in her first example. Now "taken up".
- Reflective: "what they want, asked before the framework" is now "understood".
- The "Phase 1 follows her benchmarks" decision is edited in place: the six areas are no longer a condition of the
  offer.

Left alone: "at stake counts as heard once they have said what the outcome they fear would do to them" (decision of
2026-12-11), which MANI uses as a bar to reach; and the per-turn report of unknown areas. If questions still follow
the list, the report is the next thing to question, not another sentence. Not yet seen in a live chat.

## Fourth live run: after the understand phase's sentences changed (same day)

Two chats, about $0.25. No change.

- Mother's calls, Supportive: reply 2 (her first example) asked "What worries you most about what being lonelier
  might mean for your mum?", nearly the question of the third run. Offer at her third message, as before. Reply 1
  was again one sentence after the early-advice repair.
- Missed deadline, Directive: 3 of 3 replies before the offer asked; offer at her fourth message. The third question
  changed from "what would not being kept past probation mean for you" to what her lead had said about her work
  before, which is a fact that could change the reading of the belief.

Two wording changes for one class of problem, neither moved it: the patch limit. What changed behaviour today was a
message that asks for something specific; what never changed was a reply in understand with no offer due. The model
treats that reply as one that asks, whatever the sentences say.

## Open

- Not seen in a live chat. If the model fills `answer_changes` with a justification every time, as it did with
  `why_now`, the next step is for code to leave out a question outside the framework when the field is empty or
  names no change.
- `OFFER_CONSIDERS` asks "when knowing it would add to your understanding of them", looser than her R429 ("could
  materially change its understanding of the belief or framework suitability"). Left for a separate step: it
  touches the offer's timing, which is past the patch limit. See [[no-framework-in-four-client-chats-2026-12-12]].
- Supportive has 3 characters of prompt room after this change.
- Reflective's exploring questions were left under the same test before the framework; stage questions are
  untouched. Raise it with her if her marked turns say otherwise.
