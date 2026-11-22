# Plan, then write: a chat turn that keeps corrections and moves forward

Date: 2026-11-22. Size: a project, in two stages. Approach chosen by muhammad, 2026-11-22: "Option 2 in stages, start
with stage 1". Past decisions and requirements are suspended as constraints for this work (muhammad, 2026-11-22); they
are background here, not rules.

## Why

The client's latest ratings ([Lolly](../../client/)): conversational continuity 9, natural language 8.5, emotional
exploration 8.5, ABCDE 8+; but understanding the user 4, recognising contradictory evidence 3, challenging distorted
beliefs 2, Directive style 4, practical progression 4. The browser reviews say the same from the inside
([round 4](../../reviews/2026-11-20-review-set-round-4.md), [blind comparison](../../reviews/2026-11-20-blind-comparison.md)):

1. **Retelling.** Replies hand the person's story back in new words instead of adding something.
2. **Lost corrections.** People correct MANI four to six times a conversation, and it drifts back to a reading they
   rejected.
3. **Heard but not helped.** MANI can see the situation and even the belief, yet the person does most of the work:
   questions without development, help late or refused.

Four rounds of prompt changes and seven chat models left the averages flat at about 6.6, and the round-1 prompt beat the
round-4 prompt in five of seven conversations. The failures that held on every model came from the prompt and the
turn's design, not the model ([model test](../../reviews/2026-11-20-model-test.md)).

muhammad's order of priority: (1) reduce retelling, (2) respect corrections, (3) give each reply a purpose beyond another
question, (4) recognise when there is enough to offer an insight, a challenge, the set or a practical step.

## What the turn's design causes

Found by an independent architecture review and checked against the code, 2026-11-22:

- **One call does every job.** A turn is one model call that writes a 12-field picture of the person (`route`), then
  the reply, the action, safety and notes ([reply.py](../../../backend/mani/chat/reply.py)). The same call that judges what
  they need picks its own next step and writes the words. Research on emotional-support models finds this setup
  over-uses one habit (reassurance about 60% for GPT-4, reflection of feelings over 70%), that thinking harder in the
  same call deepens it, and that replies often ignore their own hidden plan (Kang et al., ACL 2024; MultiAgentESC,
  EMNLP 2025; IntentionESC, ACL 2025). An outside planner reduced the bias most.
- **The old reading is handed back as fact.** The previous turn's `route` and `notes` go into the "Facts for this
  reply" block after the person's newest message ([facts.py:65-68](../../../backend/mani/chat/facts.py#L65-L68)). On the
  turn after a correction, the last thing the model reads is the reading they just rejected, labelled as fact.
- **Corrections live only in text the model rewrites.** `notes` is rewritten whole every turn; a correction survives
  only if the model copies it forward each time. The `corrected` flag the model fills in is read by nothing.
- **A summary of the person is written just before the reply,** in the same output, and leaks into it.
- **What doesn't fit and "stuck" are written down and never used** by anything: matching the client's 3 for
  contradictions and 2 for challenging beliefs.

## Goals

- A reading the person rejects stays rejected for the rest of the conversation.
- A reply adds something the person didn't say, built from what they did say, when there is something to add.
- Each reply takes a step with a purpose; once enough is understood, MANI offers insight, a fair challenge, the set or
  a practical step instead of another question.
- Hearing, understanding and helpfulness each improve, measured separately.

## Non-goals

- Changing safety behaviour, the set's mechanics or the buttons. They won their comparisons in round 4 and stay as
  they are.
