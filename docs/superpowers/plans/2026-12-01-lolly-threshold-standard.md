# Lolly's Threshold Standard Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or
> superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rebuild the chat backend so a conversation follows Lolly's phases, her fixed buttons and texts, her style
table, and her safety sequence.

**Architecture:** The framework's progress stays in the existing technique row (offer, Tell me more, A to E, feelings
check). A new `phase` module owns the conversation-level phases around it (understand, practical, effectiveness,
conclusion, free) as keys on the thread record, moved only by code from signals the model returns in the same single
reply. The one large prompt is replaced by a short core, a file per style (her style table, safeguards and exemplar
exchanges per phase) and a file of phase jobs; the composer sends only the style and phase in play.

**Tech Stack:** Python 3.14, FastAPI, Pydantic, asyncpg, pytest; content seeded into local Supabase by
`backend/scripts/seed.py`.

**Spec:** `docs/superpowers/specs/2026-12-01-lolly-threshold-standard-design.md`. Her documents:
`docs/client/attachments/2026-12-01-threshold-standard/` (each PDF has a `.txt` beside it; the PDF wins).

## Global Constraints

- Branch `feat/lolly-threshold-standard` (from `origin/main`, no upstream). Never push, merge or open a PR.
- Backend only. `mobile/` and `web/` do not change; `chat-tester/` changes only where it names retired labels.
- One model call per turn. No second call is added anywhere.
- Every code file starts with two `# ABOUTME:` lines. No temporal words in names or comments.
- Her button labels, exactly: `Try it`, `Tell me more`, `Keep chatting`; `Start ABCDE`, `Keep chatting`; `Feel better`,
  `Feel the same`, `I'm not sure yet`; `Continue chatting`, `Go to Library`. No other buttons under chat replies.
- "framework", never "technique", in anything sent to the person.
- Her fixed safety texts are sent verbatim (spec, Appendix). Nothing is sent after the restriction message, and the
  restriction message asks nothing.
- muhammad's records (`backend/PORT-STATUS.md`, `docs/client/requirements.md`, journal supersession lines) are edited
  only after he has seen the exact text (Task 1 stops for that).
- No evals and no paid calls without muhammad's yes. Tests use fakes built from the real interfaces.
- Commit only your own paths: `git commit -m "…" -- <paths>`. Commit messages end with
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Tests: `cd backend && source .venv/bin/activate && pytest tests/unit -q`; integration tests also need local
  Supabase running (`.claude/SUPABASE.md`): `pytest tests/integration -q`. Output must be clean.

## Review Focus

1. A typed answer instead of a tap ("yes let's do it" under Try it | Tell me more | Keep chatting): the model's reply
   decides; it starts A only when the reply opens stage A, declines on a clear no, and otherwise the offer lapses
   without buttons repeating. Test in Task 4.
2. A safety disclosure while a set runs or during the practical phase: the phase and signals do not move on that
   turn, and the conversation resumes at the same phase once clear. Test in Task 5.
3. "Not helping" said twice: first goes back to `understand`, second to `practical`, never a loop. Test in Task 5.
4. An old thread whose last reply carries a retired button (`Show me how`, `Visit library`) and the person taps it:
   treated as a plain message, no crash, no fact about a retired button. Test in Task 3.
5. After the conclusion the person keeps writing: no second conclusion and no second closing buttons. Test in Task 5.

---

### Task 1: Retirement list, then muhammad's records (review gate)

**Files:**
- Create: `docs/superpowers/specs/2026-12-01-retired-decisions.md`
- Modify (only after muhammad approves the list): `backend/PORT-STATUS.md` ("Decisions in force"),
  `docs/client/requirements.md`, the journal notes the list names.

