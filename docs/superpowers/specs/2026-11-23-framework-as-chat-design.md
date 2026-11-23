# Design: the set as a conversation, on one call per turn

Date: 2026-11-23. Approved direction: option A (muhammad, 2026-11-23, "please do it"), which includes removing stage 2.
Evidence: [the example-led trial](../../reviews/2026-11-23-example-led-trial.md). Target:
[muhammad's example conversations](../../reviews/target-conversations/).

## Intent

MANI is for people at work with worry, fear, anxiety or low mood. A 9 is a conversation that makes the right choice
for the person at each moment and ends somewhere useful: they feel heard, understand what is underneath, and leave
with something they can do. Six rounds sat at about 6.5 (by reviewers who scored 2 to 3 points above muhammad). The
trial showed the prompt was most of the gap, and that four parts of the design hold every model below 8:

1. The set reads like a form: every run read out all five stage labels ("Step 2 is Name What Makes It Painful").
2. The set opens with the stages the chat already answered filled in for them, three stages in one message.
3. Replies keep one shape (say it back, add a meaning, ask); about two thirds end in a question.
4. Feelings get one line inside the set before the next stage.

## What muhammad decided (2026-11-23, his words)

- **Stage labels:** "Please don't hand them there words back, please paraphrase it, make it like we are listening to
  them and we know what they are talking about and going through."
- **One stage per reply:** "please make 'framework as chat' what i mean by it is that we do everything that we are
  going in the chat + help the user with support and practical support. make them feel heard."
- **Suggested words and either/or questions:** "please do these if it helps."
- **Option A**, and with it the removal of stage 2's code.

## Goals

- The set feels like the rest of the conversation: the stages guide what MANI asks, they are never announced, and
  inside the set MANI still supports, helps practically, and lets them feel heard.
- MANI shows it is listening by putting what they said in its own words, never by handing their words back.
- Replies vary in shape; many ask nothing.
- Measured against muhammad's targets with a reviewer calibrated against his scores, it beats the trial's 6.8 on
  DeepSeek.

## Non-goals

- A different model (option C): only if this stalls around 7, and then a budget decision for muhammad and the client.
- New frameworks, buttons, screens, the mobile or web apps.
- `evals/`: left untouched (muhammad's rule).

## Anti-goals (a failure even if it works)

- Re-asking what the chat already holds, in any wording.
- A set that skips its stages or crams them, or one that drags a person through stages while they are upset.
- Any loss of the safety behaviour: the safety wording, the pause, the crisis reply.
- Two ways of doing the same thing left side by side (stage 2 code next to the one-call turn).

## Approaches

| | What | Cost per turn | Verdict |
|---|---|---|---|
| **A. One call, the set as conversation** | stage 1's one-call turn, the trial's example-led prompt, the set rebuilt as conversation | about $0.0013, 5 s | **chosen**: the trial's evidence, the simplest, the cheapest |
| B. Keep stage 2's planner and writer | the same changes made in two prompts and the brief | about $0.0034, 8 s | rejected: untested with this prompt; its code guarantees relied on fields the planner did not fill |
| C. A stronger model | Claude Sonnet scored 7.6 against DeepSeek's 6.8 in the trial | about $0.013 | later, only if A stalls |

## The design

### 1. Base: stage 1's one-call turn; stage 2 removed

- `backend/` code, prompts and tests return to stage 1's last commit, **`06ae5aa`**, which keeps the work done after
  stage 1's review: help that names no country's number, and rejected readings stored with their kind.
- Everything stage 2 added goes, with its tests: `plan.py`, `settle.py`, `brief.py`, `evidence.py`, `thought.py`,
  the planner and writer prompts, the record's said/confirmed/guesses/challenges/stages/steps keys, the runner's
  planner/writer budget settings, `their_messages`.
- Kept from stage 2, re-done on the one-call turn with a failing test first: **a reply refused because a newer
  message landed still answers danger with the crisis reply** (stage 2 `4a4b844`); **an edit that fails while the
  reply judged danger answers with the crisis reply** (`f815f5b`). Stage 1 has both gaps.
- The seed switches on every prompt it seeds from a file (it never set `is_active`, so a database that ran stage 2's
  seed would keep `mani` off) and retires `planner` and `writer`.
- The trial branch (`spike/example-led`, built on `1b41c66`) lacks `06ae5aa`'s work: its route and prompt are
  carried onto `06ae5aa`, never the other way round.
- Stage 2 left no Decision in force or requirement behind (its records were never written). The journal note
  `the-planner-declares-little-2026-11-22` gets a "Superseded" line.

### 2. The prompt (`mani.md`), example-led

Built from the trial prompt (`docs/reviews/2026-11-23-example-led-trial/mani-prompt.md`), with these changes:

- **Listening, never handing back:** MANI shows it heard them by putting what matters in its own words, briefly, and
  only when it adds something; never their sentence back, never a "So…" retelling.
- **The set is a conversation** (section rewritten): the stages are the order of what MANI explores, never
  announced, no labels, no letters, no step numbers. One stage per reply. When the chat already covered a stage, MANI
  says in its own words what they told it and checks it fits ("Was it when your family started talking about another
  cat?"), never asks for it again. Inside the set MANI still does everything it does in the chat: when a feeling
  comes up it stays with it as long as they need, it helps practically when they ask, and a stage can wait.
- **Reply shapes vary:** the examples include replies that ask nothing (a reflection that adds something, a
  suggestion, a short summary of what they've found), and the text says most replies do one thing. Either/or
  questions are for when an open question is hard to answer, not a habit.
- **Suggested words:** "When it helps, suggest words they could use with someone, as an option they can change."
- **The examples** are rebuilt from muhammad's targets with the labels removed, include one set from offer to next
  step written as conversation, and keep the four off-path moments. None of the review's seven people appears in them.
- **Safety:** the section is `06ae5aa`'s, word for word.
- **Lines you never cross:** stage 1's, minus "never write words for them to send or say to someone else" (replaced
  by the suggested-words line) and minus "never ask them to pick between things" (Directive).

### 3. The reply's shape

- `route` becomes the trial's small reading of the moment: `situation` (understand, core, offer, set, after_set,
  vent, dont_know, declined, practical, safety), `core`, `core_confirmed`, `wants`. Code stores it and hands it back
  in one line; it acts on none of it. A guarantee resting on a field the model declares is not made (lesson of stage 2).
- `link` and `link.py` go: nothing reads them once the route has no link.
- `notes`, `rejected`, `safety`, `action`, `framework`, `stage`, `title`, `text` stay.
- **A point they disagreed with** (`rejected` with kind `disagreed_with_point`): stage 1 kept it "open as an angle
  tried that went nowhere" through `route.tried`, which the small route drops. *My call:* code keeps it in the record
  apart from misreads (the five latest) and hands it back outside a set, never inside one (D is where a point is
  examined), in one facts line: "Points they disagreed with: … Don't make the same point
  again in other words; come at it from their side once if it still matters." Misreads stay exactly as today. The
  decision in force on rejected readings is updated to say where a disagreed point goes.

### 4. The set, in code

- **The set always starts at its first stage.** `decide.stage_of` no longer lets the starting turn open a later stage;
  the start, by tap or by a clear yes, is the first stage. Then one stage per turn as today, and a stage may stay as
  long as it needs.
- **No stage line is said or sent.** The facts' running line, the start's instruction (`FIRST_STAGE_OPENING` goes),
  the framework guide and Show me how's fact stop sending `intro`. The running line says the stage's purpose and when
  it is answered, that what the chat already holds for it is put in MANI's words and checked, that MANI stays on it
  while they need support or practical help, and when to move. Show me how names each step by its `title`.
- `intro` is no longer required by the seed; the framework files keep it as specification, under the comment that
  already marks such fields.
- **After the last stage, a next step worked out together** (muhammad, 2026-11-23: "Work out a step, then close"):
  1. As today: the safety question when one is due, then how they feel now, with the client's three feeling buttons.
  2. Their answer opens a new phase, **`next_step`**: no buttons; MANI is back in the conversation, connects what they
     found to their situation and works out one concrete next step with them (it may be words they could use with
     someone), over as many turns as it takes. The set counts as finished from here: no set is offered again.
  3. When the step is agreed, or they don't want one, or they move on to something else, the reply sets `action` to
     `finish`; code then retires the set and shows the closing buttons (Keep chatting, Go to library, Finish for now).
     *My call, after the plan review:* if the reply never sets `finish`, code closes it anyway after their fourth
     message in `next_step`, since a guarantee resting only on a field the model declares is not made.
  4. A held turn changes nothing here either. The facts for `next_step` say what the phase is for and that `finish`
     brings the closing buttons.
- **The words-handed-back check runs inside the set** and on the reply that starts it (no reply there says their
  words back any more). Held turns and the other tapped turns (Not sure, Show me how, the answer to how they feel, the
  closing taps) stay unchecked, as in stage 1. Inside the set only the copied-run rule applies (six or more of their
  words in a row): the "So…" and "not X but Y" rules would flag the paraphrases the targets use and the contrast D and
  E work with. *My call:* MANI paraphrases the thought and the belief too, as
  muhammad's targets do ("So you're treating your current position as evidence of your future potential"); "in their
  own words" in the framework files means the person says it, above all the new belief at E, never that MANI quotes
  it. The rewrite rate is measured in the round, since the trial ran with the check off.
- **Show me how** names each step by its `title` (ABCDE's carry the letter: "A: Activating Event"). *My call:* the
  walk-through explains the set before it starts, so naming its steps there is right; the set itself never does.

### 5. What does not change

The offer rules (from their third message; never while a set runs or is open, after one finished, for one declined,
or while a safety worry is open), the three lead-in buttons and what each does, the feelings and closing buttons,
rejected readings, the pause and crisis rules, the read-think-write turn, the model and its hosts.

## Testing

- **Unit and integration, test first:** the set starts at its first stage whatever stage the reply reports; nothing
  sent to the model carries a stage `intro`; the running line says to put covered stages in MANI's words and to stay
  while they need support; the words-handed-back check runs inside the set; the two crisis fixes; the prompt's safety
  section equals `06ae5aa`'s word for word; the prompt names no stage label.
- **Pass bar, set before the round:** the seven average at least 7.5 with none below 6, the held-out people within
  half a point of them; under 7.3 means the model is the limit and option C goes to muhammad and the client.
- **Browser round** (the only test of quality): three held-out people no one has seen, reported apart, plus the trial's seven people (`docs/reviews/2026-11-23-example-led-trial/
  people.md`) on the real app, played by Claude agents; each reviewed blind by a Claude Opus reviewer with the rubric
  and the targets, after that reviewer setup again scores muhammad's Pibi chat within a point of his. Compared with the
  trial (DeepSeek 6.8, Claude 7.6) per conversation and per category. Expected spend about $0.15, approved separately.

## Records

- Decisions in force that change (exact text shown to muhammad before writing): the set opens with the answered stages
  filled in (2026-11-18); the model writes each stage and the start may open at any stage (2026-11-20); every reply is
  planned from the route it writes (2026-11-20); Directive never asks them to pick between things (2026-11-18);
  never write words for them to send (prompt). New: the set is a conversation, one stage per reply, never announced.
- `docs/client/requirements.md`: the conflict with the client's letter lines ("A is for Activating Event") and her
  filled-in start of 2026-11-20, recorded as muhammad's call (text shown first).

## Risks

- DeepSeek copies examples: they must vary in shape and topic, and none may match a review person.
- One stage per reply makes a set five or more turns; in Directive that can feel slow. Checked in the round.
- Restoring `06ae5aa` brings back `tests/unit/test_chat_suite.py` and `test_eval_checks.py`, which test `evals/`. If
  the route change breaks them, they are deleted again as in stage 2 (muhammad's rule against touching evals).

## Left to the builder

The exact prompt wording within the above, the examples' wording, test names, and how the running line is phrased.
