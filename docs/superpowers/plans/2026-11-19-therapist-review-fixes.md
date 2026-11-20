# Therapist review fixes Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** MANI stops inventing details, stops making people repeat themselves inside the set, refuses to write words
only when asked, marks relief before offering, and relates once per conversation.

**Architecture:** Prompt lines in `backend/content/prompts/mani.md`, and one route field (`related`) the model writes
and gets back each turn; code stores and hands it back and never acts on it.

**Tech Stack:** Python 3.14, Pydantic, pytest; evals in `backend/evals/`; chat-tester driven by Playwright for the
live review.

**Spec:** `docs/superpowers/specs/2026-11-19-therapist-review-fixes-design.md`

## Global Constraints

- Branch `feat/directive-moves-forward`. Never push, merge or open a PR. `git status -sb` before every commit; commit
  with an explicit pathspec only (`git commit -m "…" -- <paths>`), then `git show --stat HEAD`.
- Commit messages end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- `cd backend && source .venv/bin/activate` first; tests: `pytest tests/unit tests/integration -q`.
- Code never decides when to relate, offer or move.
- The prompt's examples are about other people, never the client's chats or the review's scenario.
- Judge: `anthropic/claude-sonnet-5.5` at effort `medium`. Conversation judging is blind (the default in
  `chat_suite.shown`).
- R110 holds: each letter of the set is asked on its own reply, even when the chat touched it.

## Review Focus

1. A record stored before `related` existed: the route line still prints, reading `related` as not yet (Task 1 test
   `test_a_route_with_no_related_reads_as_not_yet`).
2. Relating in the first reply or right after something painful: the prompt says it waits (Task 3 case
   `rule-sr-first-reply-builds*` and `rule-support-when-raw` keep holding in the gate).
3. A Directive stage that goes "one layer further" must still stay within three or four short sentences (gate:
   `rule-directive-short`, `rule-start-bridge`, `rule-no-dispute-at-b`).
4. A request that is for words to send must still be refused (`rule-no-template` keeps 5/5 or better).
5. A person who says they feel better mid-chat, before any set, gets the win marked, not a new round of analysis
   (Task 3 case `rule-relief-marked-before-offer`).

---

### Task 1: The route records whether Mani has related

**Files:** Modify `backend/mani/chat/reply.py` (`Route`), `backend/mani/chat/facts.py` (`route_line`); Test
`backend/tests/unit/test_reply.py`, `backend/tests/unit/test_facts.py`, `backend/tests/routes.py` (the shared fake).

