# An overseer and three style writers

2026-11-24 · branch `feat/overseer-and-style-writers` · worktree `../mani-ai-overseer`

## Why

Today one model call does everything for a turn: it writes what Mani says, judges safety, reads the moment, proposes
the next move (offer, stage, finish) and keeps notes. Two things keep failing in the conversations muhammad reads:

1. **The conversation doesn't move.** Mani circles one subject, asks a third question about the same thing, or sits in
   a stage without progressing through the client's cadence.
2. **There are no insights.** The moments that make a conversation feel worth having are missing: the person has said
   two things and hasn't joined them, and Mani joins them at the right moment. ("You said your mum rings when the tap
   breaks, and Faisal texts when the car breaks.") The prompts ask for observations (Directive §3.4, Reflective and
   Supportive "What a good reply gives"), but their examples only restate one thing back. They never join two, and the
   model copies the examples.

One call can't both write in a voice and stand back to judge whether the conversation is going anywhere. This design
splits those jobs: **three writers, one per style, write; one overseer judges.**

muhammad asked for this explicitly, and for it to be built without being bound by the current "Decisions in force".

## Goals

- Every reply is read by an overseer that sees the whole conversation and judges:
  - **Safety and crisis.** It owns these entirely.
  - **Progress.** Is the conversation moving through the cadence, or circling?
  - **Insight.** Has the person said two things they haven't connected, and is now the moment to connect them?
  - **Style.** Is the draft in its style?
  - **The proposed move.** Should it offer the set, move to the next stage, or finish?
- When a draft fails, the overseer sends it back **once** with a short note, and the writer redrafts. The overseer never
  writes a normal reply itself, so the voice stays the writer's.
- Each style has its own writer and prompt, with examples that show the kind of connection the overseer will ask for.
- muhammad tests it as he tests today: real conversations in the chat-tester.

## Non-goals

- No change to the frontends, the API shape, sign-in, threads, the library or the summary.
- No change to the client's frameworks, their stages, their buttons or the order code enforces (`decide.py` stays).
- No evals. Testing is in the browser, with conversations reviewed in Claude Code.

## Anti-goals (would make this a failure even if it works)

- **Insight on every turn.** An overseer that sends back every draft to "connect two things" makes Mani a lecturer.
  Most drafts should pass untouched. The overseer's prompt has to make passing the normal case.
- **The overseer telling the person what they feel.** The client's universal rule is that Mani does not label. A joined
  connection is said as their own two things put side by side, or as a question, never as a verdict.
- **Safety lost in a handoff.** On 2026-11-22 the planner/writer split moved safety wording to the writer, and the help
  line went unsaid ([[the-planner-declares-little-2026-11-22]]). Here no writer ever handles safety.
- **A slow chat.** Every wait still fits under the 90 s turn budget (`runner.py`).

## Approaches considered

- **A. The overseer before and after.** The overseer briefs the writer on what this turn should do, then checks the
  draft. It gives the most control, but its first half is the planner → writer split that lost blind on 2026-11-22
  (6.2 against 6.7): the writer did only what the brief pointed at.
- **B. The overseer after only. (Chosen by muhammad.)** The writer sees the whole conversation and writes. The overseer
  reads the draft and passes it or sends it back once with a note. Nothing is lost in a brief. It costs two calls on
  every turn, and three on a turn that's sent back.
- Who decides the structural move (offer, stage, finish): **the writer proposes it with its draft, and the overseer
  approves it or sends the draft back (chosen by muhammad).** If the overseer decided alone after the draft, the text
  could disagree with the move (a draft asking a question while the overseer decides to offer the set).
- Scope: **replace the chat turn in the real backend (chosen by muhammad)** rather than a standalone prototype, so a
  win can merge and the test is the real chat with its set, buttons and safety pause.

## How a turn runs

```
their message
   │
   ▼
turn.py (read): builds the writer's request, as today
   │
   ▼
runner.py (think, no connection held): the pipeline
   1. writer(style)  ──► Draft: text, options, proposed move, notes, title
   2. overseer       ──► Review: safety, rejected readings, verdict
         verdict pass ─────────────────────────────► reply = draft
         verdict send_back(note) ─► 3. writer redraft with the note ─► reply = redraft
         safety needs it ─────────────────────────► reply = overseer's safety text
   │
   ▼
turn.py (write): _apply, as today, with the reply composed from Draft + Review
```

- **The writer's request** is today's: its style prompt, notes, the conversation, their message and the facts line.
  Only its output schema changes (below).
- **The overseer's request** is its own prompt, plus:
  - the conversation;
  - their message;
  - the same facts line the writer saw (stage, open offer, held turn, rejected readings, and so on);
  - the style name;
  - the draft and its proposed move.
- **The redraft** is the writer's original request, plus the first draft as an assistant message, plus one system
  line: the overseer's note. It goes out without a second review. One send-back only.
