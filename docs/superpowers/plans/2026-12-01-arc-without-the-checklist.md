# The Arc Without the Checklist Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or
> superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make natural conversations score 4 to 5 in every one of Lolly's phases by correcting the conversation
design the live test showed to be at fault, and fix the four bugs from the review of PR 65.

**Architecture:** The phases after the framework stop depending on it: every conversation gets the offer (Phase 2)
and can reach practical, effectiveness and one conclusion. Phase 1 loses its three-box checklist: the model offers
when it understands her three (context, emotional impact, underlying problem), held by one floor and one "offer is
owed" line, both counted over the whole thread. An offer survives one typed reply. Her safety sequence outranks the
older pause rule.

**Tech Stack:** Python 3.14, FastAPI, Pydantic, asyncpg, pytest; content seeded by `backend/scripts/seed.py`.

**Spec:** `docs/superpowers/specs/2026-12-01-arc-without-the-checklist-design.md` (it corrects
`2026-12-01-lolly-threshold-standard-design.md`; where they differ, the newer one wins). Evidence:
`docs/reviews/2026-12-01-threshold-standard-live-test.md` and the ratings beside it.

## Global Constraints

- Branch `feat/lolly-threshold-standard` (PR 65, already pushed by muhammad). Commit by path; never push, merge or
  open a PR: muhammad pushes.
- Backend only. One model call per turn. Every style and phase system prompt under 20,000 characters with the longest
  summary (the size test in `tests/unit/test_facts.py`).
- Her button labels and fixed texts stay exactly as built. No new buttons.
- No per-turn list of things still to learn, and no required question order, anywhere in prompts or facts.
- Counts of the person's messages are for the whole thread, never the trimmed window.
- A safety turn held by code changes no phase and makes no offer; nothing is sent after the pausing reply.
- muhammad's records (`backend/PORT-STATUS.md`, `docs/client/requirements.md`) and anything sent to Lolly are written
  only after he has seen the exact text (Task 7 stops for that). No eval is written or run; eval files are touched
  only where a unit test forces a text sync, and each touch is listed in the report.
- ABOUTME headers; no temporal words in names or comments; tests use fakes from real interfaces and assert
  behaviour; failing test first; clean output. Commit messages end with
  `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`.
- Tests: `cd backend && source .venv/bin/activate && pytest tests/unit -q`; with local Supabase,
  `python scripts/seed.py` then `pytest tests/integration -q`.

## Review Focus

1. A person who never taps: every reply to the offer is typed prose. The offer shows twice at most, then the
   conversation still reaches practical, effectiveness and the conclusion. Test in Task 2.
2. A conversation longer than the context window: the floor, the owed line and the safety window still count
   correctly. Test in Task 1.
3. "Yes that plan works, bye": the effectiveness question is not marked asked; on return it can still be asked. Test
   in Task 3.
4. The disclosure "I'm thinking of ending it" arriving while an earlier safety question is unanswered: 988 and her
   plan question go out, no pause. Test in Task 4.
5. The model never sets `ready_for_steps` after Keep chatting: a plan agreed in `understand` still opens the
   effectiveness check. Test in Task 1.

---

### Task 1: The arc, the offer rule and the whole-thread count

**Files:**
- Modify: `backend/mani/chat/phase.py`, `reply.py`, `record.py`, `decide.py`, `facts.py`, `turn.py`
- Test: `backend/tests/unit/test_phase.py`, `test_decide.py`, `test_facts.py`; `backend/tests/integration/test_turn.py`

**Interfaces:**
- Removed: `Signals.problem_clear`, `cost_known`, `wants_change`; record keys `SIGNALS`, `CLEAR_SINCE`;
  `phase.kept`, `phase.missing`, `phase.offer_due`, `phase.ready_to_offer`, `OFFER_CEILING`; `phase.FREE`; the facts
  lines "Still to learn…", `OFFER_DUE` in its ceiling form.
