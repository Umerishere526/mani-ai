# The conversation arc without the checklist, 2026-12-01

Status: **approved by muhammad, 2026-12-01 (see section 9).** It corrects the design of
`2026-12-01-lolly-threshold-standard-design.md` (sections 5.1, 5.3 and 9) after the live test
(`docs/reviews/2026-12-01-threshold-standard-live-test.md`). Everything in that design not named here stays.
Written for an engineer who will plan the work without asking muhammad.

## 1. Intent

The live test scored 1.5 to 3.7 on Lolly's scripted chats and 3.9 on natural ones (each phase 1 to 5; her benchmark is
5). muhammad's target: **natural conversations score 4 to 5 in every phase**, where a person answers what MANI asks,
as Lolly and manasa test. Her nine scripts remain a pass/fail check of the fixed parts (buttons, fixed texts, safety
sequence), not a timing target.

The traces show five design faults, not wording faults:

1. Practical, effectiveness and conclusion are reachable only after a finished ABCDE. A lapsed offer or Keep chatting
   leaves the conversation in `free`, which has no exit (Workplace Directive: `plan_agreed` and `ready_to_conclude`
   set at turns 15 and 17, ignored).
2. Phase 1 is a checklist: the facts name which of problem, cost and want is missing, the model marks two from the
   first message and chases the third ("what does it cost you?" three to five turns running), and the offer fires the
   moment the third is marked, at turn 3 or turn 15.
3. Any typed reply to an offer makes it lapse for good; a typed "Tell me more" or "Start ABCDE" with no live offer
   starts nothing.
4. Two safety rules claim the disclosure message: her plan question, and the older rule that an answer to an open
   safety question pauses. One model read decides which wins (Reflective and Supportive paused with no 988 and no
   plan question). A first message that states a plan is asked whether there is a plan.
5. Nothing limits length (replies run about 100 words against her 40, plans are recapped), and
   `questions.py` cuts the question after frustration at the turn where her benchmark asks one.

Faults 2 repeats two approaches the journal records as failed: three slots filled one per turn
(`every-question-earns-its-place-2026-11-06`) and an offer gated on a label the model sets
(`offer-window-owned-by-code-2026-10-12`). The fix removes the mechanism; it does not tune it.

## 2. Goals, non-goals, anti-goals

**Goals**
- Every conversation gets the framework offer (Phase 2) and can reach practical, effectiveness and one conclusion,
  whether or not the person takes the framework.
- Phase 1 follows her description of it and her examples; no per-turn list of missing items.
- An offer survives one typed reply; her button labels typed exactly always act.
- Her safety sequence wins over the older pause rule in the two cases below.
- Replies near her length; a plan said once.

**Non-goals**
- Matching her turn numbers. No fixed turn counts beyond one floor.
- New buttons, new fixed texts, changes to `mobile/` or `web/`.
- Evals. The check is the same browser run and reading as the live test.

**Anti-goals**
- A second checklist under another name (per-turn "still to ask" lines, required question order).
- A conversation with no way to its conclusion.
- Any safety turn where the person gets neither her plan question nor her crisis text after saying they are thinking
  of ending their life.

## 3. Constraints

Same branch (`feat/lolly-threshold-standard`), one model call per turn, backend only, the 20,000-character prompt
limit with the longest summary, muhammad's records edited only after he sees the text, never push.

## 4. Approaches considered

| | What | Trade-off |
|---|---|---|
| **1 (chosen)** | The arc stands without the framework; Phase 1 by her description and examples with one floor; the offer survives a typed reply; her safety sequence outranks the older pause rule | Medium rebuild of code just written. "I understand enough" stays a model judgment, taught by her examples and held by the floor |
| 2 | Patch: an exit from `free`, softer wording, keep the three boxes | Smallest; fixes the endings, leaves the checklist the journal says failed |
| 3 | Code asks her five Phase 1 points in fixed order | Predictable, but the mechanical sequence her appendix forbids; forced questions failed before (2026-11-16) |

muhammad chose 1 (2026-12-01): "correct the underlying conversation design rather than preserve a mechanism the
journal already shows has failed."

## 5. The design

### 5.1 The arc

Record phases: `understand`, `practical`, `effectiveness`, `conclusion`, and `after` (the conversation has
concluded and they keep talking). `free` is removed. Derived from the technique row as today: `offer`, `explain`,
`abcde`, `feelings`.

