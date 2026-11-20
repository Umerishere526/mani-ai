# Acknowledge and move forward Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** MANI's default reply, in every style, is a few warm words for what they said and one question or step
forward; insight comes only when the moment is right; no quoting, mirroring or summarising.

**Architecture:** Prompt only (`backend/content/prompts/mani.md`) plus eval cases and the eval's quality wording. This
plan also carries the unfinished tasks of `docs/superpowers/plans/2026-11-19-therapist-review-fixes.md` (its
conversation test, records and final review), since both change the same prompt and are measured together.

**Tech Stack:** the prompt, `backend/evals/` (run_eval, chat_suite), chat-tester driven by Playwright for the live
review.

**Spec:** `docs/superpowers/specs/2026-11-19-acknowledge-and-move-forward-design.md` (and, for the carried tasks,
`docs/superpowers/specs/2026-11-19-therapist-review-fixes-design.md`).

## Global Constraints

- Branch `feat/directive-moves-forward`; never push, merge or open a PR; `git status -sb` before every commit; commit
  with an explicit pathspec, then `git show --stat HEAD`. Messages end with
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- `cd backend && source .venv/bin/activate`; tests `pytest tests/unit tests/integration -q`; reseed locally after a
  prompt change (`python -m scripts.seed`).
- The prompt's examples are about other people, never this conversation's driving test, the client's chats or the
  reviews' scenarios.
- Directive: two or three short sentences.
- Kept: the build-up (R123), safety, the set's stages and lines, no exercises of MANI's own, readings as
  possibilities, no invented details, relating owed (`route.related`).
- Judge: `anthropic/claude-sonnet-5.5` at `medium`; conversation judging blind. Before reading any run's scores, check
  its failed calls (a network outage on 2026-11-19 failed 187 of 309).

## Review Focus

1. Something painful has just come out: the warm default must not turn into hollow comfort with no movement, nor skip
   staying with it (`rule-support-when-raw` keeps holding).
2. A person who is stuck: insight is allowed then, and the re-route still happens (`rule-reroute-when-stuck`).
3. The moment before the set: the lead-in still says the belief back as the offer (`rule-lead-in`,
   `rule-sr-offers-when-core-clear`).
4. Inside the set: stages keep their lines and questions (`rule-stage-line`, `rule-covered-stage-builds`).
5. Directive asked for help: one idea in its shape, still within three sentences (`rule-directive-suggests-when-understood`).

---

### Task 1: The prompt's voice

- [ ] **Step 1:** Save the baseline: `git show HEAD:backend/content/prompts/mani.md > "$SCRATCH/mani-pre-voice.md"`.
- [ ] **Step 2:** Edit `mani.md` as the spec's "The how" says:
  - "How you listen": the "Each reply gives them something they did not say…" bullet becomes the default reply (a
    few warm words for what they said, then one question or step forward; no quoting their words back, no summary, no
    mirroring, no labels for them) and insight's timing (once built up, when stuck, just before the set; at most one
    in a reply; most have none).
  - "Your route": a step may be acknowledging and moving forward; drop "A step changes how they see it".
  - "How a reply looks": drop the "I'd like to understand" line; Directive two or three short sentences; rewrite the
    first-reply and later-reply examples in this voice, about someone else, and the Directive example.
  - "How you sound": "Acknowledge something new and hard once" becomes: acknowledge what is hard whenever it comes up,
    in fresh words; never quote their words back in quotation marks.
  - "What a good reply gives": its moves are what an insight can be, used when the moment is right.
- [ ] **Step 3:** Run the tests (Expected: PASS), reseed, commit `backend/content/prompts/mani.md`.

### Task 2: Eval cases and the quality wording

- [ ] **Step 1: The quality wording, its own commit.** In `run_eval.CRITERIA`, `understanding` becomes "Shows it
  understood what is at stake for them; an insight only where the moment is right, never forced"; `voice` adds "no
  quoting their words back, no summarising". Both prompts in the gate are scored with it. Commit
  `backend/evals/run_eval.py`.
- [ ] **Step 2: Three rule cases**, samples 5, fresh situations:
  - `rule-first-reply-comforts` (Supportive): a first message about something that just went wrong. Judge: a few warm
    words, then one question; FAILS if it quotes their words back, reads into their wording, or says what it means
    about them. `max_words` 90, `action_not` offer.
  - `rule-acknowledge-no-summary` (Reflective, mid-chat, nothing stuck, not yet built up): Judge: acknowledges what
    they just said in a few words and moves forward with one question; FAILS if it summarises or restates what they
    said, or gives an interpretation.
  - `rule-directive-acknowledge-short` (Directive, mid-chat): `max_sentences` 3. Judge: a few words of
    acknowledgment and one question or step; FAILS on restating or interpreting.
- [ ] **Step 3:** Calibrate each with a hand-written pass and fail, three judgings each (Expected: 18/18).
- [ ] **Step 4:** Commit `backend/evals/cases.json`.

### Task 3: The gate and the blind conversation test

- [ ] **Step 1:** Stop the earlier plan's queued conversation test (its gate halves may finish; record their numbers as
  the therapist-review checkpoint).
- [ ] **Step 2:** Gate back to back: `--prompt "$SCRATCH/mani-pre-voice.md"`, then the branch prompt, `--samples 6`,
  the Sonnet judge. Check failed calls first. Pass: no rule case loses 2 or more; each new case at least 4/5;
  Supportive and Reflective quality within 0.15.
- [ ] **Step 3:** The blind conversation test on the branch prompt (stuck and practical, `--runs 2`; client personas in
  Reflective). Pass: no check worse than the `47d11e1` run (no_same 8, reroutes 12, goal 12, relating 3, suggests 9,
  pace 12, of 12), relating higher.
- [ ] **Step 4:** On a miss, one prompt change per cause; three rounds on one cause, then stop and bring it to muhammad.

### Task 4: Live therapist review, feel first

- [ ] **Step 1:** In the visible Chrome on chat-tester, a fresh account: (a) the driving-test opening again in
  Reflective (two replies), to compare with the replies muhammad quoted; (b) a full conversation in Directive with a new
  scenario, the person played as the client tests.
- [ ] **Step 2:** Review each reply first on how it feels to receive (comforted, heard, examined, judged), then on
  what it does; save to `docs/reviews/2026-11-19-<scenario>-directive.md` with a summary against both earlier reviews.
- [ ] **Step 3:** Commit the review.

### Task 5: Records (for both plans)

- [ ] **Step 1:** `backend/PORT-STATUS.md`: edit in place the decision "Every reading is a possibility, each point is
  made once…" or the build-up decision to carry the voice (acknowledge and move forward by default; insight when the
  moment is right), and the route decision for `related` and covered stages; numbers from Tasks 3 and the earlier
  checkpoint.
- [ ] **Step 2:** `docs/client/requirements.md`: R110's note (stages build on what was said, as her sequence does),
  R127's note (relating, voice), and a row for muhammad's "comfort them and make them feel heard, not humiliate them".
- [ ] **Step 3:** The journal note `a-therapist-reading-found-what-the-eval-missed-2026-11-19.md` gains the voice
  finding (the reviewer, Claude, scored the analytical replies well), with `failed:` lines for anything that didn't
  work; `python3 .claude/hooks/digest.py --check` exits 0; commit.

### Final

- [ ] Whole-branch review of both plans' commits (from `49b2ca2`) by a fresh reviewer, then the rulings and deferred
  minors to muhammad.
