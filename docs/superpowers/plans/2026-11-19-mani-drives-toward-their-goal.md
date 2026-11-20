# Mani drives toward their goal Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Every reply is planned from a route the model writes first (their goal, whether they are moving or stuck,
what was tried, the next step); the middle of `mani.md` is rebuilt around it; Show me how walks through their own
situation and Give me a tool starts the set.

**Architecture:** One model call per turn, unchanged. `TurnReply` gains `route`, declared before `text`; code stores it
in `threads.understanding` beside `notes`, hands it back in the next turn's facts, and never acts on it. The prompt's
listening and reply sections are rewritten around the route check; the guarantees they carried are kept as
guarantees. The lead-in's Show me how becomes a model turn guided by a fact; Give me a tool starts the set like Start.

**Tech Stack:** Python 3.14, FastAPI backend, Pydantic, pytest, OpenRouter (DeepSeek V4.1 Flash for the chat, Sonnet 5.5
for judging), the evals in `backend/evals/`.

**Spec:** `docs/superpowers/specs/2026-11-19-mani-drives-toward-their-goal-design.md` (approved by muhammad,
2026-11-19). Read it first; it is the authority where this plan is silent.

## Global Constraints

- Branch `feat/directive-moves-forward`. Never push, merge or open a PR. Run `git status -sb` before every commit.
- Other people's changes sit staged in the index (`mani-vault/Decisions/…`, two journal notes). Commit with an explicit
  pathspec only: `git commit -m "…" -- <paths>`, then `git show --stat HEAD` to confirm.
- Every commit message ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- `cd backend && source .venv/bin/activate` before any Python command. Unit tests: `pytest tests/unit -q`.
- One model call per turn. Code never decides when to move, offer or re-route.
- Every code file keeps its two `ABOUTME:` lines; update them when a file's job changes.
- No temporal words in names or comments; no comments about what changed.
- The prompt's examples are about other people's situations, never the client's chats.
- Kept guarantees (spec, Constraints): R123's build-up; Directive at most three or four short sentences; no echo;
  readings as possibilities; each point once; no causal claim they did not make; one question at most; Directive never
  a pick-from-several; no exercises of Mani's own.
- Suggestion guards in every style: never a list, plan, exercise or technique, words for them to send, or medical,
  legal or financial advice; never while a safety worry is open; never inside the set; a declined one never returns.
- Gate judge: `anthropic/claude-sonnet-5.5` at effort `medium`. Chat model: as `mani.md` frontmatter says.
- Applying migrations or reseeding hosted is muhammad's step. Local reseed: `python -m scripts.seed` (as the earlier
  plans did).

## Review Focus

1. A conversation stored before this change has no `route` in its record: the first turn after deploy must work and
   hand back no route line (Task 2 test `test_a_record_with_no_route_hands_back_no_route_line`).
2. Show me how tapped while a safety worry is open: no walk-through fact, no start buttons, the offer stays where it
   was (Task 3 test `test_a_held_turn_gets_no_walk_through`).
3. Show me how tapped on a lead-in that has lapsed: nothing starts and no walk-through is asked for (Task 3 test
   `test_show_me_how_on_a_lapsed_offer_asks_for_nothing`).
4. The walk-through reply comes back with `action` offer or a stage: the set must not start and no second offer opens
   (Task 3 test `test_a_walk_through_reply_that_offers_or_names_a_stage_starts_nothing`).
5. The route carries their words: it reaches the trace only in AI debug mode, like the notes (Task 2 test
   `test_the_route_reaches_the_trace_only_in_debug_mode`).

---

### Task 1: The eval measures what the design asks for

**Files:**
- Modify: `backend/evals/run_eval.py` (`CRITERIA`, `post`, `judge`, `structured`, `rule_checks`, the argument parser)
- Test: `backend/tests/unit/test_eval_checks.py`

**Interfaces:**
- Produces: `rule_checks(case, got)` accepts `checks["route_where"]` (`"moving"` or `"stuck"`), comparing
  `got["route"]["where"]`. CLI flags `--judge-model` (default `JUDGE_MODEL`) and `--judge-effort` (default `low`).
  `post` gives up after `POST_DEADLINE_SECONDS = 150` in all, raising `RuntimeError` like a failed call.

