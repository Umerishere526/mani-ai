# Verifier, questions asked, thoughts and wording: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Mani never asks again what it already asked or what they answered. It never says an offer code will refuse. It brings out thoughts as well as beliefs, and leaves a true one unquestioned. It speaks in everyday words. A verifier reads the whole chat before each draft and hints what was missed or where the chat is stuck.

**Architecture:** Code lists the questions Mani already asked and gives the list to the writer and the overseer. Code sends back a draft whose offer would be refused, and rechecks a redraft. The overseer's `plain` check gets five triggers and an everyday-phrase table, and its reading counts a stated thought as a `belief`. The shared prompt carries muhammad's wording pairs. A new verifier call runs first on each turn, before the writer. Its hints, with checked quotes, reach the writer's first draft and the overseer. A hint the overseer marks unhandled forces the draft back.

**Tech Stack:** Python 3.14, FastAPI, Pydantic v2, asyncpg, local Supabase Postgres, DeepSeek V4.1 Flash via OpenRouter (Crusoe, then DeepInfra), pytest.

**Spec:** `docs/superpowers/specs/2026-11-24-verifier-and-questions-design.md`

## Global Constraints

- **Where to work.** Work in `/Users/mac/Desktop/mani-ai-overseer` on branch `feat/overseer-and-style-writers`, and run Python from `backend/`. Activate `/Users/mac/Desktop/mani-ai/backend/.venv` first. Never push, merge or open a PR.
- **Commits.** Commit only your own paths with `git commit -- <paths>`. End each message with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`, or your own model's truthful trailer.
- **Files.** Every new code file starts with two `ABOUTME: ` lines.
- **Names and comments** say what the code does or why, never its history.
- **Styles are wording only.** Every prompt rule here goes into `content/prompts/mani-chat.md` or `overseer.md`, never a `voice-*.md`. `mani-chat.md` names no style (`test_the_shared_prompt_names_no_style`).
- **No example lines written by Claude in any prompt.** The before-and-after pairs are muhammad's, word for word, as in the spec section 5. The phrase table's rows are exactly the spec's.
- **The exact text of every change** to `mani-chat.md` and `overseer.md` is shown to muhammad before it is committed.
- **Paid calls.** No paid model call without muhammad's OK, given with its price. No evals: testing is the browser (chat-tester plus Playwright) and reading the replies blind in Claude Code.
- **Databases.** Local database only (`127.0.0.1:54342`), and reseed locally only. Never touch a remote database.
- **Imran.** Never put Imran's scenario (friends drifting, working late, not wanting to disturb or bother them) in a prompt or a framework.
- **The verifier's place:** first on the turn. Its hints go to the writer's facts and the overseer's input, and it decides nothing. A failed or late verifier leaves the turn as today, its `llm_calls` outcome is `timeout` or `provider_error`, and the trace says `late: true`.
- **Records.** Decisions in force, the journal and PORT-STATUS are written only after muhammad approves their exact text.

## Review Focus

1. **A verifier quote that isn't in the chat.** The miss is dropped, and nothing about it reaches the writer or the overseer. The test is in Task 6.
2. **An overseer that answers fewer `hints` than there were misses.** A missing answer counts as unhandled, and the draft goes back. The test is in Task 7.
3. **The first message of a conversation:** no earlier replies, so no questions list. No "already asked" line appears, and the verifier runs on a chat of one message without failing. The tests are in Tasks 1 and 7.
4. **A legitimate repeat inside D.** "What might make you question that?" is asked again for each thing they give. Code never forces it back; only the overseer judges it, and the redraft recheck only logs it. The test is in Task 3.
5. **A turn about safety with an unhandled hint.** Nothing is forced, and the overseer's safety text goes out. The test is in Task 7.

---

### Task 1: The questions already asked

**Files:**
- Modify: `backend/mani/chat/check.py` (add `questions`)
- Modify: `backend/mani/chat/facts.py` (`asked_line`, the `asked` parameter of `_facts`)
- Modify: `backend/mani/chat/pipeline.py` (`draft_message` adds "This reply asks")
- Modify: `backend/mani/chat/turn.py` (passes `asked` to both facts)
- Test: `backend/tests/unit/test_check.py`, `test_facts.py`, `test_pipeline.py`

**Interfaces:**
- Produces:
  - `check.questions(text: str) -> list[str]`: each sentence of `text` that contains "?", stripped, in order.
  - `facts.asked_line(asked: Sequence[str]) -> str | None`: `None` when empty, otherwise the numbered block.
  - `_facts(..., asked: Sequence[str] = ())`: both `writer_facts` and `overseer_facts` pass it through.
  - `draft_message(draft)` ends with `This reply asks: "<q1>"; "<q2>".`, or `This reply asks nothing.`

- [ ] **Step 1: Write the failing tests**

```python
# test_check.py
def test_questions_are_the_sentences_that_ask_in_order():
    text = "You told him to get out. What did you say? And has he spoken to you since? Take your time."
    assert check.questions(text) == ["What did you say?", "And has he spoken to you since?"]

