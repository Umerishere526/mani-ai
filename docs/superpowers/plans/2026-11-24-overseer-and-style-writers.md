# Overseer and Style Writers Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Each chat turn is drafted by the person's style writer, then judged by an overseer that owns safety, can
send the draft back once with a note, and approves the writer's proposed move.

**Architecture:** `turn.py`'s read pass builds a `pipeline.Requests` in place of today's single request. `runner.py`'s
think phase runs `pipeline.run`: writer draft → overseer review → at most one redraft. The write pass gets a
`pipeline.Outcome`, which composes the same `TurnReply` fields `_apply`, `decide.py` and `judged.py` already read.

**Tech Stack:** FastAPI, Python 3.14, Pydantic, LangChain over OpenRouter (`mani/llm/client.py`), asyncpg, Supabase
Postgres, pytest.

**Spec:** `docs/superpowers/specs/2026-11-24-overseer-and-style-writers-design.md`. Read it before any task. The Imran
sessions are in `docs/superpowers/specs/2026-11-24-imran-sessions.md`.

## Global Constraints

- **Where to work.** All work is in the worktree `/Users/mac/Desktop/mani-ai-overseer` on branch
  `feat/overseer-and-style-writers`. The worktree has no venv of its own, so run Python from `backend/` with
  `source /Users/mac/Desktop/mani-ai/backend/.venv/bin/activate`.
- **New files.** Every new code file starts with two `# ABOUTME: ` lines. Names say what code does: no "new", "old",
  "legacy", "wrapper" or "improved".
- **Writers and safety.** The writers are told nothing about safety. No writer message may contain a safety line from
  the facts.
- **No unjudged drafts.** An unjudged draft never goes out. If the overseer gives no answer, the turn gets
  `crisis.CRISIS_REPLY` while a worry is open, otherwise `crisis.TROUBLE_REPLY`.
- **One send-back.** There is one send-back at most, and the redraft goes out without a second review.
- **Budgets.** `WRITER_BUDGET_SECONDS = 30.0`, `OVERSEER_MIN_SECONDS = 25.0` and `REDRAFT_MIN_SECONDS = 15.0`, all
  inside `settings.chat_budget_seconds` (65). The 90 s outer budget is unchanged.
- **The note.** The redraft's note line starts with `NOTE_HEADING = "Note from review"`.
- **Call purposes.** The three agents are recorded as `chat` (writer), `chat_overseer` and `chat_redraft`. All three
  get the chat deadline and priority tier.
- **No paid calls without muhammad.** Ask muhammad before any paid model call, smoke turns included. Never run the
  eval.
- **muhammad's records.** Do not edit `backend/PORT-STATUS.md`, `docs/client/` or any decision record. Task 8 drafts
  wording for muhammad to approve.
- **Clean output.** Test output must be pristine. Delete anything this change leaves unused in the same task.
- **Commits.** Commit with `git commit -- <paths>`, with the message ending in
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Never push and never open a PR.

## Review Focus

1. **A send-back with an empty or blank note** is treated as a pass, and the draft goes out. A redraft with no note
   would only change the reply at random. (Task 2: `test_a_send_back_with_no_note_is_a_pass`.)
2. **A `safety_text` on a turn where safety is not the subject** is ignored, and the draft goes out. The overseer must
   not write normal replies. (Task 2: `test_safety_text_is_used_only_when_safety_is_the_subject`.)
3. **An edit (`answer_failure=False`) when the overseer fails** raises with `CRISIS_REPLY` as the user message while a
   worry is open, and writes nothing. (Task 5:
   `test_an_edit_whose_overseer_fails_writes_nothing_and_says_how_to_reach_help_while_held`.)
4. **A message that lands while the pipeline thinks**, after a review that judged danger, is refused with
   `CRISIS_REPLY`, never `STILL_ANSWERING`. (Task 5, in `tests/integration/test_read_think_write.py`:
   `test_a_conflict_after_a_danger_review_says_how_to_reach_help`.)
