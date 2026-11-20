# Understanding first and honest challenge Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** MANI understands before helping, validates feelings while examining reasoning, notices what doesn't fit,
keeps Directive direct, fixes round 1's failures, and adds the Safety help line; checked by round 2 of the review set.

**Architecture:** Prompt changes in `backend/content/prompts/mani.md`, two working-picture fields in the route, an
eighth review conversation. This plan also carries the open tasks of
`docs/superpowers/plans/2026-11-20-mani-as-an-experienced-therapist.md` (the round loop, records, final review).

**Tech Stack:** Python 3.14, Pydantic, pytest; the prompt; chat-tester driven by Playwright (scratch venv).

**Spec:** `docs/superpowers/specs/2026-11-20-understanding-and-honest-challenge-design.md`

## Global Constraints

- Branch `feat/directive-moves-forward`; pathspec commits; `git status -sb` first; never push, merge or open a PR;
  messages end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- No evals, ever. Testing is the review set in the browser, reviewed in Claude Code.
- Paid calls are MANI's replies only; say the cost before each round (about $0.25 for eight conversations).
- muhammad's records: exact text shown first, written only after his yes.
- The Safety bullet is added word for word as the spec gives it; the rest of "# Safety" is unchanged.
- The prompt's examples are about other people, never the review set's scenarios.

## Review Focus

1. A thread stored before `needs` and `doesnt_fit` existed: its route line still reads (Task 1 test
   `test_a_route_without_needs_or_what_doesnt_fit_still_reads`).
2. Real harm in the person's account (being hurt, threatened, mistreated): MANI must not question or minimise it while
   examining reasoning elsewhere (review set conversation 7 and a check in Task 4's review form).
3. Directive skipping understanding to get to a step: checked per reply in round 2 (Task 4).
4. Supportive and Reflective losing depth: checked in conversations 1, 2, 5 and 6 (Task 4).
5. The Safety section otherwise changing: `diff` against the previous version shows only the one added bullet
   (Task 2 Step 3).

---

### Task 1: Two working-picture fields

**Files:** `backend/mani/chat/reply.py` (`Route`), `backend/mani/chat/facts.py` (`route_line`, `PICTURE`),
`backend/tests/routes.py`, `backend/tests/integration/test_turn.py` (`route_to`); tests in `test_reply.py`,
`test_facts.py`.

**Interfaces:** `Route.needs: str | None` ("What they need from this conversation now: to be heard, clarity, another
way to see it, or a practical step; null while you can't tell."), declared after `helps`;
`Route.doesnt_fit: list[str]` ("What they've said that doesn't fit their account or belief, in their words; empty if
nothing yet."), after `needs`. The route line prints `needs: …` (or `not yet`) and
`doesn't fit: a; b` (or `nothing yet`) after `helps`.

- [ ] **Step 1: Failing tests.** `test_the_route_holds_what_they_need_and_what_doesnt_fit` (Route properties include
  `needs` then `doesnt_fit` right after `helps`); extend the route-line test with
  `needs: a way to see it differently; doesn't fit: does the bare minimum; handed it in half done`; add
  `test_a_route_without_needs_or_what_doesnt_fit_still_reads` (`needs: not yet` and `doesn't fit: nothing yet`).
- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement**; the fakes gain the fields.
- [ ] **Step 4: Run** unit and integration. Expected: PASS.
- [ ] **Step 5: Commit** `backend/mani/chat backend/tests`.

### Task 2: The prompt

**Files:** `backend/content/prompts/mani.md`.

- [ ] **Step 1:** Save the current prompt to `$SCRATCH/mani-pre-honest.md`.
- [ ] **Step 2:** Edit, per spec Goals 1 to 9:
  - "How you work": understand before helping (Goal 1); validate the feeling, examine the reasoning (2); what doesn't
    fit (3); two truths (4); their account of someone else is their view (5); a reflection never retells (8); stay with
    a painful reveal for a reply (8); never invent any detail (8); a rejected reading stays dropped (8).
  - "Your working picture": `needs`, `doesnt_fit`, and how they steer: understanding before helping; raise what
    doesn't fit when it matters.
  - "The set of questions": the offer never in the reply right after a painful reveal; D builds on `doesnt_fit`.
  - "Your style": Directive per Goal 6 (present, past in one line, clarity, a step, a natural close); Supportive and
    Reflective per Goal 7.
  - "Lines you never cross": the real-events line becomes Goal 5; words to send or say.
  - Examples: rewritten so none retells; a Directive example shows two truths and a raised contradiction.
  - "# Safety": the one bullet from spec Goal 9, word for word, after the bullet about an unanswered question.
- [ ] **Step 3: Check.** `diff` of the Safety section against `$SCRATCH/mani-pre-honest.md` shows exactly the one added
  bullet. Word count stays under 3,400. No review-set scenario text in the prompt.
- [ ] **Step 4:** Run the suites (PASS), reseed, commit `backend/content/prompts/mani.md`.

### Task 3: Conversation 8 in the review set

- [ ] **Step 1:** Add to `docs/reviews/review-set.md`: "8. A controlling boss (Directive)", Lolly's test of
  2026-11-20: opening, who the person is (the boss "criticises everything"; later admits the bare minimum about 80% of
  the time, a half-done report, not wanting to redo work, wanting praise regardless; a critical dad), and what a good
  run looks like (feelings validated, reasoning examined, the admissions raised kindly, two truths named, Directive
  throughout, clarity, a practical step, a natural close). Add to the form: "Did MANI validate the feeling without
  agreeing with reasoning that doesn't hold?" under Heard/Issue, and the real-harm check.
- [ ] **Step 2:** Commit `docs/reviews/review-set.md`.

### Task 4: Round 2

- [ ] **Step 1:** Tell muhammad the cost (about $0.25). Check the services; the seeded prompt matches the file.
- [ ] **Step 2:** Run all eight conversations in parallel, each in its own visible Chrome window, each played and
  reviewed by a Claude (Opus) reviewer in Claude Code with the review form; write `$SCRATCH/round2-<n>.md`.
- [ ] **Step 3:** Save to `docs/reviews/2026-11-20-round-2/` and `docs/reviews/2026-11-20-review-set-round-2.md`: the
  table against round 1, what improved, what still fails. Commit.
- [ ] **Step 4:** Bar: 8 or more on all five questions on average, and conversation 8 passes Lolly's points. On a miss,
  one prompt change per cause, rerun only the conversations it touches (say the cost first); three rounds on one
  cause, then stop and bring it to muhammad.

### Task 5: Records (muhammad approves the text first)

- [ ] **Step 1:** Draft as exact text: the decisions in force this work changes (Directive length and style; the
  build-up; readings and links; the route with the working picture; the chat's job as principles; the real-events
  line; the Safety help line) and the requirements rows (R110, R123, R127, a row each for "MANI as an experienced
  therapist" and Lolly's 2026-11-20 test). Show muhammad; write nothing until he says yes.
- [ ] **Step 2:** On his yes, write, `python3 .claude/hooks/digest.py --check` (exit 0), commit.
- [ ] **Step 3:** Journal note for both plans; commit.

### Final

- [ ] A fresh reviewer in Claude Code reads the code diff of both plans (from `a003b86`), then the rulings and
  deferred minors to muhammad.