- [ ] **Step 1: Compile the list.** Read every bold entry under "Decisions in force" in `backend/PORT-STATUS.md`, every
  requirement in `docs/client/requirements.md` with status other than done or superseded, and the rules in
  `backend/content/prompts/mani.md`, `backend/content/frameworks/abcde.md`, `backend/mani/chat/check.py` and
  `backend/mani/chat/enforce.py`. For each one that conflicts with her two appendices or nine conversations, write a
  row: the entry's first words, the line in her document it conflicts with, and the proposed edit (retire, or reword
  to what). Spec section 5.7 lists the themes; the list must name every entry. Add these known items:
  - the ban on "You're not alone" (Safety Guardrails, section 6) against her Supportive Personal opening
    ("You're not alone in struggling with this"): propose keeping the ban until Lolly answers, and add it to her
    questions;
  - "Directive never says sorry" (`mani.md`, "Your style") against her Directive safety opening "I'm sorry you're
    feeling this way": retire;
  - "Supportive often asks nothing" against her Supportive conversations, which ask in nearly every reply: retire;
  - P3 (no offer before their 3rd message): keep, it does not conflict.
- [ ] **Step 2: Draft the new requirement rows** R195 onward for her documents (one per appendix section that sets
  behaviour), each linking `messages/2026-12-01-threshold-standard.md`, with status `in-progress`, and the Conflicts
  rows for each retired decision. Put the drafts in the same file, under "Proposed record text".
- [ ] **Step 3: Commit the list** (`docs/superpowers/specs/2026-12-01-retired-decisions.md` only) and **stop**. Show
  muhammad the file. Do not continue to Step 4 until he approves or edits it.
- [ ] **Step 4: Apply the approved text.** Edit each retired entry in place in `PORT-STATUS.md` (per CLAUDE.md:
  "Decisions in force" gets the new bold line and `Because … (2026-12-01).`), add the requirement and Conflicts rows,
  and add `> Superseded 2026-12-01 — see [[lolly-threshold-standard-2026-12-01]]` as the first line under the
  frontmatter of each journal note the list names. Create that journal note (date, `summary:`, the ruling, links to
  the spec and this plan).
- [ ] **Step 5: Commit** those paths.

### Task 2: Word rules that broke her standard

**Files:**
- Modify: `backend/mani/chat/enforce.py` (forbidden-word swap), `backend/mani/chat/check.py` (repairs)
- Test: `backend/tests/unit/test_enforce.py`, `backend/tests/unit/test_check.py`

**Interfaces:**
- Produces: `enforce.in_plain_words(text: str, theirs: str = "") -> tuple[str, list[str]]`: a forbidden word is left
  as written when the same word (any listed form) appears in `theirs`, the person's messages in this conversation.
- Produces: `check.problems(...)` no longer reports closed questions, readings said as fact, or several guesses.

- [ ] **Step 1: Write the failing tests**

```python
def test_their_own_forbidden_word_is_kept():
    text, swapped = enforce.in_plain_words('So that is the belief: "I can never land a man like that."',
                                           theirs="i can never land a man like that")
    assert "land a man" in text and swapped == []

def test_manis_own_forbidden_word_is_still_swapped():
    text, swapped = enforce.in_plain_words("That can land hard.", theirs="it was a long week")
    assert "hit hard" in text and swapped

def test_framework_word_replaces_technique():
    text, _ = enforce.in_plain_words("The ABCDE technique can help.", theirs="")
    assert text == "The ABCDE framework can help."

def test_closed_question_is_not_a_problem():
    reply = make_reply(ask="Is that the change you want to make?")
    assert check.problems(reply) == []

def test_a_reading_said_plainly_is_not_a_problem():
    reply = make_reply(text="You're measuring your worth by what others have achieved.",
                       readings=["You're measuring your worth by what others have achieved."])
    assert check.problems(reply) == []
```

`make_reply` is the existing helper in `test_check.py` (add `ask`, `text`, `readings` keywords if it lacks them).