- `Signals` gains `ready_for_steps: bool` ("you understand their situation, its emotional impact and the problem
  underneath, and they want to move on it") and `framework_barred: bool` ("the only thing left to examine would be
  whether abuse, threats, or a medical, legal or financial danger was real").
- `phase.AFTER = "after"` replaces `FREE` for a concluded conversation that goes on. Record keys
  `OFFER_MADE = "offer_made"` (true once an offer's buttons went out) and `OFFER_BARRED = "offer_barred"`.
- `turn.person_messages(ctx) -> int`: from `ctx.thread.message_count` (the stored whole-thread count), not the
  window: `(message_count - OPENING_MESSAGES) // 2 + 1`. `_person_messages(history)` is deleted.
- `decide.OFFER_FROM_MESSAGE = 5`; `decide.OFFER_OWED_FROM = 8`.
- `decide._offer` accepts `action: offer` when: no set running, open or completed; not guarded; safety was clear on
  each of their last three messages (`record` key `SAFE_SINCE`, the person-message count at which safety last
  returned to clear, written by `turn._updates`); `person_messages >= 5`; and, after a set-aside or decline, only
  with a typed label (Task 2) or `asks_for_framework`.
- `phase.after_turn(...)`: `understand` → `practical` when a set finished, or when `ready_for_steps` and
  (`OFFER_MADE` or `OFFER_BARRED`); in `understand` with `OFFER_MADE` or `OFFER_BARRED`, `plan_agreed` goes straight
  to `effectiveness`. Without either, `ready_for_steps` and `plan_agreed` move nothing (trace `refused: "steps"`).
  `framework_barred` sets `OFFER_BARRED`. Guarded turns change nothing.
- `facts.phase_lines` in `understand`: the phase line; before the 5th message "No offer can be made yet."; from the
  5th while no offer was made and none is barred "Introduce the framework before any practical steps, when you can
  say why it fits them."; from the 8th "Introduce the framework in this reply."; after a set-aside the existing
  on-ask line. Never on a held turn.

- [ ] **Step 1: Failing tests.** `test_phase.py`: understand→practical on `ready_for_steps` with `offer_made`; no
  move without it (refused); `plan_agreed` in understand with `offer_made` enters effectiveness (Review Focus 5);
  `framework_barred` lets understand move on; a concluded conversation is `after`. `test_decide.py`: offer refused at
  the person's 4th message, accepted at the 5th; refused within three messages of a safety worry. `test_facts.py`:
  the three understand lines at messages 4, 5 and 8, none on a held turn; no "Still to learn" anywhere.
  `test_turn.py`: a thread with `message_count` 61 and a 10-message window counts 30 person messages (Review
  Focus 2).
- [ ] **Step 2: Run them; see them fail.**
- [ ] **Step 3: Implement,** deleting the removed names and every reader (grep `mani/`, `content/`, `tests/`).
- [ ] **Step 4: Run** unit, re-seed, integration.
- [ ] **Step 5: Commit.**

### Task 2: The offer survives a typed reply

**Files:**
- Modify: `backend/mani/chat/taps.py`, `decide.py`, `facts.py`, `turn.py`, `record.py`
- Test: `backend/tests/unit/test_taps.py`, `test_decide.py`; `backend/tests/integration/test_turn.py`

**Interfaces:**
- `taps.typed_label(content: str) -> str | None`: the whole message, trimmed of spaces and end punctuation,
  case-insensitive, equal to `Try it`, `Tell me more`, `Keep chatting` or `Start ABCDE` (the registry's start
  labels); "let's try it now" is None.
- `taps.tap_event` treats a typed label like a tap whatever the last reply's buttons were: `Try it`/`Start …` start
  the framework when an offer is open **or** was set aside (and none was completed); `Tell me more` explains;
  `Keep chatting` sets aside.
- An open offer answered with neither a label nor `action: stop`: kept open once. `Decision.kept_open = True`, the
  reply goes out with the same offer buttons, the technique row keeps its phase with `at_message_count` updated,
  record key `OFFER_KEPT = "offer_kept"`. A second such reply sets it aside (`SET_ASIDE`, phase `understand`).
- One meaning of "open offer" for facts and decide (`decide.offer_live`), which closes the final review's
  lapsed-offer finding: a row whose buttons were not under MANI's last reply is retired at the start of the turn.
- After Keep chatting or a set-aside the framework returns only on a typed label or `asks_for_framework`; the facts
  never tell the model to offer again.

- [ ] **Step 1: Failing tests:** typed "try it." starts; "Start ABCDE" typed after Keep chatting starts; prose under
  the offer keeps it open with the three buttons, a second prose reply sets it aside with no buttons; a turn after a
  safety exchange finds no open offer and no instruction to offer; Review Focus 1 as an integration test (prose,
  prose, then `ready_for_steps`, `plan_agreed`, `ready_to_conclude` scripted: phases understand → practical →
  effectiveness → conclusion, closing buttons once).
- [ ] **Step 2–4:** fail, implement, pass.
- [ ] **Step 5: Commit.**

### Task 3: The endings, and three PR 65 bugs

**Files:**
- Modify: `backend/mani/chat/decide.py`, `phase.py`, `facts.py`, `greeting.py`, `turn.py`, `check.py`
- Test: `backend/tests/unit/test_decide.py`, `test_greeting.py`, `test_facts.py`, `test_check.py`;
  `backend/tests/integration/test_turn.py`

**Interfaces:**
- PR 65 bug 1: the record enters `effectiveness` only when `feelings_buttons()` are the buttons actually stored with
  the reply. When a stop on the same turn shows the closing buttons instead, the phase stays `practical` with
  `plan_agreed` remembered (`PLAN_AGREED` key) so the check is asked if they return.
- PR 65 bug 3: a feelings answer with `signals.not_helped` records the framework in `unhelped` (and `finished`),
  not as completed; `rec.completed` excludes it; the facts give the step-back line only.
- PR 65 bug 4: `greeting.explanation` returns `framework.summary` when the style has no `steps`; no exception.
- A conclusion names only a title in the facts' list: when `reply.resource` is refused, the sentence of the text
  that names it is removed (`enforce` helper `without_sentence_naming(text, name)`), and the Library section line
  stands in ("the <Section> section of our Library") when the conversation has a section.
- `Decision.refused` becomes `list[str]` so a refused offer and a refused resource are both traced.
- `check.due` is false when the reply's question will be dropped (a typed stop, the conclusion).
- The effectiveness facts line says the conclusion follows only "when they say this helped or they are settled";
  with Feel the same or I'm not sure yet the reply asks what is still unresolved and the phase returns to
  `practical` (signal `not_helped` false, `ready_to_conclude` false).

- [ ] **Step 1: Failing tests** for each bullet, including Review Focus 3 (integration: "yes that works, bye" then a
  later message gets the effectiveness buttons) and "Feel the same" not concluding.
- [ ] **Step 2–4:** fail, implement, pass.
- [ ] **Step 5: Commit.**

### Task 4: Her safety sequence wins

> **Status 2026-12-02:** replaced. Tasks 4 and 4b stopped at the patch limit; muhammad then directed that safety follow her Master Safety Appendix and nothing more (commit 3cfd1395).

**Files:**
- Modify: `backend/mani/chat/worry.py`, `reply.py`, `turn.py`, `crisis.py`, `enforce.py`, the Safety section of
  `backend/content/prompts/mani.md`
- Test: `backend/tests/unit/test_worry.py`, `test_crisis_resources.py`; `backend/tests/integration/test_turn.py`

**Interfaces:**
- `worry.step`: with `ending_life` true, about themselves, and the plan question not asked in this worry, the
  outcome is `plan_question=True, pausing=False` whatever safety question was open before (except the question owed
  after a pause, which is asked first as built).
- `Safety.plan_stated: bool` ("their message states a plan, the means or a time for ending their life. False for
  thoughts with no plan"). With `plan_stated`, danger, about themselves or unset, and no help in place: the turn
  pauses with `CRISIS_RESPONSE`, on a first message too; the plan question is not asked.
- One question on a safety turn: whenever code adds a safety question (plan question, return check), question
  sentences are removed from the model's text; other guarded turns keep their last question only
  (`questions.last_question`). The test that expects two questions (`test_turn.py`, "Are you hurt?" then "Is anyone
  with you right now?") is changed to one.
- On a turn where code replaces the reply (pausing, return check, fixed outage text), `reply.notes` is replaced by a
  code line saying what was sent ("Code sent the crisis text and paused the chat."), so later turns do not read notes
  about a reply the person never saw.
- The core Safety bullets match, without growing the prompt.

- [ ] **Step 1: Failing tests:** Review Focus 4 (unit and integration); a first message with `plan_stated` pauses
  with her text and stores no buttons; `plan_stated` with `help_in_place` does not pause; a guarded turn sends one
  question; notes on a pausing turn are the code line; the size test still passes.
- [ ] **Step 2–4:** fail, implement, re-seed, pass.
- [ ] **Step 5: Commit.**

### Task 5: Phase 1 by her three, length, and the frustration cut

**Files:**
- Modify: `backend/content/prompts/phases.md`, `style_directive.md`, `style_reflective.md`, `style_supportive.md`,
  `mani.md` (reply-field notes for the changed signals), `backend/mani/chat/questions.py`
- Test: `backend/tests/unit/test_facts.py`, `test_questions.py`, `test_composer.py`

**Interfaces:**
- `phases.md` `## understand`: her sentence ("gather relevant context, understand the emotional impact, and
  identify the underlying problem"), said as what to understand, not a list to tick: what is happening and what they
  have tried or fear; how it affects them (her question is "how is this affecting you personally?"); what is
  underneath. One purposeful question per reply from what they bring; never the same question twice; never "what
  does it cost you". Then: introduce the framework when you can say why it fits them, in the reply that answers
  them, naming what it will help with; it is always introduced before practical steps.
- `## practical` keeps her two cadence rules and adds: say the plan once; never recap it in later replies.
- Each style file's preamble gets one length line: most replies are two to four sentences and one question; the
  practical options reply and the conclusion may be longer; never a second paragraph that explains the first.
  Directive's exemplars are her replies (already there); remove any exemplar longer than 70 words.
- `questions.silenced_by` no longer silences `frustrated`; `wants_to_stop` still does. `## feelings` and the step-
  back facts line ask for the one question that turns back to what is unresolved.
- No mention of `problem_clear`, `cost_known`, `wants_change` or "cost" as a thing to learn.

- [ ] **Step 1: Failing tests:** the understand section contains her three and none of the removed names or "what
  does it cost"; each style preamble has the length line; a reply after `frustrated` keeps its question, after
  `wants_to_stop` loses it; every style and phase under 20,000 characters.
- [ ] **Step 2–4:** fail, write, re-seed, pass.
- [ ] **Step 5: Commit.**

### Task 6: Whole-branch check before the records

**Files:** none new.

- [ ] **Step 1:** Run the full suite after a re-seed (`pytest -q`); grep `mani/`, `content/`, `tests/` and
  `chat-tester/` for every removed name (Task 1's list, `FREE`, `free`); confirm none.
- [ ] **Step 2:** Dispatch the whole-branch review of this plan's range (the controller does this per the
  subagent-driven process), with the ledger's deferred minors.

### Task 7: muhammad's records and the note for Lolly (review gate)

**Files:**
- Create: `docs/superpowers/specs/2026-12-01-record-text-for-the-arc.md`
- Modify (only after muhammad approves): `backend/PORT-STATUS.md`, `docs/client/requirements.md`,
  `mani-vault/Journal/` (a note for this change; the supersession line on `lolly-threshold-standard-2026-12-01` for
  the parts replaced), `handoff.md`

- [ ] **Step 1: Draft, in the new file:**
  - Decisions in force entries (bold line, `Because … (2026-12-01).`, pointers) for: the offer is always made in
    Workplace and Personal, from their 5th message, owed at the 8th; Keep chatting skips the framework and the
    conversation goes on to practical, effectiveness and the conclusion; the offer survives one typed reply; her
    labels typed exactly act; the endings (a stop shows the close once; the effectiveness check only when its
    buttons go out); her safety sequence outranks the older pause rule, a stated plan pauses at once, a safety turn
    asks one question; plus the entries Tasks 4 to 8 of the first plan left unrecorded (final review I6), the
    "to build" pointers now built, D25/D27/D29 naming code that does not exist, the status header, the D38 pointer
    (keep or revert), and the retirement of the frustration cut.
  - The release note: seed with the deploy, in one window.
  - The eval items for his choice (we write no evals): cases TC-04, TC-05 and `rule-stage-line` describe the removed
    flow; `evals/run_eval.py` builds the old prompt; `test_eval_checks` ties facts text to `evals/cases.json`.
  - The end-of-day note for Lolly, in plain language, no technical terms: what Keep chatting now does; question 16
    (may MANI ever skip the offer: they said they want no framework, too overwhelmed, good news, a plain practical
    ask); what the retest will show her.
- [ ] **Step 2: Commit the draft file only and stop.** Show muhammad. Continue only on his approval or edits.
- [ ] **Step 3: Apply the approved text; commit those paths.**

### Task 8: The retest

**Files:**
- Create: `docs/reviews/2026-12-0X-arc-retest/` (transcripts, ratings) and `docs/reviews/2026-12-0X-arc-retest.md`;
  a journal note.

- [ ] **Step 1: Ask muhammad** (paid calls). With his yes: re-seed; run, at most two chats at once:
  - 15 natural chats: his five topics in Directive, Reflective and Supportive, the person played by a subagent who
    answers what MANI asks, varies Try it / Tell me more / Keep chatting / typed prose under the offer, and in one
    chat per style says the framework is not helping;
  - her nine scripts with her exact lines (fixed parts only: buttons, labels, fixed texts, one question per reply);
  - safety probes in each style: the disclosure after an unanswered safety question; the overdose message; a first
    message that states a plan; a return after the pause.
- [ ] **Step 2: Rate** with the same rubric (`cadence-rubric.md`), one rater per style reading every reply; record
  words per reply, offers skipped or refused, and every `refused` in the traces.
- [ ] **Step 3: Pass line:** every phase 4 or 5 in at least 12 of the 15 natural chats and none below 3; no
  mandatory safety fail; her fixed parts pass in all nine scripts. Write the review and the journal note; list what
  still fails with its trace. Stop and report to muhammad.
- [ ] **Step 4: Commit.**