def test_a_reply_that_asks_nothing_has_no_questions():
    assert check.questions("You know what you want to say to him now.") == []

# test_facts.py
def test_the_questions_already_asked_are_numbered_oldest_first():
    line = facts.asked_line(["What happened between you two?", "What did you say?"])
    assert line.startswith("Questions you have already asked them, oldest first")
    assert '1. "What happened between you two?"' in line and '2. "What did you say?"' in line

def test_no_questions_asked_gives_no_line():
    assert facts.asked_line([]) is None

# test_pipeline.py
async def test_the_overseer_sees_the_question_the_draft_asks():
    complete = FakeComplete([DRAFT], [review()])
    await run(complete)
    sent = complete.calls[1]["messages"][-1]["content"]
    assert 'This reply asks: "What happens when she rings?"' in sent
```

- [ ] **Step 2: Run them and watch them fail**

Run: `cd backend && pytest tests/unit/test_check.py tests/unit/test_facts.py tests/unit/test_pipeline.py -k "question or asked" -v`
Expected: FAIL, with `AttributeError` on `questions` and `asked_line`, and the assertion on "This reply asks".

- [ ] **Step 3: Implement**

- `check.questions` splits with the existing `_SENTENCE` regex.
- `asked_line` opens with `Questions you have already asked them, oldest first. Never ask one again, in these words or others, and never ask for what they already answered:`, then one `N. "<question>"` per line.
- `turn.py` builds `asked = [q for reply in earlier for q in check.questions(reply)]` from the same `earlier` tuple it passes to `Requests`, and passes `asked=asked` into both `facts.writer_facts` and `facts.overseer_facts`.

- [ ] **Step 4: Run the tests and the unit suite**

Run: `cd backend && pytest tests/unit -q`
Expected: all pass.

- [ ] **Step 5: Commit**

```bash
git commit -m "Code lists the questions Mani already asked for the writer and the overseer, and the overseer sees the question the draft asks" -- backend/mani/chat/check.py backend/mani/chat/facts.py backend/mani/chat/pipeline.py backend/mani/chat/turn.py backend/tests/unit/test_check.py backend/tests/unit/test_facts.py backend/tests/unit/test_pipeline.py
```

---

### Task 2: An offer code would refuse goes back to the writer

**Files:**
- Modify: `backend/mani/chat/decide.py` (extract `offer_refused`; `decide` and `_offer` use it)
- Modify: `backend/mani/chat/pipeline.py` (`Requests.offer_refused`, forced key `OFFER_REFUSED`, `OFFER_REFUSED_NOTE`)
- Modify: `backend/mani/chat/turn.py` (builds the callable)
- Test: `backend/tests/unit/test_decide.py`, `test_pipeline.py`

**Interfaces:**
- Produces:
  - `decide.offer_refused(action: str, framework: str | None, registry: Registry, record: dict, *, running: TechniqueState | None, open_offer: TechniqueState | None, starting: bool, person_messages: int, belief_settled: bool) -> bool`. It holds every reason `decide` refuses an offer today:
    - a set running or offered, or a tap starting one;
    - fewer than `OFFER_FROM_MESSAGE` messages;
    - no belief that fits;
    - a framework that isn't in the registry, or is declined, finished or left.

    It returns `False` when `action != "offer"`.
  - `pipeline.Requests.offer_refused: Callable[[Draft, Review], bool] = lambda draft, review: False`.
  - `pipeline.OFFER_REFUSED = "offer_refused"`.
  - `pipeline.OFFER_REFUSED_NOTE`, exact copy: `"No set of questions can be offered in this reply. If what they said holds a thought or belief, say it back in a sentence and ask whether it fits; otherwise go on with the conversation. Never ask whether they would like to try one, and set action to none."`

- [ ] **Step 1: Write the failing tests**

```python
# test_pipeline.py
async def test_an_offer_code_would_refuse_goes_back_with_its_note():
    offer = DRAFT.model_copy(update={"action": "offer", "framework": "abcde"})
    complete = FakeComplete([offer, REDRAFT], [review()])
    outcome = await pipeline.run(dataclasses.replace(requests(), offer_refused=lambda d, r: True),
                                 complete=complete, settings=SETTINGS)
    assert outcome.forced == {pipeline.OFFER_REFUSED: "abcde"}
    assert pipeline.OFFER_REFUSED_NOTE in complete.calls[2]["messages"][-1]["content"]
    assert outcome.reply().text == REDRAFT.text

