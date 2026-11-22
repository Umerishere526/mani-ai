# Stage 2: Plan, Then Write Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Each chat turn becomes two model calls: a planner that decides what the moment needs from a code-kept record,
and a writer that turns that decision into MANI's words; code's guarantees run between them.

**Architecture:** The turn stays read, think, write (`runner.run`). The read pass gathers everything the think phase
needs and stops at the planner call. The think phase calls the planner, runs a pure `settle()` (safety judgment, the
set's decision, the evidence and offer and challenge guarantees, the record after the turn), builds the writer's brief,
and calls the writer with a reserved retry. The write pass takes the thread's lock, checks the thread is still at the
version the read pass saw (messages, record, safety, the set's state), re-runs the same pure `settle()`, and stores the
reply only when that result equals the one the writer's brief was built from; otherwise the turn is refused as a
conflict and nothing is stored. `route`, `notes`, the reply schema and the words-handed-back rewrite are removed.

**Tech Stack:** Python 3.14, FastAPI, Pydantic 2, asyncpg, LangChain via OpenRouter, pytest.

**Spec:** `docs/superpowers/specs/2026-11-22-stage-2-plan-then-write-design.md`

## Global Constraints

- Branch `feat/plan-then-write` (muhammad, 2026-11-22: keep building on it). Commit only your own paths with
  `git commit -m "…" -- <paths>`; end each message with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Run Python from `backend/` with `.venv`. Every new code file starts with two `# ABOUTME: ` lines.
- `pytest.ini` has `filterwarnings = error`; output pristine. Integration tests need local Supabase; a run that skipped
  them is not a pass (11 JWKS auth skips predate this work).
- Never run `evals/`, never make a paid model call without muhammad's yes. `evals/` is left as it is (not run); its
  references to the removed reply schema and `mani.md` are listed in the final summary.
- Models: planner `deepseek/deepseek-v4.1-flash-1017`, `reasoning_effort: high`, `temperature: 0.3`; writer the same
  model, `reasoning_effort: none`. Both route only to zero-data-retention hosts; the planner keeps today's list of hosts
  that run its reasoning.
- Budgets (settings, next to `chat_budget_seconds = 65`): `turn_reserve_seconds = 5` (the write pass, its checks and
  the response), `planner_budget_seconds = 36`, `writer_attempt_seconds = 12`, `writer_silence_seconds = 6`. The models
  share what the reserve leaves (60 s). After the planner, with `left = 65 - 5 - planner time`: the writer runs twice
  only when `left >= 24`, once when `12 <= left < 24`, not at all under 12 s. Worst case: 36 + 12 + 12 + 5 = 65 s.
- Concurrency: a reply is stored only when the thread's messages are at the version the read pass saw, the write
  pass's `Turnstate` (every input `settle()` and the brief read) has the same fingerprint as the read pass's, and the
  write pass's `settle()` equals the think phase's. Otherwise the turn is refused and nothing is stored, and the
  person's message is not kept: with today's conflict error, or with `crisis.CRISIS_REPLY` as the error's message when
  the plan or either `settle()` judged danger.
- Every record entry from the person cites `said` entries; a `said` entry names its message (their message number, from
  1, over the whole thread) and is kept only when its text is found in that one message.
- New wording is not new evidence: a `said` entry that `restates` another counts as the same evidence.
- A technical failure never sends a less safe reply than the plan called for.
- Safety wording moves word for word from `mani.md`'s "Safety" section into the writer's prompt; the planner keeps the
  judging rules (`level`, `about`, `help_in_place`, …) word for word.
- The two prompts together are no longer than `mani.md` is today (3,485 words): cut, don't add.
- Prompt text the person reads is unchanged in style: MANI's voice comes from the round-1 prompt (`118a03d`).

## Review Focus

- **A thread stored before stage 2** (has `route`, `notes`, `rejected`, safety keys, no `said`): the next turn runs,
  keeps its rejected readings and safety state, and ignores `route` and `notes`. Test in Task 7.
- **The planner cites a `said` id it is adding this turn, and that entry fails validation:** the citation is dropped and
  whatever stood only on it (an offer, a challenge, a stage) is refused. Test in Task 4.
- **An edit of the last message after a two-call turn:** the record returns to before that turn and both calls run again.
  Test in Task 7.
- **The writer returns empty text:** treated as a writer failure (retry, then the fixed reply that fits the plan's
  safety). Test in Task 6.
- **A pausing turn whose writer would fail:** no writer runs; the pause reply goes out and the pause is written. Test in
  Task 7.

---

### Task 1: The plan and the writing schemas

**Files:**
- Create: `backend/mani/chat/plan.py`
- Test: `backend/tests/unit/test_plan.py` (`reply.py`, `test_reply.py` and `tests/routes.py` stay until Task 8 removes
  their last importers)

**Interfaces:**
- Produces, in `mani/chat/plan.py` (every field the model fills has a `description`):
  - `Safety`: moved unchanged from `reply.py`.
  - `Said(message: int, text: str, restates: int | None)`.
  - `Pushback(about: str, kind: Literal["misread", "disagreed_with_point", "already_said"], instead: str | None,
    said: list[int])`: `said` cites the entries holding their words of pushback (usually one this turn adds).
  - `Confirmed(reading: str, said: int)`; `Summary(summary: str, said: list[int])`.
  - `Guesses(feeling: str | None, underneath: str | None, keeps_going: str | None, needs: str | None)`.
  - `Reasoning(verdict: Literal["none", "holds", "partly", "doesnt_hold"], both_truths: str | None)`.
  - `ChallengeMove(move: Literal["none", "raise", "reword", "hold", "drop"], point: str | None, grounded_in: list[int])`.
  - `StageAnswer(stage: str, said: list[int])`.
  - `SetMove(action: Literal["none", "offer", "finish", "stop", "library"], framework: str | None,
    stages_answered: list[StageAnswer], stage: str | None)`.
  - `OfferCheck(heard: str, belief: Summary)`. There is one goal, `Plan.goal`: the offer check reads the goal from the
    record after this turn, so the record and the check cannot disagree.
  - `Step = Literal["listen", "support", "stay", "explore", "angle", "challenge", "insight", "suggestion", "relate",
    "safety", "offer", "stage", "close"]`.
  - `Plan`, fields in this order: `safety: Safety`, `pushback: list[Pushback]`, `said: list[Said]`,
    `confirmed: list[Confirmed]`, `goal: Summary | None`, `guesses: Guesses`, `open_threads: list[str]`,
    `landed: Literal["opened", "nowhere"] | None`, `latest_reasoning: Reasoning`, `challenge: ChallengeMove`,
    `step: Step`, `adds: str | None`, `question: str | None`, `set: SetMove`, `offer_check: OfferCheck | None`,
    `title: str | None`.
  - `Writing(text: str)`.

- [ ] **Step 1: Write `test_plan.py`**

```python
def test_the_plan_is_accepted_as_a_strict_json_schema():
    assert list(to_strict_json_schema(Plan)["properties"]) == [
        "safety", "pushback", "said", "confirmed", "goal", "guesses", "open_threads", "landed", "latest_reasoning",
        "challenge", "step", "adds", "question", "set", "offer_check", "title"]

def test_stay_and_safety_are_steps():
    steps = set(to_strict_json_schema(Plan)["properties"]["step"]["enum"])
    assert {"stay", "safety", "stage", "relate"} <= steps

def test_pushback_has_three_kinds_and_cites_their_words():
    pushback = to_strict_json_schema(Plan)["$defs"]["Pushback"]
    assert set(pushback["properties"]["kind"]["enum"]) == {"misread", "disagreed_with_point", "already_said"}
    assert "said" in pushback["required"]

def test_a_said_entry_names_its_message():
    assert set(to_strict_json_schema(Plan)["$defs"]["Said"]["required"]) >= {"message", "text", "restates"}

def test_the_writer_returns_only_text():
    assert list(to_strict_json_schema(Writing)["properties"]) == ["text"]
```

- [ ] **Step 2: Run** `pytest tests/unit/test_plan.py -q`. Expected: FAIL (no module `mani.chat.plan`).
- [ ] **Step 3: Implement `plan.py`.** Field descriptions say what the spec's "The planner" section says for each field,
  in a line each.
- [ ] **Step 4: Run** `pytest tests/unit/test_plan.py -q`. Expected: PASS.
- [ ] **Step 5: Commit** `backend/mani/chat/plan.py backend/tests/unit/test_plan.py`.

---

### Task 2: Evidence found in one message

**Files:**
- Create: `backend/mani/chat/evidence.py` (from `link.py`; delete `link.py` and `tests/unit/test_link.py` in Task 8)
- Test: `backend/tests/unit/test_evidence.py`

**Interfaces:**
- Produces: `found_in(text: str, message: str) -> bool`: `link.said_before`'s rule (content words of 4+ letters not in
  the common-word list; at least half, rounded up, present) against one message.
- Produces: `kept(entries: list[Said], theirs: list[str], first_id: int) -> tuple[list[dict], dict[int, int]]`: the entries
  whose `message` is a valid number (1..len(theirs)) and whose text is `found_in` that message, as
  `{"id", "message", "text", "restates"}` dicts with ids from `first_id` in order; and a map from the id the planner was
  told to expect (`first_id + position`) to the id kept, so citations to a dropped entry can be dropped.

- [ ] **Step 1: Write the tests**

```python
def test_text_is_found_only_in_the_message_it_names():
    theirs = ["my boss never says good job", "I stay late most days"]
    assert found_in("staying late most days", theirs[1]) and not found_in("staying late most days", theirs[0])

def test_an_entry_naming_the_wrong_message_is_not_kept():
    entries = [Said(message=1, text="stay late most days", restates=None)]
    assert kept(entries, ["my boss never says good job", "I stay late most days"], first_id=0)[0] == []

def test_kept_entries_get_ids_in_order_and_dropped_ones_leave_no_id():
    entries = [Said(message=2, text="made up", restates=None), Said(message=2, text="stay late most days", restates=None)]
    kept_entries, ids = kept(entries, ["hi", "I stay late most days"], first_id=4)
    assert [e["id"] for e in kept_entries] == [4] and ids == {5: 4}
```

- [ ] **Step 2: Run** `pytest tests/unit/test_evidence.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement `evidence.py`.**
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit.**

---

### Task 3: The record code keeps

**Files:**
- Modify: `backend/mani/chat/record.py`
- Test: `backend/tests/unit/test_record.py`

**Interfaces:**
- Consumes: `plan.Plan`, `evidence.kept`.
- Produces keys: `SAID, CONFIRMED, REJECTED, GUESSES, CHALLENGES, STAGES, STEPS, GOAL, OPEN_THREADS, RELATED` beside
  `DECLINED, FINISHED` and the safety keys. `ROUTE` and `NOTES` are removed.
- Produces readers: `said(record) -> list[dict]`, `confirmed`, `rejected`, `guesses(record) -> dict`, `challenges`,
  `stages(record) -> dict[str, list[int]]`, `steps`, `goal(record) -> dict | None`, `open_threads`,
  `related(record) -> bool`, `declined`, `finished` (kept), and `same_evidence(record, said_id: int) -> int`: the id at
  the root of a `restates` chain.
- Produces `with_turn(record: dict, plan: Plan, theirs: list[str], *, declined: list[str], finished: list[str],
  step: str, adds: str | None, question: str | None, challenge: dict | None) -> dict` where `step`, `adds`, `question`
  and `challenge` are what `settle` let through (Task 4). It:
  - keeps new `said` entries via `evidence.kept` (ids continue from `len(said)`), remapping every citation in the plan;
  - appends `confirmed` whose cited entry is kept;
  - acts on a `pushback` only when it cites at least one kept entry: `misread` appends to `rejected` (existing
    dedupe); `disagreed_with_point` and `already_said` as below. A pushback with no kept citation changes nothing;
  - replaces `guesses` and `open_threads`; replaces `goal` when it cites a kept entry;
  - records `stages` from `set.stages_answered` whose cited entries are all kept;
  - marks the last step's `question` answered (`"answered": true`) for each `already_said` pushback;
  - sets the last step's `landed` from `plan.landed`; when the last step was a challenge and `landed` is `nowhere`, adds 1
    to that challenge's `nowhere`; at 2 its status becomes `dropped`;
  - for `disagreed_with_point`, sets the open challenge's status to `held`;
  - appends `challenge` (new) or updates it (`used` grows by the root ids it stood on);
  - appends `{step, question, adds, landed: null}` to `steps`; sets `related` once when `step == "relate"`.

- [ ] **Step 1: Write the tests** (replace the stage 1 route and notes tests; keep the rejected-reading tests)

```python
def test_said_is_kept_only_when_found_in_its_message():
    after = turn_with(said=[Said(message=1, text="never says good job", restates=None),
                            Said(message=1, text="invented detail here", restates=None)], theirs=["she never says good job"])
    assert [s["text"] for s in record.said(after)] == ["never says good job"]

def test_a_restatement_points_to_the_same_evidence():
    before = {"said": [{"id": 0, "message": 1, "text": "boss doesn't trust me", "restates": None}]}
    after = turn_with(before, said=[Said(message=2, text="doesn't believe I can do the job", restates=0)],
                      theirs=["my boss doesn't trust me", "maybe she doesn't believe I can do the job"])
    assert record.same_evidence(after, 1) == 0

def test_a_stage_is_answered_only_when_every_cited_entry_is_kept():
    ...  # stages_answered=[StageAnswer(stage="belief", said=[0, 1])] with entry 1 failing validation -> no "belief"

def test_two_nowheres_drop_a_challenge():
    ...  # challenge with nowhere=1, last step "challenge", plan.landed="nowhere" -> status "dropped"

def test_already_said_marks_the_last_question_answered():
    ...

def test_a_misread_is_kept_only_when_it_cites_their_words():
    kept_one = turn_with(said=[Said(message=1, text="not angry, I'm hurt", restates=None)],
                         pushback=[Pushback(about="angry at her", kind="misread", instead="hurt", said=[0])],
                         theirs=["no, I'm not angry, I'm hurt"])
    uncited = turn_with(pushback=[Pushback(about="angry at her", kind="misread", instead="hurt", said=[])],
                        theirs=["no, I'm not angry, I'm hurt"])
    assert record.rejected(kept_one) == [{"reading": "angry at her", "instead": "hurt"}]
    assert record.rejected(uncited) == []

def test_an_old_thread_keeps_its_rejected_readings_and_safety_keys():
    old = {"route": {"goal": "x"}, "notes": "n", "rejected": [{"reading": "angry", "instead": "hurt"}],
           "danger_reached": True}
    after = turn_with(old, theirs=["hello"])
    assert record.rejected(after) == old["rejected"] and after["danger_reached"] is True
    assert "route" not in after and "notes" not in after
```

`turn_with(before=None, *, theirs, **plan_fields)` is a test helper building a `Plan` with defaults and calling
`with_turn` with `step="listen"`, no adds, no question, no challenge.

- [ ] **Step 2: Run** `pytest tests/unit/test_record.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement.** `route` and `notes` are dropped from the record by `with_turn` (an old thread's keys are not
  carried).
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit.**

---

### Task 4: `settle`: the guarantees between the calls

**Files:**
- Create: `backend/mani/chat/settle.py`
- Modify: `backend/mani/chat/decide.py` (takes `SetMove` instead of `TurnReply`; stage skipping; finish on the last
  answered stage; an offer needs `offer_ok`)
- Test: `backend/tests/unit/test_settle.py`, `backend/tests/unit/test_decide.py`

**Interfaces:**
- Consumes: `plan.Plan`, `record.with_turn`, `judged.judge`, `decide.decide`, `evidence.kept`.
- Produces `@dataclass(frozen=True) class Turnstate`: every input `settle()` and the brief read, and nothing else,
  built by one function `turnstate(ctx, history, content, theirs, config, settings) -> Turnstate` that both the read
  and the write pass call. `Turnstate.fingerprint() -> str` is a stable hash of all its fields. Its fields and where
  each comes from (all re-read under the lock in the write pass, so the fingerprint covers each):

  | Field | Source | Can change during the model calls? |
  |---|---|---|
  | `record` | `threads.understanding` | yes: another turn, an edit |
  | `theirs` | `messages.their_messages` (all their messages) | yes: another turn, an edit |
  | `running`, `open_offer` | the technique row | yes: another turn |
  | `tap` | their message and the history's buttons (`taps.find_tapped_prompt`, `taps.tap_event`) | yes, through the history |
  | `check`, `answering` | `pause.return_check(ctx)`, `pause.answering(ctx)`: the pause rows and the database clock | yes: a pause can run out while the models think |
  | `before`, `holding` | `threads.safety`, and `check` | yes: another turn |
  | `end_check_asked` | the record | yes |
  | `count_after`, `person_messages` | `message_count`, the history | yes: another turn |
  | `style` | the thread's style, the profile's | yes: a profile change |
  | `thread_id`, `pause_minutes` | the request, settings | no |

  The registry and prompts come from one `cache.load()` per request, handed to both passes (`runner.py:157`, `:228`),
  so they cannot differ between them.
- Produces `@dataclass(frozen=True) class Settled`: `judgment`, `guarded: bool`, `decision: decide.Decision`,
  `step: str`, `adds: str | None`, `question: str | None`, `challenge: dict | None` (the point and the one `said` entry
  it stands on, or None), `fixed_text: str | None` (pause reply or end check; no writer runs), `record_after: dict`.
- Produces `settle(plan: Plan, state: Turnstate, registry: Registry) -> Settled`, pure and deterministic, and
  `Settled.fingerprint() -> str`: a stable hash of every field the writer's brief or the stored turn depends on
  (judgment's state, about and pausing; the decision; step, adds, question, challenge, fixed_text; record_after).
- `decide.decide(move: SetMove, registry, *, …, offer_ok: bool, answered: set[str])`; `stage_of(framework, reported,
  current, answered: set[str] = frozenset())` moves to the reported stage when every stage between is answered, and
  never to a stage in `answered`; on the last stage, or when every stage is answered, `finish` closes.

Rules `settle` applies, in order:
1. Judgment and `guarded` exactly as `_apply` does today.
2. Evidence: `evidence.kept` over `plan.said`; citations to dropped ids are removed everywhere in the plan.
3. Offer: `offer_ok` only when the goal (the record's after this turn, from `Plan.goal`) and `offer_check.belief` each
   cite at least one kept entry (from any messages). A re-offer that keeps the open lead-in (`decide._kept_open`) needs no check.
4. Challenge: `raise`/`reword`/`hold` with no kept citation becomes `none`. A held point raised again must stand on a
   root id (`same_evidence`) its `used` list does not hold; otherwise `none`. A `dropped` point is never raised again.
5. Stages: `answered` = recorded stages plus this turn's `stages_answered` whose citations are all kept.
6. When code changed the step (offer refused, challenge made `none`, stage moved by `stage_of`), `adds` and
   `question` become None and the step becomes `explore` (offer, challenge) or `stage` (moved stage).
7. `fixed_text` = pause reply when pausing, `crisis.END_CHECK` when the decision asks it, else None.
8. `record_after` = `record.with_turn(...)` with what was let through.

- [ ] **Step 1: Write `test_settle.py`**, one test per rule:

```python
def test_an_offer_without_cited_goal_and_belief_is_refused_and_the_writer_gets_explore():
    settled = settle(plan(step="offer", set=SetMove(action="offer", framework="abcde", stages_answered=[], stage=None),
                          offer_check=None, adds="the set could help", question="want to try?"), state(), REGISTRY)
    assert settled.decision.refused == "offer" and settled.step == "explore"
    assert settled.adds is None and settled.question is None

def test_an_offer_may_stand_on_evidence_from_several_messages(): ...
def test_a_challenge_with_no_kept_evidence_becomes_none(): ...
def test_a_held_point_raised_again_on_a_restatement_becomes_none(): ...
def test_a_held_point_raised_again_on_new_evidence_stands(): ...
def test_a_dropped_point_is_never_raised_again(): ...
def test_an_answered_stage_is_skipped(): ...
def test_e_answered_with_d_closes_the_set_in_one_turn(): ...
def test_a_pausing_turn_has_fixed_text_and_no_writer(): ...
def test_a_guarded_turn_changes_no_set_state(): ...
def test_settle_is_deterministic(): assert settle(p, s, R) == settle(p, s, R)
```

  Update `test_decide.py` to pass `SetMove` and `offer_ok=True`; add `test_an_offer_is_refused_without_offer_ok` and
  `test_stage_of_skips_answered_stages`.
- [ ] **Step 2: Run** `pytest tests/unit/test_settle.py tests/unit/test_decide.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement** `settle.py` and the `decide.py` changes.
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit.**

---

### Task 5: What each call reads: the planner's facts and the writer's brief

**Files:**
- Modify: `backend/mani/chat/facts.py` (planner facts; `route_line` and the notes line removed; the framework guide
  sends `listen_for`)
- Create: `backend/mani/chat/brief.py`
- Test: `backend/tests/unit/test_facts.py`, `backend/tests/unit/test_brief.py`

**Interfaces:**
- Produces `facts.facts(...)` with the same parameters as today minus nothing, reading the record instead of
  `route`/`notes`. It adds, before the rejected line: kept `said` entries as `#id (their message N): "text"` with
  restatements marked; `confirmed`; `goal`; MANI's guesses labelled "your guesses last turn, not confirmed"; challenges
  with status, used evidence and `nowhere`; answered stages; the last six steps (step, question, adds, landed, answered);
  open threads; whether MANI has related; and "New said entries you add this turn get ids from {N} on." The rejected
  line stays last.
- Produces `facts.planner_conversation(history: list[Message], content: str, theirs_before_window: int) -> list[dict]`:
  `turn.conversation` with each of their messages prefixed `[their message N] `, N counted over the whole thread.
- Produces `facts.planner_system(config, ctx, *, summary_due) -> str` (the planner prompt, the guide, the person,
  the summary) and `facts.writer_system(config, ctx) -> str` (the writer prompt and the person).
- Produces `brief.brief(settled: Settled, plan: Plan, *, style: str, registry, running, tap, record_after) -> str`, a
  "Brief for this reply (never mention it):" block with: style; the step and what it asks (`stay`: no task, no new
  angle, a question only if it opens room); `adds`; the question or "no question"; for a challenge the point, the one
  `said` text it stands on and "grant what is fair first, then ask"; `both_truths` when `partly`/`doesnt_hold`; the set's
  stage line (code's text) and, on the turn that starts a set, the answered stages with their `said` texts; for an offer
  the lead-in's parts; for button turns the event's writing instruction (today's `taps` facts); the readings they
  rejected, as "never say or imply"; for the `safety` step and held turns, the safety direction.
- The brief never contains `said` texts except in the three named places (a challenge's ground, a starting set's
  answered stages, Show me how), nor `guesses`, other challenges, the step history or `open_threads`.

- [ ] **Step 1: Write the tests**

```python
def test_the_brief_never_hands_the_writer_their_words_or_mani_guesses():
    text = brief(settled(step="insight", adds="the bar is his dad's, not his"), plan(guesses=Guesses(
        feeling="shame", underneath="turning into his dad", keeps_going=None, needs=None)), record_after={
        "said": [{"id": 0, "message": 1, "text": "I snapped at my son", "restates": None}]}, ...)
    assert "I snapped at my son" not in text and "turning into his dad" not in text and "shame" not in text
    assert "the bar is his dad's, not his" in text

def test_the_brief_tells_the_writer_never_to_say_a_rejected_reading(): ...
def test_a_challenge_brief_carries_its_one_piece_of_evidence(): ...
def test_a_stay_brief_asks_for_no_task_and_no_new_angle(): ...
def test_a_safety_step_brief_carries_the_safety_direction(): ...
def test_the_planner_sees_said_entries_with_their_message_numbers(): ...
def test_the_planner_sees_its_guesses_labelled_as_guesses(): ...
def test_the_planner_conversation_numbers_their_messages_over_the_whole_thread(): ...
def test_the_framework_guide_sends_listen_for(): ...
```

  Remove the route-line tests from `test_facts.py`; keep the rejected-line tests.
- [ ] **Step 2: Run** `pytest tests/unit/test_facts.py tests/unit/test_brief.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit.**

---

### Task 6: Two calls in the think phase, with the writer's reserved retry

**Files:**
- Modify: `backend/mani/config.py` (`turn_reserve_seconds = 5.0`, `planner_budget_seconds = 36.0`,
  `writer_attempt_seconds = 12.0`, `writer_silence_seconds = 6.0`)
- Modify: `backend/mani/llm/client.py` (`complete` gains `deadline_seconds: float | None` and
  `silence_seconds: float | None`, defaulting to today's settings)
- Modify: `backend/mani/chat/runner.py` (the think phase; `Model` returns a `Thought`; `_in_its_own_words` removed)
- Test: `backend/tests/unit/test_runner_think.py`

**Interfaces:**
- Produces in `runner.py`: `@dataclass(frozen=True) class Thought: plan: client.Call | None; text: str | None;
  fingerprint: str | None; turnstate: str | None; danger: bool; writer_calls: int`. `Model.__call__(messages, schema, *, then: Callable[[Plan], Next], **kwargs)`.
  The turn's pure `then` always returns `Next(fingerprint: str, danger: bool, writer: WriterAsk | None)`: the
  fingerprint of the `Settled` it computed, whether the plan or that `settle()` judged danger, and the writer's call,
  `WriterAsk(messages: list[dict], kwargs: dict)`, or None when `settle` gave `fixed_text`.
- `thread_version` stays `(message_count, newest message id)`. The write pass's other checks are in Task 7: the
  `Turnstate` fingerprint, then the `Settled` fingerprint.
- `Thought` also carries `turnstate: str | None` (the read pass's `Turnstate` fingerprint) and `danger: bool` (the plan or
  the think phase's `settle()` judged danger).
- Produces `async think(request, *, settings) -> Thought`: model time is `chat_budget_seconds - turn_reserve_seconds`;
  calls the planner with `budget_seconds=min(planner_budget_seconds, model time)`. `request.turnstate` is the read pass's
  `Turnstate` fingerprint, carried on every `Thought`. The think phase ends in one of four ways, always with every field
  named:
  - planner failed: `Thought(plan=None, text=None, fingerprint=None, turnstate=request.turnstate, danger=False,
    writer_calls=0)`; the write pass sends today's fixed reply (`turn._unanswered`);
  With `next = request.then(plan)` once the planner answered:
  - fixed text, no writer (`next.writer` is None: a pause or the end check): `Thought(plan=call, text=None,
    fingerprint=next.fingerprint, turnstate=request.turnstate, danger=next.danger, writer_calls=0)`;
  - writer answered: `Thought(plan=call, text=<text>, fingerprint=next.fingerprint, turnstate=request.turnstate,
    danger=next.danger, writer_calls=1 or 2)`;
  - writer failed or no time for it: `Thought(plan=call, text=None, fingerprint=next.fingerprint,
    turnstate=request.turnstate, danger=next.danger, writer_calls=0, 1 or 2)`; the write pass sends the fixed reply
    that fits the plan's safety.
  `next.danger` is true when the plan's `safety.level` is `danger` or the think phase's `settle()` judgment is danger.
  For the writer:
  `left = model time − planner time`: `left >= 24` → up to two writer attempts; `12 <= left < 24` → one; `< 12` → none. Each attempt has `deadline_seconds=12`,
  `silence_seconds=6`. Empty text counts as a failed attempt. The second attempt sends the same messages (same plan).
- `run()` on the write pass hands the `Thought` to the steps.

- [ ] **Step 1: Write the tests** with a fake `client.complete` (a function that answers by schema and records each
  call's kwargs and timing):

```python
async def test_the_writer_retry_uses_the_same_plan_and_messages(): ...
async def test_a_writer_that_fails_twice_leaves_no_text_and_keeps_the_plan(): ...
async def test_an_empty_writer_text_is_a_failed_attempt(): ...
async def test_with_under_24_seconds_left_the_writer_gets_one_attempt(): ...
async def test_with_under_12_seconds_left_no_writer_runs(): ...
async def test_a_fixed_text_turn_calls_no_writer(): ...
async def test_a_planner_failure_calls_no_writer():
    # returns Thought(plan=None, text=None, fingerprint=None, turnstate=<the request's>, danger=False, writer_calls=0)
async def test_the_worst_case_fits_the_turn_budget_with_its_reserve():
    # planner takes 36 s: two writer attempts of 12 s, total model time 60 s, leaving the 5 s reserve
```

- [ ] **Step 2: Run** `pytest tests/unit/test_runner_think.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement.** Remove `_in_its_own_words` and the `echo_against` kwarg.
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit.**

---

### Task 7: The turn: plan, settle, brief, write

**Files:**
- Modify: `backend/mani/chat/turn.py` (`_turn` builds `Turnstate`, asks with `then`; `_apply` takes a `Thought`, runs
  `settle`; refuses the turn when the `Turnstate` fingerprint or `settled.fingerprint()` differs from the think
  phase's, raising `ServiceError(CONFLICT, retryable=True)` with `user_message=crisis.CRISIS_REPLY` when
  `thought.danger` or the write pass's judgment is danger, and today's conflict message otherwise; nothing is stored
  either way; on success stores `record_after`; writer failure gives the fixed reply that fits `settled.judgment`; the trace keeps
  `step`, `refused`, and in debug mode the plan)
- Modify: `backend/mani/db/messages.py`: `async their_messages(conn, thread_id, user_id) -> list[str]`, every message of
  theirs in order.
- Modify: `backend/tests/integration/fixtures.py`: `said(text, **plan_fields) -> Scripted` holding a `Plan` and a text;
  `ScriptedModel` answers `Plan` and `Writing` by schema from the same scripted turn; `calls` counts provider calls,
  `turns` counts plans; `sent` keeps every call's messages, `planner_sent` the planner's.
- Modify: `backend/tests/integration/test_turn.py`, `test_read_think_write.py`, `test_threads_api.py`: update call counts
  and facts reads (`facts_of` reads the planner's last facts).
- Test: `backend/tests/integration/test_turn.py`

**Interfaces:**
- Consumes: Tasks 1 to 6.

- [ ] **Step 1: Write the integration tests**

```python
async def test_a_turn_costs_a_planner_and_a_writer_call_and_sends_the_writer_text(alice, model): ...
async def test_the_writer_never_receives_the_record(alice, model):
    # a kept said entry's text and a guess are in the planner's facts, not in any writer message
async def test_a_writer_failure_sends_the_fixed_reply_that_fits_the_plans_safety(alice, model): ...
async def test_a_pausing_turn_pauses_without_a_writer_call(alice, model): ...
async def test_an_offer_without_its_check_is_refused_before_the_writer_runs(alice, model):
    # no lead-in buttons, no open offer, and the writer's brief says explore
async def test_a_stage_answered_earlier_is_never_asked(alice, model): ...
async def test_an_old_thread_keeps_its_rejected_readings_and_safety_state(alice, model): ...
async def test_an_edit_after_a_two_call_turn_restores_the_record(alice, model): ...
async def test_two_turns_at_once_on_one_thread_store_one_and_refuse_the_other(alice, model):
    # two different messages sent concurrently: one turn is stored with its record; the other is refused as a
    # conflict, stores nothing, and its writer text appears nowhere
async def test_a_record_change_during_the_model_calls_refuses_the_write(alice, model):
    # the thread's understanding is changed while the planner runs: the turn is refused, nothing stored
async def test_a_write_pass_settle_that_differs_refuses_the_turn(alice, model, monkeypatch):
    # settle is made to differ in the write pass with no danger: refused with the ordinary conflict message,
    # nothing stored, no pause written
async def test_a_pause_running_out_during_the_model_calls_refuses_the_write(alice, model, monkeypatch):
    # the return check differs between the read and the write pass: refused, nothing stored
async def test_a_conflict_on_a_turn_the_think_phase_judged_danger_answers_with_the_crisis_reply(alice, model):
    # the plan judges danger; another message lands during the model calls: the error's message is CRISIS_REPLY,
    # nothing stored, no pause written
async def test_a_conflict_where_the_write_pass_judges_danger_answers_with_the_crisis_reply(alice, model, monkeypatch):
    # the think phase judged none; the write pass's settle judges danger and differs: CRISIS_REPLY, nothing stored
```

  Remove the stage 1 tests that read `route`, `notes`, `link` or the echo rewrite; keep the rejected-reading tests,
  rewritten for `pushback`.
- [ ] **Step 2: Run** `pytest tests/integration -q`. Expected: the new tests FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** `pytest -q`. Expected: PASS, integration tests not skipped.
- [ ] **Step 5: Commit.**

---

### Task 8: The two prompts, and what goes away

**Files:**
- Create: `backend/content/prompts/planner.md` (id `10000000-0000-0000-0000-000000000020`, name `planner`) and
  `backend/content/prompts/writer.md` (id `10000000-0000-0000-0000-000000000021`, name `writer`)
- Delete: `backend/content/prompts/mani.md`, `backend/mani/chat/reply.py`, `backend/mani/chat/echo.py`,
  `backend/mani/chat/link.py`, `backend/tests/unit/test_echo.py`, `backend/tests/unit/test_link.py`,
  `backend/tests/unit/test_reply.py`, `backend/tests/routes.py`
- Modify: `backend/mani/prompts/cache.py` (`REQUIRED_PROMPTS = ("planner", "writer")`), `turn.py` (model settings per
  prompt), the unit tests that build a `mani` prompt (`test_composer.py`, `test_facts.py`)

**Content:**
- `planner.md`: who it serves and what it decides; "How you work" judgement lines from `mani.md` (understand before
  helping, validate the feeling and examine the reasoning, stay when it hurts, go deeper, let it build, change the angle,
  help when asked, relate, follow their road); the evidence rules (cite `said`, restatements, never your guess as
  evidence); pushback kinds; challenge moves and the two-`nowhere` rule; D done only with no unraised evidence of theirs
  and no open reservation; "The set of questions" (when to offer, the start, inside the set, after); safety judging
  rules word for word; the fields. Frontmatter: today's model, `reasoning_effort: high`, `temperature: 0.3`, today's
  routing.
- `writer.md`: "You are MANI" and the voice from `118a03d`; the three styles; plain warm words; the lines never crossed;
  safety wording word for word; how to follow a brief (one addition, the question or none, never retell, never a
  rejected reading); the five examples. Frontmatter: same model, `reasoning_effort: none`, `temperature: 0.3`,
  `routing: {zdr: true}`.
- Together no longer than 3,485 words.

- [ ] **Step 1: Write the test**

```python
def test_both_prompts_are_seeded_and_no_longer_than_the_one_they_replace():
    planner, writer = (parse_prompt(PROMPTS_DIR / f"{n}.md") for n in ("planner", "writer"))
    assert planner["model_parameters"]["reasoning_effort"] == "high"
    assert writer["model_parameters"]["reasoning_effort"] == "none"
    assert len(planner["content"].split()) + len(writer["content"].split()) <= 3485

def test_the_safety_wording_moves_word_for_word():
    # each bullet of today's "Safety" section that tells MANI what to say is in writer.md verbatim
```

- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Write both prompts; delete the files above; update the importers.**
- [ ] **Step 4: Run** `pytest -q` and `python scripts/seed.py` (local database). Expected: PASS; seed prints
  `planner` and `writer`.
- [ ] **Step 5: Commit.**

---

### Task 9: Review, then the browser round and the blind comparisons

- [ ] **Step 1:** Final whole-branch code review by a fresh reviewer (most capable model), per
  superpowers:executing-plans; fix Critical and Important findings test-first.
- [ ] **Step 2:** Ask muhammad before the browser round (about $0.40 of OpenRouter credit).
- [ ] **Step 3:** The review set's eight conversations, four at a time, played and reviewed by Claude reviewers with the
  stage 1 brief extended by the spec's counts and the four failures muhammad named (a rejected reading recreated; a
  guess treated as confirmed; a challenge repeated after its evidence was used; a challenge that went nowhere unnoticed).
- [ ] **Step 4:** Blind comparisons, both orders: stage 2 against round 4, stage 2 against stage 1.
- [ ] **Step 5:** Measure latency and cost from the traces and the key's usage.
- [ ] **Step 6:** Write `docs/reviews/<date>-stage-2-review.md`, commit with its files.

### Task 10: Records

- [ ] **Step 1:** Draft PORT-STATUS ("Decisions in force": two calls a turn, the record, the guarantees; "What the
  service does") and show muhammad the exact text before writing.
- [ ] **Step 2:** Journal note with what stage 2 showed.
- [ ] **Step 3:** Commit.
