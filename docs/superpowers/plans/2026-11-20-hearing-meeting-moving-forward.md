# Hearing them, meeting them, moving them forward Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Remove the causes of retelling, re-asking and moving on after pain, and build the client's 2026-11-20 behaviour
(one purpose a reply, a stay step, the offer in one reply, three distinct buttons, a set that fills in what the chat
answered); checked by round 3 of the review set.

**Architecture:** The working picture loses its story summary and gains a `stay` step; `decide` lets the starting turn
open at the first unanswered stage and keeps an open lead-in alive on a re-offer instead of appending the five steps;
Not sure becomes a model turn; the prompt is rewritten at its causes. One model call a turn, as now.

**Tech Stack:** Python 3.14, Pydantic, pytest; `backend/content/prompts/mani.md`; chat-tester driven by Playwright.

**Spec:** `docs/superpowers/specs/2026-11-20-hearing-meeting-moving-forward-design.md`

## Global Constraints

- Branch `feat/directive-moves-forward`; `git status -sb` before each commit; commit only own paths with
  `git commit -m "…" -- <paths>`; never push, merge or open a PR; messages end with
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- No evals, ever. Testing is the review set in the browser, reviewed in Claude Code.
- The paid round (MANI's replies, about $0.30) is said to muhammad, with model and account, before it runs.
- muhammad's records (the client message file, requirements, decisions in force) are shown as exact text and written
  only after his yes.
- The prompt does not grow: 3,400 words or fewer (now 3,637). `# Safety` is unchanged. Examples are about other people,
  never the review set's scenarios.
- Applies to every set (ABCDE and Thought Reframe), worded from each set's own stages and texts.
- Suites: `cd backend && source .venv/bin/activate && pytest tests/unit -q` and `pytest tests/integration -q`.

## Review Focus

1. A thread stored before this change (its route has `happened`, its `next` has no `stay`) must still read: Task 1,
   `test_a_stored_route_with_happened_still_reads`.
2. A tap on Not sure while a safety worry is open must not explain the set: Task 3,
   `test_not_sure_while_held_asks_for_no_explanation`.
3. A starting reply that reports the last stage must open it without finishing the set: Task 2,
   `test_the_starting_turn_may_open_the_last_stage_but_never_finishes`.
4. A re-offer of a different set while a lead-in is open must not swap sets: Task 2,
   `test_a_re_offer_of_another_set_at_the_lead_in_lets_the_offer_lapse`.
5. A re-offer on a lead-in that is no longer the last reply must lapse, not revive: Task 2,
   `test_a_re_offer_on_a_stale_lead_in_lapses`.

---

### Task 1: The working picture

**Files:** `backend/mani/chat/reply.py` (`Route`), `backend/mani/chat/facts.py` (`PICTURE`, `route_line`),
`backend/tests/routes.py` (`ROUTE`), `backend/tests/integration/test_turn.py` (`route_to`); tests in
`tests/unit/test_reply.py`, `tests/unit/test_facts.py`.

**Interfaces:** Produces `Route` without `happened`; `Route.next: Literal["listen", "support", "stay", "angle",
"suggestion", "offer", "set"]` described as "The step this reply takes; `stay` when something painful, or the deeper
thing, has just come out."; `Route.goal` "What they want from this conversation, briefly; null while it is not clear.";
`Route.doesnt_fit` "What they've said that doesn't fit their account or belief, briefly; empty if nothing yet.".
`facts.PICTURE` without `("happened", "happened")`.

- [ ] **Step 1: Failing tests.**
  - `test_the_route_has_no_story_summary`: `"happened" not in Route.model_json_schema()["properties"]`.
  - `test_the_route_can_stay`: `"stay" in Route.model_json_schema()["properties"]["next"]["enum"]`.
  - `test_the_route_keeps_nothing_in_their_words`: no property description of `Route` contains `"in their words"`.
  - `test_a_stored_route_with_happened_still_reads`: `route_line({**ROUTE_DICT, "happened": "the whole story"})`
    contains no `"the whole story"` and no `"happened:"`.
  - Update the route-line test so its expected string has no `happened:` part.
- [ ] **Step 2:** `pytest tests/unit/test_reply.py tests/unit/test_facts.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement**; remove `happened` from the fakes (`tests/routes.py`, `route_to`).
- [ ] **Step 4:** Unit and integration suites. Expected: PASS.
- [ ] **Step 5: Commit** `backend/mani/chat/reply.py backend/mani/chat/facts.py backend/tests`.

### Task 2: Where the set starts, and the lead-in's answer

**Files:** `backend/mani/chat/decide.py` (`stage_of`, `_started`, `_answered_offer`, `_offer`, `Decision`),
`backend/mani/chat/turn.py` (the `show_steps` path), `backend/mani/chat/facts.py` (`_offer_line`); tests in
`tests/unit/test_decide.py`, `tests/integration/test_turn.py`.

**Interfaces:**
- `stage_of(framework, reported, current)`: with `current` None (the starting turn) any of the framework's stages is
  allowed; otherwise at most one past `current`, as now.
- A reply to an open lead-in (`phase == OFFERING`, still current) with `action == "offer"` and the same `framework`
  keeps the offer open: `prompts=lead_in_buttons()`, `technique` with `at_message_count=count_after`, phase `OFFERING`.
  With a stage of that framework it starts it (as `_started`). `action == "stop"` declines. Anything else retires it.
- `Decision.show_steps` and every use of it are removed (no five steps after a typed answer).
- `_offer_line` at `OFFERING`: "Your last reply was the lead-in to {name} (id {id}). A clear yes in their words starts
  it: set stage to the first of its stages they haven't answered and open it as the set's start says. A clear no: set
  action to stop. If they ask about it or are still deciding, answer in a sentence or two and set action to offer with
  framework {id}, so its buttons show again. Anything else: answer them; the offer lapses." At `STEPS`: the start
  buttons are showing; a clear yes starts it the same way; a clear no stops.

- [ ] **Step 1: Failing tests** (replace the tests that pin the old behaviour):
  - `test_the_starting_turn_opens_the_stage_it_asks` (replaces `test_the_starting_turn_opens_the_first_stage_only`):
    with `tap=TapEvent(starting=ABCDE)`, `reply(stage="dispute")` gives phase `"dispute"`.
  - `test_the_starting_turn_may_open_the_last_stage_but_never_finishes`: starting, `reply(stage="effective",
    action="finish")` gives phase `"effective"` and `d.finished == []`.
  - `test_after_the_start_a_stage_moves_one_step_at_most`: running at `"belief"`, `reply(stage="effective")` gives
    `"consequence"`.
  - `test_a_typed_yes_at_the_lead_in_starts_the_set` (replaces the steps-phase version): `open_offer=offered("abcde")`,
    `reply(stage="consequence")` gives outcome ACCEPTED, phase `"consequence"`.
  - `test_a_question_about_the_lead_in_shows_its_buttons_again` (replaces
    `test_a_typed_reply_to_the_lead_in_gets_the_five_steps_and_the_start_buttons`): `reply(action="offer",
    framework="abcde")`, open lead-in, `count_after=6` gives labels `["Not sure", "Show me how", "Give me a tool"]`,
    phase `"offering"`, `at_message_count == 6`, `d.refused is None`.
  - `test_another_answer_to_the_lead_in_lets_the_offer_lapse`: `reply()` at the lead-in gives `retire_technique` and no
    prompts.
  - `test_a_re_offer_of_another_set_at_the_lead_in_lets_the_offer_lapse`: `reply(action="offer",
    framework="thought_reframe")` at an open ABCDE lead-in gives `refused == "offer"`, `retire_technique`, no prompts.
  - `test_a_re_offer_on_a_stale_lead_in_lapses`: lead-in at `at_message_count=4`, `count_after=10`, `reply(action="offer",
    framework="abcde")` gives `retire_technique` and no prompts.
  - Integration `test_a_question_about_the_lead_in_is_answered_with_its_buttons_again` (replaces
    `test_a_typed_reply_to_the_lead_in_gets_the_reply_then_the_steps`): typed "maybe not yet?" answered with
    `said("Fair. It's there whenever you want it.", action="offer", framework="abcde")`: content equals that text alone,
    buttons are the three lead-in buttons.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3: Implement.** Remove `show_steps` and the turn's append path; drop `_offer`'s block for this one case
  (a re-offer of the open lead-in's own framework is the keep-open path, decided before `_offer`).
- [ ] **Step 4:** Suites. Expected: PASS (update `test_the_floor_never_closes_an_offer_already_made` and
  `test_a_lead_in_that_is_no_longer_the_last_reply_lapses_instead_of_showing_the_steps` to the new outcomes).
- [ ] **Step 5: Commit** `backend/mani/chat backend/tests`.

### Task 3: Not sure and Show me how

**Files:** `backend/mani/chat/taps.py` (`tap_event`, `explain_fact`), `backend/mani/chat/turn.py` (`_explained`
removed, `_event`), `backend/mani/chat/decide.py` (`_answered_offer`), `backend/mani/chat/techniques.py`
(`steps_text` stays as the material); tests in `tests/unit/test_taps.py`, `tests/unit/test_decide.py`,
`tests/integration/test_turn.py`.

**Interfaces:**
- `taps.explain_fact(framework: Framework, style: str) -> str`: "They tapped Not sure about {name}. In a few sentences,
  in your style, say what it is, how its steps work and how it might help with what they want, written for them, from
  this material (never word for word): {steps_text(framework, style)}. Don't start it, and ask nothing: its start
  buttons follow your reply."
- `tap_event` for Not sure returns `TapEvent(explain=offered)`, as now. `turn._event(tap, *, held: bool, style: str)`
  returns `explain_fact(tap.explain, style)` for it unless held (then None); the turn no longer branches to a fixed
  reply for `tap.explain`.
- Show me how's fact: worded from the framework's own stage lines (no fixed "A, B, C, D and E"), and adds: "Never add a
  detail they didn't give: a step the chat hasn't reached says what they would look at there."
- `_answered_offer`: a reply to Not sure, like the walk-through, gets `start_buttons(offered, with_example=True)` and
  phase `STEPS`.

- [ ] **Step 1: Failing tests:**
  - `test_not_sure_is_explained_for_them_from_the_clients_material`: `explain_fact(ABCDE, "supportive")` contains
    `steps_text(ABCDE, "supportive")` and `"never word for word"`.
  - `test_not_sure_while_held_asks_for_no_explanation`: `turn._event(TapEvent(explain=ABCDE), held=True,
    style="supportive")` is None, and with `held=False` it equals `explain_fact(ABCDE, "supportive")`.
  - `test_show_me_how_never_invents_a_detail`: the walk-through fact contains `"Never add a detail they didn't give"`;
    for Thought Reframe it contains none of `"A, B, C, D and E"`.
  - `test_not_sure_shows_the_start_buttons_after_its_reply` (decide): `tap=TapEvent(explain=ABCDE)` at an open lead-in
    gives start-button labels and phase `"steps"`.
  - Integration: `test_the_offer_runs_lead_in_steps_example_then_start` becomes
    `test_not_sure_is_a_written_reply_then_the_example_then_start`: Not sure makes a model call (calls go 3 to 4), its
    facts contain `"They tapped Not sure"`, its buttons are `START`; the example stays the client's fixed text.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3: Implement**; delete `_explained` and anything only it used.
- [ ] **Step 4:** Suites. Expected: PASS.
- [ ] **Step 5: Commit** `backend/mani/chat backend/tests`.

### Task 4: The set's start, its close, and the guide

**Files:** `backend/mani/chat/techniques.py` (`FIRST_STAGE_OPENING`), `backend/mani/chat/taps.py` (`_start`),
`backend/mani/chat/facts.py` (`_running_line` at `FEELINGS`, `framework_guide`); tests in `tests/unit/test_taps.py`,
`tests/unit/test_facts.py`.

**Interfaces:**
- `FIRST_STAGE_OPENING`: "each of its stages they have already answered in their own words, in order from the first,
  as its line and one short line of what they said; then the first stage they haven't answered, its line and your
  question for it. A belief you only suggested is not answered: ask whether it fits. Set stage to the stage you ask."
- `_start`'s fact uses it and names no single stage line.
- Feelings line: "…carrying their new way of seeing it forward. Offer a practical next step only if it would help them
  now; otherwise let them finish. Recap nothing: code closes the set and shows the closing buttons."
- Guide: "Example questions of this kind, only for what the chat doesn't already hold:".

- [ ] **Step 1: Failing tests:** `test_the_start_fills_in_what_they_answered` (the start fact contains `"already
  answered"` and `"first stage they haven't answered"` and not `'"A is for Activating Event."'`; replaces the A-only
  start test); `test_the_close_offers_a_next_step_only_when_it_helps` (the feelings line contains `"only if it would
  help"`); `test_the_guide_keeps_example_questions_to_what_is_missing` (contains `"only for what the chat doesn't
  already hold"`).