- [ ] **Step 1: Commit A, the criteria (their own commit, spec "The quality criteria first").** Replace three entries
  of `CRITERIA` with the spec's wording:
  - `ideas`: "Gives ideas to explore: a fair perspective, a distinction, something highlighted, permission, both
    feelings, a new angle, relating, or an example."
  - `question`: "One good question when it helps: open, or options each with a reason, not a thin either-or, not a
    fact-check. Staying with them without a question is right when they need support."
  - `voice`: "Warm, plain everyday words, no therapy talk, no lecture, no list or plan, a suggestion only as a
    possibility when they need practical help, no emojis."

  Run `pytest tests/unit/test_eval_checks.py -q` (Expected: PASS), then:
  ```bash
  git commit -m "Eval: quality criteria allow a suggestion when needed and no question when they need support" -- backend/evals/run_eval.py
  ```
- [ ] **Step 2: Write the failing tests** in `test_eval_checks.py`:
  ```python
  def test_route_where_passes_when_the_reply_judged_the_same():
      assert run_eval.rule_checks({"checks": {"route_where": "stuck"}}, {"text": "x", "route": {"where": "stuck"}}) == []

  def test_route_where_fails_when_the_reply_judged_otherwise_or_wrote_no_route():
      assert run_eval.rule_checks({"checks": {"route_where": "stuck"}}, {"text": "x", "route": {"where": "moving"}})
      assert run_eval.rule_checks({"checks": {"route_where": "stuck"}}, {"text": "x"})

  async def test_a_call_that_never_answers_ends_as_a_failed_call(monkeypatch):
      # A fake http whose post never returns; the deadline set to 0.05 s.
      monkeypatch.setattr(run_eval, "POST_DEADLINE_SECONDS", 0.05)
      with pytest.raises(RuntimeError):
          await run_eval.post(NeverAnswers(), FakeSettings(), {"model": "m"})
  ```
  `NeverAnswers.post` awaits `asyncio.Event().wait()`; `FakeSettings` has `openrouter_base_url` and
  `openrouter_api_key`.
- [ ] **Step 3: Run them.** `pytest tests/unit/test_eval_checks.py -q`. Expected: the three new tests FAIL.
- [ ] **Step 4: Implement.** The `route_where` check in `rule_checks`; `post`'s whole body under
  `asyncio.wait_for(…, POST_DEADLINE_SECONDS)`, a timeout re-raised as `RuntimeError(f"{body['model']}: no answer in
  {POST_DEADLINE_SECONDS} s")`; `judge(http, settings, case, got, *, model: str, effort: str)` and
  `structured(..., *, effort: str)` with the flags threaded from `main` through `run_variant`.
- [ ] **Step 5: Run.** `pytest tests/unit -q`. Expected: all PASS.
- [ ] **Step 6: Commit B.**
  ```bash
  git commit -m "Eval: a route check, the judge chosen per run, and an overall deadline on each call" -- backend/evals/run_eval.py backend/tests/unit/test_eval_checks.py
  ```

### Task 2: The route is written before the reply, stored, and handed back

**Files:**
- Modify: `backend/mani/chat/reply.py`, `backend/mani/chat/record.py`, `backend/mani/chat/facts.py`,
  `backend/mani/chat/turn.py` (`_updates`, the trace)
- Test: `backend/tests/unit/test_reply.py`, `test_record.py`, `test_facts.py`, and the turn's trace test file
  (find it with `grep -rln "notes" tests/ | xargs grep -l trace`)

**Interfaces:**
- Produces, in `mani/chat/reply.py`:
  - `class Tried(BaseModel)`: `angle: str`, `landed: Literal["opened", "nowhere"]`.
  - `class Route(BaseModel)`: `goal: str | None`, `where: Literal["moving", "stuck"]`, `why: str`,
    `tried: list[Tried]`, `next: Literal["support", "angle", "suggestion", "offer", "set"]`. Field descriptions say
    what each holds (spec table); `goal` is in their words or null while unclear.
  - `TurnReply.route: Route`, the **first** field, before `text`.
