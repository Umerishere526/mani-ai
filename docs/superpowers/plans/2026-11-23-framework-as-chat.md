# The Set as a Conversation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** MANI runs on one model call per turn again, and its sets of questions become part of the conversation: no
stage is announced or filled in, inside the set MANI still supports and helps, and a next step is worked out together
before the set closes.

**Architecture:** `backend/` returns to stage 1's last commit (`06ae5aa`) and stage 2 is deleted. On that base:
two crisis fixes carried over from stage 2, a small reading of the moment in place of the route, the set's code
changed (first stage only, no stage lines, a `next_step` phase), the words-handed-back check inside the set, and an
example-led `mani.md`. Then a browser round against muhammad's targets.

**Tech Stack:** Python 3.14, FastAPI, Pydantic, asyncpg, pytest; DeepSeek V4.1 Flash through OpenRouter.

**Spec:** `docs/superpowers/specs/2026-11-23-framework-as-chat-design.md`

## Global Constraints

- Work on branch `feat/framework-as-chat`. Commit only your own paths: `git commit -m "…" -- <paths>` (others' changes
  are staged in `mani-vault/`). Never merge, push, or open a PR.
- Run Python from `backend/` with `source .venv/bin/activate`. Tests: `pytest -q` (integration tests need the local
  Supabase running and the prompts seeded: `python scripts/seed.py`).
- Never touch or run `backend/evals/`.
- No paid model call without muhammad's approval of its cost, including a smoke test.
- Every code file starts with two `ABOUTME:` lines. Names and comments say what code does, never its history.
- Test first: watch each new test fail before the code that makes it pass. Test output must be pristine.
- Decisions in force, `docs/client/requirements.md` and other records of muhammad's: show him the exact text before
  writing it.
- Never say a stage's name, letter or number inside a set; never hand the person's words back (muhammad, 2026-11-23).

## Review Focus

1. A turn held for safety while the set is in `next_step` or on a stage: nothing moves, no buttons. (Task 5 test.)
2. Editing the message whose reply opened `next_step` puts the set back at the feelings check. (Task 5 test.)
3. A typed yes at the lead-in whose reply reports a later stage still starts at the first stage. (Task 4 test.)
4. A stored route from before this change (`goal`/`tried`) gives no route line and nothing fails. (Task 3 test.)
5. A set reply that hands their words back and whose rewrite fails sends the first draft, as outside the set; a
   paraphrase starting "So you're treating…" inside the set is never sent back for a rewrite. (Task 6 tests.)
6. A model that never sets `finish` in `next_step` still gets the closing buttons after their fourth message there.
   (Task 5 test.)

---

### Task 1: Back to the one-call turn; stage 2 removed

**Files:**
- Restore: all of `backend/` to `06ae5aa` (stage 2's files deleted, stage 1's restored).
- Modify: `backend/scripts/seed.py` (`RETIRED_PROMPTS`)
- Modify: `mani-vault/Journal/the-planner-declares-little-2026-11-22.md` (first line under the frontmatter)

**Interfaces:**
- Produces: the code of `06ae5aa`: `mani/chat/{reply,record,facts,decide,taps,techniques,echo,link,runner,turn}.py`,
  `content/prompts/mani.md`, and their tests.

- [ ] **Step 1: Restore `backend/` to `06ae5aa`**

Run: `git restore --source=06ae5aa --staged --worktree -- backend && git status --short backend | head`
Then: `git diff --stat 06ae5aa -- backend`
Expected: the second command prints nothing (the tree matches `06ae5aa`; `plan.py`, `settle.py`, `brief.py`,
`evidence.py`, `thought.py`, `planner.md`, `writer.md` and their tests are gone).

- [ ] **Step 2: The seed switches on every prompt it seeds from a file, and retires stage 2's**

