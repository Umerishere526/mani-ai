---
date: 2026-12-01
summary: Lolly's threshold appendices and nine standard chats became the measure; crisis words, capsules, Directive voice, the E belief, distress rules and the close after a framework changed to match.
failed:
  - "Tried keeping our five question jobs and only rewording the style rules toward her chats; failed because muhammad's test still asked for the last incident twice, since the jobs and the last-time examples steered every question"
  - "Tried writing prompt examples by paraphrasing the client's standard chats; failed because seven of her sentences came through word for word, which the model would repeat to everyone (caught by test_threshold.py)"
---

# The threshold standard, adopted (2026-12-01)

muhammad pasted the client's two appendices (Master Threshold, Master Safety Threshold), her nine standard chats
(Workplace, Personal, Safety × three styles) and three Directive chats from our build. The analysis is
[`docs/evaluation/threshold_matrix.md`](../../docs/evaluation/threshold_matrix.md); he took every recommendation.

- **Which build a pasted chat came from:** check the button labels against each branch before mapping. Those chats
  said "Continue chatting", which only `origin/main` has; this branch said "Keep Chatting". Local `main` was weeks
  behind `origin/main`, and the sandbox blocks `git fetch`, so the cached ref was all there was.
- **Most gaps were our own rules, not the model.** Directive hedged because every reading had to be a possibility; E
  was a dead end because the belief had to be theirs; there was no practical phase because "no plans before a set
  finishes". Before blaming the model, look for the rule that forbids the thing.
- **The one model gap:** at B it chose a fact ("saying no costs me the bonus") as the belief and then disputed it.
  `set.md` now says what a conclusion looks like and that a real risk stands.
- **Crisis:** the pausing reply now sends the client's approved words in place of the model's, with no question. Two
  exceptions are ours and must be shown to Lolly: no one to call (R151) and already acted (R90). Her named story,
  Every Storm Runs Out of Rain, is not in the library; only Calm Your Mind is named until she says which she means.
- **Running the suite here:** the sandbox refuses local Postgres sockets, so tests run outside it, against the
  throwaway DB (`KEEP_DB=1 scripts/test_db.sh`, port 55432) seeded first.
- **The close after a framework** (R171, muhammad chose the shape the same day): the framework ends at E, Mani leads
  the practical steps, `check` asks how they feel, `conclude` names one Library resource and shows the final buttons
  once. Code holds only the order, in the record key `close`; migration 046 retired the old `feelings_check` phase. The
  branch stack needed `supabase migration up --local --workdir .scenario-runs/cadence-stack` and a reseed.
- **Her chats as the measure (decision 8):** `evals/threshold.json` holds all nine; `threshold_eval.py` scores each
  reply at its point, `threshold_replay.py` checks structure. Writing the guard test (`test_threshold.py`) caught seven
  of her sentences I had pasted into prompt examples the same day, so examples from a standard leak in even when you
  mean to paraphrase: write them about someone else from the start.
- The temperature was set back to 0.3 (muhammad).
- **Her questions, not ours (later the same day):** muhammad's own test still asked "the last time" twice where her
  standard asked which boundary and what he had tried. The cause was our question rules, not wording: five jobs
  (situation, feeling, belief, wants, step), "prefer the last time", Directive's "one specific recent example", the
  nudge to offer a list after a run of questions, and a ban on judging the situation. Replaced by her working order
  (problem, tried, obstacle, stakes, impact, belief, goal), a read of the situation before most questions in every
  style, and a goal check before the offer. A rule about how to ask beats any example of what to ask.
- **Measure before claiming (same day, after I overclaimed):** I said the new question rules would make both of
  muhammad's turns go her way without running anything. The first Directive Workplace run scored 3.26/5. Causes found
  in the replies, not guessed: my own examples taught "it's not X, it's Y" (the model copied it into almost every
  early reply), the offer came before impact and goal were asked, and `abcde.md` and `directive-set.md` still said A
  is "the last time". Fixed one at a time with the same 19 replies re-scored: 3.26, 3.26, 3.11, then 3.50 on two
  samples. One sample of 19 moves by a few tenths on noise, so use `--samples 2` and read the replies, not only the
  number. Also found a live bug: inside a set a question written in both the text and the question field was sent
  twice (`with_question`). A shell that exports a dummy `OPENROUTER_API_KEY` for pytest also overrides the real one
  for a paid run: 19 calls returned 401.

See [[failure-classes-from-later-branches-2026-10-21]] for why a change to how Mani talks starts from one root cause.