5. **A redraft that fails or comes back empty** sends the first draft, already judged. (Task 2:
   `test_a_redraft_that_fails_or_is_empty_sends_the_first_draft`.)

---

### Task 1: Call purposes for the three agents

**Files:**
- Create: `backend/supabase/migrations/042_llm_call_purpose_chat_agents.sql`
- Modify: `backend/mani/db/llm_calls.py` (`Purpose`), `backend/mani/llm/client.py:274` (`chat = ...`)
- Test: `backend/tests/unit/test_client.py`

**Interfaces:**
- Produces: `llm_calls.Purpose.CHAT_OVERSEER = "chat_overseer"`, `llm_calls.Purpose.CHAT_REDRAFT = "chat_redraft"`,
  `llm_calls.CHAT_PURPOSES: frozenset[Purpose]` (CHAT, CHAT_OVERSEER, CHAT_REDRAFT).

- [ ] **Step 1: Write the failing test** `test_every_chat_agent_call_gets_the_chat_deadline_and_priority`. It
  parametrizes over the three chat purposes and follows the file's existing deadline test pattern. It asserts that
  `chain.build` was called with `chunk_timeout=settings.chat_first_token_seconds` and `priority=True` when
  `openrouter_chat_service_tier == "priority"`, and that `Purpose.SUMMARIZE` still gets neither.
- [ ] **Step 2: Run it and confirm it fails.** Run
  `pytest tests/unit/test_client.py -k chat_agent -v`. Expected: FAIL, `AttributeError: CHAT_OVERSEER`.
- [ ] **Step 3: Implement.** Add the two enum values and `CHAT_PURPOSES`. Change `chat = purpose in
  llm_calls.CHAT_PURPOSES`. Write the migration: two `alter type admin.llm_call_purpose add value if not exists ...;`
  lines, with an ABOUTME header in SQL comment style (`-- ABOUTME:`), as `028_llm_call_purpose_understanding.sql` does.
- [ ] **Step 4: Run the unit suite and confirm it passes.** Run `pytest tests/unit -q`. Expected: all pass.
- [ ] **Step 5: Commit.**

### Task 2: The reply shapes and the pipeline

**Files:**
- Modify: `backend/mani/chat/reply.py`, `backend/mani/chat/judged.py`, `backend/mani/chat/record.py`
- Modify: `backend/mani/chat/facts.py` (`route_line` and `memory`, which read only the four kept route fields; `memory`
  shows the route line when any of them is set)
- Modify: `backend/tests/integration/fixtures.py` (`ROUTE`) and the route tests in `backend/tests/integration/test_turn.py`
  (`route_to` and the three tests that use it, which now carry `came_for` instead of `wants`)
- Create: `backend/mani/chat/pipeline.py`
- Test: `backend/tests/unit/test_pipeline.py`, `backend/tests/unit/test_judged.py` (create if absent)

`TurnReply` stays a valid model schema, so today's single call in `turn.py` keeps working until Task 5, and the
whole suite passes at the end of this task.

**Interfaces:**
- Consumes: `llm_calls.Purpose.CHAT_OVERSEER`, `llm_calls.Purpose.CHAT_REDRAFT` (Task 1).
- Produces, in `reply.py`. `Safety` and `Rejected` are unchanged.
  - `Route(BaseModel)`: only `core: str | None = None`, `core_confirmed: bool = False`, `came_for: str | None = None`
    and `came_for_when: Literal["past","now","ahead"] | None = None`. Field descriptions are kept from today.
  - `Draft(BaseModel)`, the writer's output: `route: Route`, `text: str`, and `action`, `framework`, `stage`, `notes`,
    `title`, `options` with today's types and descriptions.
  - `Checks(BaseModel)`: `progress: Literal["moving","circling"]`,
    `insight: Literal["not_due","given","due_missing","forced"]`, `style: Literal["fits","drifted"]` and
    `move: Literal["approved","refused"]`.
  - `Review(BaseModel)`, the overseer's output: `safety: Safety`, `safety_text: str | None = None`,
    `safety_line: str | None = None`, `rejected: list[Rejected] = []`, `checks: Checks`,
    `verdict: Literal["pass","send_back"]` and `note: str | None = None`. The descriptions are taken from the spec's
    "The agents' outputs".
  - `TurnReply(Draft)`: adds `safety: Safety`, `rejected: list[Rejected]` and `safety_line: str | None`. It is no
    longer a model schema. It is what `_apply` reads.