- A fine-tuned model or a trained planner (the research's strongest results). Possible later, once there are enough
  reviewed turns to train on.
- Frontend changes. The API shape of a reply does not change.

## Anti-goals

These would make it a failure even if it technically works:

- **More prompt rules.** Each round of added rules made the conversation worse; prompt text is cut or swapped, not
  added.
- **Code forcing the next step** ("if they asked for help, the step is help"). Code-forced steps failed repeatedly (the
  offer floor, phrase lists, code reacting to kinds of message; see the journal). Code gives the model what it needs to
  choose well; the model chooses.
- **A fixed reply format.** Linking two things they said is used only when the earlier detail adds meaning, never every
  reply (muhammad, 2026-11-22).
- **The ledger said back.** Rejected readings steer MANI; they are never read out to the person.
- **Worse safety,** or a turn slow enough that people notice.

## Approaches considered

| | What changes | Calls a turn | Fixes |
|---|---|---|---|
| 1. Fix the memory, keep one call | Code keeps rejected readings; stop handing guesses back as fact; drop `corrected`; optional link | 1 | Lost corrections, some retelling |
| **2. Plan, then write (chosen)** | A planning call decides understanding, the step and the one thing this reply adds; a writing call writes the words from that brief and a short voice prompt; code keeps the memory | 2 | All three |
| 3. Option 2 plus a critic | A third call checks the reply | 3–4 | Not chosen: the same model checking itself deepened the bias in the research, and the October draft-judge-redraft loop took a median 12.6 s |

Option 2 is built in two stages. Stage 1 is option 1, and every part of it carries into stage 2, so nothing is thrown
away.

**Earlier multi-call designs in the journal, and whether their reasons hold:**

- Draft, judge, redraft (2026-10-12): failed on latency (median 12.6 s, slowest 41 s) at effort high and up to three
  calls. Partly holds: stage 2 is always two calls, the plan at a moderate effort; it must be measured, not assumed.
- The reading written after the reply (2026-11-03 to 11-16): failed because it landed a median 18.8 s after the reply
  and was a second writer of the thread's state. Does not hold: the plan runs before the reply and is the only writer.

## Stage 1: memory that keeps corrections

One model call a turn, as today. Architecture changes stay limited to what this experiment needs (muhammad,
2026-11-22): the reply's fields, the thread record, the facts, the prompt lines named here, and the link check's trace.

### Rejected readings, kept by code

- The reply gains `rejected`: a list, normally empty, of readings the person rejected in their latest message. Each
  entry has `reading` (what MANI said or assumed, briefly) and `instead` (what they said is true instead, briefly, or
  null). It replaces `corrected`.
- **What counts as a reading** (muhammad, 2026-11-22): MANI's understanding of what they feel, mean or want, or of what
  happened. A fair challenge they disagree with is not a rejected reading: their disagreement does not prove the point
  wrong, so the point stays available. A set they turn down is already the `declined` list.
- **When a challenge doesn't land,** MANI owns how it landed, does not repeat the same argument, and explores their side
  from another angle. This needs no new field: the challenge is an angle in `tried`, marked `nowhere`, which is already
  handed back. The prompt's existing line on a fair point heard as blame is reworded to say so, not added to.
- Code appends new entries to a `rejected` list in the thread record (`threads.understanding`, next to `declined` and
  `finished`), dropping an entry whose reading is already there word for word. Code never removes one; the model
  cannot drop one by rewriting.
- Every later turn's facts carry the whole list, last in the facts block, after the picture, so it is the last thing
  the model reads before writing. The list is the history of what they rejected; **their current position comes
  first** (muhammad, 2026-11-22). The line says, in substance: "Readings they rejected earlier in this conversation.
  Don't bring these back yourself, and build on what they said instead. If they come back to one in their own words,
  follow them. Never mention these corrections to them."
- **The list constrains MANI's understanding; it is never said** (muhammad, 2026-11-22). MANI does not mention earlier
  corrections, apologise for them again, or remind the person of them. The browser round counts any reply that does.
- An edit restores the record from before the edited turn, so a rejection made in an edited message goes with it
  (the record is already restored this way).
- On a turn held for safety the list is still written and handed back; it changes no framework or safety state.

### Stop handing back old guesses as fact

- The facts stop carrying last turn's guesses about the person: `feeling`, `underneath`, `keeps_going` and `needs`.
  The model reads them fresh from the conversation each turn, so a rejected guess is not replayed to it.
- The facts keep what is not a guess or is not visible in the transcript: `goal`, `helps`, `doesnt_fit`, `where`,
  `tried`, `related`, `next`. `doesnt_fit` stays because it is what they said, and it is the material for a fair
  challenge.
- `notes` stays, minus "anything they corrected", which the ledger now holds.

### A link between two things they said

- `route` gains `link`, null unless something they said earlier gives meaning to what they just said. It has
  `latest` (their latest point, briefly), `earlier` (one earlier thing they said, briefly) and `adds` (what connecting
  them suggests about them, as a possibility). One earlier point, never a summary. From the MIBot study (Kumar et al.,
  JMIR Mental Health 2024), where 88% of reflections built this way were rated acceptable.
- The prompt's line on hearing them already says the reflection that helps most "adds what they didn't say"; the link
  is swapped into that line as the way to do it, not added as a rule.
- Code checks that `earlier` shares words with one of their earlier messages and records only a yes or no in the
  turn's trace (no conversation content in a trace). It changes nothing in the reply. The count tells us how often a
  link is made up.

### Removed in stage 1

- `corrected` from the reply, the prompt, `test_decide.py` and the eval's check (the eval is not run).
- The four guess fields from the facts' route line.
- "Anything they corrected" from the notes instruction.

### Kept until stage 2

- The check that rewrites a reply handing their words back (`echo.py`). Stage 2 removes it.

### Tests

- Unit: the record appends rejected readings, never drops one, and skips an exact repeat; the facts carry every
  rejected reading, last, and none of the four guesses; the link check says yes for a point they made and no for one
  they didn't. A rejected reading written by a reply that is then rewritten by the words-handed-back check is the
  rewrite's, so the turn keeps exactly one reply's list.
- Integration (scripted model, real database): a reading rejected on turn 2 is in the facts of turns 3 and 4; an edit
  of turn 2 takes it away.

### How stage 1 is judged

- The review set's eight conversations in the browser, played and reviewed by Claude in Claude Code, with **Heard**,
  **Understood** and **Helped** scored as separate columns, plus how often the person had to correct MANI, how often a
  corrected reading came back, how often a challenge that didn't land was repeated, and any reply that mentions an
  earlier correction. **Understood** (Claude's call, 2026-11-22) is the right feeling, the right issue, and seeing what
  doesn't fit their account.
- Compared blind against round 4 (the current prompt), both orders, as in the 2026-11-20 comparison.
- About $0.36 of OpenRouter credit a round; muhammad says yes before each run.

## Stage 2: plan, then write

Specified in full after stage 1's browser round, which tells us whether hidden fields change replies at all. The shape
decided now:

- **The planning call** reads the conversation and what code keeps (the rejected readings, the step history, the set's
  state, safety) and writes no words for the person. It returns the safety judgment, the action, framework and stage,
  its picture of the person, new rejected readings, the link, the step, and **the one thing this reply adds**: a link,
  a contradiction raised kindly, a fresh angle, a practical idea, or nothing when the moment needs only warmth.
- **Code between the calls** applies the guarantees it holds today (offers, one stage step, finish, safety pause), now
  before any words exist, and hands the planner the history of steps taken so it can see when it repeats itself. It
  forces no step.
- **The writing call** gets a short voice prompt (style, plain words, examples), the conversation and the planner's
  brief, and writes only the text. It never sees a summary of the person to say back. The voice prompt starts from the
  round-1 prompt (`118a03d`), which beat round 4 blind.
- **Each call can use its own model**; GPT-6.1 Terra scored best on heard (7.0) in the model test. Chosen by a small
  browser test, with muhammad's yes on its cost.
- **Removed in stage 2:** the reply's `route` and the prompt sections the planner takes over, `echo.py` and the
  rewrite in `runner.py`, and the "exactly one provider call" test, replaced by one for two.
- **Budget to check:** about $0.0025–0.003 a turn against $0.0019 today; about 6–8 s typical against 5.9 s
  (estimates). Every wait on a turn stays under 90 s, as today.

## Left to the builder

- Field descriptions and exact prompt wording within the rules above, cutting at least as much prompt text as is
  added.
- Where the link check's word overlap threshold sits (it only logs).
- Test names and fixtures, following `tests/integration/test_turn.py`.

## Records

The "Decisions in force" entries this changes (one model call a turn, the route code never acts on) and
`backend/PORT-STATUS.md` are muhammad's records: the exact text is shown to him before anything is written there.