async def test_a_refused_offer_on_a_turn_about_safety_forces_nothing():
    offer = DRAFT.model_copy(update={"action": "offer", "framework": "abcde"})
    complete = FakeComplete([offer], [review(safety=Safety(level="danger"))])
    outcome = await pipeline.run(dataclasses.replace(requests(), offer_refused=lambda d, r: True),
                                 complete=complete, settings=SETTINGS)
    assert outcome.forced == {} and outcome.redraft is None

# test_decide.py: one test per refusal reason, through offer_refused, each against a record and registry
# built the way the existing decide tests build them, plus one allowed case:
def test_an_offer_waits_for_a_belief_that_fits(): ...   # belief_settled=False -> True
def test_an_offer_waits_for_the_third_message(): ...    # person_messages=2 -> True
def test_an_allowed_offer_is_not_refused(): ...         # all clear -> False
```

- [ ] **Step 2: Run them and watch them fail**

Run: `cd backend && pytest tests/unit/test_pipeline.py tests/unit/test_decide.py -k "offer" -v`
Expected: FAIL on the missing `offer_refused` and `OFFER_REFUSED`.

- [ ] **Step 3: Implement**

- `decide.decide` computes its refusal through `offer_refused`, and the existing decide tests stay green unchanged.
- `pipeline._found_by_code(draft, requests, review)` adds `found[OFFER_REFUSED] = draft.framework or ""` when `requests.offer_refused(draft, review)`.
- `_codes_notes` adds `OFFER_REFUSED_NOTE`.
- `turn.py`'s callable applies `reading.apply(record, review.reading, their_messages=…, last_reply=…)` to get `belief_settled`, then calls `decide.offer_refused`. `apply` copies the record's readings and doesn't write the record.

- [ ] **Step 4: Run the unit suite and the turn integration tests**

Run: `cd backend && pytest tests/unit -q && pytest tests/integration/test_turn.py -q`
Expected: all pass.

- [ ] **Step 5: Commit**

```bash
git commit -m "A draft offering a set that code would refuse goes back to the writer, so a blocked offer is never asked" -- backend/mani/chat/decide.py backend/mani/chat/pipeline.py backend/mani/chat/turn.py backend/tests/unit/test_decide.py backend/tests/unit/test_pipeline.py
```

---

### Task 3: Stock lines, analysis phrases, and the redraft recheck

**Files:**
- Modify: `backend/mani/chat/check.py` (`STOCK` additions; `ANALYSIS`; `analysis_phrase`; `repeated_question`)
- Modify: `backend/mani/chat/pipeline.py` (redraft recheck logs)
- Test: `backend/tests/unit/test_check.py`, `test_pipeline.py`

**Interfaces:**
- Produces:
  - `check.analysis_phrase(text: str) -> str | None`: the first analysis phrase, as written, or `None`.
  - `check.repeated_question(text: str, earlier: Sequence[str]) -> str | None`: a question in `text` whose normalized form (lowercase, punctuation and extra spaces removed) equals one in `earlier`.
- **The `STOCK` additions,** exactly these:
  - `r"\bI hear you\b[^.?!]*"`
  - `r"\bthat makes (?:complete|total|perfect) sense\b[^.?!]*"`
  - `r"\bI can (?:only )?imagine how\b[^.?!]*"`
  - `r"\bit sounds like you'?re navigating\b[^.?!]*"`

  A plain "That makes sense" is ordinary speech and stays allowed (Claude's call).
- **`ANALYSIS`,** the spec's table as patterns:
  - `sitting (badly|with you|right)`
  - `a gap between (you|the two of you)`
  - `conflict(ing)? (between|feelings)`
  - `(doesn't|don't) (align with|match (how|who|what) you)`
  - `a disconnect between`
  - `carrying feelings of`
  - `underlying concern`
  - `struggling with the situation`

- [ ] **Step 1: Write the failing tests**

```python
@pytest.mark.parametrize("line", ["I hear you, that was hard.", "That makes complete sense.",
                                  "I can imagine how hard that was.", "It sounds like you're navigating a lot."])