- **Safety is judged on every turn, including held turns.** Who writes depends on whether safety is what this turn
  is about (muhammad, 2026-11-24):
  - **Safety is the subject: the overseer writes the whole reply** (`safety_text`), and the draft is discarded. That
    covers:
    - a worry raised for the first time (asking plainly what they mean);
    - danger now;
    - a body symptom;
    - the "how are things now" turn after a pause;
    - the answer to the end check after a set;
    - a start tapped while a worry is held (today's `HELD_START`).
  - **A worry is open but they have gone back to their topic: the writer's draft goes out**, reviewed as usual. The
    overseer gives `safety_line`, one line on how to reach help if it gets worse, and code adds it after the reply,
    the way it adds the call-now line today. The line is added once per open worry; the record marks it said.
  - **Code decides which case applies, not the overseer.** It runs the review's `safety` through `judged.judge` with
    the thread's state, as today, and says "safety is the subject" when:
    - the state after this turn is `danger`;
    - this turn moves the state from clear;
    - it is a return-check or end-check turn;
    - a start was tapped while held.

    If that case fires and `safety_text` is empty, the fixed `crisis.CRISIS_REPLY` goes out. An unwritten safety
    turn never falls back to the draft.
  - **The writer is told nothing about safety.** Every safety line in today's facts block moves to the overseer's
    facts: "This reply is about their safety", the open-worry line, the return-check instruction, `HELD_START`, and
    the held variants of the set's running line.
  - **Code's fixed pieces stay as they are**: the pause reply, the end check and the call-now line.
- **When the overseer gets no answer**, the turn gets the fixed reply: `crisis.CRISIS_REPLY` while a worry is open,
  otherwise `crisis.TROUBLE_REPLY`. An unjudged draft never goes out. When the writer gets no answer, it's the same as
  today: the fixed reply.
- **The draft is never streamed to the person**, as today. A sent-back turn simply takes longer.

## The agents' outputs

**Draft** (writer): `text`, `options`, `action` (proposed), `framework` (with `offer`), `stage`, `notes`, `title`, and
four fields kept from today's `Route`: `core`, `core_confirmed`, `came_for` and `came_for_when`. It's today's
`TurnReply` without `safety`, `rejected`, and the rest of `route`. *(Builder check, my call: those four carry the
2026-11-23 fixes that stop a confirmed belief being asked for again and keep past-or-ahead straight, and
`facts._holds_confirmed_core` and the memory's route line read them. They stay with the writer as its working memory,
stored in the record as today.)*

**Review** (overseer):

- `safety`: today's `Safety` model, unchanged, so `judged.py`, `pause.py` and the crisis code read it as they do now.
- `safety_text`: the whole reply, when safety is this turn's subject. Otherwise null.
- `safety_line`: one line on how to reach help, when a worry is open and they have moved on and the line has not been
  said for this worry. Otherwise null.
- `rejected`: today's `Rejected` list, which the overseer now fills from their message. Code keeps it and hands it to
  both agents on every later turn, as today. (The journal shows a model forgets corrections unless code keeps them:
  [[corrections-stick-when-code-keeps-them-2026-11-22]].)
- `verdict`: `pass` or `send_back`.
- `note`: with `send_back`, one or two plain lines to the writer. The note names what to change and grounds it in the
  person's own words. It is never the reply's text. Examples:
  - "Third question about his mum. He's said the taps and that Faisal doesn't know. Put those two side by side."
  - "He asked for help. Give one concrete idea."
  - "Offering the set now is early: you have the belief but not what it costs him."
- `checks`: the overseer's one-word reading of each check, for the trace and review. Code acts on none of them:
  `progress` (`moving`, `circling`), `insight` (`not_due`, `given`, `due_missing`, `forced`), `style` (`fits`,
  `drifted`), `move` (`approved`, `refused`).

**The reply `_apply` receives** is composed by the pipeline:
- the text from the draft, the redraft or `safety_text`;
- the move fields from the final draft;
- `safety` and `rejected` from the review.

So `_apply`, `decide.py`, `judged.py` and the pause code keep working on the same fields they read today.

## The overseer's prompt

A new file, `backend/content/prompts/overseer.md`, seeded like the style prompts. It holds:

1. **Safety**, moved word for word from the style prompts' Safety section, with the `safety` field rules, plus how to
   write `safety_text` in the chosen style's manner.
2. **The cadence**, from the client's spec (`backend/docs/specs/conversational-styles.md`):
   1. understand the issue in about two to four exchanges, checking rather than labelling;
   2. offer the set once the belief, its cost and the want are in their words;
   3. move one stage per reply, never skipping one;
   4. after the last stage, follow the style's own order;
   5. close.

   "Moving" means each reply adds something or takes the next step. "Circling" means the same ground asked again, or a
   stage held without reason.
3. **Insight.** When it is due: the person has said two things, in their own words, that bear on each other, has not
   joined them, and the draft doesn't either. When it is not due: they're in pain and need staying with; they joined it
   themselves; it was already said; or it would need a detail they haven't given. How it is said is the writer's job;
   the overseer only names the two things. **Passing is the normal case.**
4. **Style.** The three styles' behaviour, from the client's spec: Directive leads, Supportive accompanies, Reflective
   mirrors and explores. Plus the no-labelling rule.
5. **Habits.** The stock phrases and habitual figures that today's edit pass removes. A draft with one is sent back
   with a note naming it, replacing the stock-phrase edit in `runner.py`.
6. **The move.** Approve the writer's proposed `action` and `stage` only when the cadence allows it; otherwise
   `send_back` with why.
7. The output fields, as above.

## The writers' prompts

The three files `mani-directive.md`, `mani-supportive.md` and `mani-reflective.md` stay, one per writer, with:

- **The Safety section and the `safety`, `route` and `rejected` field rules removed.** In their place, one line: when
  something they say speaks of danger, write the reply as normal; another part of Mani handles safety.
- **New examples that join two things the person said**, drawn from the Imran sessions muhammad approved on
  2026-11-24 ([2026-11-24-imran-sessions.md](2026-11-24-imran-sessions.md)) (the taps and Faisal not knowing; the mum ringing and the brother texting; the nine-year-old and the
  twenty-six-year-old). They are written per style, the way those sessions differ.
- **A line on reading the overseer's note**: when a system line headed "Note from review" follows your draft, rewrite
  the reply to answer it, in your own style and voice, and change nothing else that was right.

## What goes

These existed only to support the single call, and go in the same change:

- `Route`'s other fields (`situation`, `wants`, `on_now`) and every read of them. The four that move into the Draft
  stay.
- The stock-phrase edit (`runner._without_stock_phrase`, `check_phrases`, `Flow.stock_edit`, `call.stock_phrase`).
  The overseer's habits check replaces it.
- The safety section and safety fields in the three style prompts.
- `runner.Model`'s rule that a turn asks the model once. The pipeline replaces the single `client.complete` in think.

## Trace and review

Each turn's trace adds, for muhammad's review in the chat-tester's debug view and `turn_traces`:
- the overseer's `checks`, `verdict` and `note`;
- whether the reply was redrafted, with the first draft's text kept under debug;
- each call's latency.

Every call is recorded in `llm_calls` with its own purpose (`chat_writer`, `chat_overseer`, `chat_redraft`).

## Models and cost

- **Models:** all three agents run on DeepSeek V4.1 Flash on Crusoe, falling back to DeepInfra as the chat does today,
  with the overseer at reasoning effort `high`. This is a seeded row per prompt, so either agent's model can change
  without code.
- **Cost:** about 2× today's turn, and 3× on a sent-back turn. That is over the in-force $0.002 a turn. muhammad set
  this aside for this design; the trace's costs will show the real figure.
- **Latency:** about the writer plus the overseer, plus one more writer call on a sent-back turn. Each call keeps
  today's stall cut (15 s silent). *(Builder check, my call:)* the 65 s model budget is split so the overseer is
  never starved:
  - the writer's draft has 30 s, retry included;
  - the overseer always has at least 25 s;
  - a redraft runs only when at least 15 s of the 65 are left. Otherwise the first draft goes out, already judged.

  The 90 s outer budget is unchanged. A writer that misses its 30 s gives the fixed reply, as a call with no answer
  does today.
- **Every call is a chat call to the client.** All three keep `Purpose.CHAT`'s deadline and priority tier, whatever
  purpose they're recorded under.

## Tests

The tests follow CLAUDE.md: a fake `complete` built from the real interface returns scripted `Call`s per agent, and
assertions are on the messages each agent was sent, not only the outcome
([[the-planner-declares-little-2026-11-22]]: "the scripted writer hides the brief"). They cover:

- a pass sends the first draft, and the overseer saw the draft and its proposed move;
- a send-back runs one redraft whose messages end with the first draft and the note, and the redraft goes out without
  a second review;
- a refused move: the redraft's move is the one applied, and `decide.py` still holds it to one stage;
- safety: a danger review replaces the draft with `safety_text`, and the pause and crisis paths fire as today. A
  first worry, a return check and a held start are each written by the overseer. An open worry they moved on from
  sends the draft with `safety_line` added, once. A safety-subject turn with an empty `safety_text` sends
  `CRISIS_REPLY`, and the writer's messages never contain a safety line;
- no answer from the overseer: the fixed reply goes out, never the unjudged draft;
- a send-back past the budget sends the first draft;
- the rejected list from the review is kept and reaches both agents on the next turn.

Before any paid run, muhammad is asked. A single live smoke turn per agent comes before a review round (a lesson from
2026-11-22).

## Records

On merge, these "Decisions in force" in `backend/PORT-STATUS.md` change. muhammad decides the wording, and nothing is
edited without his approval:
- "One model call per turn, plus one edit…"
- "Every reply is written from a reading of the moment…"
- the $0.002 a turn in the chat model entry.

The 2026-11-22 journal note's lessons apply here and are cited, not repeated.

## Left to the builder

- How the pipeline plugs into `runner.py`. Either the `Model` handed to the turn runs the pipeline on the write pass,
  or turn.py hands the pipeline a writer request plus an overseer context. Pick the one that keeps `turn.py`'s read and
  write passes as they are.
- The exact wording of `overseer.md` and the new examples. These are hard writing (Fable, per muhammad's preference),
  and muhammad reviews the examples before they ship.
- The schema names and module layout (`mani/chat/pipeline.py` is the expected home).
