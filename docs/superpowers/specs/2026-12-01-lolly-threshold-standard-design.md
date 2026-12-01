# Rebuilding the chat toward Lolly's threshold standard, 2026-12-01

Status: **approved by muhammad, 2026-12-01.** Nothing is built. His answers: `feat/chat-on-gpt-6-luna` is a
colleague's and unrelated; `main`'s chat model is unchanged (DeepSeek V4.1 Flash). He did not answer whether `mobile/`
and `web/` may change, so the plan assumes **backend only**: Go to Library carries a section, and the recommended
resource is named in the text, until he says otherwise. Written for an engineer who will plan the work without
asking muhammad.

## 1. Intent

Lolly (the client's behavioural expert) delivered nine conversations (Workplace, Personal, Safety, each in Directive,
Reflective and Supportive) and two appendices (Master Threshold, Master Safety) on 2026-12-01. She asked for an
assessment of what can be built and calls these "the standard we want MANI to achieve". muhammad ruled on 2026-12-01
that **her documents are binding**: every decision in force that conflicts with them is retired, and the chat is rebuilt
toward her phases.

Why: the earlier chat design (a large prompt plus code checks, then the offer gate) kept losing to her examples. It
made offers late or never, rewrote questions her examples ask, hedged every Directive reply, ran a framework past the
person's real problem, and ended without a conclusion. A prompt of 56,000 characters is followed only in part by the
chat model (journal: patching-the-prompt-stopped-working-2026-11-25), and the model copies examples more than it
follows rules (a-session-not-a-set-of-rules-2026-10-29, example-led trial 2026-11-23).

Her three capabilities, which every style must meet: hear the user, meet them where they are, move them forward.
Style changes how MANI delivers, never the quality.

## 2. Goals, non-goals, anti-goals

**Goals**
- The conversation moves through her phases, owned by code, and can step back when the person is not helped.
- Everything she fixed is produced by code, identical in all three styles: button labels, order and placement; the
  explanation after Tell me more; the plan question and crisis text; the Library recommendation before the closing
  buttons.
- Style differences are behavioural, per her style table (understanding, insight, questioning, ABCDE, Dispute, Effective
  New Belief, recommendations, action plan, uncertainty, conclusion).
- Safety is its own track that overrides any phase.
- The prompt shrinks to a short shared core plus the current phase and a few short exchanges from her conversations.

**Non-goals**
- Reproducing her sentences. Her appendix calls them "illustrative engineering benchmarks".
- Thought Reframe and the paused frameworks. Her standard covers ABCDE only; Thought Reframe is paused.
- Writing or running evals (standing rule). Testing is in the browser with the chat-tester; replies are read by Claude.
- New clinical decision rules. Where her appendix defers to "the approved safety protocol" without giving it, the
  existing provisional decisions (S1 to S18) stay in force until she answers the questions in the assessment.

