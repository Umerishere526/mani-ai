# One Root, Three Voices: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The three styles become wording only. One shared writer prompt (`mani-chat.md`) holds how every conversation goes, three short voice files hold how each style words it, and code has one flow after a set with one set of feeling buttons.

**Architecture:** Code joins `mani-chat` and the person's `voice-<style>` into the writer's system prompt. `styles.Flow`, the `practical_check` phase and its Yes/No taps are removed, so every style works out a next step and then asks how they feel, with Stronger, More focused and I'm not sure yet. The overseer's Style section checks wording only. The final task closes out both this plan and the reading plan: docs, the paid live test, journal and records, each behind muhammad's OK.

**Tech Stack:** Python 3.14, FastAPI, Pydantic v2, pytest, asyncpg, local Supabase Postgres; markdown prompts seeded by `scripts/seed.py`.

**Spec:** `docs/superpowers/specs/2026-11-24-one-root-three-voices-design.md` (approved 2026-11-24). It builds on `docs/superpowers/specs/2026-11-24-reading-and-reflection-design.md`, whose Tasks 1–7 are built on this branch.

## Global Constraints

- **Branch rules.** Work only in `/Users/mac/Desktop/mani-ai-overseer` on `feat/overseer-and-style-writers`. Never push, merge or open a PR.
- **Commits.** Commit only your own paths with `git commit -m "<message>" -- <paths>`, and end each message with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- **Python.** Run `source /Users/mac/Desktop/mani-ai/backend/.venv/bin/activate` from `backend/`.
- **Tests.**
  - Unit: `pytest tests/unit -q`.
  - Integration: `DATABASE_URL=postgresql://postgres:postgres@127.0.0.1:54342/postgres SUPABASE_URL=http://127.0.0.1:54341 pytest tests/integration -q --deselect tests/integration/test_seed_prompts.py`.
  - Reseed (local only): the same env with `python scripts/seed.py`, then `tests/integration/test_seed_prompts.py`.
  - Output must be pristine.
- **Code files.** Every code file starts with two `# ABOUTME:` lines. Names and comments say what code does, never its history. No orphans: remove the old path completely.
- **Costs.** No paid model call without muhammad's OK. Never write or run evals.
- **Logs.** No conversation content in a log line or a stored error.
- **No Imran.** Imran's scenario never goes in a prompt or framework file: friends drifting, working late, not wanting to disturb or bother them.
- **Shared prompt.** `mani-chat.md` never names a style ("Directive", "Supportive", "Reflective", "this style" or "your style's"), since a style-only clause in shared text is what leaked between styles before. Each voice file holds wording only: no field names, actions, stages or rules about what happens.
- **The feeling buttons, exactly:** `("Stronger", "More focused", "I'm not sure yet")`.
- **Records need muhammad's OK as exact text before any edit:** Decisions in force (`backend/PORT-STATUS.md`), `docs/client/requirements.md` and the journal's superseded lines.

## Review Focus

1. **A thread stored at the old `practical_check` phase.** Main has it, so production threads can be there. Their next message must close the set calmly, not crash or misread a stage. → Task 1, `test_a_set_stored_at_the_old_practical_phase_closes_calmly`. This is backward compatibility, so it needs muhammad's OK before it is built; see the handoff.
2. **A style tap or saved preference arriving with a style that has no voice file.** It must fail loudly at startup through `REQUIRED_PROMPTS`, not at the first turn. → Task 2, `test_every_style_has_a_voice_row_that_is_required`.
3. **The prompt version in the trace.** It must change when either the shared prompt or the voice changes. → Task 2, `test_the_writer_prompt_version_covers_the_shared_prompt_and_the_voice`.
4. **Rules lost in the move.** Every rule of the three old files must land somewhere or be listed as dropped. → Task 2's migration notes, checked by its reviewer against the deleted files.
5. **Rules leaking between styles.** The shared prompt must name no style, and no voice file may hold a rule. → Task 2, `test_the_shared_prompt_names_no_style` and `test_a_voice_file_holds_wording_only`.

---

### Task 1: One flow after a set, and one set of feeling buttons

**Files:**
- Modify: `backend/mani/chat/styles.py` (delete `Flow`, `FLOWS` and `flow_of`; keep `prompt_name` until Task 2)
- Modify: `backend/mani/chat/decide.py`, `backend/mani/chat/facts.py`, `backend/mani/chat/taps.py`, `backend/mani/chat/techniques.py` (`PRACTICAL`)
- Modify: whatever else defines `yes_no_buttons` or `TapEvent.practical` (grep), and `chat-tester/` if it references either
- Test: `tests/unit/test_decide.py`, `tests/unit/test_facts.py`, `tests/unit/test_taps.py`, `tests/unit/test_styles.py`, `tests/integration/test_turn.py`

