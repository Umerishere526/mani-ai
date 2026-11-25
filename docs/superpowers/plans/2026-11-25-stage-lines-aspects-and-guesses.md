# One stage line per reply, questions from another aspect, guesses as "I wonder": Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** In every style, a reply says at most the line of the stage the set reaches, asks from a different aspect or another person's point of view instead of the client's wording, and offers a guess as "I wonder…" rather than as fact.

**Architecture:** Code removes stage lines that do not belong after `decide` has set the stage (one function in `check.py`, called from `turn._apply`). The other two fixes are wording in the shared writer prompt, the framework guide's framing of the client's questions, and two overseer checks; every style reads all of them.

**Tech Stack:** FastAPI backend, Python 3.14, pytest; prompts seeded from `backend/content/prompts/` by `scripts/seed.py`.

**Spec:** `docs/superpowers/specs/2026-11-25-stage-lines-aspects-and-guesses-design.md`

All paths are in the worktree `/Users/mac/Desktop/mani-ai-overseer`, branch `feat/overseer-and-style-writers`. It has no venv of its own: run Python with `/Users/mac/Desktop/mani-ai/backend/.venv/bin/python` from `backend/` (same requirements; nothing is installed as a package, so the worktree's code runs). Below, `PY` means that path.

## Global Constraints

- Every fix holds in Directive, Supportive and Reflective; rules go into `mani-chat.md`, `overseer.md`, `facts.py` or `check.py`/`turn.py`. Voice files change only by Task 4: muhammad's first replies for their style, and Directive's two-part question.
- Mani never states a feeling they didn't name, in any style; "That sounds [unnamed feeling]" counts as stating it (muhammad, 2026-11-25).
- Directive may ask a two-part question about one thing when it makes sense, not every reply; never two questions about different things. Every other style keeps one question (muhammad, 2026-11-25).
- Code's stage guarantees do not change: `decide.stage_of` and `decide._started` are untouched.
- Nothing else about how Mani talks changes: the B and C questions muhammad liked, the insights joining two things they said, length, voice, flow after a set.
- `content/frameworks/abcde.md` and `thought_reframe.md` are not edited.
- No phrase list judges the person's words (Decision in force); the stage-line function reads only Mani's own reply.
- Prompt examples never reuse the two test chats' situations (a friend breaking a work policy; a brother asking for money) or the phrase "weighing on you".
- Prompt and model changes are tested in the browser and read blind in Claude Code, never through the eval. The live replay is paid: muhammad says yes first.
- Records (Decisions in force in `backend/PORT-STATUS.md`) are muhammad's to word: show the exact text and wait.
- Every code file keeps its `ABOUTME:` header; comments say what and why, never history.

## Review Focus

1. The writer reports a stage two ahead: code holds the set one stage on, the draft carries the later stage's line and not the entered one. Expected: the later line goes and the entered stage's line opens the reply. Test in Task 1.
2. The writer's line differs from the intro by a word ("B is for Beliefs." where the intro is "B is for Belief.", as in the brother chat). Expected: recognised by its letter and kept or removed like the intro. Test in Task 1.
3. The entered stage's line said twice in one reply. Expected: kept once. Test in Task 1.
4. A reply with no set running and none started (an offer, a plain chat reply) that mentions "A is for…". Expected: untouched; the existing send-back for a stage named with no set handles it. Test in Task 1.
5. A line removed from the middle of a paragraph. Expected: no double space, no empty paragraph, the paragraph break of the removed line's own paragraph gone. Test in Task 1.

---

### Task 1: Code keeps only the line of the stage the set reaches

**Files:**
- Modify: `backend/mani/chat/check.py` (beside `_STAGE_LINE`, ~line 75)
- Modify: `backend/mani/chat/turn.py` (`_apply`, after `text = americanize(without_dashes(text)).strip()`, ~line 322)
- Modify: `.claude/BACKEND.md` (the `chat/` paragraph, where `check.py`'s send-backs are described)
- Test: `backend/tests/unit/test_check.py`, `backend/tests/integration/test_turn.py`

**Interfaces:**
- Produces: `check.one_stage_line(text: str, entered: str | None) -> str`. `entered` is the line of the stage the set reaches this turn (e.g. `"B is for Belief."`), or `None` when the set stays on its stage. Returns the text with every stage line (`_STAGE_LINE`, matched per sentence) removed except the first one whose prefix (`"B is for"`, `"Step 3 is"`) matches `entered`'s; when `entered` is given and no such line is in the text, `entered` opens the reply as its own paragraph.
- Consumes: `techniques.line_of(framework, stage)`, `techniques.stages_of(framework)`, `Decision.technique` (`TechniqueState` with `outcome`, `phase`; `None` when the set's row does not change).

- [ ] **Step 1: Write the failing unit tests in `test_check.py`**

```python
BROTHER_START = ("A is for Activating Event. He keeps asking and has never paid it back. That's the situation we're "
                 "looking at.\n\nB is for Beliefs. You've already put it into words: if you keep giving, he'll never "
                 "stand on his own.\n\nC is for Consequences. What does believing that do to you when he asks?")

def test_only_the_entered_stage_line_is_kept():
    assert one_stage_line(BROTHER_START, "A is for Activating Event.") == (
        "A is for Activating Event. He keeps asking and has never paid it back. That's the situation we're looking "
        "at.\n\nYou've already put it into words: if you keep giving, he'll never stand on his own.\n\nWhat does "
        "believing that do to you when he asks?")

def test_a_line_worded_differently_is_known_by_its_letter():
    assert one_stage_line("B is for Beliefs. You said so. What happens next?", "B is for Belief.") == (
        "B is for Beliefs. You said so. What happens next?")

def test_staying_on_a_stage_keeps_no_line():
    assert one_stage_line("So it's every week. A is for Activating Event. When did it start?", None) == (
        "So it's every week. When did it start?")

def test_a_later_line_goes_and_the_entered_line_opens_the_reply():
    assert one_stage_line("You said it. C is for Consequences. What does it cost you?", "B is for Belief.") == (
        "B is for Belief.\n\nYou said it. What does it cost you?")

def test_the_entered_line_said_twice_is_kept_once():
    assert one_stage_line("B is for Belief. You said it. B is for Belief. What next?", "B is for Belief.") == (
        "B is for Belief. You said it. What next?")

def test_thought_reframe_step_lines_are_stage_lines():
    assert one_stage_line("Step 2 is Name the Thought. Step 3 is Explore What Makes the Thought Feel True. "
                          "What makes it feel true?", "Step 2 is Name the Thought.") == (
        "Step 2 is Name the Thought. What makes it feel true?")
```

- [ ] **Step 2: Run them and see them fail**

Run: `cd backend && $PY -m pytest tests/unit/test_check.py -k "stage_line or letter or staying or later_line or twice or thought_reframe" -v`
Expected: FAIL, `one_stage_line` cannot be imported.

- [ ] **Step 3: Implement `one_stage_line(text: str, entered: str | None) -> str` in `check.py`**

Split each paragraph (`\n\n`) into sentences with `_SENTENCE`, drop the stage-line sentences that are not the first match for `entered`'s prefix, rejoin with single spaces, drop paragraphs left empty. Docstring cites the brother chat of 2026-11-25 (three lines in one reply while the set stood at A).

- [ ] **Step 4: Run the unit tests and see them pass**

Run: `cd backend && $PY -m pytest tests/unit/test_check.py -v`
Expected: all PASS, including the existing ones.

- [ ] **Step 5: Write the failing integration tests in `test_turn.py`** (next to `test_give_me_a_tool_starts_the_set`, same fixtures and helpers: `model`, `said`, `WARM_UP`, `PUSHOVER`, `start`, `warm_up`, `send`)

```python
async def test_the_reply_that_starts_the_set_says_only_the_first_stage_line(alice, model):
    """muhammad's brother chat, 2026-11-25: the start said A's, B's and C's lines while the set stood at A."""
    model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER),
          said("A is for Activating Event. It keeps happening. B is for Belief. You said it. "
               "C is for Consequences. What does it do to you?", stage="consequence"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    turn = await send(alice, thread.id, "Give me a tool")
    assert turn.content == "A is for Activating Event. It keeps happening. You said it. What does it do to you?"
    assert (await technique_of(alice, thread.id)).phase == "activate"

async def test_a_reply_with_no_set_keeps_its_text(alice, model):
    model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    turn = await send(alice, thread.id, "i feel like a pushover")
    assert turn.content == "Lead-in."
```

- [ ] **Step 6: Run them and see the first fail**

Run: `cd backend && $PY -m pytest tests/integration/test_turn.py -k "only_the_first_stage_line or no_set_keeps" -v`
Expected: the first FAILS (content holds all three lines); the second passes.

- [ ] **Step 7: Call it in `turn._apply`**

Only when the text is the reply's own (not `judgment.pausing`, not `decision.end_check`) and a set is running before this turn or `decision.technique` is ACCEPTED at a stage: `entered` is `line_of(framework, decision.technique.phase)` when `decision.technique` is ACCEPTED, its phase is in `stages_of(framework)` and differs from `running.phase` (or no set was running); otherwise `None`. The framework comes from `config.registry` by the technique's `framework_id`. Keep the call in a small helper in `turn.py` so `_apply` grows by two lines.

- [ ] **Step 8: Run the whole backend suite**

Run: `cd backend && $PY -m pytest -q`
Expected: all pass, output clean.

- [ ] **Step 9: One sentence in `.claude/BACKEND.md`** where `check.py` is described: after the move is decided, code keeps only the line of the stage the set reaches and removes any other stage's line from the reply.

- [ ] **Step 10: Commit**

```bash
git add backend/mani/chat/check.py backend/mani/chat/turn.py backend/tests/unit/test_check.py backend/tests/integration/test_turn.py .claude/BACKEND.md
git commit -m "A reply says only the line of the stage the set reaches; code removes any other stage's line"
```

### Task 2: The shared prompt stops sending the writer to the next stage's line

**Files:**
- Modify: `backend/content/prompts/mani-chat.md:604`
- Test: `backend/tests/unit/test_prompts.py`

- [ ] **Step 1: Failing test**

```python
def test_a_reply_says_one_stage_line_and_never_runs_into_d():
    """muhammad, 2026-11-25: the start of a set said A's, B's and C's lines in one reply."""
    assert "move on to the next stage's line and question in the same reply" not in CHAT
    assert "A reply says at most one stage's line" in CHAT
    assert "never into D's work before D's line" in CHAT
```

- [ ] **Step 2: Run, expect FAIL** — `cd backend && $PY -m pytest tests/unit/test_prompts.py -k one_stage_line -v`

- [ ] **Step 3: Edit line 604.** Its last sentence becomes, exactly:

> Once the chat holds what the stage needs, it is answered: ask nothing more about it, and say what you understood in one short line. A reply says at most one stage's line, the line of the stage you reach: you may go on to what is still missing without a later stage's line, never into D's work before D's line.

- [ ] **Step 4: Run `tests/unit/test_prompts.py`, expect all PASS** (`test_a_stage_the_chat_already_answers_is_not_dug_into` still finds "ask nothing more about it").

- [ ] **Step 5: Commit** — `git add backend/content/prompts/mani-chat.md backend/tests/unit/test_prompts.py && git commit -m "The shared prompt says one stage line per reply and never runs into D"`

### Task 3: Questions come from another aspect or another person, built from their details

**Files:**
- Modify: `backend/content/prompts/mani-chat.md` (6.1 after "Never make the person repeat their story.", line 597; and line 1164)
- Modify: `backend/mani/chat/facts.py` (`framework_guide` ~line 61; `CONFUSED_FACT` line 28)
- Modify: `backend/content/prompts/overseer.md` (the **Circling** list, ~line 161)
- Test: `backend/tests/unit/test_prompts.py`, `backend/tests/unit/test_facts.py:259`

- [ ] **Step 1: Failing tests**

```python
# test_prompts.py
def test_a_question_comes_from_another_aspect_or_another_persons_view():
    """muhammad, 2026-11-25: questions close to the client's lists sounded as if Mani forgot what they said."""
    assert "from a different aspect of it, or from another person's point of view" in CHAT
    assert "built from the details they gave" in CHAT
    assert "If she knew how much this was bothering you, what do you think she'd want you to do?" in CHAT

def test_the_overseer_sends_back_a_question_that_could_be_asked_of_anyone():
    circling = OVERSEER["content"][OVERSEER["content"].index("**Circling**"):]
    assert "could be asked of anyone at this point" in circling

# test_facts.py, replacing the "Example questions" assertion at line 259
assert "never ask in these words" in painful and "Example questions" not in painful
```

- [ ] **Step 2: Run, expect FAIL** — `cd backend && $PY -m pytest tests/unit/test_prompts.py tests/unit/test_facts.py -k "another_aspect or asked_of_anyone or painful" -v`

- [ ] **Step 3: Edit the four places, with this text exactly**

`mani-chat.md` 6.1, a new bullet after "Never make the person repeat their story.":

> - When you need to ask about something they already told you, never ask it the way they answered it. Ask from a different aspect of it, or from another person's point of view, built from the details they gave. For someone whose manager has backed them for years and now wants them to cover her mistake: "If she knew how much this was bothering you, what do you think she'd want you to do?" or "If a colleague had asked you to cover the same mistake, what would you do?"

`mani-chat.md` line 1164 becomes:

> When they ask what you meant, ask again in one short plain sentence about their situation, built from the details they gave, never a question they already answered, with no apology and no comment on your wording.

`facts.py` `CONFUSED_FACT` becomes: `"They didn't understand your last reply. Ask again in one short plain sentence about their situation, built from the details they gave, never a question they already answered, with no apology and no comment on your wording."`

`facts.py` `framework_guide`, the question-bank lead-in becomes: `" What this stage looks for, in the client's questions (never ask in these words: ask from their details, from a different aspect or another person's point of view, and only for what the chat doesn't hold): "`

`overseer.md` **Circling**, a new bullet after "it asks for something they already told Mani, or that their words already make plain;":

> - its question could be asked of anyone at this point: it is not built from the details they gave, or it asks what they answered from the same side, where a different aspect or another person's point of view would show Mani remembers;

- [ ] **Step 4: Run `tests/unit` and `tests/integration/test_turn.py`, expect all PASS** — `cd backend && $PY -m pytest tests/unit tests/integration/test_turn.py -q`

- [ ] **Step 5: Commit** — `git add backend/content/prompts/mani-chat.md backend/content/prompts/overseer.md backend/mani/chat/facts.py backend/tests/unit/test_prompts.py backend/tests/unit/test_facts.py && git commit -m "Questions come from another aspect or another person's view, built from their details, never in the client's words"`

### Task 4: A feeling they didn't name is offered, never stated; each style gets muhammad's first replies; Directive's two-part question

**Files:**
- Modify: `backend/content/prompts/mani-chat.md` (3.1: the rule after line 96, and the examples at lines 100-106; the emotional-impact examples at lines 245-253; line 1019)
- Modify: `backend/content/prompts/voice-directive.md` (Questions, ~line 45; line 53; "How these moments sound")
- Modify: `backend/content/prompts/voice-supportive.md`, `backend/content/prompts/voice-reflective.md` ("How these moments sound")
- Modify: `backend/content/prompts/overseer.md` (`plain` item 4, ~line 229; the Directive line under "# Style", ~line 259)
- Test: `backend/tests/unit/test_prompts.py`

**Step 3 text, exactly (muhammad approved every example line on 2026-11-25):**

`mani-chat.md` 3.1, a new paragraph after "When someone opens with a feeling, acknowledge it specifically and ask what has been happening.":

> Never state a feeling they didn't name. Say back what they told you plainly, and use their own word for a feeling when they gave one. Anything you add that they did not say, what it feels like for them, what it is like or why, offer it as a possibility: "I wonder if…", "That makes me think…", "Maybe…". "That sounds disappointing" still names a feeling for them. Vary the opening, and never use the same one twice running. Two things they said, put side by side, stay a plain statement.

`mani-chat.md` 3.1 examples: remove the first two User/MANI pairs (overworked; failed again). Keep "I'm angry with my brother." and its reply. `mani-chat.md` emotional-impact examples: remove both pairs (canceled plans; meeting) and the "For example:" line before them; the sentences around them stay.

`mani-chat.md` line 1019 becomes:

> Ask one question at a time. A two-part question your voice allows counts as one.

`voice-directive.md` Questions, a new bullet after "Focused without being interrogative…":

> - When it makes sense, and not on every reply, a question can come in two parts about one thing, the second following from the first: "What happened this time? And what makes it feel like another failure?" That is still your one question. Never two questions about different things.

`overseer.md` Directive style line becomes:

> - Directive: it runs long, cushions every line, or asks one question after another without leading anywhere. A two-part question about one thing, now and then, is Directive's; two questions about different things, or two parts on every reply, are not.

`overseer.md` `plain` item 4 becomes:

> 4. a feeling they didn't name, or a guess about what something is like for them, stated where it should be offered as a possibility ("I wonder if…", "That makes me think…"), including "That sounds [a feeling they didn't name]" and a general line about what it is like for them;

Each voice file, in "How these moments sound", a new block placed first, introduced as `First replies, for five different people:` with each person's message and the reply. In `voice-directive.md` this replaces the line-53 bullet ("A first reply to a feeling: …"); the rest of its "someone who keeps saying yes" bullets stay.

| Their message | Directive | Supportive | Reflective |
|---|---|---|---|
| "I feel overworked and underappreciated." | "Are you being asked to do more than you can reasonably manage?" | "Putting in so much effort and not feeling appreciated for it. I wonder if it's been frustrating. What's been happening at work?" | "It sounds like you're putting a lot into your work but aren't seeing that effort recognized. Has something happened recently that's made you feel this way?" |
| "I feel like I've failed again." | "What happened this time? And what makes it feel like another failure?" | "I'm sorry it feels like that again. What happened this time?" | "'Again.' I wonder if the previous setbacks are making this one harder to deal with. What happened?" |
| "My friend canceled our plans again." | "What's bothering you most about it?" | "It keeps happening. How are you feeling about your friend canceling again?" | "The fact that it's happened again seems important here. Is it the canceled plans themselves, or what you feel it says about your friendship?" |
| "I feel embarrassed about what happened in the meeting." | "Which part of the meeting are you finding hardest to get past?" | "That sounds embarrassing. What happened in the meeting?" | "Something about that meeting seems to have stayed with you. Is it something you said, how people reacted, or something else?" |
| Someone who says yes to everyone at work: "I feel overworked and underappreciated." | "Are you taking on work even when you don't have the capacity? What's making it difficult to say no?" | "I wonder if you're worn out. Are you finding yourself taking on more work than you actually have time for?" | "I wonder if saying yes to everyone has left you doing more than people realize. Is that what's been happening?" |

The voice files' closing line ("These lines are about someone else. Never reuse their words or their details…") stays. Do not add a test or note that forbids two voice files sharing a situation: muhammad dropped that rule.

- [ ] **Step 1: Failing tests**

```python
FIRST_REPLIES = {
    "directive": ("Are you being asked to do more than you can reasonably manage?",
                  "What happened this time? And what makes it feel like another failure?"),
    "supportive": ("I'm sorry it feels like that again. What happened this time?",
                   "That sounds embarrassing. What happened in the meeting?"),
    "reflective": ("'Again.' I wonder if the previous setbacks are making this one harder to deal with. What happened?",
                   "Something about that meeting seems to have stayed with you."),
}

def test_a_feeling_they_did_not_name_is_offered_never_stated():
    """muhammad, 2026-11-25: "Being stuck between options can wear you down…" stated what they never said."""
    assert "Never state a feeling they didn't name." in CHAT
    assert 'offer it as a possibility: "I wonder if…", "That makes me think…", "Maybe…"' in CHAT
    assert "Two things they said, put side by side, stay a plain statement." in CHAT

def test_each_voice_has_muhammads_first_replies():
    for style, lines in FIRST_REPLIES.items():
        for line in lines:
            assert line in VOICES[style], (style, line)

def test_no_example_states_a_feeling_they_did_not_name():
    for name, text in WRITER_TEXTS.items():
        for line in ("can be frustrating. What's been happening", "can be discouraging, especially when",
                     "can feel disappointing, especially when", "in front of everyone can be uncomfortable",
                     "That must have been uncomfortable", "That's disappointing, especially"):
            assert line not in text, (name, line)

def test_directive_may_ask_a_two_part_question_about_one_thing():
    """muhammad, 2026-11-25: a two-part question when it makes sense, not always; never two about different things."""
    assert "not on every reply, a question can come in two parts about one thing" in VOICES["directive"]
    assert "Never two questions about different things." in VOICES["directive"]
    assert "A two-part question your voice allows counts as one." in CHAT
    assert "two questions about different things, or two parts on every reply, are not" in OVERSEER["content"]

def test_the_overseer_reads_an_unnamed_feeling_as_stated():
    assert '"That sounds [a feeling they didn\'t name]"' in OVERSEER["content"]
```

- [ ] **Step 2: Run, expect FAIL** — `cd backend && $PY -m pytest tests/unit/test_prompts.py -k "did_not_name or first_replies or two_part or unnamed_feeling" -v`

- [ ] **Step 3: Edit with the text above.**

- [ ] **Step 4: Run `tests/unit`, expect all PASS** — `cd backend && $PY -m pytest tests/unit -q`. The leak guard (the shared prompt names no style; no voice file holds a field, stage or action) must still pass: the shared prompt's new line says "your voice", never a style's name.

- [ ] **Step 5: Commit** — `git add backend/content/prompts/mani-chat.md backend/content/prompts/voice-directive.md backend/content/prompts/voice-supportive.md backend/content/prompts/voice-reflective.md backend/content/prompts/overseer.md backend/tests/unit/test_prompts.py && git commit -m "A feeling they didn't name is offered, never stated; each style has muhammad's first replies; Directive may ask a two-part question about one thing"`

### Task 5: Live replay in all three styles, records and journal

**Files:**
- Create: `docs/reviews/2026-11-25-stage-lines-aspects-guesses-live-test.md`, transcripts in `docs/reviews/2026-11-25-stage-lines-live-test/`
- Modify (after muhammad's OK on the text): `backend/PORT-STATUS.md` Decisions in force, "Inside a set the set starts at its first stage…"
- Modify: `mani-vault/Journal/verifier-and-questions-2026-11-25.md` or a new note

- [ ] **Step 1: Full suite and seed** — `cd backend && $PY -m pytest -q` (clean), then `$PY scripts/seed.py`. The running dev server picks up the prompts when its cache expires; restart it to be sure.

- [ ] **Step 2: Ask muhammad for the paid run.** Six chats: his friend chat and brother chat, each in Directive, Supportive and Reflective, replaying his own messages in the chat-tester at http://localhost:8501 through Playwright, adapting a message only where Mani's reply makes his next line not fit. Wait for yes.

- [ ] **Step 3: Run the six chats, save the transcripts and each thread's `scripts/trace.py --thread <id>` output.**

- [ ] **Step 4: Blind read in Claude Code** (a reviewer that sees only the transcripts): per chat, count (a) replies with more than one stage line, (b) stage lines said twice across the chat, (c) questions that ask for what they told or read as forgotten, (d) guesses stated as fact, (e) "I wonder"-type openers used twice running; and check the must-not-change list: B and C questions of the kind he liked, insights joining two things they said, length per style, the after-set flow. Write it up in the review file.

- [ ] **Step 5: Show muhammad the review and the new wording of the Decision in force.** Proposed replacement for its sentence "A stage the chat already answered still gets its own reply with its line: Mani says what they told in one short line and moves on without asking about it again.":

> A reply says at most one stage's line, the line of the stage the set reaches, and code removes any other stage's line (`check.one_stage_line`, muhammad 2026-11-25); a stage the chat already answered is said back in one short line, never asked about again, and the reply may go on to what is still missing without a later stage's line, never into D.

And for "A reply asks a question only when it helps, and never more than one", the bold line becomes:

> **A reply asks a question only when it helps, and never more than one; in Directive, now and then, that one question may come in two parts about one thing, the second following from the first, never two questions about different things** (muhammad, 2026-11-17; the two-part question, 2026-11-25).

Write them only after his OK.

- [ ] **Step 6: Journal** — the cause of each fault, what was changed, the replay's numbers, and a `failed:` line for anything that did not hold.

- [ ] **Step 7: Commit** the review, the transcripts, the record (if approved) and the journal note, by path.