**Anti-goals (a failure even if it technically works)**
- Mani copying her sentences into other topics. Her examples go into the prompt as single exchanges, and we test with
  topics she has not seen (muhammad's five proposed topics of 2026-11-24).
- A phase machine that moves on without the person: no phase is "completed" for its own sake.
- Any question asked in the reply that pauses a chat, or any reply after the restriction.

## 3. Constraints

- Branch from `origin/main` (what Lolly tested; four commits past where `feat/offer-gate` began). Not from
  `feat/offer-gate`: most of its machinery is the gate being replaced. Pieces worth keeping are carried over by
  hand and named in the plan. Whose `feat/chat-on-gpt-6-luna` is on the remote, and whether it changes `main`'s
  model, must be known before the first commit.
- One model call per turn (journal: CHECK-1 failed at +5.5 s and 63% timeouts). Speed is already one of her complaints.
- Client documents rank above decisions in force; muhammad's rulings of 2026-12-01 (below) outrank the older ones.
- Never push, merge or open a PR. muhammad's records (Decisions in force, requirements, client-facing text) are edited
  only after he sees the exact text.
- Golden rules in CLAUDE.md: 150-line components, `?.`/`??`, no hardcoded user-facing strings in the frontends (the
  fixed strings she specifies live in the backend, as the current button labels do in `greeting.py`).

## 4. Approaches considered

| | What it is | Trade-off |
|---|---|---|
| **A (chosen)** | Phase state in code; per turn the model gets a short core, the style, the phase's job and short exemplar exchanges, and returns the reply plus a few signals that code uses to move the phase | Largest build. Risk sits in the signals; it is one judgment per turn instead of dozens of prompt rules |
| B | Edit the current design in place: swap buttons and crisis text, shrink the gate, add Phase 4 and the conclusion as prompt sections | Smallest diff, but phases live only in the prompt; the journal shows two failed rounds of exactly this |
| C | A planner call, then a writer call | Most control, but a second call every turn (latency) and the "planner declares little" result |

muhammad chose A, with these calls of mine (his answer: "go with your three calls"): a branch from `origin/main`;
ABCDE only; test with unseen topics, no evals.

## 5. The design

### 5.1 Phase state (code owns it)

One record on the thread, `phase`, with these values (her names):

`understand` → `offer` → (`explain` if they tap Tell me more) → `abcde` (stage A to E, as today) → `feelings` →
`practical` → `effectiveness` → `conclusion`, plus `free` (chatting after Keep chatting or Continue chatting).

- The model never sets the phase. It returns **signals** with each reply: `problem_clear`, `cost_known`, `wants_change`
  (together they let `understand` end and the offer come), `stage_answered`, `not_helped` (the person says the
  framework is not helping or the real problem is elsewhere), `option_chosen`, `plan_agreed`, `ready_to_conclude`.
- Code moves the phase forward on signals and taps, and **back** on `not_helped` (to `understand` or `practical`, per
  her Personal conversation). Nothing forces progress: with no signal the phase holds.
- The phases `feelings` and `effectiveness` use the same buttons (Feel better | Feel the same | I'm not sure yet) and
  are asked once; a typed answer counts; the question is not repeated when they have already said how they feel.

### 5.2 Offer and buttons (her specification, exact)

- Offer after `understand` ends, with `Try it | Tell me more | Keep chatting`.
- Try it: straight to A, no second set. Tell me more: her explanation of ABCDE in the person's style, then
  `Start ABCDE | Keep chatting` (only here). Keep chatting: continue without the framework; no re-offer unless they
  ask or the situation clearly changes.
- Feelings buttons after E and again after the action plan, as above.
- Closing: the Library recommendation (a named exercise from `exercises.json`, or a section when none fits) first,
  then `Continue chatting | Go to Library` once. Go to Library opens the recommended resource. "Library" is capitalised as
  in her Master Threshold Appendix (her safety documents write "library"; her question, in the assessment, asks which).
- No other buttons. Retired: Not sure, Show me how, Give me a tool, Talk more first, Feel stronger, Feel more focused,
  Yes that's it, Not quite, That's still it, That's not it, Visit library.
- The word is "framework", never "technique". Code enforces it in everything it sends.

### 5.3 The offer replaces the gate

The offer gate (belief confirmed, then cost, then want) is replaced by the three `understand` signals. The belief is
found at B, in the person's words, and nothing waits on a tapped confirmation. What survives of the gate, by decision
in the plan: the evidence-style check on the cost and want if a signal proves unreliable in browser testing (it is
built, off, and reviewed); everything about proposals and belief checks is removed with their buttons.

### 5.4 Style and the prompt

- One shared core written from her appendices (the five conversational rules, guardrails, three capabilities, what must
  stay consistent) and a style block per style from her Style differentiation tables and each style's development
  safeguards. Directive states its reading and keeps "possibly" for where a pattern came from; Reflective invites;
  Supportive pairs warmth with insight.
- D challenges the conclusion drawn, never the lived experience, and recognises a fear that experience supports; E
  offers (Directive), invites (Reflective) or develops with them (Supportive) the new belief.
- Exemplars: single exchanges from her nine conversations, chosen per phase and style, in the prompt as examples of
  behaviour, never as lines to reuse.
- Closed questions are allowed. The closed-question rewrite and the hedging, D and E rules of the old prompt are
  removed. The figure-of-speech repair is kept only after the "hit a man" trace is read (see section 7).
- The model, provider routing and zero-retention settings are unchanged.

### 5.5 Practical phase and conclusion

`practical`: three concrete options with scripted wording the person could use, one at a time: introduce, let them
respond, acknowledge, build before the next (her Cadence rules). Ends when `plan_agreed`. `conclusion`: reinforce
what was learned and the steps agreed, encourage independent use, Library recommendation, closing buttons; no new
questions or frameworks. Not entered while the person is unhappy or the issue is open (`ready_to_conclude` false).

### 5.6 Safety track

- Detection stays on every message in every phase (existing: `safety.py`, `worry.py`, the model's per-message read).
  Her three conditions map to the existing none / unsure / danger levels.
- The plan question is her fixed text: "Have you made a plan to act on these thoughts?", asked once, with 988 stated in
  the same reply. When the disclosure is clear and the person gives a method or intent, the crisis response is
  **her fixed text** in all styles, ending with `Get help now | Go to Library`, the pop-up opens, and the chat is
  restricted. The restriction message asks no question and nothing is sent after it.
- No answer rule is invented for "no", "I don't know" or silence: existing provisional rules S1 to S18 apply until she
  answers the assessment's question 2.
- Return after a pause: the existing return check stays (her appendix requires reassessment, never "timer over means
  safe").
- Her Library resources for safety: Calm Your Mind and Every Storm Runs Out of Rain, said after the crisis text.

### 5.7 What gets retired

Decisions in force that conflict, listed by theme here; the exact lines are compiled in the plan's first task and
**shown to muhammad before PORT-STATUS.md is edited**. Each retired entry is edited in place with the reason, and the
journal notes that argued for it get the supersession line.
- the offer gate decisions (belief confirmed first; want and cost question counts; offer live and consent rules; no
  offer beside an open question; "not again" list; belief-unsure retirement);
- button decisions (the lead-in set, Show me how, Talk more first, the feelings labels of 2026-11-25, proposal and check
  buttons, Visit library);
- "open questions only" and the closed-question repair;
- the Directive reading rules (readings only as possibilities; short verdict lines removed by code, if they bar her
  statements);
- D "weighs for them", E asked of the person, and the body check-in after E;
- the safety replies that differ from her approved crisis text and her plan question.

Entries that stay: pacing and memory rules she repeats (one question, no repeats, retain context), the safety state
machine, pause length, privacy, model routing, everything on frameworks other than ABCDE (paused).

## 6. How it is checked

- Structural items (buttons, order, placement, the crisis text, no question after restriction, "framework") are tested
  in the backend with fake objects, pass or fail.
- Conversation quality: in the browser with the chat-tester and Playwright, her three topics with her exact user
  messages in all three styles, then muhammad's five other topics. Claude reads every reply against her conversations
  and appendices. No evals, no paid judging models.

## 7. Left to the builder

Code layout of the phase module; exact signal field names; which exemplar exchanges go with which phase; how the
signals are prompted and how a missing signal is treated; how much of the offer-gate's cost/want check survives.
Before touching the closed-question and figure-of-speech repairs: read the thread of the "land a man" to "hit a man"
chat (muhammad can find it on the test account). Open for muhammad: who pushed `feat/chat-on-gpt-6-luna`.

## 8. Open items that wait on Lolly

Her answers to the eight questions in the assessment (referral wording, answers other than a plan, pause length,
non-US numbers, the Reflective safety transcript, the "plans you've already made" line, the word "space", the
capitalisation of Library). None blocks the structural work; the first two block the safety answers beyond the fixed
text.

## 9. Calls made after the builder check (the builder's, marked as such; muhammad can overrule)

- **Signals** arrive as structured fields in the same single reply (the reply schema is already structured, `reply.py`);
  nothing is parsed from text. **Ceiling:** if `problem_clear` and `cost_known` hold but `wants_change` is missing for
  three of their messages in a row, the offer is made anyway; a missing or contradictory signal holds the phase, and a
  phase that has held for six turns with no signal change is logged in the trace. The cost/want check stays behind the
  existing `evidence_check_live` flag, off unless browser testing shows the signals stall offers.
- **Safety and phase.** A danger or unsure turn sets no signals and leaves `phase` untouched; the existing pause and
  return check run first, and the conversation resumes at the saved phase. Whether the existing restriction already
  sends nothing after the pause is checked in the plan's first task, and fixed if it does not.
- **Storage.** `phase` is a key on the thread's JSON record (`threads.understanding`), like the gate's key; no new
  column, no migration. The service is not taking real traffic yet (PORT-STATUS, "Before it takes real traffic"), so
  no compatibility with in-flight threads: gate keys are ignored, a thread with no `phase` starts at `understand`.
- **Going back.** From `abcde`, `feelings` or `effectiveness`, `not_helped` goes to `understand` once per
  conversation (her Personal example); a second `not_helped` goes to `practical`. ABCDE answers stay in the record
  (nothing is asked twice). The offer does not reappear after a step back unless they ask for it.
- **`free`.** After Keep chatting the person can ask for the framework (a signal `asks_for_framework`), which re-enters
  `offer`'s Try it path. The conclusion fires once per conversation; `free` after the conclusion never repeats the
  closing buttons.
- **"Framework" word.** The model's text is corrected with the existing forbidden-word replacement in `enforce.py`
  ("technique" for ABCDE becomes "framework"); no new repair.
- **Library.** The model names a resource or section in the reply's existing `library` field; code accepts only a real
  title or section. Go to Library carries it in the button's existing `library` value.
- **Carried over from the old branch,** listed in the plan before use: the return check (`pause.py`), the safety state
  (`safety.py`, `worry.py`), `greeting.py`'s opener, the migration for the evidence-check log purpose, the evidence
  check module (off).

## Appendix: the fixed texts, verbatim from her documents (never paraphrased)

- Plan question: "Have you made a plan to act on these thoughts?"
- Crisis response, in this order: "I'm concerned about your safety, and I want you to have the support you need right
  now. Please contact someone you trust who can be with you and help you stay safe." / "If you feel you might act on
  these thoughts, please contact emergency services immediately." / "I'm temporarily pausing our chat so you can
  connect with someone who can help you." / "Once you have connected with someone and are safe, I recommend Calm Your
  Mind, a guided meditation, or Every Storm Runs Out of Rain, a calming story. Both are available in our Library for
  additional emotional support." Buttons: Get help now | Go to Library.
- Professional referral: "When it has been this long and it is in your days like this, a professional counselor or a
  therapist can help. It is worth talking to one." (her question to resolve: "doctor" or "professional counselor".)
- Tell me more, Directive: "ABCDE is a five-step framework: A: Activating Event. Identify what happened. B: Belief.
  Recognize what you told yourself about it. C: Consequences. Understand how that belief affected your feelings and
  behavior. D: Dispute. Challenge the accuracy of that belief. E: Effective New Belief. Establish a more realistic way of
  thinking." (Reflective and Supportive versions are in her conversations, pages 9 and 15 of the Personal document.)
- Her nine conversations and two appendices are the source; they are saved under `docs/client/` in the plan's first
  task, after muhammad has seen where they go.
