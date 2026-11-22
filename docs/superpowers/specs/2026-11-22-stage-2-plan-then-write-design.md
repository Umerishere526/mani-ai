# Stage 2: plan, then write

Date: 2026-11-22. Size: a project. Direction approved by muhammad, 2026-11-22: "B: the split plus a better-informed
planner and the code fixes", as a direction, not yet a specification. Builds on
[plan, then write](2026-11-22-plan-then-write-design.md) (stage 1 shipped) and the
[stage 1 review](../../reviews/2026-11-22-stage-1-review.md). Past decisions and requirements are background, not
constraints (muhammad, 2026-11-22).

## Why

Stage 1 made corrections stick (a rejected reading came back once in eight conversations) but tied round 4 overall
(6.6 each, blind). muhammad named three problems to solve: **repetition** (their words handed back, answered questions
asked again), **pacing** (a set entered too early, stages already covered asked again) and **challenge judgement**
(pushing into painful memories, agreeing with a belief that should have been examined).

The measure that matters is whether MANI becomes **more helpful**, not whether it follows its plan more closely
(muhammad, 2026-11-22).

## What the stage 1 traces showed

Every failure the reviewers flagged was matched to MANI's own plan (its `route` and notes) at that turn, 141 of 146
turns traced (analyses of 2026-11-22, in this session's records):

| Problem | Plan wrong | Plan right, reply ignored it | Code or facts caused it | No field for it |
|---|---|---|---|---|
| Repetition (67) | 17 | 45 | 4 | 1 |
| Pacing (23) | 13 | 3 | 4 | 3 |
| Challenge judgement (16) | 8 | 4 | 1 | 3 |

- **Retelling is a writing failure.** In 40 of 53 retells the plan had something new and the reply retold anyway; 14
  restated the link's own copy of their words while its addition went unused. The plan's fields and the notes carried
  their words to the moment of writing.
- **Re-asking is planned, or forced by code.** Notes scheduled the next stage while listing its answer. Code moves a set
  one stage per reply (`facts._running_line`, `decide.stage_of`), so an answered stage still gets its own turn, E can't
  be filled from D's answer, and the start of a set after Show me how is told to fill A to C again (`taps.tap_event`, the start fact at `taps.py:111`).
- **Early offers follow one flip.** All three early offers came on the turn a belief sentence first appeared, when
  `needs` flipped to "another way to see it". The plan never saw its own last `needs`.
- **Challenges land on their words and fail on MANI's.** Every challenge that landed stood on something the person said;
  the failures stood on MANI's guesses filed in `doesnt_fit`, and nothing of theirs was left once those were rejected.
  No field judged whether the reasoning in their latest message holds, so "she could fix it herself" was never
  examined. D closed on any "where does that leave you" answer.
- **"Stay" has no place inside a set** (`next` must be `set`), and a correct `stay` was overridden by the text 3 times.

A split alone fixes the writing failures (about half). The other half need a planner that is given and asked for
different things, and the code fixes below.

## Goals

1. Each reply adds one thing the person didn't say, or is warmth alone when that is what the moment needs; it never
   retells their story or asks what they have answered.
2. The set is offered when they feel heard, their goal is clear in their words, and the belief is theirs; a stage they
   have answered is never asked again; the set can close as soon as its last stage is answered.
3. A challenge stands only on what they said; their latest reasoning is judged before MANI agrees with it; a painful
   moment gets a reply that stays, in or out of a set.
4. MANI sounds like a natural companion, as free in wording and shape as today.
5. Conversations are more helpful: the blind comparison's Helped and Moving forward rise against round 4 and stage 1.

## Non-goals

- New frameworks, buttons or screens; any frontend change. The API's reply shape stays.
- Safety behaviour changes. The safety judgment moves into the planner unchanged.
- Numbers by country; the never-write-words rule (to review with the client, below).
- A trained or fine-tuned planner.

## Anti-goals

- **A conversation template.** The planner decides what the moment needs and the one thing to add, never the reply's
  shape, length within its style, or wording.
- **Code choosing the step.** Code keeps records and guarantees; it never picks listen, challenge or offer. Code-chosen
  steps failed repeatedly (the offer floor, phrase lists, code reacting to kinds of message).
- **More prompt rules.** The two prompts together are no longer than `mani.md` today.
- **The planner's notes in the writer's hands.** Anything carrying their words as material for a retelling stays with
  the planner.

## Approaches considered

| | What changes | Fixes |
|---|---|---|
| A. Split only | Planner with today's information; writer given its decision | Writing failures (about half) |
| **B. Split + better-informed planner + code fixes (chosen)** | Code-kept records, new planner decisions, stage rules fixed, writer kept from their-words material | All three sources |
| C. One call + records + code fixes | No split | Planning and pacing; leaves 45 retells |

muhammad chose B because a writer can't fix a plan that already chose the wrong step, and C leaves the retells that
happen with a sound plan. Earlier multi-call designs in the journal failed on latency at effort high with up to three
calls (2026-10-12) and on a reading written after the reply (2026-11-03 to 11-16); this is always two calls, both
before the reply is sent.

## The turn

```
their message
   │
   ▼
PLANNER call ── reads: planner prompt, framework guide, conversation, the record (below), facts
   │            writes: the plan (below); no words for the person
   ▼
CODE ── applies guarantees to the plan before any words exist: offer allowed?, stages answered,
   │    grounding of a challenge, safety pause; updates the record; builds the writer's brief
   ▼
WRITER call ── reads: voice prompt, conversation, the brief
   │           writes: the text only
   ▼
CODE ── dashes out; stores the message and the record; buttons as today
```

Code's guarantees now act on the plan, before the reply is written, so a refused offer never leaves a lead-in with no
buttons (the failure of 2026-11-18).

## The record code keeps (`threads.understanding`)

Kept by code, never rewritten whole by a model. "Append" means code adds; nothing is removed except as stated.

| Key | What | Who writes it | How long |
|---|---|---|---|
| `said` | What they said that matters, each `{id, message, text, restates}`: the message it comes from, the evidence in it close to their words, and the earlier `said` entry it restates, if any | Planner proposes; code keeps an entry only when its text is found in the message it names, not anywhere in the thread | Append; whole conversation |
| `confirmed` | MANI readings they agreed with, `{reading, said}`: the reading, and the `said` entry holding their words of agreement, which names their message | Planner proposes when their message agrees; code keeps it only when the cited `said` entry is kept | Append |
| `rejected` | Misreadings `{reading, instead}` (stage 1) | Planner, `kind: misread`, kept only when its pushback cites a kept `said` entry | Append |
| `guesses` | MANI's current readings: `feeling`, `underneath`, `keeps_going`, `needs`, each marked a guess | Planner, replaced each turn | Last turn only; handed back labelled "your guess last turn, not confirmed" |
| `challenges` | Points MANI raised, `{point, grounded_in: [said ids], used: [said ids], nowhere: count, status: raised/held/reworded/dropped}` | Planner proposes; code requires `grounded_in` to name kept `said` entries and keeps `used` and `nowhere` itself | Append; status updated |
| `stages` | Per set stage: `{said: [ids]}`, the `said` entries that answer it | Planner proposes; code keeps a stage answered only when every cited entry is kept | While the set runs and after |
| `steps` | Each reply's `{step, question, adds, angle, landed}`, in MANI's words, so the planner sees its own repeats | Code, from the plan; `landed` set by the next turn's planner | Append |
| `open_threads` | Things they raised that MANI hasn't picked up, in MANI's words | Planner, replaced each turn | Last turn only |
| `related` | Whether MANI has related yet | Code, from the plan | Set once |
| `goal` | What they want: `{summary, said: [ids]}`, the planner's summary and the entries it stands on | Planner proposes; code keeps it only when it cites at least one kept entry | Replace |
| `declined`, `finished`, safety keys | As today | As today | As today |

**Every record that comes from the person points to `said` entries, and every `said` entry names its message** (muhammad,
2026-11-22). Code validates the text once, against that exact message, when the entry is kept; `confirmed`, `stages`,
`goal`, a challenge's ground and the offer check then cite entries, never loose text, so nothing is marked answered,
wanted or confirmed from a matching phrase elsewhere in the conversation.

This is muhammad's distinction between evidence and interpretation: `said`, `confirmed` and `stages` hold only what the
person said or agreed to, checked by code against their messages; `guesses` are MANI's and are handed back as guesses;
`rejected` holds what they corrected. A guess never becomes evidence because it appeared in an earlier plan.

`route` and `notes` as stored today are replaced by the record and no longer read; `route_line` and the notes line are
deleted. A thread stored before this change starts the new keys empty; its `rejected`, `declined`, `finished` and safety
keys carry on (Claude's call: no backward compatibility is kept for `route` or `notes`). The word check runs against
every message of theirs in the thread, not only the context window, and validates each entry against the one message it
names, not by a loose match anywhere (muhammad, 2026-11-22). A test proves an old thread keeps its rejected readings and
safety state.

## The planner

**Reads:** the planner prompt (the judgement parts of today's `mani.md`: how you work, the set of questions, safety,
the fields below), the framework guide (now also each stage's `listen_for`), the conversation window, and the facts:
the record above, the step history, the set's state, the offer state, and safety and pause facts as today.

**Writes** (one structured reply, in this order):

1. `safety`: as today's reply.
2. `pushback`: what they pushed back on in their latest message, each `{about, kind, instead, said}`; kinds `misread`,
   `disagreed_with_point`, `already_said`. `said` cites the entries holding their words of pushback; a pushback with no
   kept citation changes nothing in the record. `already_said` marks a question MANI asked that they had answered.
3. `said`: new things from their latest message worth keeping, close to their words, each naming its message and, when
   it says again something already kept in other words, the entry it `restates`. With `confirmed` (a MANI reading
   their message agrees with, citing the entry that holds their agreement) and `goal` (a summary citing its entries).
4. `guesses`: feeling, underneath, keeps_going, needs, each a guess; `open_threads`; and `landed` for last turn's angle
   (`opened` or `nowhere`), judged from their reply.
5. `latest_reasoning`: does the reasoning in their latest message hold: `none` (no reasoning offered), `holds`,
   `partly`, `doesnt_hold`; with `both_truths` (one line: what is fair in it and what isn't) when partly or doesn't.
6. `challenge`: `none`, `raise`, `reword`, `hold`, `drop`, with the point and the `said` entries it stands on. With no
   `said` entry to stand on, the only choices are `none` or `drop`, and the planner explores or leaves it for now.
7. `step`: `listen`, `support`, `stay`, `explore`, `angle`, `challenge`, `insight`, `suggestion`, `relate`, `safety`,
   `offer`, `stage`, `close`. `stay` is valid inside a set: the stage waits a turn. `safety` when the plan's `safety`
   level is `unsure` or `danger` and the turn does not pause.
8. `adds`: the one thing this reply contributes, in MANI's words, or `null` when warmth alone is right (after something
   painful).
9. `question`: the one question this reply asks, or `null`; never one their `said`, `stages` or `already_said` answer.
10. `set`: `action` (`none`, `offer`, `finish`, `stop`, `library`), `framework`, `stages_answered` (stages their latest
    message answers, each citing its `said` entries; on the turn that starts a set, every stage the whole conversation
    answers),
    `stage` (the stage this reply asks).
11. `offer_check`, only with `action: offer`: `heard` (what shows they feel heard) and `belief`, a short summary with
    the `said` entries it stands on, from any of their messages. The goal is the one `goal` above, as the record holds it
    after this turn, so the record and the check cannot disagree.
12. `title`, when asked.

**How it handles uncertainty, corrections and rejected challenges:**

- A reading not yet confirmed stays a guess in `guesses`; the writer offers it as a possibility or not at all.
- `misread`: kept in `rejected`, never built on again; their current position comes first if they bring it back.
- `disagreed_with_point`: the challenge's status becomes `held` (the point may come back later) or `dropped` (it
  didn't stand on enough of their words). A held point is not permission to keep pushing the same belief: it comes back
  only standing on something they said that it has not stood on before, and code enforces that (below). Twice
  `nowhere`, it is dropped.
- `already_said`: the answer is taken from `said`, and the question goes into the step history as asked.
- D is done only when they've said where looking at it leaves them, no `said` entry against the belief is still unraised,
  and no reservation is open ("it still feels different when it's me").

## Code between the calls

- **Offer:** refused when the plan has no `offer_check`, or the record's goal after this turn or the check's `belief`
  does not cite at least one kept `said` entry each, or the offer rules of today refuse it (declined, finished, safety open, a set running). The goal and
  the belief may be built from several of their messages and need no particular phrase (muhammad, 2026-11-22): each is
  the planner's summary, grounded by the `said` entries it cites, and code checks the citations, not the wording. The refusal changes the step to `explore`
  before the writer runs.
- **Challenge:** a `raise`, `reword` or `hold` whose `grounded_in` names no kept `said` entry becomes `none`. **New
  wording is not new evidence** (muhammad, 2026-11-22): an entry that `restates` another counts as the same evidence, so
  "maybe she doesn't believe I can do the job" after "I don't think my boss trusts me" is one piece of ground, not two.
  A held point raised again must stand on evidence its earlier raises did not use, counted by the entries they restate;
  otherwise it becomes `none`. Code keeps `used` and the `nowhere` count; at two `nowhere` the point is `dropped` and
  cannot be raised again.
- **When code changes the plan** (a refused offer, a challenge made `none`, a stage moved), the writer gets a brief for
  the step code set: the plan's `adds` and `question` are dropped, because they were written for the step that was
  refused (Claude's call). For a moved stage, the writer is told the stage and its purpose and builds the question from
  the conversation.
- **Stages:** a stage in `stages_answered` whose cited `said` entries are all kept is recorded answered. `stage_of` moves to
  the first unanswered stage, skipping answered ones; a reply may answer the last stage and finish in one turn. A stage
  marked answered is never the one asked. Stages answered before the set began are recorded on the
  turn that starts it, from the planner's `stages_answered` over the whole conversation, each checked against their
  messages. A walk-through (Show me how) is MANI's text and answers nothing by itself; the start after it fills in only
  what they said, briefly, and never retells the walk-through (`taps.tap_event`, the start fact at `taps.py:111`)
  (Claude's call).
- **Button turns** (Show me how, Not sure, Finish for now, the feelings check after the last stage, the end check's
  answer): their event goes to the planner as a fact, as today, and its writing instruction goes in the writer's brief.
  Show me how's walk-through and the start's fill-in are the places the writer uses their situation, as the client's
  sequence shows. An answer to the open lead-in that re-offers the set needs no new `offer_check` (Claude's call).
- **Safety, pause and hold:** as today, from the plan's `safety`.
- **Record:** the updates above; the step appended.

## The writer

**Reads:** the voice prompt (who MANI is, the three styles, plain warm words, the lines never crossed, examples;
starting from the round-1 prompt `118a03d`, which beat round 4 blind), the conversation window, and a brief:

- their style;
- the step, and what it asks of a reply (for `stay`: no task, no new angle, a question only if it opens room);
- `adds`, in MANI's words;
- `question`, or "no question";
- for a challenge: the point, and the one `said` entry it stands on, with "grant what is fair first, then ask";
- for `partly`/`doesnt_hold`: the `both_truths` line;
- for a set: the stage line to say (code's fixed text), and at the start the answered stages to fill in with their words
  (the one place their words go back, as the client's sequence shows);
- for an offer: the lead-in's parts (their goal, the belief as a possibility, how they could look at it);
- safety direction text when held, as today.

- the readings they rejected, as things never to say or imply. They are MANI's words, not theirs, so they give it nothing
  to retell, and the transcript shows the old reading the writer must not recreate (muhammad's concern, 2026-11-22);
- for the `safety` step and on held turns: the safety direction from the plan's judgement (ask plainly once, never
  repeat a warning already given, the local emergency number, who could be with them), moved unchanged from today's
  prompt into the writer's prompt (Claude's call; safety behaviour does not change).

**Never reads:** `said`, `guesses`, `challenges` other than the one in the brief, `stages`, the step history, or the
planner's reasoning. The brief speaks in MANI's words except where it names the one thing of theirs it needs.

**Writes:** the text only. The words-handed-back rewrite (`echo.py`, `runner._in_its_own_words`) is removed; the
writer is not given material to retell.

## Failure handling, latency and cost

- **Planner fails** (no host, empty, unparsable after its retry): the fixed reply, nothing moves, as today
  (`turn._unanswered`; `CRISIS_REPLY` while held).
- **Writer fails:** tried once more with the same plan and brief, never a new plan, so the safety judgment cannot
  change; then the fixed reply that fits the plan's safety judgment (the pause reply when the plan pauses,
  `CRISIS_REPLY` when danger or unsure, else `TROUBLE_REPLY`). A pause the plan calls for happens whether or not the
  writer answered. The plan's safety judgment is recorded; the rest of the record and the set do not move. A technical
  failure never sends a less safe reply than the plan called for (muhammad, 2026-11-22).
- **Budgets:** one turn budget as today (65 s for both calls, every wait under 90 s), divided so the writer's retry is
  always possible:
  - 5 s are reserved for the write pass, its checks and the response; the models share the other 60 s;
  - the planner gets up to 36 s, its own retry included (today's silence cut and schema retry apply inside it);
  - the writer then has what is left, at least 24 s: two attempts of up to 12 s each, the second reserved for the retry;
  - if the planner leaves 12 to 24 s, the writer gets one attempt and no retry; under 12 s, no writer runs and the
    fixed reply that fits the plan's safety judgment is sent;
  - a writer attempt that falls silent for 6 s is cut and counts as failed.
  The builder sets these as settings next to `chat_budget_seconds` and measures them in the round.
- **Expected (estimates, to be measured):** planner at DeepSeek V4.1 Flash, effort high, about 5 to 6 s (most of
  today's 5.9 s is reasoning); writer with thinking off, 1.5 to 3 s; typical turn 7 to 9 s against 5.9 s; cost about
  $0.0025 to $0.0035 a turn against $0.0019.
- **Edits** restore the record from before the turn, as today; both calls run again.
- **Concurrency:** the write pass takes the thread's lock and stores the reply only when the thread's messages are at
  the version the read pass saw, every input `settle()` and the brief read (built the same way in both passes, and
  fingerprinted whole) is unchanged, and its own `settle()` gives the same result the writer's brief was built from.
  Otherwise the turn is refused and nothing is stored, so writer text never goes out beside a record, step or safety
  decision it wasn't written for. A refused turn answers with today's conflict message, or with `crisis.CRISIS_REPLY`
  when the plan or either `settle()` judged danger (muhammad, 2026-11-22): the crisis reply is never withheld, and the
  person resends for a fresh judgment.

## How it is judged

Before any browser run: unit tests for the record (what is kept, verified, replaced), the guarantees between the calls
(offer refused without its check, challenge without grounding, stage skipping, finish on the last stage), and the
brief (what the writer never receives); integration tests with two scripted calls (two provider calls a turn,
replacing the "exactly one" test; writer failure; planner failure; edit).

Then, with muhammad's yes on the cost (about $0.40 a round plus the comparison's no-cost reviewers):

1. **The review set's eight conversations** in the browser, played and reviewed reply by reply by Claude in Claude Code,
   **four at a time** so host timeouts under load stay a separate measurement. Heard, Understood, Helped, the form's
   questions and the client's three scores; and counts: retells, re-asks, early offers, stages re-asked, challenges not
   grounded in their words, a held point pushed again without new ground, a rejected reading recreated by the writer,
   stays overridden, invented details.
2. **Blind comparisons, both orders:** stage 2 against round 4, and stage 2 against stage 1, by the anchored rubric.
3. **Conversation failures reviewed as failures** (muhammad, 2026-11-22), not as fields filled in: the writer
   bringing back a rejected reading in any wording; treating a MANI interpretation as something the person confirmed;
   repeating a challenge after its evidence was used; the planner missing that a challenge went nowhere.
4. **Primary measure:** Helped and Moving them forward. Plan-following is a diagnostic only: from the traces, how often
   the text did what the brief said, to tell a planning failure from a writing one.
5. **Latency and cost** from the round's traces and the key's usage.

## Decisions

Decided by muhammad, 2026-11-22, each as recommended:

1. **Models:** both calls on DeepSeek V4.1 Flash; the planner thinks at effort high, the writer with thinking off. A
   stronger planner (GLM 5.2) is a separate experiment afterwards, with nothing else changed, if stage 2 still misses the
   right issue or the help.
2. **Grounding enforced by code**, by evidence reference, with restatements counted as the same evidence and a point
   dropped after twice `nowhere`.
3. **Offer checked by code**, before the writer runs, by cited evidence that may span several messages.

## Out of scope, raised separately

- **"Never write words for them to send"** (the client's rule) caused repeated refusals and retelling in the driving-test
  conversation. muhammad: clarify its scope with the client (no drafting messages for them or putting words in their
  mouth, but helping them explore what they want to say) before changing it.
- **Host timeouts under concurrent conversations** (5 of 163 calls): a reliability item in PORT-STATUS.

## Left to the builder

Field descriptions and exact prompt wording within the rules above; how `mani.md` divides into the two prompts; the
brief's wording; test names; where the word check's threshold sits for `said`, `stages` and `goal`.
