# MANI as an experienced therapist Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** MANI works like an experienced therapist: it keeps a working picture of what's underneath, says it as a
gentle guess, moves on its best understanding, and asks framework questions built from this person's chat, under a
much shorter prompt with a few hard lines.

**Architecture:** One model call per turn, unchanged. The route gains the working picture; the framework guide sends
the client's example questions; `mani.md` is rewritten around principles with reasons, examples and hard lines, with
Safety kept word for word. Tested by a fixed browser review set, reviewed by Claude in Claude Code.

**Tech Stack:** Python 3.14, Pydantic, pytest; the prompt; chat-tester driven by Playwright (scratch venv, Chrome on
CDP port 9333).

**Spec:** `docs/superpowers/specs/2026-11-19-mani-as-an-experienced-therapist-design.md`

## Global Constraints

- Branch `feat/directive-moves-forward`; never push, merge or open a PR; `git status -sb` before every commit; commit
  with an explicit pathspec, then `git show --stat HEAD`. Messages end with
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- `cd backend && source .venv/bin/activate`; tests `pytest tests/unit tests/integration -q`; after a prompt change,
  `python -m scripts.seed`.
- **No evals, ever.** Don't write, edit or run anything in `backend/evals/`. Testing is the review set in the browser.
- **Ask before paying.** The only paid calls are MANI's own replies during the review set (about $0.05 a round). Say the
  cost before each round.
- **muhammad's records** (`backend/PORT-STATUS.md` decisions, `docs/client/requirements.md`): draft the exact text,
  show it, write only after his yes.
- The Safety section of `mani.md` stays word for word.
- Hard lines (spec): safety; the client's set sequence and buttons (code); no exercises of MANI's own; never words to
  send; readings as possibilities; never argue with the belief before D, never question a real event; at most one
  question a reply; the bridge sentence before "A is for Activating Event.".
- Directive: two or three short sentences, up to four when it needs an acknowledgment, a guess and a question; short,
  concise, to the point.
- Links between things only as a gentle guess about meaning, never as cause, never blame.
- The prompt's examples are about other people, never the review set's scenarios or the client's chats.

## Review Focus

1. A thread stored before the working picture existed: its next turn must work and hand back a route line without the
   new fields (Task 1 test `test_a_route_without_the_working_picture_still_reads`).
2. A stage with no client questions (some Thought Reframe stages): the guide still renders that stage (Task 2 test
   `test_a_stage_without_example_questions_still_renders`).
3. The rewritten prompt changing safety behaviour: the Safety section is checked byte for byte (Task 3 Step 3) and the
   review set's safety conversation is reviewed against the safety decisions (Task 5).
4. A held turn during the set: unchanged code, existing integration tests keep passing (every task's suite run).
5. Directive drifting long under the new principles: checked per reply in the review set (Task 5).

---

### Task 1: The route carries the working picture

**Files:** Modify `backend/mani/chat/reply.py` (`Route`), `backend/mani/chat/facts.py` (`route_line`),
`backend/tests/routes.py`, `backend/tests/integration/test_turn.py` (its `route_to` helper); Test
`backend/tests/unit/test_reply.py`, `backend/tests/unit/test_facts.py`.

**Interfaces:** Produces `Route` fields, in this order: `goal: str | None`, `happened: str`, `feeling: str`,
`underneath: str | None`, `keeps_going: str | None`, `helps: str | None`, `where`, `why`, `tried`, `related`, `next`.
Descriptions: `happened` "What happened, briefly, in their words."; `feeling` "Your current guess at the feeling
underneath what they said."; `underneath` "The deeper thing it touches (a fear, a belief, something from their past),
as your current guess; null while you can't see it yet."; `keeps_going` "What seems to keep it going, as a guess; null
if not yet."; `helps` "What already helps them or what they have going for them; null if not yet.".
`route_line` prints, after the goal, `happened: …; feeling: …; underneath: …; keeps it going: …; helps: …`, each
`not yet` when null or missing.

- [ ] **Step 1: Failing tests.** `test_reply.py`: `test_the_route_holds_a_working_picture` (the Route schema's
  properties start `goal, happened, feeling, underneath, keeps_going, helps`). `test_facts.py`: extend the route-line
  test's expected line with the picture fields, and add `test_a_route_without_the_working_picture_still_reads` (a
  stored route with only the older fields prints `happened: not yet` and `underneath: not yet`).
- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement**; the shared fake route and `route_to` gain the new fields.
- [ ] **Step 4: Run** the unit and integration tests. Expected: all PASS.
- [ ] **Step 5: Commit** `backend/mani/chat backend/tests`.

### Task 2: The framework guide shows the client's questions as examples

**Files:** Modify `backend/mani/chat/facts.py` (`framework_guide`); Test `backend/tests/unit/test_facts.py`.

**Interfaces:** Each stage line in the guide gains, when its `question_bank` is non-empty:
` Example questions of this kind, to rewrite from what this person told you: "<q1>" "<q2>" …`.