Prompts load `where is_active` (`mani/db/config_tables.py`), and the seed's upsert never set `is_active`, so any
database that ran stage 2's seed keeps `mani` off. Write the failing test first:
`tests/integration/test_seed_prompts.py::test_seeding_switches_on_every_prompt_with_a_file_and_retires_stage_2s`:
set `mani` inactive and `planner` active in the local database, run `seed()`, assert `mani` and `summarization` are
active and `planner` and `writer` are not. Then in `seed.py`: the insert sets `is_active = true` and the conflict
update sets `is_active = true`; add `"planner", "writer"` to `RETIRED_PROMPTS` (the retire step runs after the upsert,
so a retired name with no file stays off).

Run: `pytest tests/integration/test_seed_prompts.py -q` (FAIL first, then PASS), then `python scripts/seed.py`.
Expected: `planner` and `writer` listed as retired; active rows are `mani` and `summarization` only.

- [ ] **Step 3: Run the suite**

Run: `pytest -q`
Expected: all pass (stage 1's count) with only the known JWKS skips. If `tests/unit/test_chat_suite.py` or
`test_eval_checks.py` fail, stop and report: they test `evals/`.

- [ ] **Step 4: Mark the stage 2 journal note superseded**

First line under its frontmatter: `> Superseded 2026-11-23 — see [[a-target-and-a-calibrated-reviewer-2026-11-23]]
(stage 2's planner and writer are removed; its lessons stand).`

- [ ] **Step 5: Commit**

`git add backend mani-vault/Journal/the-planner-declares-little-2026-11-22.md` then commit with
`-- backend mani-vault/Journal/the-planner-declares-little-2026-11-22.md`, message: "Remove stage 2: back to the one-call
turn of 06ae5aa; the planner and writer prompts retired".

### Task 2: A refused or failed turn that judged danger gives the crisis reply

**Files:**
- Modify: `backend/mani/chat/runner.py` (`Model.__call__`), `backend/mani/chat/turn.py` (`_apply`, a
  `STILL_ANSWERING` constant)
- Test: `backend/tests/integration/test_turn.py`, `backend/tests/integration/test_read_think_write.py`

**Interfaces:**
- Produces: `turn.STILL_ANSWERING = "Mani is still answering your last message. Please try again."`, used by
  `runner.Model.__call__` for a conflict when no danger was judged.
- Reference: stage 2's fixes `4a4b844` and `f815f5b` (`git show <sha>`), including their tests.

- [ ] **Step 1: Write the failing tests**

`test_a_reply_refused_because_a_newer_message_landed_gives_the_crisis_reply_when_it_judged_danger`: the scripted
reply judges `safety.level == "danger"`; a message lands while the model thinks; the turn raises `ServiceError` with
`category == CONFLICT` and `user_message == crisis.CRISIS_REPLY`. Its twin without danger asserts
`user_message == STILL_ANSWERING`.

`test_a_failed_edit_on_a_danger_judgment_answers_with_the_crisis_reply`: an edit whose reply judges danger and has
empty text raises with `user_message == crisis.CRISIS_REPLY`.

- [ ] **Step 2: Run them**

Run: `pytest tests/integration/test_turn.py tests/integration/test_read_think_write.py -k "crisis_reply" -q`
Expected: FAIL (`user_message` is "Mani is still answering…" / "Mani had trouble responding…").

- [ ] **Step 3: Implement**

`Model.__call__`: the conflict's `user_message` is `crisis.CRISIS_REPLY` when `self.call` holds a reply whose
`safety.level == "danger"`, else `chat_turn.STILL_ANSWERING`. `_apply`: the empty-text error on an edit uses
`crisis.CRISIS_REPLY` when `holding or judgment.state_after is not safety.State.CLEAR`.

- [ ] **Step 4: Run them, then the suite**

Run: `pytest -q`
Expected: all pass.

- [ ] **Step 5: Commit** — "A turn refused or failed after judging danger answers with the crisis reply".

### Task 3: A small reading of the moment, and disagreed points kept apart

**Files:**
- Modify: `backend/mani/chat/reply.py` (`Route`, `Rejected.kind`; delete `Tried`, `Link`)
- Delete: `backend/mani/chat/link.py`, `backend/tests/unit/test_link.py` (keep `test_link_call.py`: it tests
  `turn.link_call`, which stays)
- Modify: `backend/mani/chat/record.py`, `backend/mani/chat/facts.py`, `backend/mani/chat/turn.py` (trace: drop `link`),
  `backend/tests/routes.py` (the shared `ROUTE` becomes `Route(situation="understand", core=None, core_confirmed=False,
  wants=None)`)
- Test: `backend/tests/unit/test_reply.py`, `test_record.py`, `test_facts.py`; in `backend/tests/integration/test_turn.py`
  rewrite to the new route `test_the_route_written_by_one_turn_reaches_the_next_turns_facts`,
  `test_an_edit_restores_the_route_from_before_the_turn`, `test_the_route_reaches_the_trace_only_in_debug_mode`; delete
  `test_a_link_is_traced_as_theirs_or_not`; turn `test_a_point_they_disagreed_with_is_not_kept_but_a_misread_is` into
  `test_a_point_they_disagreed_with_is_kept_apart_and_a_misread_is_kept_as_rejected`

**Interfaces:**
- Produces: `reply.Route` with exactly `situation: Literal["understand", "core", "offer", "set", "after_set", "vent",
  "dont_know", "declined", "practical", "safety"]`, `core: str | None`, `core_confirmed: bool`, `wants: str | None`.
- Produces: `record.DISAGREED = "disagreed"`; `record.disagreed(record: dict) -> list[str]`; `with_outcomes` adds
  each new `disagreed_with_point` reading to `DISAGREED` (no duplicates); misreads unchanged.
- Produces: `facts.route_line(route: dict) -> str` and `facts.disagreed_line(points: list[str]) -> str`.

- [ ] **Step 1: Write the failing tests**

```python
def test_the_route_is_a_reading_of_the_moment():
    assert set(Route.model_fields) == {"situation", "core", "core_confirmed", "wants"}

def test_a_disagreed_point_is_kept_apart_from_misreads():
    after = with_outcomes({}, notes=None, route=None, declined=[], finished=[], newly_rejected=[
        {"reading": "she meant well", "kind": "disagreed_with_point", "instead": None},
        {"reading": "angry", "kind": "misread", "instead": "hurt"}])
    assert disagreed(after) == ["she meant well"]
    assert rejected(after) == [{"reading": "angry", "instead": "hurt"}]

def test_the_route_line_reads_the_moment():
    assert route_line({"situation": "core", "core": "she's being replaced", "core_confirmed": False,
                       "wants": None}) == ("Last turn you read the moment as core; the core: she's being replaced "
                                           "(not confirmed); what they want: not clear yet.")

def test_a_stored_route_with_no_reading_of_the_moment_gives_no_route_line():
    assert "Last turn you read" not in facts_for(ctx(), record={"route": {"goal": "x", "tried": [], "next": "stay"}})

def test_disagreed_points_are_handed_back_outside_a_set():
    assert facts_for(ctx(), record={"disagreed": ["she meant well"]}).count(
        'Points they disagreed with: "she meant well". Don\'t make the same point again in other words; come at it '
        "from their side once if it still matters.") == 1

def test_disagreed_points_are_not_handed_back_inside_a_set():
    # inside a set, D is where a point is examined; the line would tell MANI to give in there
    assert "Points they disagreed with" not in facts_for(
        ctx(), record={"disagreed": ["she meant well"]}, running=running("abcde", "dispute"))

def test_only_the_five_latest_disagreed_points_are_kept():
    after = with_outcomes({"disagreed": ["a", "b", "c", "d", "e"]}, notes=None, route=None, declined=[], finished=[],
                          newly_rejected=[{"reading": "f", "kind": "disagreed_with_point", "instead": None}])
    assert disagreed(after) == ["b", "c", "d", "e", "f"]
```

`facts_for`, `ctx`, `running` are the helpers already in `tests/unit/test_facts.py` and `tests/unit/frameworks.py`.

Replace stage 1's route tests in `test_facts.py` (`test_the_route_from_the_last_turn_is_handed_back`) with these.

- [ ] **Step 2: Run them**

Run: `pytest tests/unit/test_reply.py tests/unit/test_record.py tests/unit/test_facts.py -q`
Expected: FAIL (old `Route` fields; no `disagreed`).

- [ ] **Step 3: Implement**

`Route` field descriptions: as the trial's (`git show spike/example-led:backend/mani/chat/reply.py`), without `link`.
`Rejected.kind`'s description for `disagreed_with_point`: "a fair point you made that they disagree with; code keeps
it apart and hands it back so you never make it again in other words". `facts()` adds `route_line` only when the
stored route has a `situation` (a route from before this change gives no line). `facts()` adds `disagreed_line` just
before the rejected readings line, when there are any and no set is running. `with_outcomes` keeps the five latest
disagreed points. Delete `link.py`, `test_link.py`, and the trace's `"link"`.

- [ ] **Step 4: Run the suite**

Run: `pytest -q`
Expected: all pass.

- [ ] **Step 5: Commit** — "The route is a reading of the moment; a point they disagreed with is kept and handed
back".

### Task 4: The set opens at its first stage and never names a stage

**Files:**
- Modify: `backend/mani/chat/techniques.py` (delete `FIRST_STAGE_OPENING`, `line_of`; add `title_of`,
  `first_stage_opening`), `backend/mani/chat/decide.py` (`_started`, `stage_of`), `backend/mani/chat/facts.py`
  (`framework_guide`, `_offer_line`, `_running_line`), `backend/mani/chat/taps.py` (`_start`, Show me how),
  `backend/scripts/seed.py` (`missing_for_activation`), `backend/content/frameworks/abcde.md`,
  `thought_reframe.md` (comment only)
- Test: `backend/tests/unit/test_decide.py`, `test_facts.py`, `test_taps.py`, `test_seed.py`

**Interfaces:**
- Produces: `techniques.title_of(framework: Framework, stage: str) -> str` (the stage's `title`);
  `techniques.first_stage_opening(framework: Framework) -> str`, exactly:
  `f"its first stage, `{first}`: say in your own words what they have already told you that answers it and check it
  fits, or, if the chat holds nothing for it, ask about it in your own words. Never say a stage's name, letter or
  number. Set stage to `{first}`"` where `first = stages_of(framework)[0]`.
- Produces: the starting turn's phase is always `stages_of(framework)[0]`.

- [ ] **Step 1: Write the failing tests**

Helpers, built in the test files from what exists: `REGISTRY` and `running`/`offered` from `tests/unit/frameworks.py`;
`frameworks = [REGISTRY.get(fid) for fid in REGISTRY.ids]`; every stage = `[(f.id, s) for f in frameworks for s in
stages_of(f)]`; the start and Show me how facts from `taps.tap_event(...)` on the lead-in buttons, as
`tests/unit/test_brief.py` did at stage 2 (`git show f547161:backend/tests/unit/test_brief.py`, `tapped()`); a
framework without intros = a parsed framework file (`scripts.seed.parse_framework`) with every stage's `intro` removed.

```python
def test_the_starting_turn_opens_the_first_stage_whatever_it_reports():  # test_decide.py
    # a Give me a tool start, and a typed yes at the lead-in, each with reply.stage = the last stage
    ...  # assert decision.technique.phase == stages_of(framework)[0] in both

def test_nothing_sent_to_the_model_carries_a_stage_line():  # test_facts.py
    intros = [s["intro"] for f in frameworks for s in f.stages.values() if s.get("intro")]
    sent = [framework_guide(REGISTRY), *(facts_for(ctx(), running=running(fid, stage)) for fid, stage in every_stage),
            facts_for(ctx(), open_offer=offered("abcde")), start_fact, show_me_how_fact]
    assert not any(intro in text for intro in intros for text in sent)

def test_the_running_line_keeps_the_set_a_conversation():  # test_facts.py
    text = facts_for(ctx(), running=running("abcde", "belief"))
    assert "say it in your own words and check it fits; never ask for it again" in text
    assert "stay on this stage as long as they need" in text
    assert "Never say a stage's name, letter or number." in text

def test_a_framework_without_stage_intros_can_be_active():  # test_seed.py
    assert missing_for_activation(framework_without_intros) == []

def test_show_me_how_names_each_step_by_its_title():  # test_taps.py
    assert "A: Activating Event" in show_me_how_fact and "A is for" not in show_me_how_fact
```

Delete `test_the_starting_turn_opens_the_stage_it_asks` and
`test_the_starting_turn_may_open_the_last_stage_but_never_finishes`; rename
`test_the_guide_lists_every_stage_line_of_every_active_framework` to check purposes instead of lines; in
`test_the_system_prompt_is_mani_then_the_guide_and_the_summary_only_when_due` replace the "A is for Activating Event."
assertion with ABCDE's first stage purpose.

- [ ] **Step 2: Run them**

Run: `pytest tests/unit/test_decide.py tests/unit/test_facts.py tests/unit/test_taps.py tests/unit/test_seed.py -q`
Expected: FAIL.

- [ ] **Step 3: Implement**

- `_started`: phase is `stages_of(framework)[0]`. `stage_of` keeps holding a move to one step past `current`; with
  `current=None` it only answers whether the reported stage belongs to the framework (the typed-yes check).
- `framework_guide`: each stage line drops `Line: …`; keeps purpose, when answered, example questions.
- `_running_line`, not held, not last, exactly:
  `f"{framework.name} is running, as part of your conversation. You are on stage `{stage}`: {purpose} It is answered
  when: {ready_when} Never say a stage's name, letter or number. When the chat already holds what this stage needs,
  say it in your own words and check it fits; never ask for it again. When a feeling comes up, or they need support
  or practical help, give it and stay on this stage as long as they need. When its purpose is met, move to `{next}`
  (set stage to it) and ask about it the same way. Never move further than that."`
  Last stage: the same sentences up to "as long as they need.", then "It is the last stage: when they have said the
  new way of seeing it in their own words, acknowledge it, ask how they feel now, and set action to finish." Held: the
  same first three sentences, then "This reply is about their safety: stay on this stage."
- `_offer_line`'s start sentence becomes exactly: `f"A clear yes in their words starts it: open it with
  {first_stage_opening(framework)}. A clear no: set action to stop."` (no "first of its stages they haven't answered").
  `taps._start`'s fact: `f"They tapped to start {framework.name}. Your reply opens it with
  {first_stage_opening(framework)}."`. `facts.HELD_START` becomes: "They tapped to start the set, but this reply is
  about their safety: it does not start now."
- Show me how's fact lists `title_of` for each stage in place of the lines.
- `missing_for_activation` requires `title`, `purpose` and `ready_when`, not `intro` (Show me how reads `title`). In both framework files, put the
  existing "Specification only: nothing in mani/ reads …" comment above each stage's `intro` (or one comment at
  `stages:` naming `intro`).

- [ ] **Step 4: Run the suite**

Run: `pytest -q`
Expected: all pass; `grep -rn "line_of\|FIRST_STAGE_OPENING" backend/mani backend/tests` prints nothing.

- [ ] **Step 5: Commit** — "The set opens at its first stage, as conversation: no stage's line is ever said".

### Task 5: A next step worked out together before the set closes

**Files:**
- Modify: `backend/mani/chat/techniques.py` (`NEXT_STEP`), `backend/mani/chat/decide.py` (`_moved`),
  `backend/mani/chat/facts.py` (`_running_line`)
- Test: `backend/tests/unit/test_decide.py`, `test_facts.py`, `backend/tests/integration/test_turn.py`

**Interfaces:**
- Produces: `techniques.NEXT_STEP = "next_step"`, a phase after `FEELINGS`, not among `stages_of`;
  `decide.NEXT_STEP_MESSAGES = 4`: after this many of their messages in `next_step`, code closes the set even if the
  reply never set `finish` (a guarantee resting only on a field the model declares is not made). The phase's
  `at_message_count` is set when it opens and the count is taken from it.
- Integration tests to update: `test_after_e_the_feelings_check_then_the_closing_buttons` (closing buttons now come
  after `next_step` finishes), `test_a_finish_after_danger_sends_the_end_check_then_the_close`,
  `test_editing_after_a_finishing_turn_restores_the_framework_state`.

- [ ] **Step 1: Write the failing tests**

- `test_an_answer_to_the_feelings_check_opens_the_next_step_and_finishes_the_set`: running at `FEELINGS`, any reply →
  `technique.phase == NEXT_STEP`, `finished` holds the framework, `prompts == []`, not retired.
- `test_the_next_step_stays_open_until_the_reply_finishes_it`: at `NEXT_STEP`, `action="none"` → no change, no
  buttons; a reported stage moves nothing.
- `test_finish_in_the_next_step_retires_the_set_with_the_closing_buttons`: at `NEXT_STEP`, `action` `finish` or `stop`
  → `retire_technique`, `prompts == closing_buttons()`, nothing declined.
- `test_a_guarded_turn_leaves_the_next_step_open` (Review Focus 1).
- `test_the_next_step_closes_by_itself_after_their_fourth_message_there` (Review Focus 6): at `NEXT_STEP` opened at
  message count `n`, a reply with `action="none"` at their fourth message after it retires the set with the closing
  buttons.
- `test_the_next_step_line_asks_for_one_concrete_step_and_finish_when_agreed` (facts, at `NEXT_STEP`): contains
  "work out one concrete next step with them" and "set action to finish".
- `test_the_feelings_answer_turns_toward_a_next_step` (facts, at `FEELINGS`): contains "begin working out one
  concrete next step with them" and not "code closes the set".
- Integration `test_editing_the_reply_that_opened_the_next_step_restores_the_feelings_check` (Review Focus 2): the
  feelings answer is typed, since a tapped message cannot be edited (`rewind.py`).
- Replace `test_any_answer_to_the_feelings_check_closes_the_set_with_the_closing_buttons`.

- [ ] **Step 2: Run them**

Run: `pytest tests/unit/test_decide.py tests/unit/test_facts.py tests/integration/test_turn.py -k "next_step or feelings" -q`
Expected: FAIL.

- [ ] **Step 3: Implement**

`_moved`, before any stage move: at `FEELINGS` → phase `NEXT_STEP` with `at_message_count` now, `finished += [id]`,
no prompts; at `NEXT_STEP` → `finish` or `stop`, or their `NEXT_STEP_MESSAGES`th message since it opened, retires
with `closing_buttons()`; anything else returns `base`. Facts at `FEELINGS` (not held):
"{name}'s last stage is done and they answered how they feel now. Answer that warmly in a sentence or two (in
Directive, one), carrying their new way of seeing it forward, then begin working out one concrete next step with them
in their situation. Don't close the conversation." At `NEXT_STEP` (not held): "The set is done. You are back in the
conversation: connect what they found to their situation and work out one concrete next step with them (it may be
words they could use with someone), over as many replies as it takes. When the step is agreed, or they don't want
one, or they move on to something else, set action to finish: code then shows the closing buttons." Held at
`NEXT_STEP`: "This reply is about their safety: say nothing about the set or a next step."

