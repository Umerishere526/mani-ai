# Example lines that stated an unnamed feeling: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The shared prompt and the voice files follow muhammad's three principles for feelings, in their rule and in every example the model may copy.

**Architecture:** Text-only changes to three prompt files, with prompt tests that pin the new text and the absence of the old. No code changes.

**Tech Stack:** Markdown prompts seeded by `backend/scripts/seed.py`; pytest.

**Spec:** `docs/superpowers/specs/2026-11-25-stage-lines-aspects-and-guesses-design.md`, section "Addendum (2026-11-25)".

Worktree `/Users/mac/Desktop/mani-ai-overseer`, branch `feat/overseer-and-style-writers`. Run Python as `/Users/mac/Desktop/mani-ai/backend/.venv/bin/python` from `backend/` (called `PY` below).

## Global Constraints

- Every replacement below is muhammad's approved text, word for word (2026-11-25). Change nothing else in these files.
- Use the feeling they named, in their word; offer a reading tentatively only when the feeling is unclear; when nothing needs interpreting, ask.
- Tentative wording is not a formula for every reply; emotional understanding stays.
- The shared prompt names no style; voice files hold no backticked field names.
- Left as they are: "You're beginning to see…", "You've seen that a no this week…", "You're allowed to want something different…", "Something about that meeting seems to have stayed with you."

## Review Focus

1. A replaced line still present elsewhere in the same file (a copy in another section). Expected: none of the old lines remain anywhere in the writer's texts. Pinned by the absence test in Step 1.
2. Section 10's Weak/Plain pairs: only the Plain lines change; the Weak lines and the pair order stay. Pinned by `MUHAMMAD_AFTER`.
3. The 3.1 rule replaced whole, not appended, so the old "offer it as a possibility…" wording is gone. Pinned in Step 1.

---

### Task 6: The rule and the examples follow the three principles

**Files:**
- Modify: `backend/content/prompts/mani-chat.md` (3.1 rule paragraph; 3.1 example; 3.5 new-fear example; 3.7 venting bullets and example; 6.4 C example; section 10 "Say the plain thing" and four Plain lines)
- Modify: `backend/content/prompts/voice-directive.md` (Warmth: the observation bullet and two of its examples)
- Modify: `backend/content/prompts/voice-supportive.md` (Length: first bullet; "How these moments sound": flatmate first line, sister example first line and its closing question)
- Test: `backend/tests/unit/test_prompts.py`

**Replacements, exactly (find the "Now" text, put the "Becomes" text in its place):**

`mani-chat.md`

| Now | Becomes |
|---|---|
| The 3.1 paragraph starting "Never state a feeling they didn't name." through "…stay a plain statement." | Use the feeling they named, in their own word: if they said angry, say angry, never upset or frustrated, and acknowledge it plainly. When what they feel is unclear and a reading would help, offer it so they can correct it: "I wonder if…", "Could it be…", "Maybe…", or an observation that leaves room. "That sounds disappointing" still names a feeling for them. When nothing needs interpreting, don't interpret: ask about what happened, what they meant, or what matters to them. Tentative wording is for a reading, not the opening of every reply. Two things they said, put side by side, stay a plain statement. |
| MANI: "Something about what happened has clearly upset you. What did he do?" | MANI: "You're angry with him. What did he do?" |
| MANI: "That's a real fear, and it's a different one. Being turned down would sting. Has she given you any sign either way?" | MANI: "So there's the fear of being turned down too, and it's part of why you haven't told her. Has she given you any sign either way?" |
| - Recognize the emotion. | - Recognize the emotion they named. |
| - Show that you understand the specific frustration. | - Show that you understand what's getting to them. |
| "You're already dealing with your own deadlines, and now you're expected to fix everyone else's problems too. I can see why you're frustrated." | "You're already dealing with your own deadlines, and now you're expected to fix everyone else's problems too." |
| "Believing that people would think less of you made it difficult to refuse. How has that affected your own work and your time outside work?" | "When you believe people would think less of you for refusing, what do you end up doing, at work and outside it?" |
| - Say the plain thing: "it hurts", "you're tired", "you're stuck". Use the everyday words, not the analysis phrase: | - Say the plain thing, in their words when they gave them: "it hurts", "you're tired", "you're stuck". Use the everyday words, not the analysis phrase: |
| Plain: "That's often the harder part to sit with, because the words are the thing you can't take back." | Plain: "Maybe the words are the harder part, because they're the thing you can't take back." |
| Plain: "You know you don't want to treat him that way, and now that you've said those things, it's bothering you. Is that what's been bothering you?" | Plain: "You know you don't want to treat him that way, and you've said those things anyway. Is that what's been bothering you?" |
| Plain: "Are you more worried that you might have hurt him, or that the way you spoke to him isn't the kind of brother you want to be?" | Plain: "I wonder if you're worried you hurt him." |
| Plain: "You wish you'd handled things differently with him, but now there's also some distance between you. Is that making it harder to move past what happened?" | Plain: "You haven't talked since, on top of what was said. Is that making it harder to move past what happened?" |

