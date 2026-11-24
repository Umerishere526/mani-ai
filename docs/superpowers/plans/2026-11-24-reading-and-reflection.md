# Reading the Person, and a Dispute That Asks — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The overseer keeps a two-layer reading of the person that code holds, a guess settles only when their next message fits a tentative reflection, offers wait for a settled belief, drafts that rewrite their reasons or need a "what?" go back, the stock-phrase check returns in code, and the prompts ask about proof at D and keep E balanced.

**Architecture:** The overseer's existing review gains a `reading` (what they said, and what may be underneath, each guess resting on a quote) and two checks (`faithful`, `plain`). A new module `mani/chat/reading.py` verifies quotes, moves guesses to *fits* or *corrected*, keeps them in `threads.understanding` under `readings`, and detects "what?". `decide` refuses an offer until a belief fits; `facts` hands the readings to both agents; `pipeline` forces a send-back on a stock line. The prompt files carry the rest.

**Tech Stack:** Python 3.14, FastAPI, Pydantic v2, pytest (asyncio), asyncpg, Supabase Postgres (local), markdown prompt files seeded by `scripts/seed.py`.

**Spec:** `docs/superpowers/specs/2026-11-24-reading-and-reflection-design.md` (approved by muhammad 2026-11-24). It builds on `docs/superpowers/specs/2026-11-24-overseer-and-style-writers-design.md`.

## Global Constraints

- Work only in `/Users/mac/Desktop/mani-ai-overseer` on branch `feat/overseer-and-style-writers`. Never push, never merge, never open a PR.
- Commit only your own paths: `git commit -m "<message>" -- <paths>`. Every message ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Python: `source /Users/mac/Desktop/mani-ai/backend/.venv/bin/activate`, run from `backend/`.
- Unit tests: `pytest tests/unit -q`. Integration: `DATABASE_URL=postgresql://postgres:postgres@127.0.0.1:54342/postgres SUPABASE_URL=http://127.0.0.1:54341 pytest tests/integration -q --deselect tests/integration/test_seed_prompts.py`. Output must be pristine.
- Every code file starts with two `# ABOUTME:` lines. Names and comments say what code does, never its history. No orphans: delete anything your change leaves unused.
- No paid model call (no live chat, no OpenRouter request) without muhammad's OK. Never write or run evals.
- No conversation content in a log line or a stored error. Text from the person or Mani goes in the trace only in debug mode (`settings.ai_debug_mode`).
- Never put Imran's scenario (friends drifting, working late, not wanting to disturb them) in any prompt or framework file. Prompt examples use other situations.
- Directive's prompt (`content/prompts/mani-directive.md`) is muhammad's own text. Its changes are shown to him as a diff and committed only on his OK (Task 7).
- Passing stays the normal case for the overseer. Both new checks fail only when it is sure.

## Review Focus

1. A quote copied with curly quotes, other case or trailing punctuation ("I don’t know." vs "i don't know") must still verify. → Task 2, `test_a_quote_verifies_through_case_curly_quotes_and_punctuation`.
2. "what?" must fire only on a short message that only asks what Mani meant. "What should I do about it?" and "what happened was he left" must not fire. → Task 2, `test_only_a_short_what_fires`.
3. Editing the last message must bring the readings back to what they were before that turn. → Task 4, `test_an_edit_restores_the_readings_from_before_the_turn`.
4. A turn that pauses the chat for safety must leave the readings unchanged. → Task 4, `test_a_pausing_turn_leaves_the_readings_unchanged`.
5. A guess they corrected, coming back reworded only in case or punctuation, must stay dropped. → Task 2, `test_a_guess_matching_a_rejected_reading_is_dropped`.

---

### Task 1: The stock-phrase check, restored and enforced

**Files:**
- Modify: `backend/mani/chat/check.py`
- Modify: `backend/mani/chat/pipeline.py`
- Modify: `backend/mani/chat/turn.py` (pass `earlier`)
- Test: `backend/tests/unit/test_check.py`, `backend/tests/unit/test_pipeline.py`