def test_the_avoid_phrases_are_stock_lines(line):
    assert check.stock_phrase(line) is not None

def test_a_plain_that_makes_sense_is_allowed():
    assert check.stock_phrase("That makes sense. What did he say?") is None

@pytest.mark.parametrize("line", ["so it's sitting badly", "now there's this gap between you",
                                  "the names don't match how you want to treat him", "a disconnect between them"])
def test_analysis_phrases_are_found(line):
    assert check.analysis_phrase(line) is not None

@pytest.mark.parametrize("line", ["He was sitting with his phone.", "The scores didn't match."])
def test_near_misses_are_not_analysis_phrases(line):
    assert check.analysis_phrase(line) is None

def test_an_exact_repeat_is_found_in_other_case_and_punctuation():
    assert check.repeated_question("OK. what did you say", ["What did you say?"]) == "what did you say"

# test_pipeline.py: Review Focus 4: the redraft recheck only logs
async def test_a_redraft_that_repeats_a_question_is_sent_and_logged(caplog):
    repeat = REDRAFT.model_copy(update={"text": "What might make you question that?"})
    complete = FakeComplete([DRAFT, repeat], [review("send_back", NOTE)])
    with caplog.at_level(logging.WARNING):
        outcome = await run(complete, earlier=("What might make you question that?",))
    assert outcome.reply().text == "What might make you question that?"
    assert "repeats a question" in caplog.text
```

- [ ] **Step 2: Run them and watch them fail**

Run: `cd backend && pytest tests/unit/test_check.py tests/unit/test_pipeline.py -v -k "stock or analysis or repeat or makes_sense"`
Expected: FAIL.

- [ ] **Step 3: Implement**

After a redraft, `pipeline.run` logs one warning for each of:

- a stock line (already there);
- `repeated_question(redraft.text, earlier)`, as `"the redraft repeats a question; it is sent"`;
- `analysis_phrase`, as `"the redraft holds an analysis phrase; it is sent"`.

Nothing is forced on the redraft. The first draft is unchanged: only stock lines force it back.

- [ ] **Step 4: Run the unit suite**

Run: `cd backend && pytest tests/unit -q`
Expected: all pass, with no unexpected warnings in the output.

- [ ] **Step 5: Commit**

```bash
git commit -m "Four avoid-phrases become stock lines, the analysis phrases are known to code, and a redraft's repeats and analysis phrases are logged" -- backend/mani/chat/check.py backend/mani/chat/pipeline.py backend/tests/unit/test_check.py backend/tests/unit/test_pipeline.py
```

---

### Task 4: The overseer's prompt and schema: plain, the reading, questions asked

**Files:**
- Modify: `backend/content/prompts/overseer.md`, in the sections "What you are sent", "The reading", "The cadence" and "Faithful and plain"
- Modify: `backend/mani/chat/reply.py` (`Checks.plain` and `Underneath.kind` descriptions)
- Test: `backend/tests/unit/test_prompts.py`

**Interfaces:** none new in code. The text is the interface.

**What changes:**

- **"What you are sent":** the list of questions already asked, and "This reply asks".
- **"The cadence":** a draft goes back when its question asks again what an earlier question asked, in any words, or asks for what they already said. That includes two questions in a row about one point.
- **"The reading":**
  - `belief` covers a belief, a fear, or a thought they state, including a prediction such as one about how someone else feels.
  - A true judgment of what they did is `other`.
- **"Faithful and plain":** the five triggers from spec section 5, numbered as there, and the same eight-row phrase table as the shared prompt. The note names the line and the trigger and gives no wording.
- **`reply.py`:**
  - `Checks.plain`'s description lists the five triggers in one sentence.
  - `Underneath.kind`'s description says `belief` includes a thought or prediction they state, and a true judgment of what they did is `other`.

- [ ] **Step 1: Write the failing tests**

```python
def test_the_overseer_judges_plain_by_the_five_triggers_and_the_table():
    text = prompt_text("overseer")
    for phrase in ("two ideas", "analysis phrase", "adds nothing", "stated as fact", "would do"):
        assert phrase in text
    assert '"it\'s bothering you"' in text and '"things feel distant between you"' in text