**Interfaces:**
- Produces: `FEELING_LABELS = ("Stronger", "More focused", "I'm not sure yet")`, in the module that builds `feelings_buttons`. Every caller of `feelings_buttons` uses it.
- Produces: `decide` and `facts` take no `Flow`. The after-set path is today's Directive path for every style: last stage → `NEXT_STEP` → `FEELINGS` → close.

- [ ] **Step 1: Write the failing tests.** Rewrite the after-set tests so each runs for all three styles. Use `@pytest.mark.parametrize("style", ["directive", "supportive", "reflective"])` where a test takes a style.

```python
def test_the_last_stage_opens_the_next_step_in_every_style(style): ...
    # finish on the last stage → technique phase NEXT_STEP, framework in finished, no buttons
def test_finishing_the_next_step_asks_how_they_feel_with_the_three_buttons(style): ...
    # NEXT_STEP + finish → phase FEELINGS, prompts' labels == ["Stronger", "More focused", "I'm not sure yet"]
def test_leaving_a_set_part_way_goes_to_the_next_step_in_every_style(style): ...
    # stop mid-set → left (never declined), phase NEXT_STEP
def test_no_style_asks_whether_they_want_one_practical_thing(style): ...
    # the facts after the last stage hold no "one practical thing" line, and a Yes/No tap is a plain tap
def test_a_set_stored_at_the_old_practical_phase_closes_calmly(): ...   # only with muhammad's OK (Review Focus 1)
    # running.phase == "practical_check" → set retired, closing buttons, no exception
```

  Delete the tests of the Supportive/Reflective feelings-then-Yes/No path, and of `Flow`/`FLOWS`, in the same change.

- [ ] **Step 2: Run them.** Expected: FAIL.

- [ ] **Step 3: Implement.**
  - In `_moved`, every `flow.next_step` branch keeps the `True` side.
  - The `FEELINGS and not flow.next_step` and `PRACTICAL` branches go. With muhammad's OK, `PRACTICAL` stays as a string only, retired with the closing buttons.
  - In `facts._running_line`, the `PRACTICAL` lines and the not-`next_step` FEELINGS and last-stage wording go.
  - The safety end-check line always says "begin working out one concrete next step with them in their situation".
  - `taps`: remove `_practical`, the Yes/No handling and `TapEvent.practical`.
  - Remove `yes_no_buttons` if nothing else uses it.

- [ ] **Step 4: Run both suites.** Expected: PASS.

- [ ] **Step 5: Commit** with the message `"Every style works out a next step after a set and then asks how they feel, with Stronger, More focused and I'm not sure yet; the question about one practical thing and its Yes and No are gone"`, plus the Co-Authored-By line, `-- <paths>`.

---

### Task 2: One shared writer prompt and three voice files

**Files:**
- Create: `backend/content/prompts/mani-chat.md` (id `10000000-0000-0000-0000-000000000024`, name `mani-chat`, type `system`). The frontmatter's `provider`, `model_id`, `model_parameters` and `routing` are copied exactly from today's `mani-directive.md`.
- Create: `backend/content/prompts/voice-directive.md` (id `…0025`), `voice-supportive.md` (`…0026`) and `voice-reflective.md` (`…0027`). Each has the same frontmatter as `mani-chat.md`, with its own id, name and description, so the seed parses it like any prompt.
- Create: `docs/superpowers/specs/2026-11-24-one-root-migration-notes.md`
- Delete: `backend/content/prompts/mani-directive.md`, `mani-supportive.md`, `mani-reflective.md`
- Modify:
  - `backend/scripts/seed.py`: `RETIRED_PROMPTS` gains `"mani-directive"`, `"mani-supportive"` and `"mani-reflective"`.
  - `backend/mani/prompts/cache.py`: `REQUIRED_PROMPTS = ("mani-chat", "voice-directive", "voice-supportive", "voice-reflective", "overseer")`.
  - `backend/mani/chat/styles.py`: `voice_name(style: str) -> str` returns `f"voice-{style}"`, and `prompt_name` goes. If that leaves one trivial function, fold it into `facts.py` and delete the module.
  - `backend/mani/chat/facts.py`: `system_prompt` joins `mani-chat`, then `voice-<style>`, then the framework guide, the person and the summary.
  - `backend/mani/chat/turn.py`: the writer's call settings come from `mani-chat`. The trace's writer prompt version is the version of the two joined.