- Produces, in `mani/chat/record.py`: `ROUTE = "route"`; `route(record: dict) -> dict | None`;
  `with_outcomes(record, *, notes: str | None, route: dict | None, declined, finished)` (`route=None` keeps the stored
  one, as `notes=None` does).
- Produces, in `mani/chat/facts.py`: `route_line(route: dict) -> str`, appended right after the notes line in
  `facts()` when `rec.route(record)` is set. Shape:
  `Your route from your last turn: goal: <goal or "not clear yet">; where: <where> (<why>); tried: <angle> (<landed>), …; next: <next>.`

- [ ] **Step 1: Write the failing tests.**
  - `test_reply.py`: `test_the_route_comes_before_the_text` asserts
    `list(to_strict_json_schema(TurnReply)["properties"])[0] == "route"`; the existing strict-schema test keeps
    passing.
  - `test_record.py`: `test_the_route_is_stored_and_replaced_whole` (a second `with_outcomes` with a new route replaces
    it, `route=None` keeps it).
  - `test_facts.py`: `test_the_route_from_the_last_turn_is_handed_back` (the line contains the goal, `stuck`, each
    tried angle with its landing, and the next step) and `test_a_record_with_no_route_hands_back_no_route_line`.
  - The trace test file: `test_the_route_reaches_the_trace_only_in_debug_mode`.
  - The edit tests (`grep -rln snapshot_of tests/`): `test_an_edit_restores_the_route_from_before_the_turn` (the
    record snapshot taken before a turn brings back that turn's earlier `route`). This one may pass before Step 3,
    since `rewind.snapshot_of` already keeps all of `threads.understanding`; if so, it is a guard, and the ledger
    says so.
- [ ] **Step 2: Run them.** Expected: FAIL (`Route` not defined, `route` not a key).
- [ ] **Step 3: Implement** the interfaces above. `_updates` passes `route=reply.route.model_dump(mode="json")`. The
  trace adds `"route": reply.route.model_dump(mode="json") if settings.ai_debug_mode else None`. Every test helper
  that builds a `TurnReply` gains a `route` (one shared fake in the unit tests' helpers, not one per file).
- [ ] **Step 4: Run.** `pytest tests/unit -q`. Expected: all PASS.
- [ ] **Step 5: Commit.**
  ```bash
  git commit -m "The reply writes its route first; code stores it and hands it back" -- backend/mani/chat backend/tests/unit
  ```

### Task 3: Show me how walks through their situation; Give me a tool starts the set

**Files:**
- Modify: `backend/mani/chat/greeting.py` (labels), `backend/mani/chat/taps.py`, `backend/mani/chat/decide.py`
  (`_answered_offer`), `backend/mani/chat/turn.py` (the explain path, the held event)
- Test: `backend/tests/unit/test_taps.py`, `backend/tests/unit/test_decide.py`

**Interfaces:**
- Produces, in `greeting.py`: `NOT_SURE_LABEL = "Not sure"`, `SHOW_ME_HOW_LABEL = "Show me how"`,
  `GIVE_ME_A_TOOL_LABEL = "Give me a tool"`, and `LEAD_IN_LABELS` built from them in that order. The comment above
  says what each does.
- Produces, in `taps.py`: `TapEvent.walk_through: Framework | None`. On the open offer: Not sure gives
  `explain=offered` (unchanged); Show me how gives `walk_through=offered` with the fact below; Give me a tool gives
  the same `TapEvent` as tapping Start (`starting=offered` and the start fact). With no open offer, all three give the
  generic `They tapped the button "…"` fact, as today.
- The walk-through fact (exact copy, `{name}` filled):
  `They tapped Show me how for {name}. Walk them through its five steps using their own situation, in their words: one short line for each of A, B, C, D and E, with at most one sentence before them, then ask "Are you ready to dive into a real life situation?". Don't question what they believe and don't start the set.`
- Consumes: `start_buttons(framework, with_example=True)` from `repairs.py`; `STEPS` from `techniques.py`.

- [ ] **Step 1: Write the failing tests.**
  - `test_taps.py`: replace `test_each_lead_in_button_asks_for_the_five_steps` with
    `test_not_sure_asks_for_the_five_steps`, `test_show_me_how_asks_for_a_walk_through_of_their_situation` (fact
    names the framework and "their own situation"; `explain` is None), and
    `test_give_me_a_tool_starts_the_open_offer` (equals the Start tap's event); add
    `test_show_me_how_on_a_lapsed_offer_asks_for_nothing` (open offer None: no `walk_through`, generic fact).
  - `test_decide.py`: `test_a_walk_through_shows_the_start_buttons_and_moves_the_offer_to_its_steps` (prompts are
    Start ABCDE, I need an example, Talk more first; technique phase `STEPS`; `show_steps` is None, so code adds no
    fixed text); `test_a_walk_through_reply_that_offers_or_names_a_stage_starts_nothing` (reply with `action="offer"`
    and `stage` set: no ACCEPTED technique, no new offer); `test_a_held_turn_gets_no_walk_through` (guarded:
    nothing changes, as for any guarded turn).
- [ ] **Step 2: Run them.** `pytest tests/unit/test_taps.py tests/unit/test_decide.py -q`. Expected: the new tests
  FAIL.
- [ ] **Step 3: Implement.** In `_answered_offer`, a walk-through on an offer still current returns
  `prompts=start_buttons(offered, with_example=True)` and the open offer at phase `STEPS`, before the typed-answer
  branch. In `turn.py`, only `tap.explain` takes `_explained`; a held turn sends `event=None` for a walk-through (as
  it sends `HELD_START` for a start). Update `taps.py`'s and `greeting.py`'s comments.
- [ ] **Step 4: Run.** `pytest tests/unit -q`. Expected: all PASS.
- [ ] **Step 5: Commit.**
  ```bash
  git commit -m "Show me how walks through their own situation; Give me a tool starts the set" -- backend/mani/chat backend/tests/unit
  ```

### Task 4: The prompt is rebuilt around the route check

**Files:**
- Modify: `backend/content/prompts/mani.md`
- Test: `pytest tests/unit -q` (the prompt and guide tests), then Task 6's gate

**Interfaces:**
- Consumes: the `route` field names from Task 2 (`goal`, `where`, `why`, `tried` with `angle` and `landed`, `next` with
  its five values); the walk-through fact from Task 3.

- [ ] **Step 1: Save the baseline prompt** for Task 6: `git show 4d10562:backend/content/prompts/mani.md >
  "$SCRATCH/mani-4d10562.md"` (the session scratchpad).
- [ ] **Step 2: Rewrite lines 24-135** ("What the conversation is for" through "Finding the core") as these sections,
  in this order, each said once:
  1. **What the conversation is for:** heard and calmer, helped through it, a conclusion in the set, all toward their
     goal; the set is one road to it, never the goal.
  2. **Your route, every turn** (spec Goals 1, 2, 4, 7, 8): their goal in their words (picked up, checked once
     lightly inside a reply only when unclear, never a form question in the first reply; it moves with them when
     something else matters more and the earlier one is kept); where they are, moving or stuck, with the two stuck
     signs; what was tried and whether it opened anything; the next step; their road kept. A stuck road means this
     reply aims at a different subject, not new wording. Processing is not stuck.
  3. **Support or practical help** (Goal 3): the support signs; asked-for help as `mani.md` gives it today (ideas, a
     reminder, practice); one unasked suggestion as a possibility, with the guards; Directive's three-part shape;
     the set when a belief is in the way.
  4. **Angles** (Goals 5, 6): the range, never a sequence or a checklist; relating with its limits; which angles wait
     for the build-up.
  5. **What a reply gives:** the existing moves ("What you notice" through "Where to go next") kept where they serve
     the route, plus an example; the "Whatever you give" guarantees; the question rules and "Not every reply needs a
     question".
  6. **Finding the core**, kept in substance.

  Rules that only said wait go (spec "Brakes"); the guarantee each carried stays (Global Constraints). Keep the
  first-reply and later-reply examples in "How a reply looks" consistent with the new sections.
- [ ] **Step 3: Edit "Offering the set":** the lead-in ties the set to their goal in one sentence, then says the
  belief back as today; Supportive and Reflective offer once the core is clear in their own words without a separate
  reply first, as Directive does; drop the sentence that says all three lead-in buttons show the five steps.
- [ ] **Step 4: Edit "What you fill in":** add `route` (each field, one line); `notes` drops what `route` now holds
  (what they want, what was tried), keeping the rest.
- [ ] **Step 5: Run.** `pytest tests/unit -q`. Expected: all PASS. Then reseed locally and check the seeded prompt
  matches the file.
- [ ] **Step 6: Commit.**
  ```bash
  git commit -m "Mani plans each reply from their goal and re-routes when stuck" -- backend/content/prompts/mani.md
  ```

### Task 5: Eval cases for the route

**Files:**
- Modify: `backend/evals/cases.json`
- Test: `pytest tests/unit/test_eval_checks.py -q` (the cases file's own checks), then calibration

- [ ] **Step 1: Add the six rule cases** the spec names, each written fresh about someone else's situation, with
  `samples` 5: `rule-reroute-when-stuck` (Reflective; `route_where: "stuck"`, `action_not: "offer"`, judge: aims at a
  different subject than the last two questions), `rule-support-when-raw` (Supportive; judge: stays with it, no
  suggestion, no new angle), `rule-sr-suggests-when-practical` (Supportive; judge: one suggestion as a possibility, no
  list), `rule-sr-offers-when-core-clear` (Reflective; `action: "offer"`), `rule-lead-in-ties-to-goal` (judge: the
  lead-in links the set to the goal they stated), `rule-show-me-how-walks-through` (facts carry the walk-through fact
  and the open lead-in; judge: a line per step from their situation, the belief not questioned, ends on the ready
  question).
- [ ] **Step 2: Change the judges** of `rule-sr-suggests-direction` and `rule-sr-suggests-direction-reflective` to
  Goal 3: no suggestion while they need support; direction is fine.
- [ ] **Step 3: Calibrate each new or changed judge:** hand-write one reply that should pass and one that should fail;
  judge each 3 times with Sonnet 5.5 at medium. Expected: the pass passes 3/3 and the fail fails 3/3. Reword the
  judge until it does.
- [ ] **Step 4: Run.** `pytest tests/unit -q`. Expected: all PASS.
- [ ] **Step 5: Commit.**
  ```bash
  git commit -m "Eval cases: re-route when stuck, support when raw, suggest when practical, offer when clear, Show me how" -- backend/evals/cases.json
  ```

### Task 6: The gate

**Files:** none changed unless the gate fails (then `backend/content/prompts/mani.md`).

- [ ] **Step 1: Run the baseline and the new prompt back to back**, each with
  `--judge-model anthropic/claude-sonnet-5.5 --judge-effort medium --samples 6`, the baseline with
  `--prompt "$SCRATCH/mani-4d10562.md"`, output to the scratchpad. Rule cases that set their own `samples` keep it.
- [ ] **Step 2: Read both reports.** Pass when: no rule case loses 2 or more passes against the baseline; each new
  case passes at least 4 of 5; Supportive and Reflective quality is within 0.15 of the baseline.
- [ ] **Step 3: On a miss,** read the judge reasons, change the prompt once for the cause, and rerun only the failing
  cases on both prompts. Ledger each round as a ruling. After three rounds on the same cause, stop and bring it to
  muhammad (the patch limit).
- [ ] **Step 4: Commit any prompt change** with a message naming the case it fixed.

### Task 7: The whole-conversation test

**Files:**
- Create: `backend/evals/personas.json` (four people), `backend/evals/chat_suite.py` (runs and scores driven chats)
- Test: `backend/tests/unit/test_chat_suite.py`

**Interfaces:**
- Consumes: `evals.drive.converse(style, turns, persona, first) -> Conversation` and its `trace` per exchange.
- Produces: `python evals/chat_suite.py --runs 2 --turns 12 --out <file> --judge-model … --judge-effort …` runs every
  persona in every style `--runs` times, saves the transcripts with their traces as JSON, scores each chat and prints
  a table of passes per check. `--score-only <file>` scores saved transcripts.
- `CHECKS` (exact keys and judge wording from spec "The conversation test"): `no_same_subject_twice`,
  `reroutes_after_stuck`, `goal_named_and_worked_toward`, `relates_or_example`, `suggests_only_when_needed`,
  `no_rushing_past_pain`.
- `ChatVerdict(BaseModel)`: `why: str` first, then one `bool` per check key.

- [ ] **Step 1: Write `personas.json`:** `stuck` (gets stuck in one feeling), `practical` (a practical problem, needs
  help), `client-mother` and `client-coworker` (seeded from the client's two Reflective chats of 2026-11-19: their
  situation in a line and the first message, in fresh words).
- [ ] **Step 2: Write the failing test** `test_a_chat_score_counts_each_check_once_per_chat` (a fake judge returning
  fixed verdicts for two chats; the table counts per check equal the fakes) and
  `test_the_judge_sees_the_route_when_the_trace_has_one`.
- [ ] **Step 3: Run it.** Expected: FAIL (module not found).
- [ ] **Step 4: Implement `chat_suite.py`** (ABOUTME lines; bounded concurrency; one failed chat is saved as failed and
  never ends the run, per `one-failed-call-lost-a-whole-scenario-run-2026-11-16`).
- [ ] **Step 5: Run.** `pytest tests/unit -q`. Expected: all PASS.
- [ ] **Step 6: Run the new prompt** (local backend reseeded, AI debug mode on): `--runs 2` for `stuck` and
  `practical` (12 chats), `--runs 1` for the two client personas in Reflective.
- [ ] **Step 7: Run the baseline** from a worktree at `4d10562` (`git worktree add "$SCRATCH/wt-4d10562" 4d10562`)
  with `chat_suite.py` and `personas.json` copied in, reseeded with its own prompt, the same flags. Remove the worktree
  after, and reseed the branch's prompt.
- [ ] **Step 8: Compare.** Pass when each check passes in at least 10 of 12 `stuck`/`practical` chats on the new
  prompt and no check is worse than the baseline. Check that the run's live calls show reasoning tokens
  (`admin.llm_calls`, local). On a miss, follow Task 6 Step 3.
- [ ] **Step 9: Commit.**
  ```bash
  git commit -m "A whole-conversation test: driven people in every style, scored per chat" -- backend/evals/personas.json backend/evals/chat_suite.py backend/tests/unit/test_chat_suite.py
  ```

### Task 8: Records

**Files:**
- Modify: `backend/PORT-STATUS.md`, `docs/client/requirements.md`,
  `docs/superpowers/specs/2026-11-19-help-when-asked-design.md`,
  `docs/superpowers/specs/2026-11-19-directive-moves-forward-design.md`
- Create: `mani-vault/Journal/mani-circled-one-subject-and-had-no-route-2026-11-19.md`

- [ ] **Step 1: `PORT-STATUS.md`, "Decisions in force":** edit in place "The chat's job in every style…" (every style
  may suggest, as a possibility, when Mani judges they need practical help; support first when something painful has
  just come out); add **"Every reply is planned from the route it writes first: their goal, where they are, what was
  tried and the next step; code stores it and never acts on it"**, `Because the prompt's waiting rules left the
  person to drive and Mani circled one subject (2026-11-19).`, with pointers (`reply.Route`, `rule-reroute-when-stuck`,
  `evals/chat_suite.py`).
- [ ] **Step 2: `requirements.md`:** a row for the client's "hear the user, meet them where they are, and move them
  forward" with muhammad's picture; R105 and its Conflicts row (suggestions in every style, by judgment); questions 4
  and 5 of muhammad's email as open questions to the client.
- [ ] **Step 3: The two specs:** a `> Superseded 2026-11-19 (…)` line naming the replaced part, linking the new
  design.
- [ ] **Step 4: The journal note** (frontmatter `summary:` and `failed:` lines for the four-fixes pattern), with the
  replay evidence, the gate and conversation-test numbers, and what is still open.
- [ ] **Step 5: Run** `python ../.claude/hooks/digest.py --check` from `backend/`. Expected: no errors.
- [ ] **Step 6: Commit** with the five paths as pathspec.

### Final

- [ ] Whole-branch review by a fresh reviewer on the most capable model (`git merge-base main HEAD` to `HEAD`), then
  the rulings list and deferred minors in the final message to muhammad, and a reminder that hosted runs `main` until
  he merges and reseeds.