**Interfaces:**
- Produces (check.py): `STOCK: list[re.Pattern]`; `stock_phrase(text: str) -> str | None`; `repeated_opening(text: str, earlier: list[str]) -> str | None`; `habit(text: str, earlier: list[str]) -> str | None` (stock first, then opening); `stock_note(line: str) -> str`.
- Produces (pipeline.py): `Requests.earlier: tuple[str, ...] = ()` (Mani's earlier replies, oldest first); `Outcome.forced: str | None = None`; trace key `forced_by_code`.

- [ ] **Step 1: Restore the tests.** Copy the tests from `git show caaa9b6:backend/tests/unit/test_check.py`, except `test_the_edit_note_shows_the_draft_and_asks_for_only_the_phrase_to_change`. Add:

```python
def test_the_lines_from_the_test_chat_and_the_video_are_found():
    assert stock_phrase("Sorry, that was a clumsy way to put it. When did you last talk?") == "that was a clumsy way to put it"
    assert stock_phrase("I truly empathize with what you're feeling.") == "I truly empathize with what you're feeling"
    assert stock_phrase("I understand how you feel.") is not None
    assert stock_phrase("Don't worry, there's a way out.") is not None
    assert stock_phrase("You'll be fine.") is not None

def test_plain_mentions_of_worry_and_understanding_are_left_alone():
    assert stock_phrase("What worries you most about calling her?") is None
    assert stock_phrase("I understand she moved in March.") is None

def test_the_note_quotes_the_line_and_asks_for_plain_words():
    note = stock_note("where does that leave you")
    assert '"where does that leave you"' in note and "plain words" in note and "everything else" in note
```

- [ ] **Step 2: Run it.** `pytest tests/unit/test_check.py -q`. Expected: FAIL (`stock_phrase` not defined).

- [ ] **Step 3: Restore `check.py`.** Bring back `STOCK`, `stock_phrase`, `_SENTENCE`, `_OPENING_WORDS`, `_opening` and `repeated_opening` exactly as at caaa9b6, plus `americanize` as now. Add these three patterns to `STOCK`:
  - `r"\bthat was a clumsy way\b[^.?!]*"`
  - `r"\bI (?:truly |really |completely )?(?:empathi[sz]e|understand (?:exactly )?how you feel)\b[^.?!]*"`
  - `r"\b(?:don'?t (?:you )?worry|there'?s a way out|you'?ll be (?:fine|okay|ok)|everything will be (?:fine|okay|ok))\b[^.?!]*"`

  Write `habit` and `stock_note`. The note's exact text: `f'Your draft says "{line}", a line said to everyone or said before in this conversation. Put plain words about what they said in its place, or drop it; keep everything else.'` Update the ABOUTME lines.

- [ ] **Step 4: Run it.** `pytest tests/unit/test_check.py -q`. Expected: PASS.

- [ ] **Step 5: Write the pipeline tests** in `tests/unit/test_pipeline.py`:

```python
async def test_a_passed_draft_with_a_stock_line_is_sent_back_with_codes_note():
    stock = DRAFT.model_copy(update={"text": "Where does that leave you with her?"})
    complete = FakeComplete([stock, REDRAFT], [review()])
    outcome = await run(complete)
    assert outcome.redraft is not None and outcome.forced == "Where does that leave you with her"
    assert complete.calls[-1]["messages"][-1]["content"] == f"{pipeline.NOTE_HEADING}: {check.stock_note(outcome.forced)}"

async def test_a_send_back_keeps_the_overseers_note_and_adds_codes():
    stock = DRAFT.model_copy(update={"text": "That's a lot to carry. What happens when she rings?"})
    complete = FakeComplete([stock, REDRAFT], [review("send_back", NOTE)])
    await run(complete)
    sent = complete.calls[-1]["messages"][-1]["content"]
    assert NOTE in sent and check.stock_note("a lot to carry") in sent

async def test_a_sentence_opening_as_an_earlier_reply_did_is_sent_back():
    again = DRAFT.model_copy(update={"text": "I'd like to understand what she says."})
    complete = FakeComplete([again, REDRAFT], [review()])
    outcome = await run(complete, earlier=("I'd like to understand more about the taps.",))
    assert outcome.forced == "I'd like to understand"

async def test_a_redraft_still_holding_a_stock_line_goes_out_without_a_second_redraft():
    stock = DRAFT.model_copy(update={"text": "That's a lot to carry."})
    complete = FakeComplete([stock, stock], [review()])
    outcome = await run(complete)
    assert outcome.redraft is not None and len(complete.calls) == 3

async def test_a_safety_turn_is_never_forced():
    stock = DRAFT.model_copy(update={"text": "That's a lot to carry."})
    complete = FakeComplete([stock], [review(safety=Safety(level="danger"), safety_text="Call now.")])
    outcome = await run(complete)
    assert outcome.redraft is None and outcome.forced is None

def test_the_trace_names_a_forced_line_only_in_debug(): ...
    # Build an Outcome with forced="a lot to carry": trace(debug=False)["forced_by_code"] is True,
    # trace(debug=True)["forced_by_code"] == "a lot to carry"; with forced None the key is absent.
```

  The test module's `run(...)` helper gains `earlier=()` and passes it into `requests(...)`.

- [ ] **Step 6: Run it.** `pytest tests/unit/test_pipeline.py -q`. Expected: the new tests FAIL.

- [ ] **Step 7: Implement it in `pipeline.run`.** After the review, and only when the turn is not about safety:
  - `line = check.habit(draft.value.text, list(requests.earlier))`.
  - If there is a line, the note becomes the overseer's note (when it sent back) followed by `check.stock_note(line)`, separated by a space. The verdict is treated as `send_back`.
  - The redraft path runs unchanged (budget rule included).
  - If the redraft still holds a habit, log a warning without the line and send it.
  - `Outcome.forced = line`.
  - In `Outcome.trace`, add `forced_by_code`: the line in debug, `True` otherwise, absent when there is none.

  In `turn.py`, build `earlier` from the Mani messages in `history`, oldest first, and pass it to `pipeline.Requests`.

- [ ] **Step 8: Run all unit and integration tests.** Expected: PASS.

- [ ] **Step 9: Commit.**

```bash
git commit -m "Code finds the stock lines and repeated openings again, adds the clumsy-wording, claimed-empathy and false-hope lines, and sends a draft that holds one back with its own note

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- backend/mani/chat/check.py backend/mani/chat/pipeline.py backend/mani/chat/turn.py backend/tests/unit/test_check.py backend/tests/unit/test_pipeline.py
```

---

### Task 2: The reading's shapes, and the module that keeps it

**Files:**
- Modify: `backend/mani/chat/reply.py`
- Create: `backend/mani/chat/reading.py`
- Modify: `backend/mani/chat/record.py` (`READINGS`, `with_outcomes(..., readings=...)`)
- Modify: `backend/tests/integration/fixtures.py`, `backend/tests/unit/test_pipeline.py` (fixtures fill the new required fields)
- Test: `backend/tests/unit/test_reading.py` (new), `backend/tests/unit/test_reply.py`, `backend/tests/unit/test_record.py`

**Interfaces:**
- Produces (reply.py):

```python
class Underneath(BaseModel):
    id: str | None = None
    kind: Literal["belief", "other"]
    text: str
    quote: str
    in_their_words: bool = False
    said_back: str | None = None
    answer: Literal["fits", "corrected", "unanswered"] | None = None
    instead: str | None = None

class Reading(BaseModel):
    said: str
    underneath: list[Underneath] = Field(default_factory=list)
```

  - `Review.reading: Reading` (required; listed before `checks`).
  - `Checks.faithful: Literal["kept", "rewrote"]` and `Checks.plain: Literal["plain", "unclear"]` (required).
  - `TurnReply.reading: Reading | None = None`, which `Outcome.reply()` fills from the review.

  Field descriptions are one or two plain lines each, taken from the spec's section 1. The descriptions for `faithful` and `plain` come from section 2.
- Produces (reading.py):
  - `MAX_KEPT = 6`
  - `normalize(text: str) -> str`
  - `quoted(quote: str, texts: Sequence[str]) -> bool`
  - `kept(record: dict) -> list[dict]`
  - `settled_belief(readings: list[dict]) -> str | None` (the text of the most recent `belief` at `fits`)
  - `@dataclass(frozen=True) class Applied: readings: list[dict]; corrected: list[dict]; trace: list[dict]`
  - `apply(record: dict, reading: Reading, *, their_messages: Sequence[str], last_reply: str | None) -> Applied`
  - `confused(message: str) -> bool`

  A kept reading is the dict `{"id": "r1", "kind": "belief"|"other", "text": str, "quote": str, "status": "guessed"|"fits", "said_back_once": bool}`.

  `Applied.corrected` entries are `{"reading": text, "kind": "misread", "instead": str | None}`, ready for `with_outcomes(newly_rejected=...)`.

  `Applied.trace` entries are `{"text": str, "outcome": one of "kept", "fits", "corrected", "unanswered", "dropped_quote", "dropped_rejected", "dropped_unknown_id", "dropped_cap"}`.
- Produces (record.py):
  - `READINGS = "readings"`
  - `with_outcomes(..., readings: list[dict] | None = None)`: None keeps what is stored, and a list replaces it (an empty list removes the key).

- [ ] **Step 1: Write the failing tests** in `tests/unit/test_reading.py`. Use a `reading(*entries, said="...")` helper that builds a `Reading`.

```python
THEIRS = ["we haven't talked in months", "I’m scared we’ll just stop being friends."]
LAST = "Maybe part of you wonders whether the friendship is already ending."

def test_a_new_guess_resting_on_their_words_is_kept_as_guessed():
    applied = apply({}, reading(Underneath(kind="belief", text="the friendships will end", quote="haven't talked in months")),
                    their_messages=THEIRS, last_reply=None)
    assert applied.readings == [{"id": "r1", "kind": "belief", "text": "the friendships will end",
                                 "quote": "haven't talked in months", "status": "guessed", "said_back_once": False}]

def test_a_guess_with_a_made_up_quote_is_dropped():
    applied = apply({}, reading(Underneath(kind="other", text="x", quote="they never call me")), their_messages=THEIRS, last_reply=None)
    assert applied.readings == [] and applied.trace[0]["outcome"] == "dropped_quote"

def test_a_quote_verifies_through_case_curly_quotes_and_punctuation():
    assert quoted("i'm scared we'll just stop being friends", THEIRS)
    assert quoted("“we haven’t talked in months.”", THEIRS)

def test_a_belief_their_own_words_state_fits_at_once():
    entry = Underneath(kind="belief", text="we'll stop being friends", quote="scared we'll just stop being friends", in_their_words=True)
    assert apply({}, reading(entry), their_messages=THEIRS, last_reply=None).readings[0]["status"] == "fits"

def test_a_guess_said_back_and_taken_up_fits():
    entry = Underneath(kind="belief", text="the friendship is ending", quote="haven't talked in months",
                       said_back="whether the friendship is already ending", answer="fits")
    assert apply({}, reading(entry), their_messages=THEIRS, last_reply=LAST).readings[0]["status"] == "fits"

def test_fits_without_the_said_back_words_in_manis_last_reply_stays_guessed():
    entry = Underneath(kind="belief", text="t", quote="haven't talked in months", said_back="you feel abandoned", answer="fits")
    assert apply({}, reading(entry), their_messages=THEIRS, last_reply=LAST).readings[0]["status"] == "guessed"

def test_a_corrected_reading_leaves_the_list_and_is_handed_to_the_rejected_list():
    record = {"readings": [{"id": "r1", "kind": "belief", "text": "t", "quote": "q", "status": "fits", "said_back_once": True}]}
    applied = apply(record, reading(Underneath(id="r1", kind="belief", text="t", quote="haven't talked in months",
                                               answer="corrected", instead="it's just the hours I work")),
                    their_messages=THEIRS, last_reply=LAST)
    assert applied.readings == [] and applied.corrected == [{"reading": "t", "kind": "misread", "instead": "it's just the hours I work"}]

def test_a_guess_matching_a_rejected_reading_is_dropped():
    record = {"rejected": [{"reading": "You feel abandoned.", "instead": None}]}
    applied = apply(record, reading(Underneath(kind="other", text="you feel ABANDONED", quote="haven't talked in months")),
                    their_messages=THEIRS, last_reply=None)
    assert applied.readings == [] and applied.trace[0]["outcome"] == "dropped_rejected"

def test_an_unanswered_reflection_stays_guessed_and_is_marked_said_back_once(): ...
    # The stored r1 is guessed. An answer of unanswered with a verified said_back → status guessed, said_back_once True.

def test_an_unknown_id_is_dropped(): ...
    # Underneath(id="r9", ...) when no r9 is kept → outcome dropped_unknown_id.

def test_past_the_cap_the_oldest_guess_goes_first():
    # Six stored readings, r1 fits and r2..r6 guessed, plus one new guess → seven. r2 is dropped, r1 stays, and the
    # new one is r7.

def test_settled_belief_is_the_most_recent_belief_that_fits(): ...
    # [belief r1 fits "a", other r2 fits "b", belief r3 fits "c", belief r4 guessed "d"] → "c"; none fit → None.

def test_only_a_short_what_fires():
    for said in ("what?", "What", "huh?", "what do you mean?", "I don't understand", "i dont get it", "Sorry?",
                 "what does that mean", "come again?", "I'm confused"):
        assert confused(said), said
    for said in ("What should I do about it?", "what happened was he left", "I don't understand why she left",
                 "what do you mean by that, I told you I work late every night"):
        assert not confused(said), said
```

  In `test_reply.py`, the route test asserts `set(route) == {"came_for", "came_for_when"}`; that is Task 3's change, so leave it to Task 3. Add a test that `Review` requires `reading`, and that `Checks` requires `faithful` and `plain`.

  In `test_record.py`, add: `with_outcomes(record, ..., readings=[...])` stores them, `readings=None` keeps them, and `readings=[]` removes the key.

- [ ] **Step 2: Run it.** `pytest tests/unit/test_reading.py tests/unit/test_reply.py tests/unit/test_record.py -q`. Expected: FAIL (module missing).

- [ ] **Step 3: Implement `reply.py`, `record.py` and `reading.py`.**
  - `normalize`: casefold, curly quotes to straight, every character that is not a letter, digit, apostrophe or space becomes a space, then collapse whitespace and strip. `quoted` is true when the normalized quote is non-empty and is a substring of a normalized text.
  - `confused`: true when the message has at most 8 words and its normalized form, with `dont`/`don't` treated alike, is one of: `what`, `huh`, `what do you mean`, `what does that mean`, `i don't understand`, `i don't get it`, `meaning`, `sorry`, `come again`, `what is that`, `i'm confused`.
  - `apply`, in this order per entry:
    1. An `id` not kept → `dropped_unknown_id`.
    2. A new entry whose quote doesn't verify against `their_messages` → `dropped_quote`.
    3. A new entry whose normalized text equals a normalized `reading` in `record["rejected"]` → `dropped_rejected`.
    4. `corrected` → removed from the list and added to `corrected`. The said-back check is not needed here.
    5. `fits` with a `said_back` that verifies against `last_reply` → status `fits`.
    6. `unanswered` with a verified `said_back` → `said_back_once` True.
    7. A new `belief` with `in_their_words` and a verified quote → `fits`.
    8. A new entry otherwise → `guessed`.

    New ids continue from the highest kept number. The cap runs last.
  - Update `fixtures.said()`, `CHECKS` in both fixture files, and the pipeline tests' `review()` so every `Review` has `reading=Reading(said="")` by default and `Checks` carries `faithful="kept", plain="plain"`. `said()` passes a `reading=` keyword through to the review.

- [ ] **Step 4: Run all unit and integration tests.** Expected: PASS.

- [ ] **Step 5: Commit.**

```bash
git commit -m "The overseer's review carries a reading of the person and two more checks, and a module keeps the readings: quotes verified, guesses settled by a reflection their next message takes up, corrections handed to the rejected list, and a short 'what?' recognized

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- backend/mani/chat/reply.py backend/mani/chat/reading.py backend/mani/chat/record.py backend/tests/unit/test_reading.py backend/tests/unit/test_reply.py backend/tests/unit/test_record.py backend/tests/unit/test_pipeline.py backend/tests/integration/fixtures.py
```

---

### Task 3: The writer stops grading its own guess; both agents get the readings

**Files:**
- Modify: `backend/mani/chat/reply.py` (`Route`: only `came_for` and `came_for_when`)
- Modify: `backend/mani/chat/facts.py`
- Test: `backend/tests/unit/test_facts.py`, `backend/tests/unit/test_reply.py`

**Interfaces:**
- Consumes: `reading.kept`, `reading.settled_belief` (Task 2).
- Produces (facts.py):
  - `readings_line(readings: list[dict], *, with_ids: bool) -> str | None`
  - `CONFUSED_FACT: str`
  - `_facts(..., confused: bool = False)`, passed through `writer_facts` and `overseer_facts`
  - `_holds_confirmed_core(stage: dict, belief: str | None) -> bool`
  - `_running_line(..., belief: str | None = None)`

- [ ] **Step 1: Write the failing tests.** In `test_reply.py`, the Route test asserts `{"came_for", "came_for_when"}`. In `test_facts.py`, rewrite the 13 `core`/`core_confirmed` tests to use `record={"readings": [...]}` and add:

```python
FITS = {"id": "r1", "kind": "belief", "text": "I'm not good enough for the role", "quote": "q", "status": "fits", "said_back_once": True}
GUESS = {"id": "r2", "kind": "other", "text": "she wants recognition", "quote": "nobody noticed", "status": "guessed", "said_back_once": False}

def test_the_readings_line_says_what_fits_and_what_is_still_a_guess():
    line = readings_line([FITS, GUESS], with_ids=False)
    assert "they took this as theirs: the belief that I'm not good enough for the role" in line
    assert 'A guess not yet said back: she wants recognition (it rests on their words: "nobody noticed")' in line
    assert "no yes-or-no question" in line and "Their reasons stay as they gave them" in line and "r1" not in line

def test_the_overseer_sees_the_ids():
    assert "(r2)" in readings_line([FITS, GUESS], with_ids=True)

def test_a_guess_said_back_once_is_named_so(): ...
    # A GUESS with said_back_once True reads "Said back once, not taken up: she wants recognition".

def test_no_readings_means_no_line():
    assert readings_line([], with_ids=False) is None

def test_b_says_back_the_belief_that_fits():   # replaces the route-based test at line ~329
    told = writer_facts(ctx(), config(), **given(record={"readings": [FITS]}, running=running("abcde", "belief")))
    assert "I'm not good enough for the role" in told and "never ask what they tell themselves again" in told

def test_a_guess_is_never_said_back_as_bs_answer(): ...
    # Same with GUESS as a belief at status guessed → the "already told you this stage's answer" sentence is absent.

def test_the_route_line_no_longer_mentions_the_core():
    assert route_line({"came_for": "the job", "came_for_when": "now"}) == "They came for: the job (it is happening now)."

def test_a_confused_message_tells_both_agents_to_ask_again_plainly():
    for build in (writer_facts, overseer_facts):
        assert CONFUSED_FACT in build(ctx(), config(), **given(confused=True))
        assert CONFUSED_FACT not in build(ctx(), config(), **given())
```

  Use the helpers already in `test_facts.py` for `ctx`, `config`, `given` and `running`, and match their real names.

- [ ] **Step 2: Run it.** `pytest tests/unit/test_facts.py tests/unit/test_reply.py -q`. Expected: FAIL.

- [ ] **Step 3: Implement it.**
  - Drop `core` and `core_confirmed` from `Route`.
  - `route_line` says only `came_for`.
  - `readings_line` exact form, with each part present only when it has entries, joined by spaces:
    - `"What's underneath, kept from earlier replies:"`
    - `"they took this as theirs: the belief that <text>."` for a `belief` at `fits`, or `"they took this as theirs: <text>."` for `other`
    - `"A guess not yet said back: <text> (it rests on their words: \"<quote>\")."`
    - `"Said back once, not taken up: <text>."`
    - and always last: `"A guess is said back once, tentatively, with no yes-or-no question, and never built on until it fits; build on one their latest message clearly takes up as theirs. Their reasons stay as they gave them."`

    With ids, each text is followed by ` (r1)`.
  - `CONFUSED_FACT = "They didn't understand your last reply. Ask the same thing again in plain words about their situation, in one short sentence, with no apology and no comment on your wording."`
  - Add the readings line to both agents' facts, just before the rejected line, so the rejected line stays last. Add `CONFUSED_FACT` when `confused` is set.
  - `_running_line` gets `belief=reading.settled_belief(reading.kept(record))`.

- [ ] **Step 4: Run all unit tests.** Expected: PASS.

- [ ] **Step 5: Commit.**

```bash
git commit -m "The writer no longer notes or confirms the belief underneath: both agents are handed the readings code keeps, B says back only a belief that fits, and a 'what?' tells both to ask again plainly

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- backend/mani/chat/reply.py backend/mani/chat/facts.py backend/tests/unit/test_facts.py backend/tests/unit/test_reply.py
```

---

### Task 4: The turn applies the reading, and an offer waits for a belief that fits

**Files:**
- Modify: `backend/mani/chat/decide.py`, `backend/mani/chat/turn.py`
- Modify: `backend/tests/integration/fixtures.py` (`belief_in_their_words`)
- Test: `backend/tests/unit/test_decide.py`, `backend/tests/integration/test_turn.py`, plus every offer test this breaks

**Interfaces:**
- Consumes: `reading.apply`, `reading.confused`, `reading.settled_belief`, `record.with_outcomes(readings=)` (Task 2); `_facts(confused=)` (Task 3).
- Produces:
  - `decide(..., belief_settled: bool)`. `_offer` refuses when it is False.
  - fixtures `belief_in_their_words(quote: str, text: str | None = None) -> Reading` (one `belief` with `in_their_words=True`; `text` defaults to `quote`).
  - trace key `reading`: a list of `{"outcome"}` entries, with `"text"` added and a `"said"` key only in debug.

- [ ] **Step 1: Write the failing tests.**

```python
# test_decide.py
def test_an_offer_with_no_belief_that_fits_is_refused():
    decision = decide_offer(belief_settled=False)   # build with the module's existing helper for a clear offer
    assert decision.refused == "offer" and decision.technique is None

def test_an_offer_with_a_belief_that_fits_is_the_lead_in():
    assert decide_offer(belief_settled=True).refused is None
```

```python
# test_turn.py
async def test_a_belief_said_back_and_taken_up_settles_and_lets_the_offer_through(alice, model): ...
    # Turn 1: draft text "Maybe you're scared the friendship is already over." passes.
    # Turn 2: the person writes "yeah, it feels like it"; the review's reading has a belief with
    #   said_back="scared the friendship is already over", answer="fits", and quote from turn 1's message.
    #   The draft offers abcde. The stored readings show status fits, and the reply has the lead-in buttons.

async def test_an_offer_resting_on_an_unverified_reflection_is_refused(alice, model): ...
    # Same, but said_back is words Mani never said → the readings stay guessed and the turn's refused is "offer".

async def test_a_corrected_reading_is_kept_as_rejected_and_handed_back_last(alice, model): ...
    # A stored reading r1 is corrected → it is gone from readings, record["rejected"] holds it, and the next
    #   turn's writer facts end with the rejected line naming it.

async def test_a_pausing_turn_leaves_the_readings_unchanged(alice, model): ...
    # A stored reading, then a danger turn with nobody with them, so it pauses, and a review whose reading adds a
    #   new guess → the stored readings are the same as before.

async def test_an_edit_restores_the_readings_from_before_the_turn(alice, model): ...
    # Model it on test_an_edit_restores_the_route_from_before_the_turn.

async def test_a_what_tells_both_agents_to_ask_again(alice, model): ...
    # The person writes "what?" → CONFUSED_FACT is in the facts the writer and the overseer were sent.
```

  Then run the integration suite. Every existing test whose draft offers a set now fails at the gate. Give each one's offering review `reading=belief_in_their_words("<a phrase from that test's own user message>")`.

- [ ] **Step 2: Run it.** `pytest tests/unit/test_decide.py -q` and the integration `test_turn.py`. Expected: the new tests FAIL.

- [ ] **Step 3: Implement it.**
  - `decide._offer`: refused unless `belief_settled`.
  - In `turn._apply`, after `judgment` and before `decide`:
    - `applied = reading.apply(record, reply.reading, their_messages=<their message texts from history, plus content>, last_reply=<last Mani message>)` when `reply.reading` is set and `not judgment.pausing`; otherwise no change.
    - `belief_settled = reading.settled_belief(applied.readings if applied else reading.kept(record)) is not None`.
  - In `_updates`:
    - `readings=applied.readings` (None when not applied);
    - `newly_rejected` adds `applied.corrected`;
    - on a turn about safety, the readings are still applied (the spec: they describe the person's words).
  - In `turn` before the calls: `confused=reading.confused(content)` goes into `given`.
  - Add `reading` to the trace as specified.

- [ ] **Step 4: Run all unit and integration tests.** Expected: PASS.

- [ ] **Step 5: Commit.**

```bash
git commit -m "Each turn applies the overseer's reading before the move is decided, an offer of any set waits for a belief that fits, and the readings come back with an edit and stay put on a pause

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- backend/mani/chat/decide.py backend/mani/chat/turn.py backend/tests/unit/test_decide.py backend/tests/integration/test_turn.py backend/tests/integration/fixtures.py
```

  Add any other integration test file you had to change to that list.

---

### Task 5: The overseer's prompt

**Files:**
- Modify: `backend/content/prompts/overseer.md`
- Test: `backend/tests/unit/test_prompts.py`

**Interfaces:**
- Consumes: the field names and values of `Reading`, `Underneath` and `Checks` (Task 2).

- [ ] **Step 1: Write the failing tests.**
  - Extend `test_the_overseer_prompt_names_every_field_and_value_of_the_review` with every field of `Reading` and `Underneath`, and the `Literal` values of `Underneath.kind`, `Underneath.answer`, `Checks.faithful` and `Checks.plain`.
  - Add the three new code patterns' sample lines to `STOCK_PHRASES` ("that was a clumsy way", "i truly empathize", "don't worry").
  - Add:

```python
def test_the_overseer_reads_two_layers_and_settles_a_guess_without_a_yes():
    reading = section(OVERSEER["content"], "# The reading")
    assert "No yes is needed" in reading and "copied exactly" in reading and "counts for this reply" in reading

def test_the_overseer_sends_back_a_rewritten_reason_and_a_line_that_needs_a_what():
    checks = section(OVERSEER["content"], "# Faithful and plain")
    assert "`rewrote`" in checks and "`unclear`" in checks
    assert "where does that leave you" in checks.lower()

def test_the_overseer_reads_blame_and_early_advice_as_labels():
    labels = section(OVERSEER["content"], "# Style")
    assert "perspective" in labels and "unasked advice" in labels

def test_the_overseer_prompt_has_no_imran():
    assert not any(word in OVERSEER["content"].lower() for word in ("work late", "disturb them", "drifted apart"))
```

- [ ] **Step 2: Run it.** `pytest tests/unit/test_prompts.py -q`. Expected: FAIL.

- [ ] **Step 3: Edit `overseer.md`.**
  - In the opening list of five things, step 3 adds "is the draft faithful to what they said and plain enough to need no 'what?'".
  - Add `the readings code keeps` to "What you are sent".
  - Add this section after "# Safety"'s "When safety is the subject" and before "# The cadence":

```markdown
# The reading

Before you judge the draft, read their latest message on two layers, and fill `reading`.

- `said`: their latest message in plain words, with their own reasons, nothing added. A reason they gave stays the reason they gave.
- `underneath`: what may lie under their words: the belief, fear or troubling thought (`belief`), or a want, a cost or a meaning (`other`). Give only entries that are new or that their latest message answers: usually none, one or two.

Each entry:

- `text`: the reading, in plain words, briefly.
- `quote`: their words it rests on, copied exactly from one of their messages. Code drops an entry whose quote is not in their messages.
- `in_their_words`: true only for a belief their quoted words state outright ("I'm afraid I'll never be good enough at this job"). A hint is false: it stays a guess until Mani says it back.
- `said_back`: when Mani's last reply said this reading back, the words of that reply that said it, copied exactly. Otherwise null.
- `answer`: with `said_back`, how their latest message answers it. `fits` when they take it as theirs: they build on it, give more of it, or answer inside it. No yes is needed. `corrected` when they say it is wrong or say what is true instead, with `instead`. `unanswered` when they move elsewhere.
- `id`: for a reading the facts list, its id; null for a new one.

The facts list the readings code keeps. Only a reading at fits is settled. A `fits` you give in this review counts for this reply: a draft that builds on it is faithful, and an offer may rest on it.
```

  - Add this section after "# Insight" and before "# Style":

```markdown
# Faithful and plain

`faithful` reads `rewrote` when the draft:

- changes a reason they gave, or puts its own cause in place of theirs, such as explaining what they did as a product of their belief;
- adds a cause, a motive or a meaning they never said, about themselves or about someone else;
- treats as settled a reading that is not at fits in the facts or in this review.

Otherwise `kept`.

`plain` reads `unclear` when they would likely have to ask what it means:

- a question about an idea or a stance ("the idea that…", "holding on to it", "where does that leave you") instead of something in their life: a person, a day, a message, what they would do;
- a sentence no friend would say out loud to them.

Otherwise `plain`. When the facts say they didn't understand Mani's last reply, a draft that asks it again in the same abstract words reads `unclear`.

Your note for `rewrote` quotes their own words for what they said. Your note for `unclear` names the line. Neither gives wording for the reply.
```

  - Under Style's "No labeling", replace the bullet "adds a detail, a cause or a motive they did not give…", which `faithful` now judges, with two bullets:
    - "tells them their way of seeing it, their perspective or their belief is the problem: that reads as blame";
    - "gives unasked advice before Mani has said back what they are going through".
  - Under the Supportive and Reflective drift bullets, add: "a summary of their pain that leaves out the strongest words they used".
  - Under Habits, "Lines that could be said to anyone", add:
    - "I truly empathize", "I understand how you feel" and lines of their shape;
    - "Don't worry", "there's a way out", "you'll be fine", "everything will be okay";
    - "That was a clumsy way to put it".
  - Under Insight, after the tap-and-car paragraph, add:

```markdown
The two things can also be something they do and something they fear from someone else. A woman says her sister hasn't asked how her exams went. Later she says she hasn't asked her sister about her new job, because she didn't want to bother her. Side by side, as a question, these let her see it for herself.
```

  - Under "What you fill in": add `reading`, and add `faithful` and `plain` to `checks`. `verdict` is `send_back` also on `rewrote` and `unclear`. The note order becomes: "a refused move first, then a rewritten reason, then circling or an insight that is due, then a line that needs a 'what?', then a label, then style, then a habit." Add the note example `"He said he works late and doesn't want to bother them. Keep that as his reason."`

- [ ] **Step 4: Run `pytest tests/unit/test_prompts.py -q`.** Expected: PASS.

- [ ] **Step 5: Commit.**

```bash
git commit -m "The overseer reads each message on two layers, settles a guess from the answer that follows it, and sends back a draft that rewrites their reason, needs a 'what?', blames their way of seeing it, or claims empathy

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- backend/content/prompts/overseer.md backend/tests/unit/test_prompts.py
```

---

### Task 6: ABCDE's D asks and E is balanced; the Supportive and Reflective writers

**Files:**
- Modify: `backend/content/frameworks/abcde.md`, `backend/content/prompts/mani-supportive.md`, `backend/content/prompts/mani-reflective.md`
- Test: `backend/tests/unit/test_abcde_content.py`, `backend/tests/unit/test_prompts.py`

- [ ] **Step 1: Write the failing tests.**

```python
# test_abcde_content.py
def test_d_asks_about_proof_and_never_tells(abcde):
    dispute = abcde.stages["dispute"]
    for question in ("Is that something you know, or something you're guessing?",
                     "Is there another reason they might be doing that?",
                     "What's the worst that could happen, and what's most likely?", "If it did happen, what could you do?"):
        assert question in dispute["question_bank"]
    assert "never tells them the belief is wrong" in dispute["purpose"]

def test_e_is_balanced_and_never_denies_what_d_found(abcde):
    assert "Balanced is not positive" in abcde.stages["effective"]["ready_when"]
```

```python
# test_prompts.py — over SUPPORTIVE and REFLECTIVE (and DIRECTIVE once Task 7 lands: list it then)
WRITER_RULES = ("never follow it with a yes-or-no question", "Their reasons stay as they gave them",
                "Never ask about an idea or a stance", "ask the same thing again in plain words",
                "At D, ask about the proof", "When D shows the belief is borne out",
                "an idea waits until you have said back what they are going through",
                "starts from something they have said already works for them",
                "When they say they have to go while the set is running")

def test_supportive_and_reflective_carry_the_reading_and_proof_rules():
    for name in ("supportive", "reflective"):
        for rule in WRITER_RULES:
            assert rule in PROMPTS[name]["content"], (name, rule)
        assert "keep the strongest words they used" in PROMPTS[name]["content"]

def test_no_writer_prompt_asks_the_writer_to_confirm_the_core():
    for name in ("supportive", "reflective"):
        assert "core_confirmed" not in PROMPTS[name]["content"] and "`core`" not in PROMPTS[name]["content"]

def test_no_writer_prompt_or_framework_holds_imran(): ...
    # "work late", "disturb them" and "drifted apart" appear in no writer prompt and not in abcde.md.
```

  Update `test_every_style_describes_the_draft_s_fields` (line ~77) to `("came_for", "came_for_when", "options", "feelings")`.

- [ ] **Step 2: Run them.** Expected: FAIL.

- [ ] **Step 3: Edit `abcde.md`.** Exact text, from the approved spec:
  - Append the four questions to `dispute.question_bank`.
  - Append to `dispute.purpose`: " The questions are about the proof for the belief in their own situation, and they ask: Mani never tells them the belief is wrong or that their way of seeing it is the problem. When what they said in C shows them doing the same thing they fear from others, D may put the two side by side as a question."
  - Append to `effective.purpose` and to `effective.ready_when`: " Balanced is not positive: it takes in what D found on both sides. When D showed the belief is borne out (what they fear is happening), the new view keeps that and adds what is still theirs to do; Mani never offers a belief that denies what they found."

- [ ] **Step 4: Edit both writers.** Keep each file's voice. Add these rules word for word where named, adjusting only "you"/"they" grammar to fit the surrounding bullets.
  - **"# Finding the core":**
    - "When you have a reading of what is underneath, say it once, tentatively, as a statement ("Maybe…", "I wonder if…", "It sounds like… perhaps"), and never follow it with a yes-or-no question such as "Is that right?" or "Is that it?". Their next message is their answer: build on it when they take it as theirs, and let it go when they don't."
    - "Their reasons stay as they gave them. Never put your own cause in place of theirs, and never explain what they did as a product of the belief."
  - **"# How you sound":**
    - "Ask about something in their life: a person, a day, a message, what they would do. Never ask about an idea or a stance ("the idea that…", "holding on to it", "where does that leave you"). If a friend wouldn't say the sentence out loud to them, say it plainly."
    - "When they ask what you meant, ask the same thing again in plain words about their situation, in one short sentence, with no apology and no comment on your wording."
    - "When you say back something painful, keep the strongest words they used ("I feel like I don't have a soul"), never a softer summary."
  - **"# What a good reply gives"** (or its practical-help bullet):
    - "Unasked, an idea waits until you have said back what they are going through. When they ask for help, give it in that reply."
    - "A practical idea starts from something they have said already works for them. Never ask what they have tried instead of helping when they asked."
  - **"# Inside the set of questions":**
    - "At D, ask about the proof for the belief in their own situation, one question per reply: what they know and what they are guessing, another reason the other person might act that way, the worst that could happen and what is most likely. Ask; never tell them the belief is wrong or that their way of seeing it is the problem."
    - "When what they told you at C shows them doing the same thing they fear from someone else, D may put the two side by side as a question. Someone believes their sister doesn't care anymore because she has stopped calling, and at C said they've been too worn out after work to call her: "You've been too worn out to call her. Could something be keeping her from calling you?""
    - "When D shows the belief is borne out, say so in a plain sentence and stay with how that feels; if it is painful, ask nothing in that reply. The new belief then keeps what is true and adds what is still theirs to do. Never offer one that denies what they found."
    - "When they say they have to go while the set is running, don't push through the stages left: leave them one thing to try, say goodbye, and set `action` to `stop`."
  - **"# What you fill in"**, the `route` bullet becomes: "- `route`: your reading of the moment, decided before you write. `came_for` is what they came to talk about, kept unless they change it, with `came_for_when` (`past`, `now` or `ahead`)."
  - Remove any other sentence that tells the writer to confirm or mark the core, and any example ending a reading with "Is that right?" or "Is that it?". A check of the situation (A's) stays.

- [ ] **Step 5: Run `pytest tests/unit -q`.** Expected: PASS. Then reseed locally: `python scripts/seed.py` (DB env as in Global Constraints) and run `test_seed_prompts` with integration. Expected: PASS.

- [ ] **Step 6: Commit.**

```bash
git commit -m "ABCDE's Dispute asks about the proof and never tells, its new belief is balanced rather than positive, and Supportive and Reflective say a reading once without a yes-or-no question, keep their reasons, ask about their life in plain words and keep their strongest words

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- backend/content/frameworks/abcde.md backend/content/prompts/mani-supportive.md backend/content/prompts/mani-reflective.md backend/tests/unit/test_abcde_content.py backend/tests/unit/test_prompts.py
```

---

### Task 7: The Directive writer (muhammad approves the diff before it is committed)

**Files:**
- Modify: `backend/content/prompts/mani-directive.md`
- Test: `backend/tests/unit/test_prompts.py`

- [ ] **Step 1: Extend the tests.** Add `"directive"` to `test_supportive_and_reflective_carry_the_reading_and_proof_rules`, without the strongest-words rule, which is for Supportive and Reflective only (rename the test `test_every_writer_carries_the_reading_and_proof_rules`). Add it to `test_no_writer_prompt_asks_the_writer_to_confirm_the_core`, and add `assert "Is that it?" not in PROMPTS["directive"]["content"]`. Run: FAIL.

- [ ] **Step 2: Edit Directive in its own structure.** Same rules, word for word, placed as follows:
  - **4.4 "State the core":** the core rule. The example at line 444 becomes "Maybe the worry is that if you asked her out, people would stop seeing you as the dependable one."
  - **4.5 "Confirm the core"** is rewritten around their next message being the answer (corrections handled as now). The reasons rule goes here as well.
  - **6.5 D:** the proof, side-by-side and borne-out rules, plus the sister example.
  - **6.6 E:** the borne-out sentence ("Never offer one that denies what they found").
  - **10 "How you sound":** the plain-words and "what?" rules.
  - **8.1 "What you can contribute":** the advice-timing and their-own-life rules.
  - **7.2:** the leaving-mid-set rule.
  - **11:** the `route` field, with `core` and `core_confirmed` removed.

  Leave line 180's "Let me check I've got this right… Is that right?" (a check of what he did, not a reading of him) and point it out in the report.

- [ ] **Step 3: Run `pytest tests/unit -q`.** Expected: PASS. **Do not commit.** Write `git diff -- backend/content/prompts/mani-directive.md` to the report file.

- [ ] **Step 4: STOP for muhammad.** The controller shows him the diff and asks for his OK, or his changes. Apply his changes, rerun the tests, then commit:

```bash
git commit -m "Directive says a reading once without a yes-or-no question, keeps their reasons, asks about proof at D in plain words, and keeps what D found true at E

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- backend/content/prompts/mani-directive.md backend/tests/unit/test_prompts.py
```

---

### Task 8: Docs, the live test, and the records for muhammad

**Files:**
- Modify: `.claude/BACKEND.md` (the turn: the reading, the offer gate, code's stock check)
- Create: `mani-vault/Journal/reading-and-reflection-2026-11-24.md`

- [ ] **Step 1: BACKEND.md.** Describe the turn as built, in present tense: the reading, `reading.py`, the gate, `forced_by_code`. Commit it.

- [ ] **Step 2: Seed and restart.**
  - Run `python scripts/seed.py` against the local DB.
  - The worktree's backend (port 8000) reloads code by itself. Confirm in its log that it reloaded cleanly.
  - Run the full unit and integration suites. Expected: PASS, pristine.

- [ ] **Step 3: STOP for muhammad: the paid live test.**
  - Ask for his OK to replay his Imran Directive chat with his own messages, plus one Supportive and one Reflective run of the same opening, in the chat-tester on port 8501 driven by Playwright.
  - On his OK, run them and read the replies blind in Claude Code against the spec's done-list:
    - a tentative belief and no yes/no;
    - his reason kept as he gave it;
    - D asks about proof, including who hasn't reached out;
    - no reply draws a "what?";
    - no stock line;
    - the trace's readings go guessed → fits before the offer.
  - Report each with the replies quoted.

- [ ] **Step 4: Journal note.** Write it with `summary:` and, for what failed in the live chat, `failed:` lines:
  - "Tried the writer marking its own guess at the belief confirmed; failed because it built on a guess he never took up and bent his reason into its theory";
  - "Tried deleting the code stock-phrase check in favor of the overseer's prompt list; failed because 'where does that leave' got through twice".

  Link `[[overseer-and-style-writers-2026-11-24]]` (write that note too if the previous plan's Task 8 has not). Commit the note only.

- [ ] **Step 5: STOP for muhammad: Decisions in force.** Draft, without writing to `backend/PORT-STATUS.md`, the exact new wording for:
  - the reading decision ("Every reply is written from a reading of the moment…");
  - the offer decision ("A set is offered only when…");
  - the one-model-call and stock-edit decision;
  - and the previous plan's pending entries.

  Show him the text. Edit PORT-STATUS only after his OK.

---

## Self-review

- **Spec coverage.** Each spec section maps to a task:
  - §1 reading → Tasks 2–4;
  - §2 checks → Tasks 2 and 5;
  - §3 "what?" → Tasks 2–4;
  - §4 stock → Task 1;
  - §5 D/E → Tasks 6–7;
  - §6 writers → Tasks 6–7;
  - §7 overseer → Task 5;
  - testing and decisions → Task 8.

  The video lessons are inside Tasks 5–7. The non-goals have no task.
- **Types.** One name for each thing in every task:
  - `Reading`/`Underneath`, `Applied`, `settled_belief`, `belief_settled`, `CONFUSED_FACT`, `habit`/`stock_note`, `Requests.earlier`, `Outcome.forced`;
  - the stored reading dict keys `id, kind, text, quote, status, said_back_once`.