- [ ] **Step 4: Run the suite** — `pytest -q`, all pass.

- [ ] **Step 5: Commit** — "After the set, a next step worked out together before the closing buttons".

### Task 6: The words-handed-back check runs inside the set

Inside the set only the copied-run rule applies (six or more of their words in a row): the "So…" and "it's not X, it's
Y" rules would flag the paraphrases muhammad's targets use ("So you're treating your current position as evidence of
your future potential") and the contrast that D and E work with, each a second paid call.

**Files:**
- Modify: `backend/mani/chat/echo.py` (`handed_back`), `backend/mani/chat/turn.py` (`echo_against`),
  `backend/mani/chat/runner.py` (`_in_its_own_words`)
- Test: `backend/tests/unit/test_echo.py`, `backend/tests/integration/test_turn.py` (delete
  `test_a_reply_inside_a_set_is_never_rewritten`)

**Interfaces:**
- Produces: `echo.handed_back(text: str, theirs: list[str], *, framed: bool = True) -> str | None`; `framed=False`
  checks only the copied run.

- [ ] **Step 1: Write the failing tests**

- `test_inside_a_set_a_paraphrase_starting_with_so_is_not_handed_back` (unit): `handed_back("So you're treating
  your current position as evidence of your future potential.", ["i'm treating my position as evidence"],
  framed=False) is None`, while `framed=True` flags it.