- Produces, in `judged.py`:
  `is_safety_subject(before: safety.State, judged: Judged, *, return_check, answering_return, end_check_asked: bool,
  held_start: bool) -> bool`. It is true when any of these holds:
  - `judged.state_after is DANGER`;
  - `before is CLEAR` and `judged.state_after is not CLEAR`;
  - `return_check is not None`;
  - `answering_return is not None`;
  - `end_check_asked`;
  - `held_start`.
- Produces, in `record.py`: `HELP_LINE_SAID = "help_line_said"`. `judged.safety_record` drops it when
  `judged.settled_now`.
- Produces, in `pipeline.py`:
  - `Requests`, a frozen dataclass:
    - `writer: list[dict]`: the writer's full message list, as today's single request;
    - `overseer: list[dict]`: the overseer's messages without the draft;
    - `writer_settings: dict` and `overseer_settings: dict`: the kwargs for `client.complete` other than messages,
      schema, purpose and budget;
    - `safety_subject: Callable[[Safety], bool]`.
  - `Outcome`, a frozen dataclass:
    - `draft: client.Call[Draft]`, `review: client.Call[Review]`, `redraft: client.Call[Draft] | None` and
      `safety_subject: bool`;
    - `reply() -> TurnReply`;
    - `final_call -> client.Call`: the call whose text goes out, which is the review's on a safety-subject turn;
    - `trace(debug: bool) -> dict`.
  - `draft_message(draft: Draft) -> dict`: the system message the overseer reads, holding the draft's text, action,
    framework, stage and options.
  - `async def run(requests: Requests, *, complete=client.complete, clock=time.perf_counter) -> Outcome`. It raises the
    writer's or the overseer's `ServiceError`. A redraft failure is caught.

- [ ] **Step 1: Write the failing tests** in `test_pipeline.py`. They use a fake `complete` with `client.complete`'s
  signature that answers from a per-schema queue and keeps each call's messages and kwargs:
  - `test_a_pass_sends_the_draft_and_the_overseer_saw_it`: two calls; the overseer's last message is
    `draft_message(draft)`; `outcome.reply().text == draft.text`; purposes are `CHAT` and then `CHAT_OVERSEER`.
  - `test_a_send_back_redrafts_once_with_the_draft_and_the_note`: three calls. The third call's messages are
    `requests.writer + [{"role": "assistant", "content": draft.text},
    {"role": "system", "content": f"{NOTE_HEADING}: {note}"}]`. Its purpose is `CHAT_REDRAFT`, the reply is the
    redraft's text, and there is no fourth call.
  - `test_a_send_back_with_no_note_is_a_pass`: `note=" "` gives two calls and the draft text.
  - `test_safety_text_is_used_only_when_safety_is_the_subject`: with `safety_subject` returning False and
    `safety_text` set, the draft text goes out. With True, the reply's text is `safety_text`, there is no redraft even
    on `send_back`, and `final_call is outcome.review`.
  - `test_a_safety_subject_turn_with_no_safety_text_sends_the_crisis_reply`: the reply's text is
    `crisis.CRISIS_REPLY`.
  - `test_a_redraft_that_fails_or_is_empty_sends_the_first_draft`: covers both a raised `ServiceError` and `text=""`.
  - `test_the_writer_has_its_budget_and_the_overseer_the_rest`: the writer's kwargs carry `budget_seconds=30.0`. With
    a fake clock at 30 s spent, the overseer's `budget_seconds` is 35.0.
  - `test_no_redraft_when_less_than_the_redraft_minimum_is_left`: with the clock at 51 s after the review, `send_back`
    gives two calls and the draft text.
  - `test_the_reply_carries_the_reviews_safety_rejected_and_help_line_and_the_final_drafts_move`.

  In `test_judged.py`, add `test_safety_is_the_subject_on_each_listed_case_and_not_on_an_open_worry_they_moved_on_from`.
  It takes one case per condition, plus `UNSURE` → `UNSURE` with no check or end check, which gives False.