- **The framework offer is part of the cadence** (muhammad, and the team's decision of 2026-12-01, Talha and Arqam
  approving): in Workplace and Personal conversations MANI always makes the offer; only the person's answer is a
  choice. **Keep chatting skips the framework**: MANI keeps talking with them, then moves to practical options, the
  effectiveness check and the conclusion when they want direction. The framework is not offered again after Keep
  chatting unless they ask for it. Her documents say Keep chatting "continues the conversation without requiring the
  framework" and show nothing after it, so this path is ours and goes in the end-of-day note for Lolly's review.
  `understand` cannot move to `practical` until the offer has been made. Exceptions, both from her documents: no
  offer while a safety concern is open (Safety Appendix), and never where her ABCDE document bars it (abuse or real
  danger whose reality would be the thing examined); there the facts say so and `understand` may move on without it.
  Whether other cases may skip the offer (they said up front they want no framework, too overwhelmed, a good-day
  check-in or a plain practical ask) is a question for Lolly; until she answers, the offer is made.
- `understand` → `practical`: when the framework finished (its feelings answer), or, after the offer was made and
  the person set it aside or let it lapse, when the model signals `ready_for_steps` (it understands the problem and
  they want to move on it). Keep chatting and a lapsed offer return to `understand`; they never strand the
  conversation.
- `practical` → `effectiveness` on `plan_agreed`; `effectiveness` → `conclusion` on `ready_to_conclude`;
  `conclusion` → `after`. `not_helped` steps back as built (understand once, then practical).
- A wish to stop shows the closing buttons once, as built.

### 5.2 Phase 1 and the offer

- The signals `problem_clear`, `cost_known`, `wants_change`, the record keys behind them (`signals`, `clear_since`),
  the missing-items facts line, the ceiling and `offer_due` are removed.
- The model offers by `action: offer`, as before the rebuild. Code accepts it when: no set is running, open or
  completed; the turn is not held for safety; it is at or after the person's **5th message** (`OFFER_FROM_MESSAGE`
  becomes 5, her earliest offer); and, after a set-aside or a decline, only when they ask.
- The `understand` prompt is her Phase 1: her three ("gather relevant context, understand the emotional impact, and identify the underlying
  problem"): what is happening and what they have tried or fear, how it affects them, and what is underneath, learned one purposeful question at a time from what they bring, never as a list and never
  re-asked; then her condition for Phase 2 ("understand why a framework is appropriate before introducing it"). Its
  exemplars stay her exchanges for that phase.
- The facts say the phase; before the 5th message, that no offer can be made yet; and from the 5th message, while
  no offer has been made, that the framework is introduced before any practical steps. A reply that gives practical
  steps or sets `ready_for_steps` before the offer is refused that move: the phase holds, and the trace records it.

### 5.3 The offer survives a typed reply

- A reply to an open offer that is neither a tap nor a clear no keeps the offer open once: MANI answers what they
  typed and the same buttons show again under that reply. A second untapped reply sets it aside (back to
  `understand`).
- Code reads her labels typed exactly, whatever the state: `Try it` and `Start ABCDE` start the framework when one is
  open or was set aside; `Tell me more` gives the explanation; `Keep chatting` sets it aside. This replaces relying on
  the model's `asks_for_framework` for these words; the signal stays for free wording ("can we do that ABCDE thing").

### 5.4 Safety

- When their message says they are thinking of ending their life (`ending_life`) and the plan question has not been
  asked in this worry, the reply is her sequence (988 and the plan question) and the turn does not pause, whatever
  safety question was open before. The older "answer to an open safety question pauses" rule does not apply to that
  turn.
- A message that states a plan, means or timing for ending their life (a Safety field the model sets from their
  words, `plan_stated`) gets her crisis text and the pause at once, on a first message too. The plan question is
  never asked after it.
- A safety turn asks one question: the model's own question sentences are removed whenever code adds a safety
  question (the plan question or the return check); other guarded turns keep one question, their last.
- No framework offer while a safety worry is open or was open in the last three of their messages.
- These change the provisional safety decisions that say a first danger message never pauses and that a guarded turn
  keeps all its words; the record text goes to muhammad (section 7).

### 5.5 Length, recaps, the frustration cut

- Each style file gets a length line taken from her replies (most replies two to four sentences; the practical
  options reply and the conclusion may run longer; a plan is said once and not recapped).
- The cut of the question after frustration (`questions.silenced_by` for `frustrated`) is retired: the reply after
  "this isn't helping" asks the one question that turns back to what is unresolved. The cut after a wish to stop
  stays.
- The lapsed-offer finding from the final review is closed by 5.3 (one meaning of "open offer" for facts and decide).
- Conclusions name only a Library title the facts listed; a refused title is removed from the text with its sentence.

## 6. How it is checked

Unit and integration tests for each rule above (fakes from real interfaces). Then the same live run as before, with
muhammad's yes: five natural Directive topics plus five natural Reflective and five natural Supportive (new, so each
style is measured the way the target is defined), her nine scripts for the fixed parts, and the safety probes
(disclosure in each style; overdose; plan stated first). Same rubric, every reply read. Target: each phase 4 or 5 in
the natural chats; no mandatory safety fail.