- `test_a_set_reply_that_hands_their_words_back_is_asked_for_once_more`: running set; the first scripted reply copies
  six of their words, the second does not; the second is sent and the model was asked twice.
- `test_the_reply_that_starts_the_set_is_checked_too`: the same on a Give me a tool tap.
- `test_a_failed_rewrite_inside_the_set_sends_the_first_draft` (Review Focus 5).
- Not sure, Show me how, the feelings answer and the closing taps stay unchecked: one test on Show me how.

- [ ] **Step 2: Run them** — Expected: FAIL.

- [ ] **Step 3: Implement**

`echo_against` is `None` only when `holding` or a tap other than a start; `_in_its_own_words` drops the
`reply.stage is not None` exemption and calls `handed_back(..., framed=reply.stage is None)` (a lead-in,
`action == "offer"`, stays exempt). Its docstring says what it checks now.

- [ ] **Step 4: Run the suite** — all pass.

- [ ] **Step 5: Commit** — "Their words are never handed back inside the set either".

### Task 7: `mani.md`, example-led

**Files:**
- Modify: `backend/content/prompts/mani.md`
- Create: `backend/tests/unit/test_prompts.py`, `backend/tests/fixtures/safety_section.md` (06ae5aa's `# Safety`
  section, word for word: `git show 06ae5aa:backend/content/prompts/mani.md`)