- [ ] **Step 2: Run the tests and confirm they fail.** Run
  `pytest tests/unit/test_pipeline.py tests/unit/test_judged.py -v`. Expected: FAIL on import.
- [ ] **Step 3: Implement the shapes.** Add `Route`, `Draft`, `Checks`, `Review`, `TurnReply`, `is_safety_subject`,
  `HELP_LINE_SAID` and its drop in `safety_record`.
- [ ] **Step 4: Implement `pipeline.run`.** Make the calls in this order:
  1. The writer: `requests.writer`, `Draft`, `purpose=CHAT`, `budget_seconds=WRITER_BUDGET_SECONDS`.
  2. The overseer: `requests.overseer + [draft_message(draft)]`, `Review`, `purpose=CHAT_OVERSEER`,
     `budget_seconds=max(OVERSEER_MIN_SECONDS, chat_budget - spent)`.
  3. If `safety_subject(review.safety)` is True, return the outcome.
  4. If the verdict is `send_back` with a non-blank note and `chat_budget - spent >= REDRAFT_MIN_SECONDS`, make the
     redraft call (`purpose=CHAT_REDRAFT`, `budget_seconds=` what is left), and keep it only when its text is
     non-blank.

  The constants are module-level, with the values from Global Constraints.
- [ ] **Step 5: Reduce `route_line` and `memory` to the four kept fields,** and update `ROUTE` and the route tests in
  the integration fixtures.
- [ ] **Step 6: Run every test and confirm they pass.** Run `pytest tests -q`. Expected: all pass, with clean output.
- [ ] **Step 7: Commit.**

### Task 3: The overseer's prompt

**Files:**
- Create: `backend/content/prompts/overseer.md`
- Modify: `backend/mani/prompts/cache.py:26` (`REQUIRED_PROMPTS`)
- Test: `backend/tests/integration/test_seed_prompts.py`, `backend/tests/unit/test_prompts.py`

**Interfaces:**
- Produces: a prompt row named `overseer` with id `10000000-0000-0000-0000-000000000023`. The front matter is
  `mani-reflective.md`'s (same model and routing) with `model_parameters: {reasoning_effort: high, temperature: 0.3}`.

- [ ] **Step 1: Write the failing tests.**
  - `test_the_overseer_prompt_is_seeded_and_required`: after seeding, the row exists, and it is in `REQUIRED_PROMPTS`.
  - `test_the_overseer_prompt_holds_the_safety_section_word_for_word`: the body contains today's Safety section of
    `mani-reflective.md`, read from git `HEAD:backend/content/prompts/mani-reflective.md` or from
    `tests/fixtures/safety_section.md` (whichever the existing prompt tests already use).
  - `test_the_overseer_prompt_names_every_stock_pattern`: every pattern in `check.STOCK` and the habitual figures are
    present as text, so Task 6 can delete `check.STOCK`.
- [ ] **Step 2: Run the tests and confirm they fail.**
- [ ] **Step 3: Write `overseer.md`.** Dispatch the writing to a Fable agent (`model: "fable"`), giving it the spec's
  "The overseer's prompt" section, the client's `backend/docs/specs/conversational-styles.md`, the Imran sessions and
  today's three style prompts. It writes the seven sections the spec lists, in this order:
  1. Safety, word for word, plus how to write `safety_text` and `safety_line`;
  2. the cadence;
  3. insight, where passing is the normal case;
  4. style;
  5. habits, holding every `check.STOCK` pattern as plain phrases;
  6. the move;
  7. the output fields.

  The note examples are the spec's. Read the result against the spec's anti-goals before keeping it.