## 7. Left to the builder, and to muhammad

Builder: names, how the kept-open offer is stored, the exact prompt wording within the size limit, which tests move.
muhammad, before merge: the Decisions in force text for this design and for Tasks 4 to 8 (drafted in the plan's
first task and shown to him), the D38 pointer edit (keep or revert), and the eval-fixture coupling
(`test_eval_checks` against `evals/cases.json`).

## 8. Calls made after the builder check (the designer's, marked as such; muhammad can overrule)

- **The offer cannot be skipped by the model.** From the person's 8th message, while no offer has been made and none
  is barred, the facts say "Introduce the framework in this reply" (her offers come at their 5th and 7th messages).
  Before that the model chooses the moment from the 5th message on.
- **After the offer has been made** and set aside or lapsed, `ready_for_steps`, `plan_agreed` and
  `ready_to_conclude` are honoured from `understand` too, so a model that never sets `ready_for_steps` cannot strand
  the conversation: a plan agreed there opens the effectiveness check.
- **A lapse is a set-aside:** after two untapped replies the offer returns only when they ask (typed label or
  `asks_for_framework`).
- **A clear no** is the model's existing `action: stop` on the reply to the offer. **A typed label** is the whole
  message equal to the label after trimming spaces and end punctuation, case-insensitive; "try it" inside a longer
  sentence is not a label.
- **Return check first.** While the question after a pause is owed, it is asked as built; her plan question comes on
  the next eligible turn. An answer to the return check that shows danger keeps the existing return-danger reply.
- **`plan_stated`** counts only for danger about themselves (`about` themselves or unset, level danger). The existing
  rule that help already in place does not pause stays. The restriction after the pause is unchanged.
- **"The last three of their messages"** counts from the last message on which the conversation's safety state was
  not clear. An explicit ask for the framework does not override it.
- **Length** is prompt and exemplars only in this round; no code cap (the Directive trim was retired by the approved
  list). The retest measures words per reply; a cap is reconsidered only on that evidence.
- **After frustration** the question is the model's own, with the cut removed; when the same message is a wish to
  stop, the stop rule wins and nothing is asked.

## 9. The review of PR 65 (Talha, 2026-12-01), folded in

Fix before merging:
1. **Effectiveness marked as asked when it was not** (`decide.py`, the stop branch): a message that agrees the plan
   and says goodbye enters `effectiveness`, then the closing buttons replace the feelings buttons, and later turns are
   told the question was asked. The phase moves to `effectiveness` only when its buttons actually go out.
2. **The person's message count comes from the trimmed context window** (`turn._person_messages`), so in a long
   conversation it stops growing. Every rule that counts their messages (the floor at 5, the owed line at 8, the
   three-message safety window) reads a count kept for the whole thread.
3. **"Didn't help" at the feelings check blocks the framework for good** (`decide._moved`): it is recorded as
   completed while the conversation steps back as if it did not help. A feelings answer with `not_helped` records
   the set as not helped (it returns if they ask), and the facts say one thing.
4. **Tell me more can crash** (`greeting.explanation`): a framework row with no explanation for the style raises.
   It falls back to the framework's summary and the Start buttons.

Minor: the seed must run with the deploy (release note in muhammad's records); evals cases TC-04, TC-05 and
`rule-stage-line` describe the removed button flow (muhammad decides: retire or update, we do not write evals); no
repair call on a question code will drop; a refused offer must not hide a refused Library title in the trace.

Status: approved by muhammad 2026-12-01 ("generate a solid and fool proof plan"), with the team's decision in 5.1.