- [ ] **Step 2–4:** Fail, implement, pass (unit and integration).
- [ ] **Step 5: Commit** `backend/mani/chat backend/tests`.

### Task 5: The prompt

**Files:** `backend/content/prompts/mani.md`.

- [ ] **Step 1:** Copy the current prompt to `$SCRATCH/mani-pre-hearing.md`.
- [ ] **Step 2:** Rewrite, per spec Goals 1 to 18 and "The how":
  - "How you work": the one-purpose frame replaces "Meet them where they are…"; corrections acknowledged in a few words;
    "I already said" gets a brief sorry; "Stay when it hurts" names `stay`; "Go deeper" loses "what it was like for them
    back then" (the past goes to Supportive and Reflective in "Your style"); no scripted openers.
  - "Your working picture": no `happened`; `goal`, `doesnt_fit` briefly; `stay` among the steps; the offer's three
    conditions read from `needs`.
  - "The set of questions": offer conditions and the one-reply lead-in (no "name it as a guess first"); the start fills
    in answered stages (both sets); "none is skipped" becomes "each stage still missing gets a reply of its own"; the
    close per Goal 13.
  - "How it sounds": rewritten; no example restates; the set example is a Give me a tool start with the first two
    stages filled in and the third asked, then the dispute from what didn't fit.
