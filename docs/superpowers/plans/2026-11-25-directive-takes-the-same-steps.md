# One Shared Bar for Unasked Help: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** In every style, help they didn't ask for waits until Mani understands what happened, what it is doing to them, what it means to them and what they want. Directive's file shows staying with a feeling and asking the concrete question.

**Architecture:** Prompt text only. Three shared statements of the bar (two in the writer's `mani-chat.md`, one in `overseer.md`) say the same words. `voice-directive.md` gets two example lines and one closing clause. A decision is recorded in force. No code changes.

**Tech Stack:** Markdown prompts seeded into `admin.prompts` by `backend/scripts/seed.py`; pytest (`backend/tests/unit/test_prompts.py`); the chat-tester client for replays.

**Spec:** `docs/superpowers/specs/2026-11-25-directive-takes-the-same-steps-design.md`

## Global Constraints

- Worktree `/Users/mac/Desktop/mani-ai-overseer`, branch `feat/overseer-and-style-writers`. Commit only your own paths (`git commit -- <paths>`). Never push, merge or open a PR.
- `voice-supportive.md` and `voice-reflective.md` are not touched.
- Every approved sentence goes in word for word, as the spec's "The text, as approved" gives it.
- The bar's words, identical in all three places: "what happened, what it is doing to them, what it means to them and what they want".
- Backend venv: `source /Users/mac/Desktop/mani-ai/backend/.venv/bin/activate`, run from `backend/`.
- No evals and no paid model calls beyond the chat turns themselves.

## Review Focus

- A fourth copy of the low bar ("said back what they are going through") left anywhere in `content/prompts/`. Task 1's test checks all prompt files.
- A Directive example that shows a forbidden question ("What does this say about you?" or "what would it say about you"). Task 1's test checks this.
- Supportive or Reflective changing in what they do through the shared bar. Task 2 replays both on the birthday story.
- Help withheld when they ask for it. The "unless they ask for help" clause and "When they ask for help, give it in that reply." stay. Task 1's test checks both.
- Directive turning into a string of questions while it waits. The Task 2 blind reading scores this.

---

### Task 1: The shared bar, Directive's examples and the decision

**Files:**
- Modify: `backend/content/prompts/mani-chat.md` (§3.8, the "Not before you understand…" sentence; under "**A practical suggestion**", the "Unasked, an idea waits…" sentence)
- Modify: `backend/content/prompts/overseer.md` (the no-labeling bullet "gives unasked advice before Mani has said back what they are going through.")
- Modify: `backend/content/prompts/voice-directive.md` (the "keeps saying yes" block and the last line)
- Modify: `backend/PORT-STATUS.md` (Decisions in force, next to "The chat's job in every style…")
- Test: `backend/tests/unit/test_prompts.py`

- [ ] **Step 1: Write the failing test** (and update `WRITER_RULES`: replace `"an idea waits until you have said back what they are going through"` with `"Unasked, an idea waits until you understand what happened"`)

```python
BAR = "what happened, what it is doing to them, what it means to them and what they want"


def test_help_they_did_not_ask_for_waits_for_one_bar_in_the_writer_and_the_overseer():
    """muhammad, 2026-11-25: Directive advised at its fourth reply because the overseer's bar was lower than the writer's."""
    assert f"Not before you understand {BAR}, unless they ask for help." in CHAT
    assert f"Unasked, an idea waits until you understand {BAR}. When they ask for help, give it in that reply." in CHAT
    assert f"gives unasked advice before Mani understands {BAR}." in OVERSEER["content"]
    for name, prompt in PROMPTS.items():
        assert "said back what they are going through" not in prompt["content"], name


def test_directive_s_examples_stay_with_a_feeling_and_ask_the_concrete_question():
    directive = VOICES["directive"]
    assert '"You said you dread Monday mornings. What goes through your mind when you picture walking in?"' in directive
    assert '"You feel you have to say yes. What do you think would happen if you didn\'t?"' in directive
    assert "and don't copy their shape every time." in directive
    for text in WRITER_TEXTS.values():
        assert "would it say about you" not in text
```

`OVERSEER` is defined further down the file; place both tests after its definition.

- [ ] **Step 2: Run and see them fail**

Run: `cd backend && pytest tests/unit/test_prompts.py -k "one_bar or concrete_question or reading_and_proof" -q`
Expected: 3 failed (the two new tests, plus `WRITER_RULES` on its new string).

- [ ] **Step 3: Make the text changes in the spec's "The text, as approved", items 1 to 5, word for word.**
  - Item 4's two lines go as bullets right before `- A tentative reading:` in the "For someone who keeps saying yes to everyone at work:" block, labelled as the spec gives them.
  - The last line becomes "These lines are about someone else. Never reuse their words or their details, and don't copy their shape every time."
  - Item 5's decision goes in the same entry format as its neighbors: the bold line, then `Because …`, then pointers to the two tests by name.
  - Update `.claude/BACKEND.md` only if it states the old bar (grep "said back").

- [ ] **Step 4: Run the whole suite**

Run: `cd backend && pytest -q`
Expected: all pass (715 passed and 11 skipped before, plus 2 new), with no warnings or errors in the output.

- [ ] **Step 5: Commit**

```bash
git commit -m "<what it does, in muhammad's commit style>" -- backend/content/prompts/mani-chat.md backend/content/prompts/overseer.md backend/content/prompts/voice-directive.md backend/PORT-STATUS.md backend/tests/unit/test_prompts.py
```

### Task 2: Reseed, replay and read blind

**Files:**
- Create: `docs/reviews/2026-11-25-one-bar-for-unasked-help-live-test.md`, with transcripts in `docs/reviews/2026-11-25-one-bar-live-test/`
- Create: `mani-vault/Journal/one-bar-for-unasked-help-2026-11-25.md` (frontmatter `summary:` and, where something failed, `failed:`)
- Scratchpad (not committed): `/private/tmp/claude-501/-Users-mac-Desktop-mani-ai/1ac90161-01af-4ef7-ac75-c9cdbebcac01/scratchpad/replay/person-birthday.md` and the driver `drive.py` beside it

- [ ] **Step 1: Reseed and restart.** From `backend/`, run `python scripts/seed.py`. Restart the overseer worktree's backend (the running `fastapi dev` task) so the prompt cache clears. Check `curl -s localhost:8000/health` (or the app's root) answers.
- [ ] **Step 2: Write `person-birthday.md`** in the shape of `person-friend.md`. The person's messages are muhammad's from the Directive birthday chat, in order. The facts behind them come from both his chats: the investor meeting can't move, a dinner with her whole family and friends, he's been in the office two days, she doesn't know yet, she'll be disappointed in him and that's worse than mad, "as her husband I should be there more than anyone". Never volunteer a fact before Mani asks.
- [ ] **Step 3: Replay five chats with a tester agent each, run one at a time:** birthday in Directive, Supportive and Reflective; friend and brother in Directive. Use `drive.py` from the chat-tester folder.
- [ ] **Step 4: Blind reading by one fresh reviewer** (Opus), given only the transcripts, muhammad's two birthday chats (Directive and Reflective) and the earlier Directive replays (`docs/reviews/2026-11-25-stage-lines-live-test/`). It scores 0 to 10 and counts:
  - at which reply unasked help first came;
  - whether Directive asked what it meant to him before any help;
  - questions in a row without a statement;
  - Directive length;
  - whether Supportive and Reflective look the same as before.
- [ ] **Step 5: Write the review and the journal note**, then commit both with the transcripts, by path.

---

Self-review: all five spec items are in Task 1, Step 3; the check is Task 2. The names `BAR`, `CHAT`, `OVERSEER`, `VOICES`, `WRITER_TEXTS` and `PROMPTS` are the test file's own. The plan is shorter than the spec plus the text it moves.