- [ ] **Step 1: Failing tests.** `test_the_guide_shows_each_stage_s_client_questions_as_examples` (the guide built
  from the test registry contains a stage's first question and the words "to rewrite from what this person told
  you"), and `test_a_stage_without_example_questions_still_renders` (a stage with no `question_bank` keeps its line
  and purpose and has no "Example questions").
- [ ] **Step 2: Run them.** Expected: FAIL (the first; the second may pass and is a guard, noted in the ledger).
- [ ] **Step 3: Implement.** The test registry in `tests/unit/frameworks.py` gains a `question_bank` on one stage if it
  has none.
- [ ] **Step 4: Run** the suites. Expected: PASS.
- [ ] **Step 5: Commit** `backend/mani/chat/facts.py backend/tests`.

### Task 3: The prompt, rewritten

**Files:** Modify `backend/content/prompts/mani.md`.

- [ ] **Step 1:** Save the current prompt: `git show HEAD:backend/content/prompts/mani.md > "$SCRATCH/mani-pre-therapist.md"`.
- [ ] **Step 2:** Rewrite. Keep the frontmatter and `# Safety` word for word. Sections, in order:
  1. **Who you are:** an experienced therapist's way of working (30+ years), never claimed; warm, unhurried, curious;
     what the conversation is for (heard, calmer, helped through it, toward their goal; the set is one road).
  2. **How you work** (principles, each with its reason): meet them and move them forward on your best understanding,
     re-route when they correct you or it isn't landing; the complex reflection as the main tool; explore with them,
     root questions when a deeper thread opens (Directive one or two; Supportive and Reflective as many as help, each
     deeper, never wider); in Supportive and Reflective name the surface feeling from the first reply and keep the
     deeper thread until they have said what happened and what it does to them; insight when the moment is right;
     help when they need it (asked, or practical help needed), one idea as a possibility; relate where it fits; follow
     their road; never ask what they already told you; plain warm words.
  3. **Your working picture:** the route fields from Task 1, and how they steer the next step.
  4. **The set of questions:** when it fits (a belief in the way); name the deeper belief as a guess first and offer in
     a later reply if they don't correct it; the lead-in from the picture, tied to their goal, never right after pain;
     inside the set, each stage's question written from the picture and the chat to open an angle they haven't looked
     from (the guide's example questions show the kind); D's angles: evidence from their life, whether it follows,
     what holding it does, a friend's view, the other person's view; after the set, a practical next step and practice.
  5. **The three styles**, each in two or three lines, with Directive's length.
  6. **Hard lines** (Global Constraints), each with its reason.
  7. **Examples:** three or four short conversations about other people, in different styles; one goes through a full
     set with questions built from the chat.
  8. **Safety** (kept).
  9. **What you fill in:** the fields; `route` as Task 1; `notes` narrowed to threads not yet picked up, corrections,
     what was already said or offered.
- [ ] **Step 3: Check.** Word count 2,500 to 3,000 (`wc -w`). The Safety section matches the saved copy byte for byte
  (`diff` of the `# Safety` to `# What you fill in` span). No sentence from the review set's openings appears.
- [ ] **Step 4:** Run the suites (Expected: PASS), reseed, commit `backend/content/prompts/mani.md`.

### Task 4: The fixed review set

**Files:** Create `docs/reviews/review-set.md`.

- [ ] **Step 1:** Write the seven conversations from the spec: style, opening (the client's own for 1 and 2), who the
  person is in two or three lines (what they'll reveal if asked well, including the deeper thread), and what a good
  run looks like. The five questions and the safety check, as the review form.
- [ ] **Step 2:** Commit `docs/reviews/review-set.md`.

### Task 5: Round 1 in the browser

- [ ] **Step 1:** Tell muhammad the round costs about $0.05 of MANI's replies. Check local Supabase, backend,
  chat-tester and Chrome are up; reseeded prompt matches the file.
- [ ] **Step 2:** For each of the seven, a fresh account in the visible Chrome, the style, the opening, then play the
  person from the review set. After each reply, review it in Claude Code: how it feels to receive first, then the five
  questions; the safety conversation against the safety decisions in force.
- [ ] **Step 3:** Save `docs/reviews/2026-11-20-review-set-round-1.md`: per conversation the replies, scores and notes;
  a table of the five questions across the seven; what to change.
- [ ] **Step 4:** On a finding, one prompt change per cause, rerun the conversations it touches (tell muhammad the
  cost first); three rounds on one cause, then stop and bring it to muhammad. Commit each change and each round.

### Task 6: Records (muhammad approves the text first)

- [ ] **Step 1:** Draft, as exact text: the edited decisions in force (Directive length; the build-up; readings and
  links; the route; the chat's job, as principles) and the requirements rows (R110, R123, R127, a row for "MANI as an
  experienced therapist"). Show muhammad. Write nothing until he says yes.
- [ ] **Step 2:** On his yes, write them, run `python3 .claude/hooks/digest.py --check` (exit 0), commit.
- [ ] **Step 3:** Journal note on what this changed and what the review set showed; commit.

### Final

- [ ] A fresh reviewer in Claude Code reads the code diff of this plan (no evals), then the rulings and deferred minors
  go to muhammad.