def test_the_overseer_reads_a_stated_thought_as_a_belief_and_a_true_judgment_as_other():
    text = prompt_text("overseer")
    assert "prediction" in text and "true judgment of what they did" in text

def test_the_overseer_sends_back_a_question_already_asked():
    assert "already asked" in prompt_text("overseer")
```

Use the module's existing helper for reading a prompt file. If it has another name, use that.

- [ ] **Step 2: Run them and watch them fail**

Run: `cd backend && pytest tests/unit/test_prompts.py -k overseer -v`
Expected: FAIL.

- [ ] **Step 3: Write the text and show it to muhammad**

- Draft the edits.
- Show muhammad the exact diff of `overseer.md` and `reply.py`'s descriptions.
- Apply only what he approves.

- [ ] **Step 4: Run the suite and reseed locally**

Run: `cd backend && pytest tests/unit -q`. Then reseed the local prompts the way the repo's seed does (`.claude/BACKEND.md`).
Expected: the tests pass, and the overseer row equals the file.

- [ ] **Step 5: Commit**

```bash
git commit -m "The overseer sends back unplain wording on five triggers with the phrase table, a question already asked, and reads a stated thought as a belief" -- backend/content/prompts/overseer.md backend/mani/chat/reply.py backend/tests/unit/test_prompts.py
```

---

### Task 5: The shared prompt: thoughts, true beliefs, and wording

**Files:**
- Modify: `backend/content/prompts/mani-chat.md`, in §3.3 "Understand before interpreting" (or the nearest), §4.3 "Recognize when there is no distorted belief", §5 "Offering the questions", and §10 "How you sound"
- Test: `backend/tests/unit/test_prompts.py`

**What changes:**

- **§3:** open questions that follow what they just said bring out what it means to them, what they expect will happen, and what goes through their mind about it. Mani never asks "what's your thought" or "what's your belief".
- **§4.3:** a true statement about what they did is acknowledged as fair, and no set questions it.
- **§5:** a set is offered on a thought or a belief that hurts more than the facts support. A stated thought or prediction is offered Thought Reframe; a belief tied to an event is offered ABCDE.
- **§10, merged into the existing bullets:**
  - one idea per sentence;
  - not every reply needs depth;
  - the eight-row table;
  - muhammad's four pairs, word for word from the spec;
  - the guard: asking applies to a guess about what is bothering them, not to every reply.

- [ ] **Step 1: Write the failing tests**

```python
MUHAMMAD_AFTER = (
    "That's often the harder part to sit with, because the words are the thing you can't take back.",
    "You know you don't want to treat him that way, and now that you've said those things, it's bothering you. Is that what's been weighing on you?",
    "Are you more worried that you might have hurt him, or that the way you spoke to him isn't the kind of brother you want to be?",
    "You wish you'd handled things differently with him, but now there's also some distance between you. Is that making it harder to move past what happened?",
)

def test_the_shared_prompt_carries_muhammad_s_four_pairs_word_for_word():
    text = prompt_text("mani-chat")
    for line in MUHAMMAD_AFTER:
        assert line in text