(Each "Plain:" row keeps the file's existing layout: a `Plain:` line followed by the quoted line on its own line. Only the quoted line changes.)

`voice-directive.md`

| Now | Becomes |
|---|---|
| - You can express a meaningful observation directly without adding unnecessary cushioning: | - You can say a meaningful observation about what they told you directly, without unnecessary cushioning, and name back a feeling they named: |
| - "You're frustrated because you've raised this several times and nothing has changed." | - After they said they're fed up: "You're fed up because you've raised this several times and nothing has changed." |
| - "You're worried about making the wrong decision, but staying where you are is also a decision." | - After they said they're scared of choosing wrong: "You're scared of making the wrong decision, but staying where you are is also a decision." |

`voice-supportive.md`

| Now | Becomes |
|---|---|
| - Give a few sentences about what this is like for them before anything else. | - Before anything else, give a few sentences that show you understand what they told you, using their own words for how it feels. Offer a feeling they didn't name only as a possibility, and only when it helps. |
| "That sounds tiring, and it's your home, so there's no getting away from it. | "It's your home, so there's no getting away from it. |
| "I can see why you feel torn. You love your sister, you feel guilty saying no, and you can already feel what another week like this will cost you. | "You love helping her, you're exhausted, and saying no feels awful. |
| …would that feel okay, or would the guilt still be there?" | …would that feel okay, or would it still feel awful?" |

- [ ] **Step 1: Update and add the tests in `test_prompts.py`**

Replace the two assertions at ~537-538 (`"Never state a feeling they didn't name."` and the `offer it as a possibility…` string) with:

```python
    assert "Use the feeling they named, in their own word: if they said angry, say angry" in CHAT
    assert '"I wonder if…", "Could it be…", "Maybe…", or an observation that leaves room' in CHAT
    assert "When nothing needs interpreting, don't interpret" in CHAT
    assert "Tentative wording is for a reading, not the opening of every reply." in CHAT
```

Replace `MUHAMMAD_AFTER` with the four new Plain lines (comment: muhammad's lines from 2026-11-24, their Plain side rewritten by him on 2026-11-25 to his three principles):

```python
MUHAMMAD_AFTER = (
    "Maybe the words are the harder part, because they're the thing you can't take back.",
    "You know you don't want to treat him that way, and you've said those things anyway. Is that what's been bothering you?",
    "I wonder if you're worried you hurt him.",
    "You haven't talked since, on top of what was said. Is that making it harder to move past what happened?",
)
```

Add to the line tuple of `test_no_example_states_a_feeling_they_did_not_name`: `"clearly upset you"`, `"Being turned down would sting"`, `"I can see why you're frustrated"`, `"made it difficult to refuse"`, `"That sounds tiring"`, `"I can see why you feel torn"`, `"would the guilt still be there"`, `"You're frustrated because"`, `"You're worried about making the wrong decision"`, `"the specific frustration"`.

Add:

```python
def test_examples_name_back_the_feeling_they_named():
    """muhammad, 2026-11-25: angry stays angry; exhausted and awful are never reread as guilt."""
    assert 'MANI: "You\'re angry with him. What did he do?"' in CHAT
    assert '"You love helping her, you\'re exhausted, and saying no feels awful.' in VOICES["supportive"]
    assert "After they said they're fed up:" in VOICES["directive"]
```

- [ ] **Step 2: Run, expect FAIL** — `cd backend && $PY -m pytest tests/unit/test_prompts.py -q`

- [ ] **Step 3: Make the replacements above.**

- [ ] **Step 4: Run `tests/unit`, expect all PASS** — `cd backend && $PY -m pytest tests/unit -q` (style-word guard, voice field guard and `test_no_example_shows_what_a_rule_forbids` included). Then the full suite once: `$PY -m pytest -q`.

- [ ] **Step 5: Commit** — `git commit -- backend/content/prompts/mani-chat.md backend/content/prompts/voice-directive.md backend/content/prompts/voice-supportive.md backend/tests/unit/test_prompts.py` with subject "Examples name back the feeling they named, offer one they didn't, and ask when nothing needs reading" and the Co-Authored-By line.