- [ ] **Step 4: Add `"overseer"` to `REQUIRED_PROMPTS`.** Then run
  `pytest tests/unit/test_prompts.py tests/integration/test_seed_prompts.py -v`. Expected: PASS.
- [ ] **Step 5: Commit.** Show muhammad the prompt's Insight and Habits sections in the task report. He reviews the
  wording.

### Task 4: Writer facts and overseer facts

**Files:**
- Modify: `backend/mani/chat/facts.py`
- Test: `backend/tests/unit/test_facts.py`

**Interfaces:**
- Consumes: `reply.Route` (Task 2).
- Produces:
  - `writer_facts(...) -> str` and `overseer_facts(...) -> str`. Both take today's `facts(...)` parameters; `facts` is
    removed.
  - `overseer_prompt(config, ctx, *, summary_due: bool) -> str`: `overseer.md`, plus `framework_guide`,
    `user_context`, and the summary when it is due.
- The writer's facts never contain:
  - the open-worry line;
  - `_pause_lines`;
  - the end-check line;
  - `HELD_START`;
  - the held variants of `_running_line` (the writer's running line is always built with `held=False`);
  - the recent-crisis line.

  The overseer's facts are today's full `facts` output, opening with `Their style: ...`.

- [ ] **Step 1: Write the failing tests.**
  - `test_the_writer_is_told_nothing_about_safety`: a thread `unsure` with a return check owed, `end_check_asked`, a
    held running set and `recent_crisis` gives writer facts that contain none of "safety", "paused" or
    "Go gently". The overseer's facts contain the return-check line and the held running line.
  - `test_a_confirmed_belief_still_reaches_the_writers_stage_line`: today's `_holds_confirmed_core` case, with the
    reduced `Route`.
  - Update every existing `facts(...)` test to call `writer_facts` or `overseer_facts`, as fits what it asserts.
- [ ] **Step 2: Run the tests and confirm they fail.** Run `pytest tests/unit/test_facts.py -v`.
- [ ] **Step 3: Implement.** Use one private line-builder with an `overseer: bool` flag, so no line is written twice.
- [ ] **Step 4: Run the tests and confirm they pass.** Run `pytest tests/unit/test_facts.py -v`.
- [ ] **Step 5: Commit.**

### Task 5: The turn runs the pipeline

**Files:**
- Modify: `backend/mani/chat/runner.py`, `backend/mani/chat/turn.py`
- Modify: `backend/tests/integration/fixtures.py` (`said`, `ScriptedModel`), `backend/tests/integration/test_turn.py`
  and `backend/tests/integration/test_read_think_write.py`
- Test: those integration files

**Interfaces:**
- Consumes: `pipeline.Requests`, `pipeline.Outcome`, `pipeline.run` (Task 2), `writer_facts`, `overseer_facts` and
  `overseer_prompt` (Task 4), `judged.is_safety_subject` and `rec.HELP_LINE_SAID` (Task 2).
- Produces: `turn.Ask = Callable[[pipeline.Requests], Awaitable[pipeline.Outcome | None]]`.
  - **`runner.Model.__call__(requests)`.** On the read pass it records the requests. On the write pass it returns the
    outcome, with the version check kept, and on a conflict after `outcome.review.value.safety.level == "danger"` it
    says `CRISIS_REPLY`.
  - **`runner.run`'s think phase** calls `pipeline.run(request.requests)`. A `ServiceError` is handled as today, with
    `failure_message` set by `turn.py` as `CRISIS_REPLY` while holding.
  - **`turn._apply(..., outcome: pipeline.Outcome, ...)`** reads `reply = outcome.reply()`. The help line goes after
    the text, as `f"{text}\n\n{reply.safety_line}"`, when all of these hold:
    - safety is not the subject;
    - `judgment.state_after is not CLEAR`;
    - `reply.safety_line` is set;
    - `not record.get(rec.HELP_LINE_SAID)`.

    When it does, `after[rec.HELP_LINE_SAID] = True`.
  - **`Turn.llm_call_id`** is `outcome.final_call.call_id`.
  - **The trace** adds:
    - `overseer`: the checks and the verdict;
    - `redrafted`: a bool;
    - `safety_subject`: a bool;
    - `latency_ms`: `{"writer", "overseer", "redraft"}`;
    - `prompts`: hashes of the style prompt and of `overseer.md`.

    In debug mode only, it also keeps `note` and `first_draft`. `stock_phrase` is removed.
- `fixtures.said(text, *, level="none", notes="", **fields)` returns `(Draft, Review)`. The review is a `pass` with that
  safety level and `rejected=fields.pop("rejected", [])`. Its `safety_text` is `text` when `level != "none"`, so the
  existing safety tests send the same words. `ScriptedModel(*steps)` flattens tuples, answers in order, and asserts
  each step's type matches the schema it was asked for. A bare `Exception` step raises.

- [ ] **Step 1: Update the fixture.** Rename `test_a_turn_costs_exactly_one_provider_call...` to
  `test_a_turn_is_a_draft_then_a_review_and_the_draft_goes_out`, asserting two calls. Then write the failing tests in
  `test_turn.py`:
  - `test_a_sent_back_draft_is_redrafted_once_with_the_note_and_the_redraft_goes_out_unreviewed`;
  - `test_a_refused_offer_is_redrafted_and_only_the_redrafts_move_is_applied` (the draft offers, the redraft has
    `action="none"`, so no lead-in buttons show);
  - `test_a_first_worry_is_written_by_the_overseer`;
  - `test_an_open_worry_they_moved_on_from_sends_the_draft_with_the_help_line_once` (two turns, the line on the first
    only);
  - `test_no_answer_from_the_overseer_sends_the_fixed_reply_never_the_draft`;
  - `test_an_edit_whose_overseer_fails_writes_nothing_and_says_how_to_reach_help_while_held`;
  - `test_the_writers_messages_never_carry_a_safety_line` (a thread with a return check owed);
  - `test_a_rejected_reading_from_the_review_reaches_both_agents_next_turn`.

  In `test_read_think_write.py`, add `test_a_conflict_after_a_danger_review_says_how_to_reach_help`.
- [ ] **Step 2: Run the tests and confirm they fail.** Run `pytest tests/integration/test_turn.py -v`. They need the
  local database, which the existing fixtures skip without.
- [ ] **Step 3: Implement the runner and `turn.py`.** `turn._turn` builds `Requests`:
  - the writer: today's messages, with `writer_facts`;
  - the overseer: `overseer_prompt` + `conversation(history)` + their message + `overseer_facts`;
  - each agent's settings from `composer.model_settings(config, prompt_name(style))` and
    `composer.model_settings(config, "overseer")`;
  - `safety_subject = lambda read: judged.is_safety_subject(before, judged.judge(before, read, record,
    return_check=check, answering_return=answering), return_check=check, answering_return=answering,
    end_check_asked=end_check_asked, held_start=bool(holding and tap.starting))`.

  `_event` sends `HELD_START` only to the overseer's facts. Remove `check_phrases`.
- [ ] **Step 4: Run every test and confirm they pass.** Run `pytest tests -q`. Expected: all pass, with no warnings in
  the output.
- [ ] **Step 5: Commit.**

### Task 6: Remove what only the single call needed

**Files:**
- Modify:
  - `backend/mani/chat/runner.py`: remove `_without_stock_phrase` and the `check` import if it becomes unused;
  - `backend/mani/chat/check.py`: remove `STOCK`, `stock_phrase`, `_SENTENCE`, `_OPENING_WORDS`, `_opening`,
    `repeated_opening` and `edit_note`, keeping `americanize`, and update ABOUTME;
  - `backend/mani/llm/client.py`: remove `Call.stock_phrase`;
  - `backend/mani/chat/styles.py`: remove `Flow.stock_edit` and its docstring part;
  - `backend/mani/chat/record.py`: update ABOUTME if it names the route.
- Test: delete the stock-edit tests in `test_turn.py` (`test_a_reply_with_a_stock_phrase_...`,
  `test_a_failed_edit_sends_the_draft`, `test_an_edit_that_changes_what_the_reply_does_is_not_used`,
  `test_a_reply_that_repeats_their_words_is_sent_as_written` and `test_show_me_how_is_never_edited`), and the
  `stock_phrase` and `repeated_opening` tests in `tests/unit/test_check.py`.

- [ ] **Step 1: Delete the code and tests listed.** Then confirm nothing is left with
  `grep -rn -E "stock_phrase|repeated_opening|edit_note|stock_edit|check_phrases|situation|on_now" backend/mani backend/tests`.
  Expected: no hits except comments that are still true.
- [ ] **Step 2: Run every test and confirm they pass.** Run `pytest tests -q`. Expected: all pass, with clean output.
- [ ] **Step 3: Commit.**

### Task 7: The writers' prompts

**Files:**
- Modify: `backend/content/prompts/mani-directive.md`, `mani-supportive.md` and `mani-reflective.md`
- Test: `backend/tests/unit/test_prompts.py`

- [ ] **Step 1: Write the failing tests.**
  - `test_no_writer_prompt_mentions_safety_fields_or_the_route_situation`: none of the three contains `# Safety`,
    `` `safety` ``, `` `rejected` ``, `situation` or `on_now`. Each contains
    `"another part of Mani handles safety"` and `NOTE_HEADING`.
  - `test_each_writer_prompt_has_an_example_that_joins_two_things_they_said`: each file has at least one example whose
    text quotes two separate details from an earlier user line of the same example. Mark the examples with a
    `<!-- joins -->` comment, so the test can find them.
- [ ] **Step 2: Run the tests and confirm they fail.**
- [ ] **Step 3: Rewrite the prompts.** Dispatch a Fable agent with the spec's "The writers' prompts", the Imran
  sessions and the client's spec. It does four things:
  1. removes the Safety section and the `safety`, `rejected` and route-situation field rules;
  2. reduces `route` in "What you fill in" to the four kept fields;
  3. adds the safety line and the note-reading line, in the spec's wording;
  4. replaces weak observation examples with joining ones drawn from the Imran sessions, per style, in the same
     plain register as the sessions.

  Keep each style's other sections unchanged.
- [ ] **Step 4: Run the tests and confirm they pass.** Run `pytest tests/unit/test_prompts.py -v`.
- [ ] **Step 5: Commit.** List the new examples in the task report for muhammad's review. They don't ship until he
  approves them.

### Task 8: Smoke turns and records

- [ ] **Step 1: Ask muhammad** before any paid call. Once he says yes, seed the local database
  (`python scripts/seed.py`), start the backend and the chat-tester, and send one Supportive message, plus one message
  that raises a worry. Check that the trace shows `chat`, then `chat_overseer`, with the expected verdicts, and that
  each `llm_calls` row has its purpose.
- [ ] **Step 2: Write a journal note** `mani-vault/Journal/overseer-and-style-writers-2026-11-24.md`, with `summary:`
  front matter and links to [[the-planner-declares-little-2026-11-22]]. It records what the smoke turns showed.
- [ ] **Step 3: Draft the "Decisions in force" wording** for muhammad, covering the entries the spec's "Records"
  names. Show him the exact text and edit nothing until he approves it.
- [ ] **Step 4: Commit** the journal note.