- Test: `tests/unit/test_prompts.py`, `tests/unit/test_styles.py`, `tests/unit/test_facts.py`, `tests/unit/test_seed.py`, `tests/integration/test_seed_prompts.py`

**Interfaces:**
- Consumes: Task 1's single flow. The shared prompt describes one order after a set.
- Produces: `voice_name(style)` (or its folded equivalent), and the prompt rows `mani-chat` and `voice-*`.

- [ ] **Step 1: Write the migration notes first.**
  - Go through `mani-directive.md`, `mani-supportive.md` and `mani-reflective.md` section by section. For every rule and example, record where it goes:
    - `mani-chat.md`, with its section;
    - a voice file;
    - merged with another rule (which one, and which wording survived);
    - dropped, with the reason. Dropped is allowed only when another rule already says it, or when a decision of 2026-11-24 overrules it: one flow, one rule for practical ideas, or the feeling buttons.
  - Use a table per old file. muhammad reads these notes.

- [ ] **Step 2: Write the failing tests** in `test_prompts.py`. Rewrite every per-style test so it targets either the shared prompt or a voice file, and keep what each one guarded. Add:

```python
STYLE_WORDS = ("Directive", "Supportive", "Reflective", "this style", "your style's")
def test_the_shared_prompt_names_no_style():
    for word in STYLE_WORDS:
        assert word not in PROMPTS["mani-chat"]["content"], word

def test_a_voice_file_holds_wording_only():
    for style in ("directive", "supportive", "reflective"):
        content = PROMPTS[f"voice-{style}"]["content"]
        for field in ("`action`", "`stage`", "`route`", "`options`", "`notes`", "`framework`", "set `action`"):
            assert field not in content, (style, field)

def test_each_voice_opens_with_the_client_s_definition_of_its_style(): ...   # the definitions today's test checks

def test_every_style_has_a_voice_row_that_is_required():
    assert set(REQUIRED_PROMPTS) >= {"mani-chat", "voice-directive", "voice-supportive", "voice-reflective"}

def test_the_writer_prompt_version_covers_the_shared_prompt_and_the_voice(): ...
    # the version of system_prompt changes when either the mani-chat or the voice content changes

def test_no_prompt_holds_imran(): ...   # "work late", "disturb them", "want to bother", "drifted apart" absent from all prompts
```

  The rule-presence tests from the reading plan (`WRITER_RULES`, the strongest-words rule, no `core_confirmed`, no "Is that it?") now assert against `mani-chat.md`. The strongest-words rule becomes one rule for every style: keeping their strongest words is how Mani hears pain, not wording.

- [ ] **Step 3: Run them.** Expected: FAIL.

- [ ] **Step 4: Write `mani-chat.md`.**
  - Its backbone is `mani-directive.md`: keep its sections and numbering style, and muhammad's wording wherever it is not style-specific.
  - Lift each non-wording rule from Supportive and Reflective into the section it belongs to. Directive-only wording leaves, for example "one to three short sentences" and "In Directive, A asks for one specific, recent moment".
  - The shared prompt says once, near the top: "How you word each reply (its length, its warmth, the shape of its questions) comes from the voice below; everything else here holds whatever the voice."
  - The after-set order is Task 1's: next step, then how they feel.
  - Practical ideas: one when they ask, or when you judge they need one, always as a possibility.

- [ ] **Step 5: Write the three voice files.** Each one is 30–60 lines and holds:
  - the client's definition of the style, word for word from today's file;
  - reply length (Directive: "one to three short sentences, an offer may take four"; Supportive: "a few sentences about what this is like for them before anything else"; Reflective: open questions that let them do the finding, early replies short);
  - warmth;
  - question shape;
  - the same six moments in this voice: a first reply to a feeling, a tentative reading, a D question, the offer's lead-in, the next step, and the question how they feel.

  Take the moments from today's examples where they exist. Use no situation that one of the other two voice files uses, since the model copies examples, and never Imran's.

- [ ] **Step 6: Wire it up.** Update the seed, cache, facts, turn and styles as listed under Files. Reseed locally and run `test_seed_prompts`.

- [ ] **Step 7: Run both suites.** Expected: PASS, output pristine.

- [ ] **Step 8: Commit** with the message `"One writer prompt holds how every conversation goes and three short voice files hold how each style words it; the three style prompts are retired"`, plus Co-Authored-By, `-- <every path>`, including the deleted files and the migration notes.

---

### Task 3: The overseer checks wording only for style

**Files:**
- Modify: `backend/content/prompts/overseer.md`
- Test: `tests/unit/test_prompts.py`

- [ ] **Step 1: Write the failing tests.**