- [ ] **Step 3: Check.** `diff <(awk '/^# Safety/,/^# What you fill in/' $SCRATCH/mani-pre-hearing.md) <(awk '/^# Safety/,/^# What you fill in/' content/prompts/mani.md)`
  prints nothing. `wc -w` ≤ 3,400. `grep -c "in their words"` counts only the lead-in's belief, a filled-in stage and
  E. No review-set scenario words (`grep -iE "drawing|roundabout|eulogy|maid of honour|budget report"` prints nothing).
- [ ] **Step 4:** Suites (PASS), reseed locally, commit `backend/content/prompts/mani.md`.

### Task 6: The review form

- [ ] **Step 1:** `docs/reviews/review-set.md`: the client's three scores out of 10 (hearing them, meeting them where
  they are, moving them forward) beside the five questions; conversation 1 taps Not sure, 3 Give me a tool, 6 Show me
  how when the set is offered; checks for a filled-in start, a re-asked stage, a `stay` moment, and a typed answer to
  the lead-in.
- [ ] **Step 2:** Commit `docs/reviews/review-set.md`.

### Task 7: Round 3

- [ ] **Step 1:** Tell muhammad: DeepSeek V4.1 Flash, the OpenRouter key in `backend/.env`, about $0.30. Wait for his yes.
  Then check the services and that the seeded prompt matches the file.