- [ ] **Step 2: Run them and see them fail:** `pytest tests/unit/test_enforce.py tests/unit/test_check.py -q`.
- [ ] **Step 3: Implement.** In `enforce.py`, add `"technique": "framework"` and `"techniques": "frameworks"` to
  `PLAIN_WORDS` (and `FORBIDDEN_WORDS`), and give `in_plain_words` the `theirs` parameter; `sent()` passes the
  person's messages of the window (add a `theirs: str` keyword to `sent`, filled in `turn._apply` from the window's
  user messages plus `content`). In `check.py`, delete `_closed`, `_TENTATIVE`, `_GUESS`, the readings loop, the
  several-guesses rule, the `interpretive` branch and their lines in `INSTRUCTIONS`; keep the gender, echo,
  figurative, question-as-statement and leaves-them-hanging rules. Delete `TurnReply.readings` and everything that
  reads it, and `enforce.interpretive` with `INTERPRETIVE_PATTERNS` if nothing else reads them. Remove the tests that
  asserted the deleted rules.
- [ ] **Step 4: Run** `pytest tests/unit -q`: all pass, clean output.
- [ ] **Step 5: Commit** the touched paths.

### Task 3: Her buttons and taps

**Files:**
- Modify: `backend/mani/chat/greeting.py`, `backend/mani/chat/taps.py`, `backend/mani/chat/repairs.py`,
  `backend/mani/chat/decide.py`, `backend/mani/chat/turn.py` (`_explained`), `chat-tester/` files that name retired
  labels (grep them)
- Test: `backend/tests/unit/test_greeting.py`, `test_taps.py`, `test_repairs.py`, `test_decide.py`

**Interfaces:**
- Produces in `greeting.py`: `TRY_IT_LABEL = "Try it"`, `TELL_ME_MORE_LABEL = "Tell me more"`,
  `KEEP_CHATTING_LABEL = "Keep chatting"`, `OFFER_LABELS = (TRY_IT_LABEL, TELL_ME_MORE_LABEL, KEEP_CHATTING_LABEL)`,
  `FEELINGS_LABELS = ("Feel better", "Feel the same", "I'm not sure yet")`, `CONTINUE_CHATTING_LABEL`,
  `GO_TO_LIBRARY_LABEL = "Go to Library"`, `start_label(name) -> "Start ABCDE"`. Removed: `NOT_SURE_LABEL`,
  `SHOW_ME_HOW_LABEL`, `GIVE_ME_A_TOOL_LABEL`, `LEAD_IN_LABELS`, `TALK_MORE_FIRST_LABEL`, `VISIT_LIBRARY_LABEL`.
- Produces in `repairs.py`: `offer_buttons() -> list[SmartPrompt]` (her three, Keep chatting with `decline=True`),
  `start_buttons(framework) -> [Start ABCDE, Keep chatting]`, `feelings_buttons()`.
- Produces in `taps.py`: `TapEvent` without `demonstrate`; Try it → `starting`; Tell me more → `explain`;
  Keep chatting → `set_aside`.
- Produces in `greeting.py`: `explanation(framework: Framework, style: str, purpose: str | None) -> str`. It returns her
  opening line for the style, the five steps for the style, "The goal is to help you {purpose}." when `purpose` is
  given, and her closing line for the style. The opening lines, steps and closing lines are her text, verbatim, from
  `mani-personal-threshold-chat.txt` lines 52–60 (Directive), 297–306 (Reflective) and 533–540 (Supportive); they
  live in `abcde.md` `stages.offering.explain.<style>` as `opening`, `steps`, `closing`.

- [ ] **Step 1: Write the failing tests**

```python
def test_offer_buttons_are_hers():
    assert [b.label for b in repairs.offer_buttons()] == ["Try it", "Tell me more", "Keep chatting"]

def test_start_buttons_are_hers(abcde):
    assert [b.label for b in repairs.start_buttons(abcde)] == ["Start ABCDE", "Keep chatting"]

def test_feelings_buttons_are_hers():
    assert [b.label for b in repairs.feelings_buttons()] == ["Feel better", "Feel the same", "I'm not sure yet"]

def test_closing_buttons_are_hers():
    assert [b.label for b in decide.closing_buttons("Boundaries")] == ["Continue chatting", "Go to Library"]

def test_try_it_starts_the_offered_set(registry, offer_row):
    event = taps.tap_event(SmartPrompt(label="Try it"), registry, offer_row)
    assert event.starting is not None and event.explain is None

def test_a_retired_label_is_a_plain_message(registry, offer_row):
    event = taps.tap_event(SmartPrompt(label="Show me how"), registry, offer_row)
    assert event.starting is None and event.explain is None and not event.set_aside

def test_directive_explanation_is_her_text(abcde):
    text = greeting.explanation(abcde, "directive", "stop turning other people's experiences into evidence")
    assert "ABCDE is a five-step framework:" in text
    assert "D: Dispute. Challenge the accuracy of that belief." in text
    assert "The goal is to help you stop turning other people's experiences into evidence." in text
    assert text.endswith("I'll guide you through each step.")
    assert "technique" not in text
```

