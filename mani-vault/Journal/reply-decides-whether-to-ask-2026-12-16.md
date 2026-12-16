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
  - "Tried treating the questions before the offer as the fault and narrowing when Mani may ask (the areas 'guide your judgment', no longer a condition of the offer); muhammad's two chats the same day were offered ABCDE at the third message without what they want or what is at stake, against the fifth and seventh message in Lolly's threshold conversations, whose phase 1 asks one purposeful question on every reply. Reverted the same day. Compare with her threshold documents before deciding which way a behaviour is wrong."
  - "Tried code telling Mani the offer is due once a belief is recorded (built 2026-12-13, muhammad approved then); a belief is nearly always in the first message, so from the removal of the five-message minimum on 2026-12-15 offers came at the third or fourth message. Removed 2026-12-16: Mani decides."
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

## The design review (same day, `architecture-reviewer` on Opus, read-only; it did not read the journal)

Its diagnosis, with the claims Claude checked marked:

1. **Understand is built as gathering until the offer, and the offer is the only reply that ends without a question.**
   `signals.understood` is five slots filled every turn; `at_stake` is defined one level deeper than people
   volunteer ("what the outcome they fear would do to them"), so something is always left to ask; `OFFER_CONSIDERS`
   lists the empty slots and says "this reply asks for it". About a third of the reasons it read chase the meaning
   of a fear already named.
2. **The examples.** All nine understand exchanges in the three style files end on a question (checked: true); the
   only examples without one are offers. They are her threshold lines.
3. **There is nowhere to put the ending she describes.** The reply is assembled acknowledgement, text, question
   (`reply.as_sent`, checked), Reflective hides the acknowledgement, and the early-advice repair takes away "a
   practical next step". Without advice, the only "somewhere to go" left is a question.
4. Code is not the cause, and one call is not the obstacle: the direct-request case showed one call can decide.

Its recommendation (not built, not approved): replace `answer_changes` with a choice made before the words
(`ends_on`: question, acknowledgement, observation, answer, offer); for a question, require the two branches ("if
they say X I would…, if Y…"); when it ends on an acknowledgement, code places it last and always shows it; then, as
a separate change, remove the areas report (`signals.understood`, `decide.unknown_areas`, `offer_considers`,
`AREA_NAMES`, the unknown list in `OFFER_CONSIDERS`), keeping the six areas as principles in `phases.md`. It ruled
out a second call (the judge call of 2026-12-08 added about 5 s and timed out on 7 of 93) and code deciding whether
to ask (a judgment of meaning; the 2026-12-03 count rule).

No journal note records an earlier attempt at an ending choice or an acknowledgement placed last (grepped).

**A contradiction it found in her own documents.** Her first example of 2026-12-16 (the worry about a boundary
already explained: end on a specific acknowledgement) lands on a turn of her own workplace threshold conversation,
where after "He would punish me…" all three styles ask "How might setting a boundary affect your own performance
review…". And "give them room to respond" pulls against "not leaving the individual responsible for moving the
conversation forward" (2026-12-15). This goes to muhammad and to her; it is not ours to settle.

Where Claude disagrees with the review: it counts earlier offers as a risk that "runs the way she wants". muhammad
ruled on 2026-12-15 that an earlier offer is never the goal ([[no-framework-in-four-client-chats-2026-12-12]]).
Removing the areas report has to be judged on whether MANI still understands the person before it offers.

## The offer: Mani decides (same day, muhammad's ruling)

muhammad pasted two local chats (backup friend, Directive; family and the sister's wedding, Supportive). Both were
offered ABCDE at the third message. The traces: a belief recorded from the first message, the offer marked due from
the second, the offer one reply later; "at stake" unknown or filled with a want, "what they want now" not asked.

Her threshold conversations reach the invitation at the seventh message (workplace, all three styles) and the fifth
(personal), after six and four replies that each ask one question. Ours, from the local database: median fifth to
ninth message up to 2026-12-14, fourth on 2026-12-15 after the five-message minimum went, third or fourth today
(eight chats). Our scripted people say more per message than hers, so the counts are not like for like; what is
understood at the offer is the measure.

muhammad: "return the understood before the framework", keep the areas and contextual judgment, deeper
understanding, staying with them, making them feel heard; and the code offer is the cause, the model decides.

Changed, with his approval of each wording:

- "Before you introduce the framework you understand these" is back, and "ask about one only when what they just
  said leads to it" is back. "A fear they name is taken up" and Reflective's "understood before the framework" stay.
- A sentence in understand: take the replies you need, stay with what they tell you so they feel heard, understand
  what sits under the problem before naming a belief.
- The offer-due path is removed completely (`decide.offer_due`, `offer_considers`, `OFFER_DUE`, `OFFER_FIRM`,
  `OFFER_CONSIDERS`, both pace lines, the held and considered counts, `unfit_last`). Every understand reply from
  their second message reads one line: Mani decides, the six things it understands first, room to feel heard, never
  only because a belief was named, and "another question then adds nothing" once it understands them.
- `signals.understood` and `belief_shown` stay as Mani's own account, in the trace; code does not act on them.

The journal says muhammad approved the due design on 2026-12-13; what he ruled against on 2026-12-15 was a code
hold on the areas. The reason the due design was built is not disproved: in the rerun of 2026-12-13 Mani was free
to offer on five replies and asked on all five. Two things that fed that are gone (a question required on every
reply, and the offer line saying nothing about when to stop asking). Not yet seen in a live chat.

Still open in the prompt, not approved to change: the understand bullet says "Introduce it once you understand what
happened and can name the belief accurately", a lower bar than the line above; and `STEPS_REFUSED` ("First ask about
them") now goes out beside the offer line again, which on 2026-12-13 steered two of five replies.

## Fifth live run: Mani decides the offer (same day, four chats, $0.49)

Before the run, with muhammad's approval: the understand bullet reads "Introduce it once you understand these and
can name the belief accurately", and `STEPS_REFUSED` says "Stay with them and understand…" with no "First ask".

| Chat | Offer before | Offer now | Areas unknown at the offer |
|---|---|---|---|
| Backup friend, Directive (muhammad's) | 3rd message | none by the 3rd; script ended | "at stake" still unknown |
| Family, Supportive (muhammad's) | 3rd | 4th, naming the fear of seeming jealous | none |
| Lolly's boss chat, Directive | none in nine (2026-12-12), 7th (2026-12-13) | 3rd, Thought Reframe | none |
| Missed deadline, Directive | 4th | 4th | none |

In all three chats that reached an offer, Mani offered on the first reply where it reported no area unknown, and not
before. The 2026-12-13 failure (no offer at all) did not appear. The message number still sits at three or four
because the scripted people give several areas per message; Lolly's people give one. Whether Mani weighs "room to
feel heard" beyond the five slots being filled is not visible in these traces. One chat each: an impression.

The first backup-friend question asked for a recent occasion, which the earlier run never did. The fixed second and
third messages did not answer the new questions, so that chat is not a clean read.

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