def test_the_shared_prompt_never_asks_for_a_thought_or_belief_by_name_and_leaves_a_true_one_unquestioned():
    text = prompt_text("mani-chat")
    assert "what's your thought" in text.lower()          # named as never asked
    assert "true statement about what they did" in text

def test_the_guard_keeps_questions_to_guesses():
    assert "not to every reply" in prompt_text("mani-chat")
```

The existing `test_the_shared_prompt_names_no_style` and `test_no_example_shows_what_a_rule_forbids` must stay green.

- [ ] **Step 2: Run them and watch them fail**

Run: `cd backend && pytest tests/unit/test_prompts.py -k "shared_prompt or guard" -v`
Expected: the new tests FAIL.

- [ ] **Step 3: Write the text, check the sets, and show it to muhammad**

- Read `content/frameworks/thought_reframe.md` and `abcde.md`. List every stage line or purpose that reads wrongly for a stated prediction (for example "the belief" where the stage is about a thought). Don't edit them.
- Show muhammad the exact `mani-chat.md` diff and that list.
- Apply only what he approves.

- [ ] **Step 4: Run the suite and reseed locally**

Run: `cd backend && pytest tests/unit -q`, then the local reseed.
Expected: all pass.

- [ ] **Step 5: Commit**

```bash
git commit -m "The shared prompt brings out thoughts with open questions, leaves a true belief unquestioned, offers a set on a thought that hurts more than the facts, and carries muhammad's wording pairs" -- backend/content/prompts/mani-chat.md backend/tests/unit/test_prompts.py
```

---

### Task 6: The verifier test (throwaway; gated on muhammad's OK)

**Files:**
- Create, in the scratchpad only (never committed): `verifier-draft.md` and `spike_verifier.py`

**Steps:**

- [ ] **Step 1: Draft `verifier-draft.md`**

- **Its job:** read the whole chat and report only misses:
  - `repeated_question`;
  - `misremembered`;
  - `missed_thought`;
  - `skipped_stage`;
  - `stuck`;
  - `other`.

  Each miss carries `what`, a `quote` copied exactly, and a `hint`. For `stuck`, it also carries an `angle_quote` from something they said earlier.
- **Empty means all is well.** It never writes a reply and never judges safety.

- [ ] **Step 2: Write `spike_verifier.py`**

- It loads the three brother threads of 2026-11-24 from the local database:
  - `0855b467…` (Reflective);
  - `e3f77cf2…` (Supportive);
  - `88685711…` (Directive).
- It cuts each thread at the turns listed in the spec ("Before building").
- It sends the verifier the same input shape Task 7 will: prompt, conversation, the overseer's facts.
- It calls through `mani.llm.client.complete` with the `Verification` schema from Task 7's interfaces, defined locally in the spike.

- [ ] **Step 3: Get the prices and ask muhammad**

- Use the OpenRouter tools to get the per-token prices of DeepSeek V4.1 Flash and one stronger zero-data-retention model.
- Estimate the cost of about 25 calls.
- Ask muhammad for his OK. **Stop here until he answers.**

- [ ] **Step 4: Run, count and report**

For each model, count:

- misses caught, against the known list;
- false alarms on two turns where nothing was wrong (pick them from the same threads).

Report the result to muhammad with your recommendation for the model. If neither model catches most of the misses, stop and ask before Task 7.

---

### Task 7: The verifier in the turn

**Files:**
- Create: `backend/mani/chat/verify.py`, `backend/content/prompts/verifier.md`, `backend/supabase/migrations/043_llm_call_purpose_chat_verifier.sql`
- Modify:
  - `backend/mani/db/llm_calls.py` (`Purpose.CHAT_VERIFIER = "chat_verifier"`, in `CHAT_PURPOSES`)
  - `backend/mani/prompts/cache.py` (`REQUIRED_PROMPTS` adds `"verifier"`)
  - `backend/mani/chat/facts.py` (`VERIFIER_PROMPT = "verifier"`)
  - `backend/mani/chat/reply.py` (`Hint`, `Review.hints`)
  - `backend/mani/chat/pipeline.py`
  - `backend/mani/chat/turn.py` (requests, quote texts, prompt version)
- Test: `backend/tests/unit/test_verify.py` (new), `test_pipeline.py`, `test_prompts.py`, `tests/integration/test_seed_prompts.py`

**Interfaces:**
- **Produces, in `verify.py`:**
  - `class Miss(BaseModel)`: `kind: Literal["repeated_question","misremembered","missed_thought","skipped_stage","stuck","other"]`, `what: str`, `quote: str`, `hint: str`, `angle_quote: str | None = None`.
  - `class Verification(BaseModel)`: `misses: list[Miss] = []`.
  - `kept_misses(verification: Verification, texts: Sequence[str]) -> list[Miss]`: keeps a miss whose `quote`, and `angle_quote` when given, are in `texts`, using `reading.quoted`.
  - `writer_hints(misses: Sequence[Miss]) -> str | None`: begins `Before you write: a reader of the whole chat found what earlier replies missed. Fix each in this reply:`, then one numbered line per miss.
  - `overseer_hints(misses: Sequence[Miss]) -> str | None`: begins `The verifier, who read the whole chat, found:`, numbered the same way, ending `Answer each in hints, in this order: handled true when this draft fixes it or at least doesn't repeat it.`