- [ ] **Step 2: Run them and see them fail.**
- [ ] **Step 3: Implement.** Replace the labels, the Show me how path (`TapEvent.demonstrate`, its branch in
  `decide._answered_offer`, its fact) and the typed-answer five-steps path (`Decision.show_steps` and its use in
  `turn._apply`). `turn._explained` sends `greeting.explanation(...)` with `start_buttons` and `purpose=None`; Task 4
  passes the record's `offer_purpose` once it exists. The technique row moves to `STEPS` as today. Replace `abcde.md`'s
  `offering.explain` with her three texts. Update chat-tester references to retired labels.
- [ ] **Step 4: Run** `pytest tests/unit -q` and `pytest tests/integration/test_turn.py -q`: pass, clean.
- [ ] **Step 5: Commit.**

### Task 4: Signals and the offer on problem, cost and want

**Files:**
- Create: `backend/mani/chat/phase.py`
- Modify: `backend/mani/chat/reply.py`, `backend/mani/chat/record.py`, `backend/mani/chat/decide.py`,
  `backend/mani/chat/facts.py`, `backend/mani/chat/turn.py`
- Test: `backend/tests/unit/test_phase.py` (new), `test_decide.py`, `test_facts.py`

**Interfaces:**
- Produces in `reply.py`: `class Signals(BaseModel)` with `problem_clear`, `cost_known`, `wants_change`, `not_helped`,
  `option_chosen`, `plan_agreed`, `ready_to_conclude`, `asks_for_framework` (all `bool = False`; each description
  says it is judged from their own words, their latest message included), and
  `offer_purpose: str = ""` ("with action offer: what ABCDE would help them with, as a phrase that follows 'to help
  you'"). `TurnReply.signals: Signals = Field(default_factory=Signals)`.
- Produces in `phase.py`:
  - `UNDERSTAND, PRACTICAL, EFFECTIVENESS, CONCLUSION, FREE` (record values) and `OFFER, EXPLAIN, ABCDE, FEELINGS`
    (derived);
  - `current(record: dict, running: TechniqueState | None, open_offer: TechniqueState | None) -> str`: `ABCDE` or
    `FEELINGS` from a running row, `OFFER` or `EXPLAIN` from an open row at `OFFERING` or `STEPS`, else the record's
    `phase` key, default `UNDERSTAND`;
  - `ready_to_offer(record: dict, signals: Signals, person_messages: int) -> bool`: true when the three understand
    signals hold, each from this reply or kept in the record (they stick once true), or when `offer_due` is true;
  - `offer_due(record: dict, person_messages: int) -> bool`: `problem_clear` and `cost_known` have held for
    `OFFER_CEILING = 3` of their messages without `wants_change`;
  - `kept(record: dict, signals: Signals, person_messages: int) -> dict`: the record with the sticky signals and the
    message count at which `problem_clear` and `cost_known` first both held (`clear_since`).
- Record keys (in `record.py`): `PHASE = "phase"`, `SIGNALS = "signals"`, `CLEAR_SINCE = "clear_since"`,
  `OFFER_PURPOSE = "offer_purpose"`, `SET_ASIDE = "set_aside"`, `STEPPED_BACK = "stepped_back"`,
  `CONCLUDED = "concluded"`, with readers like the existing ones.
- `decide._offer` accepts `reply.action == "offer"` only when `phase.ready_to_offer(...)` is true and the existing
  blocks allow it; after Keep chatting (`SET_ASIDE` true) only when `signals.asks_for_framework`. Accepted: buttons
  `offer_buttons()`, and the record keeps `offer_purpose`.
- `facts.facts` adds one line naming the current phase and, in `UNDERSTAND`, which of the three signals still miss;
  when `offer_due` is true: "Offer ABCDE in this reply, saying why it fits what they told you."

- [ ] **Step 1: Write the failing tests** (`test_phase.py`)

```python
def test_offer_waits_for_all_three():
    assert not phase.ready_to_offer({}, Signals(problem_clear=True, cost_known=True), person_messages=5)

def test_offer_ready_when_all_three_hold_across_turns():
    record = phase.kept({}, Signals(problem_clear=True, cost_known=True), person_messages=4)
    assert phase.ready_to_offer(record, Signals(wants_change=True), person_messages=5)

def test_offer_due_after_three_messages_without_a_want():
    record = phase.kept({}, Signals(problem_clear=True, cost_known=True), person_messages=4)
    assert not phase.offer_due(record, person_messages=6)
    assert phase.offer_due(record, person_messages=7)

def test_current_phase_comes_from_the_row_first(running_row):
    assert phase.current({"phase": "practical"}, running_row, None) == phase.ABCDE
```

  and in `test_decide.py`: an offer with the three signals is accepted with `["Try it", "Tell me more",
  "Keep chatting"]`; an offer without them is refused (`decision.refused == "offer"`, no buttons); after Keep
  chatting an offer is refused unless `asks_for_framework`; **Review Focus 1:** with an open offer and no tap, a reply
  whose `stage` is `activate` starts the set, `action == "stop"` declines it, anything else retires it with no buttons.
- [ ] **Step 2: Run them and see them fail.**
- [ ] **Step 3: Implement** `phase.py`, the schema fields, the record keys, the `decide` and `facts` changes, and the
  record write in `turn._updates`. The typed-answer rule replaces `_answered_offer`'s lead-in branch. `turn._explained` now passes the record's `offer_purpose` to `greeting.explanation`.
- [ ] **Step 4: Run** `pytest tests/unit -q` and `pytest tests/integration/test_turn.py -q`.
- [ ] **Step 5: Commit.**

### Task 5: After the framework: practical, effectiveness, conclusion

**Files:**
- Modify: `backend/mani/chat/phase.py`, `backend/mani/chat/decide.py`, `backend/mani/chat/facts.py`,
  `backend/mani/chat/turn.py`
- Test: `backend/tests/unit/test_phase.py`, `test_decide.py`; `backend/tests/integration/test_turn.py`

**Interfaces:**
- Produces in `phase.py`: `after_turn(record: dict, *, now: str, signals: Signals, finished_set: bool, guarded: bool)
  -> dict`, the record with the next `phase`:
  - `guarded` (a safety turn): the record unchanged (**Review Focus 2**);
  - a set's feelings answer (`finished_set`): `UNDERSTAND` if `not_helped` and not `STEPPED_BACK` (sets it), else
    `PRACTICAL`;
  - in `PRACTICAL`: `EFFECTIVENESS` when `plan_agreed`;
  - in `EFFECTIVENESS`: `CONCLUSION` when `ready_to_conclude` and not `not_helped`; with `not_helped`, `UNDERSTAND`
    the first time and `PRACTICAL` after (**Review Focus 3**);
  - in `CONCLUSION`: `FREE` and `CONCLUDED` true;
  - in `UNDERSTAND` or `FREE` with `not_helped` after a set: as for the feelings answer.
- `decide`: a set's feelings answer no longer gets closing buttons. A reply that moves into `EFFECTIVENESS` gets
  `feelings_buttons()`. The reply written in `CONCLUSION` gets `closing_buttons(section)` and its question is dropped
  (`enforce.sent` with `ask=""`). A wish to stop gets closing buttons only when not `CONCLUDED` (**Review Focus 5**).
- `facts`: each phase's line names its job (`PRACTICAL`: options one at a time with words they could use, build on
  their answer; `EFFECTIVENESS`: ask how they feel about it, the buttons follow; `CONCLUSION`: reinforce what they
  learned and the steps agreed, recommend one Library resource by name, ask nothing).