- [ ] **Step 2:** Run all eight conversations in parallel, each in its own Chrome window, each played and reviewed by a
  Claude (Opus) reviewer in Claude Code with the updated form; `$SCRATCH/round3-<n>.md`.
- [ ] **Step 3:** Save to `docs/reviews/2026-11-20-round-3/` and `docs/reviews/2026-11-20-review-set-round-3.md`
  (table against round 2, the client's three scores, what improved, what still fails, measured cost). Commit.
- [ ] **Step 4:** Bar: 8 or more on all five questions and the client's three. On a miss, report to muhammad with the
  cause before any further change.

### Task 8: Records (muhammad approves the text first)

- [ ] **Step 1:** Draft as exact text and show muhammad:
  - `docs/client/messages/2026-11-20-hearing-meeting-moving-forward.md`: the client's reply, word for word, with the
    email it answers.
  - `docs/client/requirements.md`: rows from R129 for 1a to 3e, the three buttons and "when to offer"; the conflict
    with the sequence document ("every letter on its own reply", "a typed answer gets the five steps"), the newer
    message winning.
  - `backend/PORT-STATUS.md` decisions in force: one stage a turn (the start opens at the first unanswered stage), the
    offer's three steps (three distinct buttons, no steps after a typed answer), the set's opening, the closing reply's
    next step, the route, plus the earlier plan's open records (Directive length and style, the build-up, readings and
    links, the chat's job, the real-events line, the Safety help line).
- [ ] **Step 2:** On his yes, write; `python3 .claude/hooks/digest.py --check` (exit 0); commit.
- [ ] **Step 3:** Journal note (the causes found, the model test, what changed); commit.

### Final

- [ ] A fresh reviewer in Claude Code reads the code diff of this plan and the earlier two (from `a003b86`) with this
  plan's Review Focus; then the rulings and deferred minors to muhammad.

### Task 9: The check for words handed back (approved by muhammad after round 3)

**Spec:** `docs/superpowers/specs/2026-11-20-words-handed-back-check-design.md`.

**Files:** create `backend/mani/chat/echo.py` (`handed_back(text: str, theirs: list[str]) -> str | None`,
`rewrite_note(copied: str) -> str`); modify `backend/mani/chat/runner.py` (`run`: pop `echo_against` from the request,
rewrite once), `backend/mani/chat/turn.py` (pass `echo_against`: their last three messages, only when not held, no set
running or starting and no button tapped), `backend/mani/llm/client.py` (`complete(..., budget_seconds: float | None =
None)`); tests `tests/unit/test_echo.py`, `tests/integration/test_turn.py`, `tests/integration/fixtures.py` (a scripted
reply may be an exception).

- [ ] Failing tests: a copied run of six words is found and five is not; "So…" and "it's not … it's" built on three of
  their words are found; a reply in its own words passes; curly apostrophes match. A flagged reply is rewritten once and
  the second text sent; a failed rewrite sends the first draft; a lead-in, a set reply and a tapped button make one call.
- [ ] Implement; suites pass; commit; the decision in force "One model call per turn" gains the rewrite (approved text,
  `records-draft.md` 4e), in the same commit.