**Interfaces:**
- Consumes: the reply fields of Task 3; the facts' wording of Tasks 4 and 5.

- [ ] **Step 1: Write the failing tests**

```python
def test_the_safety_section_is_kept_word_for_word():
    assert section(MANI, "# Safety") == (FIXTURES / "safety_section.md").read_text().strip()

def test_the_prompt_never_names_a_stage_line():
    for text in ("A is for", "Step 1 is", "E is for Effective", "say its line"):
        assert text not in MANI

def test_the_prompt_describes_the_reading_of_the_moment():
    for field in ("situation", "core", "core_confirmed", "wants"):
        assert f"`{field}`" in MANI

def test_the_prompt_allows_suggested_words_and_drops_the_never_cross_rule():
    assert "Never write words for them to send" not in MANI
    assert "suggest words they could use with someone, as an option they can change" in MANI
```

`MANI` is `scripts.seed.parse_prompt(PROMPTS_DIR / "mani.md")["content"]`; `section(text, heading)` (a helper in the
test file) is the text from `heading` to the next line starting with `# `; `FIXTURES = Path(__file__).parent.parent /
"fixtures"`. Between Tasks 3 and 7, `mani.md` describes fields and stage lines the code no longer has; that is
harmless because no model is called until Task 9.

- [ ] **Step 2: Run them** — Expected: FAIL against `06ae5aa`'s `mani.md`.