```python
def test_the_overseer_reads_style_as_wording_only():
    style = section(OVERSEER["content"], "# Style")
    assert "gives advice" not in style and "how it is said" in style
def test_the_overseer_cadence_has_one_order_after_a_set():
    cadence = section(OVERSEER["content"], "# The cadence")
    assert "the style's own order" not in cadence and "next step" in cadence
```

- [ ] **Step 2: Run them.** Expected: FAIL.

- [ ] **Step 3: Edit the prompt.**
  - Cadence step 4 becomes: "**After the last stage,** Mani works out one concrete next step with them, then asks how they feel."
  - In Style, the three bullets describe only how each voice says things.
  - Drift becomes "it says things in another voice's way" (Directive runs long or cushions every line; Supportive goes cold or clinical; Reflective tells instead of mirroring). The behavior bullets go: "Reflective: it gives advice, draws the conclusion for them…" becomes one shared bullet under No labeling for anything it still says, and advice is not a style matter.
  - Add the sentence: "Style is how it is said: a draft that does the right thing in a slightly different voice passes."
  - No labeling and everything else stays.

- [ ] **Step 4: Run the unit suite and reseed.** Expected: PASS.

- [ ] **Step 5: Commit** with the message `"The overseer judges style as how a reply is worded, and knows one order after a set"`, plus Co-Authored-By.

---

### Task 4: Docs, the live test, and the records (closes this plan and the reading plan)

**Files:**
- Modify: `.claude/BACKEND.md`
- Create: `mani-vault/Journal/reading-and-reflection-2026-11-24.md` and `mani-vault/Journal/one-root-three-voices-2026-11-24.md`
- Also `mani-vault/Journal/overseer-and-style-writers-2026-11-24.md`, if the earlier plan has not written it

- [ ] **Step 1: BACKEND.md.** Describe, as built and in present tense:
  - the turn: the reading, the offer gate and code's stock check;
  - the writer prompt: `mani-chat` plus the voice;
  - the one flow after a set.

  Commit.

- [ ] **Step 2: Reseed locally and run both suites.** Confirm in its log that the worktree backend on port 8000 reloaded cleanly.

- [ ] **Step 3: STOP for muhammad: the paid live test.** Ask his OK. On his OK, in the chat-tester on port 8501 driven by Playwright:
  - replay his Imran Directive chat with his own messages;
  - run one Supportive and one Reflective run of the same opening.

  Read the replies blind in Claude Code and report each against both specs' done-lists, quoting the replies:
  - a tentative belief, and no yes/no;
  - his reason kept as he gave it;
  - D asks about proof, including who hasn't reached out;
  - no reply that draws a "what?";
  - no stock line;
  - the readings go guessed → fits before the offer;
  - the three styles reach the same next step and the same three feeling buttons, and differ only in wording;
  - how often "don't worry" fired, and how often the overseer sent a draft back for `unclear`.

- [ ] **Step 4: Journal notes.** Each has `summary:`, and `failed:` lines where something failed. Carry:
  - "Tried the writer marking its own guess at the belief confirmed; failed because it built on a guess he never took up and bent his reason into its theory";
  - "Tried deleting the code stock-phrase check in favor of the overseer's prompt list; failed because 'where does that leave' got through twice";
  - "Tried three full writer prompts, one per style; failed because every rule had to be written three times and the styles drifted in behavior, not just wording".

  Link the notes to each other, and commit only the notes.

- [ ] **Step 5: STOP for muhammad: the records.** Draft, without writing, the exact text for:
  - **Decisions in force**, all in one approval:
    - the reading decision;
    - the offer decision;
    - the one-model-call and stock-edit decision;
    - "Each conversation style has its own prompt file…";
    - "After the last stage each style has its own order…";
    - the previous plan's pending entries;
  - the R111 and R120 lines in `docs/client/requirements.md`;
  - the "Superseded 2026-11-24" first lines for the journal notes that argued for the split. Find them with `grep -l "own prompt file\|each style has its own" mani-vault/Journal`.

  Show him, and write each only on his OK.

---

## Self-review

- **Spec coverage.** Each part of the spec has a task:
  - decision 1 → Task 2; decision 2 → Task 1; decision 3 → Task 2 (shared rule) and Task 3; decision 4 → Tasks 2 and 3; decision 5 (buttons) → Task 1;
  - prompts, code and tests → Tasks 1–3; records → Task 4; the order before the live test → Task 4 comes last.
- **Types and names** are the same in every task: `FEELING_LABELS`, `voice_name`, the rows `mani-chat` and `voice-*`, ids …0024 to …0027, and the `RETIRED_PROMPTS` additions.