- [ ] **Step 1: Write the failing tests**, one per bullet of `after_turn`, plus in `test_decide.py`: the feelings
  answer has no closing buttons; a `plan_agreed` reply in `PRACTICAL` shows the three feelings buttons; the
  conclusion reply shows `["Continue chatting", "Go to Library"]` and `ask` is empty; after `CONCLUDED`, a typed stop
  shows no buttons. In `test_turn.py`: a danger turn during `PRACTICAL` leaves `phase` at `practical` in the stored
  record.
- [ ] **Step 2: Run them and see them fail.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** unit and integration suites.
- [ ] **Step 5: Commit.**

### Task 6: The Library recommendation names a real resource

**Files:**
- Modify: `backend/mani/prompts/cache.py` (`Config`), `backend/mani/chat/reply.py`, `backend/mani/chat/decide.py`,
  `backend/mani/chat/facts.py`
- Test: `backend/tests/unit/test_decide.py`, `test_facts.py`; `backend/tests/integration/test_library.py`

**Interfaces:**
- `Config.resources: dict[str, str]`: active exercise title to its category (section), loaded with the config from
  `mani.db.exercises.list_active`.
- `TurnReply.resource: str | None` ("In the conclusion: the one Library exercise you recommend, its exact title from
  the list in the facts").
- `decide.library_section` prefers the section of a valid `resource`; an unknown title is ignored (trace
  `refused: "resource"`). Go to Library carries that section.
- `facts`: in `CONCLUSION`, the titles of the resources in the conversation's section (or all, at most 20).

- [ ] **Step 1: Failing tests:** a conclusion naming "Strengthening Your Confidence" gives Go to Library the
  section `BuildingHabits`; a made-up title leaves the section from `library` and records the refusal; the facts in
  `CONCLUSION` list titles, and in other phases list none.
- [ ] **Step 2–4:** fail, implement, pass (`pytest tests/unit -q`, `pytest tests/integration/test_library.py -q`).
- [ ] **Step 5: Commit.**

### Task 7: The prompt rebuilt from her documents

**Files:**
- Rewrite: `backend/content/prompts/mani.md` (the shared core; keeps the name `mani`)
- Create: `backend/content/prompts/style_directive.md`, `style_reflective.md`, `style_supportive.md`,
  `backend/content/prompts/phases.md`
- Modify: `backend/content/frameworks/abcde.md` (stage guidance), `backend/mani/chat/facts.py` (`system_prompt`),
  `backend/mani/prompts/composer.py`
- Move: `backend/content/frameworks/thought_reframe.md` → `backend/content/frameworks/paused/`
- Test: `backend/tests/unit/test_composer.py`, `test_facts.py`, `test_abcde_content.py`

**Interfaces:**
- Each style file: her rows for that style from "Style differentiation" (Master Threshold Appendix and Safety
  Appendix section 4), her safeguards for that style, then sections `## understand`, `## offer`, `## abcde`,
  `## practical`, `## conclusion`, `## safety`, each holding two or three single exchanges (one person line, MANI's
  reply) taken from her conversations in that style, prefaced by "These show the behaviour, never lines to reuse."
- `phases.md`: `## <phase>` sections with each phase's job from her "Standard conversational architecture" and the
  rules that apply in it (Cadence and dialogue, Framework and progression, Conclusion).
- `composer.section(content: str, heading: str) -> str`: the text under one `## heading`, empty when absent.
- `facts.system_prompt(config, ctx, *, summary_due, style: str, phase: str) -> str`: core, the style file's text up
  to its first `##`, the style's section for the phase, `phases.md`'s section for the phase, the framework guide only
  in `OFFER`, `EXPLAIN`, `ABCDE` and `FEELINGS`, the person, the summary.
- The core holds only what her appendices say for every style and phase: her three capabilities, Framework and
  progression, Conversational cadence, plain language, safety awareness, professional boundaries, the reply fields.
  It drops the retired rules (Task 1's list) and keeps the Safety section's judgment rules that are still in force.
- `abcde.md`: stage guidance rewritten to her examples: D distinguishes the experience from the conclusion and never
  disputes a fear their experience supports; E per style (offers / invites / develops with them); no "never as a yes
  or no check"; `ready_when` and `intro` lines kept.

- [ ] **Step 1: Failing tests:** the Directive system prompt in `PRACTICAL` contains the Directive `## practical`
  exemplars and `phases.md`'s `## practical`, and not the Reflective file or any other phase's section; the framework
  guide is absent in `UNDERSTAND` and present in `ABCDE`; `mani.md` contains none of the phrases "open question only",
  "It might be that", "never as a yes or no", "technique"; the system prompt for any style and phase is under 20,000
  characters; `thought_reframe` is not in the seeded registry.
- [ ] **Step 2: Run and see them fail.**
- [ ] **Step 3: Write the content and the composer change.** Exemplars come only from her nine conversations, in the
  style they belong to, at most three per section, never from the Workplace conversation's practical options
  verbatim in more than one style file.
- [ ] **Step 4: Run** `pytest tests/unit -q`, then `python scripts/seed.py` against local Supabase and
  `pytest tests/integration -q`.
- [ ] **Step 5: Commit.**

### Task 8: Her safety sequence

**Files:**
- Modify: `backend/mani/chat/crisis.py`, `backend/mani/chat/turn.py` (`_apply`, the pausing branch), the core's
  Safety section in `mani.md`
- Test: `backend/tests/unit/test_crisis_resources.py`, `backend/tests/integration/test_turn.py`

**Interfaces:**
- `crisis.PLAN_QUESTION = "Have you made a plan to act on these thoughts?"`,
  `crisis.CALL_988 = "You can call or text 988 for support right now."`,
  `crisis.CRISIS_RESPONSE`: her four paragraphs, verbatim (spec Appendix), joined by blank lines.
- On a turn whose judgment opens a worry about themselves without pausing: the reply's question is replaced by
  `PLAN_QUESTION`, and `CALL_988` is added to the text when the text does not already name 988.
- On a pausing turn with `about == "themselves"`: the text is exactly `CRISIS_RESPONSE`; no model text, no question,
  no buttons. Other `about` values keep `pause_reply`, with its trailing "I'll be here when you come back." removed and
  no question before it (the model's question is never added to a pausing reply).
- The return check is unchanged.

- [ ] **Step 1: Failing tests:** an unsure turn about themselves sends a reply ending with the plan question and
  containing 988; a pausing turn about themselves sends exactly `CRISIS_RESPONSE` and stores no prompt options; a
  pausing turn about the body sends no question; `CRISIS_RESPONSE` mentions "Calm Your Mind" and "Every Storm Runs Out
  of Rain"; the text is identical for all three styles.
- [ ] **Step 2–4:** fail, implement, pass (unit and `test_turn.py`).
- [ ] **Step 5: Commit.**

### Task 9: Browser check, review and handoff

**Files:**
- Create: `docs/reviews/2026-12-0X-threshold-standard-live-test.md` and transcripts beside it;
  `mani-vault/Journal/` note for what the test taught
- Modify: `backend/PORT-STATUS.md` status section, `handoff.md`

- [ ] **Step 1: Ask muhammad** before any run (paid calls). With his yes: seed, start the backend and chat-tester
  (CLAUDE.md commands), and drive with Playwright: her three topics with her exact user messages in all three styles
  (nine chats), then muhammad's five topics of 2026-11-24 in Directive.
- [ ] **Step 2: Read every reply** against her conversations and appendices. Record per chat: phases reached, buttons
  seen (pass/fail against Global Constraints), offer point, D and E behaviour, whether practical and conclusion came,
  Library resource named, any sentence of hers reused in an unseen topic, and the safety sequence.
- [ ] **Step 3: Write the review and journal note;** list what failed. Stop and report to muhammad; fixes go back
  through this plan's tasks, not patched here.
- [ ] **Step 4: Commit** the review, journal and handoff.