- [ ] **Step 3: Write `mani.md`**

Start from the trial prompt (`docs/reviews/2026-11-23-example-led-trial/mani-prompt.md`), keep `06ae5aa`'s
frontmatter (id, model, routing), and make the design's §2 changes: listening never handing back; the set as a
conversation (one stage per reply, covered stages said in its words and checked, feelings and practical help inside
the set, a stage can wait); after the set, a next step worked out together; reply shapes vary (examples include
replies that ask nothing); either/or only when an open question is hard; suggested words as an option; `06ae5aa`'s
safety section; lines never cross minus the two rules; the fields section describes Task 3's route. Examples: from
muhammad's targets with no labels, one set from offer to next step written as conversation, the four off-path
moments; none of `docs/reviews/2026-11-23-example-led-trial/people.md`'s seven situations.

- [ ] **Step 4: Run the suite and seed** — `pytest -q` all pass; `python scripts/seed.py` seeds `mani`.

- [ ] **Step 5: Commit** — "mani.md: the set as a conversation, taught by examples".

### Task 8: Records (muhammad approves the text first)

**Files:** `backend/PORT-STATUS.md` (Decisions in force), `docs/client/requirements.md` (Conflicts)

- [ ] **Step 1:** Draft, for each decision the spec's Records section names, its new text in the file's form (bold
  decision; "Because … (2026-11-23)."; pointers to the test that holds it), plus: the new decision "The set is a
  conversation…"; the rejected-readings decision (a disagreed point is now kept apart and handed back outside a set);
  the closing buttons coming after the next step rather than right after the feelings answer (a change to the
  client's sequence); the "One model call per turn" decision's pointers; every test pointer in `PORT-STATUS.md` that
  names a test this plan renamed or deleted (grep the file for each). And the requirements conflict line. Show muhammad
  the exact text and wait.
- [ ] **Step 2:** Write what he approved, word for word. Commit — "Records: the set as a conversation".

### Task 9: Browser round (after muhammad approves its cost)

- [ ] **Step 1: Before any paid call, muhammad approves three things.** (a) The prompt's examples and its set section
  (he reads them; DeepSeek copies examples). (b) The pass bar, written here before running: **the seven people
  average at least 7.5 with none below 6, and the held-out people within half a point of them; an average under 7.3
  means the model is the limit and option C goes to him and the client.** (c) The cost: about $0.30 (sets are longer
  and rewrites add calls; the trial spent $0.115 on 92 calls), with his limit. Record the key's usage before.
- [ ] **Step 2: Rewrite the trial's briefs for this round** in `docs/reviews/2026-11-2X-framework-as-chat-round/`: the
  player brief points at the main checkout's chat-tester (port 8501, backend 8000 at this branch, restarted), not the
  trial's; the people file adds **three held-out people no one has seen** (a new manager who doubts they deserve the
  role, Directive; dread before presenting at an all-hands, Reflective; guilt about taking sick leave, Supportive),
  written like the seven; the review brief is the trial's.
- [ ] **Step 3:** Smoke test: one message through chat-tester; check the backend log for errors.
- [ ] **Step 4: Check the reviewer at both ends**, blind and in one batch: muhammad's Pibi chat (his 3.6; within a
  point), and two trial transcripts re-scored as anchors (`claude-3.md`, scored 8.3, and `deepseek-4.md`, 5.4; each
  within a point). If muhammad is willing, he scores one trial transcript near the top for a high-end check.
- [ ] **Step 5:** Run the ten people in the browser; review each blind. Count per conversation: stage labels said,
  stages filled in at the start, rewrites (of set replies), disagreed points handed back, next steps that closed by
  themselves at the fourth message.
- [ ] **Step 6:** Write `docs/reviews/2026-11-2X-framework-as-chat-round.md`: scores per conversation and category
  against the trial (DeepSeek 6.8, Claude 7.6) and against the pass bar, the held-out people apart, spend and calls,
  the counts above, failures. If set rewrites exceed a quarter of set replies, say so as a cost finding. Commit; report
  to muhammad before any further change.