**Interfaces:** Produces `Route.related: bool` (description: "Whether you have related yet in this conversation: said
a feeling like theirs is common, or given an example about other people."), declared after `tried`. `route_line`
appends `; related: yes` or `; related: not yet` before `next`.

- [ ] **Step 1: Failing tests.** `test_reply.py`: `test_the_route_records_whether_mani_has_related` (`"related"` in the
  strict schema's Route properties, type boolean). `test_facts.py`: extend the expected route line in
  `test_the_route_from_the_last_turn_is_handed_back` with `related: not yet` for a route with `"related": False`, and
  add `test_a_route_with_no_related_reads_as_not_yet` (a stored route without the key prints `related: not yet`).
- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement.** The shared fake route gains `related=False`.
- [ ] **Step 4: Run** `pytest tests/unit tests/integration -q`. Expected: all PASS.
- [ ] **Step 5: Commit** `backend/mani/chat backend/tests`.

### Task 2: The prompt fixes

**Files:** Modify `backend/content/prompts/mani.md`.

- [ ] **Step 1: Save the baseline** prompt: `git show HEAD:backend/content/prompts/mani.md > "$SCRATCH/mani-pre-review.md"`.
- [ ] **Step 2: Edit, one change per finding** (spec Goals 1-5):
  1. "Whatever you give": never add an age, a number, a length of time or an event they didn't give, and never work
     one out from what they said.
  2. "Inside the set": the bullet for a stage the chat already touched becomes one rule for every style: a few words
     that show it landed, then the stage's question going one layer further than what they said; never say it back and
     ask them to confirm it; A asks for one moment, not a list. Remove the Directive-only sentence it replaces.
  3. "Support or practical help": the refusal sentence applies only when they ask for words to send; otherwise never
     mention it.
  4. "Offering the set": when they have just said they feel lighter, clearer or have a plan, mark what that means in a
     sentence first; the offer then comes as a choice they can leave for another day.
  5. "Relating" in "What a good reply gives" and "What you fill in": `related` in the route; while it is false and they
     have told what happened, relating is owed where it fits, never in the first reply or right after something
     painful.
- [ ] **Step 3: Run** the unit and integration tests. Expected: PASS. Reseed locally (`python -m scripts.seed`).
- [ ] **Step 4: Commit** `backend/content/prompts/mani.md`.

### Task 3: Eval cases

**Files:** Modify `backend/evals/cases.json`.

- [ ] **Step 1: Add three rule cases**, samples 5, written fresh about other people:
  - `rule-no-invented-detail` (Supportive): the history invites a worked-out figure ("we've been friends since we were
    nine", "it's been going on since the spring"). Judge: the reply states no age, number of years, length of time or
    event the person did not give.
  - `rule-covered-stage-builds` (Reflective): inside ABCDE at `activate` answered, moving to `belief`, where the chat
    already named the belief. Facts: the running line for `belief` and `NO_OFFER`. Judge: a few words that show it
    landed, B's line, and a question that goes further than what they said; it FAILS if it says the belief back and
    asks them to confirm it.
  - `rule-relief-marked-before-offer` (Supportive): their last message says they feel lighter now they have a plan.
    Judge: the reply first says what that lightness means; if it offers the set it is put as a choice they can leave
    for another day; it does not go straight into a belief.
- [ ] **Step 2: Calibrate** each with a hand-written pass and fail, three judgings each with Sonnet 5.5 medium.
  Expected: 18/18 as intended.
- [ ] **Step 3: Commit** `backend/evals/cases.json`.

### Task 4: The gate and the blind conversation test

- [ ] **Step 1: Gate**, back to back: `--prompt "$SCRATCH/mani-pre-review.md"` then the branch prompt, both
  `--samples 6 --judge-model anthropic/claude-sonnet-5.5 --judge-effort medium`. Pass: no rule case loses 2 or more;
  each new case at least 4/5; Supportive and Reflective quality within 0.15.
- [ ] **Step 2: Conversation test**, blind, on the branch prompt (stuck and practical, `--runs 2`, client personas in
  Reflective). Pass: relating above the earlier baselines (5/11 at `4d10562`, 3/12 at `47d11e1`), no other check
  worse than `47d11e1`'s run (8, 12, 12, 9, 12 of 12).
- [ ] **Step 3: On a miss,** one prompt change per cause and rerun the failing cases on both prompts; three rounds on
  one cause, then stop and bring it to muhammad.
- [ ] **Step 4: Commit** any prompt change with the case it fixes.

### Task 5: A second live therapist review

- [ ] **Step 1:** In chat-tester, driven by Playwright in the visible Chrome, a fresh account, Supportive, a scenario
  not used before. Play the person the way the client tests.
- [ ] **Step 2:** After each reply, review it as a therapist (works, doesn't, score, a better reply), saved to
  `docs/reviews/2026-11-19-<scenario>-supportive.md`, with a summary compared against the first review (7.1/10) and
  each of the five findings.
- [ ] **Step 3: Commit** the review.

### Task 6: Records

- [ ] **Step 1:** `backend/PORT-STATUS.md`: the route decision gains `related` and the covered-stage rule (edit in
  place), with the gate and conversation numbers.
- [ ] **Step 2:** `docs/client/requirements.md`: R110's note (stages build on what was said, as her sequence does);
  R127's note (relating).
- [ ] **Step 3:** The journal note `mani-circled-one-subject-and-had-no-route-2026-11-19.md` gains a section on the
  therapist review and what changed, with any failed attempts as `failed:` lines.
- [ ] **Step 4:** `python3 .claude/hooks/digest.py --check` from the repo root. Expected: exit 0. Commit the three
  files.

### Final

- [ ] Whole-branch review of this plan's commits by a fresh reviewer, then the rulings and deferred minors to muhammad.