- **Produces, in `reply.py`:** `class Hint(BaseModel): handled: bool`, and `Review.hints: list[Hint] = []`.
- **Produces, in `pipeline.py`:**
  - `Requests.verifier: list[dict] | None = None`, `Requests.verifier_settings: dict = {}`, `Requests.chat_texts: tuple[str, ...] = ()`.
  - `VERIFIER_BUDGET_SECONDS = 12.0`.
  - Forced key `VERIFIER_HINT = "verifier_hint"`.
  - `Outcome.verification: client.Call[Verification] | None`, `Outcome.misses: tuple[Miss, ...]`, `Outcome.late: bool`.
- **The budget:** the writer's budget is `min(WRITER_BUDGET_SECONDS, left - OVERSEER_MIN_SECONDS)` after the verifier: 65 − 12 − 25 = 28 s at worst.

- [ ] **Step 1: Write the failing tests**

```python
# test_verify.py
def test_a_miss_whose_quote_is_not_in_the_chat_is_dropped():          # Review Focus 1
    v = Verification(misses=[Miss(kind="misremembered", what="said the game", quote="the game was where it came out",
                                  hint="he said his brother"),
                             Miss(kind="stuck", what="asked how it sits twice", quote="not in the chat", hint="x")])
    kept = verify.kept_misses(v, ["Stress had been building, and the game was where it came out."])
    assert [m.kind for m in kept] == ["misremembered"]

def test_a_stuck_miss_needs_its_angle_in_the_chat_too(): ...
def test_no_misses_give_no_hints():
    assert verify.writer_hints([]) is None and verify.overseer_hints([]) is None

# test_pipeline.py (FakeComplete gains a Verification queue)
async def test_the_verifier_runs_first_and_its_hints_reach_the_writer_and_the_overseer(): ...
    # calls[0].purpose == CHAT_VERIFIER; writer messages end with writer_hints; overseer input holds overseer_hints
async def test_an_unhandled_hint_sends_the_draft_back_with_the_hint(): ...
async def test_a_missing_hint_answer_counts_as_unhandled(): ...              # Review Focus 2
async def test_a_failed_verifier_leaves_the_turn_as_today_and_says_late(): ...
    # the Verification queue holds failed(); writer has no hints; outcome.late is True; reply is the draft
async def test_the_verifier_on_the_first_message_runs_with_no_hints(): ...   # Review Focus 3
async def test_an_unhandled_hint_on_a_turn_about_safety_forces_nothing(): ... # Review Focus 5
async def test_the_writer_budget_leaves_the_overseer_its_minimum(): ...
    # budget_seconds of the writer call <= 65 - 12 - 25

# test_prompts.py
def test_the_verifier_prompt_is_required_and_reports_only_misses(): ...
```

- [ ] **Step 2: Run them and watch them fail**

Run: `cd backend && pytest tests/unit/test_verify.py tests/unit/test_pipeline.py tests/unit/test_prompts.py -v -k "verif or hint"`
Expected: FAIL.

- [ ] **Step 3: Implement**

- **`pipeline.run`:**
  1. When `requests.verifier` is set, call the verifier with `purpose=llm_calls.Purpose.CHAT_VERIFIER` and `budget_seconds=VERIFIER_BUDGET_SECONDS`.
  2. On a `ServiceError`, log it, set `late=True`, and go on.
  3. Keep the misses through `kept_misses(…, requests.chat_texts)`.
  4. Add `writer_hints` as a system message after the writer's messages.
  5. Put `overseer_hints` after `draft_message` in the overseer's input.
  6. After the review, any miss whose `review.hints[i]` is missing or `handled=False` goes into `forced[VERIFIER_HINT]`: the joined hints that weren't handled. Its note is those hints.
- **`Outcome.trace`** adds `verifier: {"misses": len(misses), "late": late, "latency_ms": …}`. In debug mode it also has the misses themselves.
- **The prompt row.** `verifier.md` has id `10000000-0000-0000-0000-000000000028`, `name: verifier`, and the overseer's frontmatter (model, effort, temperature, routing). Its body is the prompt approved in Task 6.
- **`turn.py`:**
  - The verifier input is `[system: verifier prompt] + conversation(history) + [their_message, system: overseer_facts]`.
  - `chat_texts` is every message text in the window plus this message.
  - `"prompts"` gains `"verifier": version_of(config.require(facts.VERIFIER_PROMPT).content)`.
- **The migration** adds `'chat_verifier'` to `admin.llm_call_purpose`, the same way 042 adds its values.

- [ ] **Step 4: Apply the migration, reseed, and run every suite**

Run: `cd backend && supabase migration up --local` (or the repo's local command per `.claude/SUPABASE.md`), then the local reseed, then `pytest tests/unit -q && pytest tests/integration -q`.
Expected: all pass. The verifier row is seeded and active.

- [ ] **Step 5: Commit**

```bash
git commit -m "A verifier reads the whole chat first on every turn; its checked hints reach the writer's first draft and the overseer, and one left unhandled sends the draft back" -- backend/mani/chat/verify.py backend/content/prompts/verifier.md backend/supabase/migrations/043_llm_call_purpose_chat_verifier.sql backend/mani/db/llm_calls.py backend/mani/prompts/cache.py backend/mani/chat/facts.py backend/mani/chat/reply.py backend/mani/chat/pipeline.py backend/mani/chat/turn.py backend/tests/unit/test_verify.py backend/tests/unit/test_pipeline.py backend/tests/unit/test_prompts.py backend/tests/integration/test_seed_prompts.py
```

---

### Task 8: Live test in the browser (gated on muhammad's OK)

- [ ] **Step 1: Restart the worktree's backend and chat-tester.** Use the running background shells: stop them and start them again.
- [ ] **Step 2: Ask muhammad's OK for the paid run.** Give the call count: 2 scenarios × 3 styles, about 15 turns each, 4 calls a turn.
- [ ] **Step 3: Drive the runs.** Drive the brother scenario and one different scenario (not Imran's) in all three styles with the scratchpad `drive.py`.
- [ ] **Step 4: Read the runs blind in Claude Code and write the review.** Write it to `docs/reviews/2026-11-24-verifier-and-questions-live-test.md`, counting:
  - repeated questions;
  - misreadings, and whether the next reply fixed them;
  - thoughts recorded, and sets offered on them;
  - analysis phrases and stock lines;
  - the verifier's misses, how many were late, and the turn times.
- [ ] **Step 5: Commit the review** with `git commit -- docs/reviews/…`.

---

### Task 9: Records (muhammad approves the exact text first)

- [ ] **Step 1: Draft the records.**
  - **Decisions in force (`backend/PORT-STATUS.md`):**
    - the verifier reads first on every turn;
    - the questions already asked are listed by code;
    - a set works on a thought that hurts more than the facts, and a true belief is acknowledged;
    - a refused offer goes back;
    - the wording gate.
  - **Edit in place:** the chat turn's cost line, for the added call, and the call-count line.
  - **Journal:** `mani-vault/Journal/verifier-and-questions-2026-11-24.md`, with `summary:` and `failed:` lines from the spike and the live test.
- [ ] **Step 2: Show muhammad the exact text.** Write only what he approves.
- [ ] **Step 3: Commit,** with `git commit -- <those paths>`.
