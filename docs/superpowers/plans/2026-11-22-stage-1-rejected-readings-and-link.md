# Stage 1: Rejected Readings and Link Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A reading the person rejects is kept by code and steers every later turn; MANI stops being handed its old
guesses as fact; a reply can link two things the person said; the unused `corrected` flag is gone.

**Architecture:** Still one model call a turn. The reply gains `rejected` (written before the route) and `route.link`.
Code appends rejected readings to the thread record (`threads.understanding`), never drops one, and hands the whole
list back as the last line of the facts. The facts' route line stops carrying `feeling`, `underneath`, `keeps_going`
and `needs`. A plain-code check records in the trace whether a link's earlier point is something they said.

**Tech Stack:** Python 3.14, FastAPI, Pydantic 2, asyncpg, pytest (unit + integration against local Supabase).

**Spec:** `docs/superpowers/specs/2026-11-22-plan-then-write-design.md` (stage 1)

## Global Constraints

- Work on branch `feat/plan-then-write`. Check `git branch --show-current` before every commit. Commit only your own
  paths: `git commit -m "…" -- <paths>` (other changes are staged in this repo and are not yours).
- End every commit message with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Run Python only from `backend/` with the venv: `cd backend && source .venv/bin/activate`.
- Every new code file starts with two `# ABOUTME: ` lines saying what it does.
- `pytest.ini` sets `filterwarnings = error`; output must be pristine. Integration tests skip without a database: a
  run that skipped them is not a pass, so check the count.
- Never run `evals/` and never make a paid model call without muhammad's yes.
- Prompt text is cut or swapped, not added to; stage 1 touches only the prompt lines Task 5 names.
- Rejected readings constrain MANI and are never said to the person; nothing in code or prompt reads them out.
- A fair challenge the person disagrees with is not a rejected reading; only MANI's reading of what they feel, mean or
  want, or of what happened, is.
- No conversation content in a trace: the link check records only `true` or `false`.
- `backend/PORT-STATUS.md` and "Decisions in force" are muhammad's records: Task 7 drafts their text and shows it to
  him; nothing is written there without his yes.

## Review Focus

- **A thread stored before this change** (no `rejected` key, a route with the four guess fields): turns run, facts
  read with no rejected line and no guesses. Tested in Task 2 and Task 3.
- **The same reading rejected twice in one conversation:** kept once. Tested in Task 2.
- **An edit of the message that rejected a reading:** the reading goes with it. Tested in Task 6.
- **A reply rewritten by the words-handed-back check:** the rewrite's rejected list is the one kept, never both.
  Tested in Task 6.
- **A link whose earlier point was never said:** recorded as `false`, the reply unchanged. Tested in Task 4 and Task 6.

---

### Task 1: The reply's fields

**Files:**
- Modify: `backend/mani/chat/reply.py` (add `Rejected`, `Link`; `Route.link`; `TurnReply.rejected`; remove `corrected`)
- Modify: `backend/tests/unit/test_reply.py`, `backend/tests/unit/test_decide.py:210-218`
- Modify: `backend/evals/run_eval.py:201-202`, `backend/evals/cases.json:760,789` (remove the `corrected` check and the
  two `"corrected"` keys; the eval is not run)

**Interfaces:**
- Produces:
  - `class Rejected(BaseModel)`: `reading: str`, `instead: str | None`.
  - `class Link(BaseModel)`: `latest: str`, `earlier: str`, `adds: str`.
  - `Route.link: Link | None = None`, placed right after `doesnt_fit`.
  - `TurnReply.rejected: list[Rejected] = Field(default_factory=list)`, the **first** property, before `route`.
  - `TurnReply` has no `corrected`.

Field descriptions (the model reads them):
- `TurnReply.rejected`: "Readings of yours they rejected in their latest message: what you understood about what they
  feel, mean or want, or about what happened, that they say is wrong. A fair point they disagree with is not one.
  Usually empty."
- `Rejected.reading`: "What you said or assumed, briefly." `Rejected.instead`: "What they said is true instead,
  briefly; null if they didn't say."
- `Route.link`: "Something they said earlier that gives meaning to what they just said, when there is one; null
  otherwise, which is most replies."
- `Link.latest`: "Their latest point, briefly." `Link.earlier`: "One earlier thing they said, briefly; never a
  summary." `Link.adds`: "What connecting them suggests about them, as a possibility."

- [ ] **Step 1: Update the tests**

In `test_reply.py`:

```python
def test_the_reply_schema_is_accepted_as_a_strict_json_schema():
    schema = to_strict_json_schema(TurnReply)
    assert set(schema["properties"]) == {"rejected", "route", "text", "action", "framework", "stage", "safety", "notes",
                                         "title"}


def test_rejected_readings_and_the_route_come_before_the_text():
    """What they rejected is settled before the picture and the words (2026-11-22)."""
    assert list(to_strict_json_schema(TurnReply)["properties"])[:3] == ["rejected", "route", "text"]


def test_the_route_can_link_two_things_they_said():
    """One earlier point and what it adds, never a summary (MIBot, JMIR Mental Health 2024)."""
    route = to_strict_json_schema(TurnReply)["$defs"]["Route"]["properties"]
    assert "link" in route
    assert set(to_strict_json_schema(TurnReply)["$defs"]["Link"]["properties"]) == {"latest", "earlier", "adds"}
```

Delete `test_the_route_comes_before_the_text` (replaced above).

In `test_decide.py`, swap `corrected=True` for a rejected reading in both tests and rename them:
`test_an_offer_made_with_a_rejected_reading_keeps_its_buttons` and
`test_a_rejected_reading_inside_a_set_still_moves_the_stage`, passing
`rejected=[Rejected(reading="angry at her", instead="hurt")]`. The assertions stay as they are.

- [ ] **Step 2: Run them to see them fail**

Run: `pytest tests/unit/test_reply.py tests/unit/test_decide.py -v`
Expected: FAIL (no `rejected` property; `Rejected` cannot be imported).

- [ ] **Step 3: Implement the fields in `reply.py`** as in Interfaces, and remove `corrected`. Update the module's
ABOUTME if it lists the reply's parts. Remove the `corrected` check from `run_eval.py` and the two keys from
`cases.json`.

- [ ] **Step 4: Run them to see them pass**

Run: `pytest tests/unit -v`
Expected: PASS, no warnings. `grep -rn "corrected" mani tests evals --include=*.py --include=*.json` prints nothing.

- [ ] **Step 5: Commit**

```bash
git commit -m "Reply: rejected readings before the route, an optional link, no corrected flag" -- backend/mani/chat/reply.py backend/tests/unit/test_reply.py backend/tests/unit/test_decide.py backend/evals/run_eval.py backend/evals/cases.json
```

---

### Task 2: The thread record keeps rejected readings

**Files:**
- Modify: `backend/mani/chat/record.py`
- Modify: `backend/mani/chat/turn.py:278-283` (`_updates` passes this turn's rejected readings)
- Test: `backend/tests/unit/test_record.py`

**Interfaces:**
- Consumes: `TurnReply.rejected: list[Rejected]` (Task 1).
- Produces:
  - `REJECTED = "rejected"` in `record.py`.
  - `rejected(record: dict) -> list[dict]`: the kept list, each `{"reading": str, "instead": str | None}`; `[]` when
    the record has none.
  - `with_outcomes(record, *, notes, route, declined, finished, newly_rejected: Sequence[dict] = ()) -> dict`: appends
    each new entry whose `reading` is not already kept word for word; never removes one; sets the key only when the
    list is non-empty, so a record with none stays unchanged.

- [ ] **Step 1: Write the failing tests**

```python
def test_rejected_readings_are_added_to_the_ones_kept():
    kept = {"rejected": [{"reading": "angry at her", "instead": "hurt"}]}
    after = with_outcomes(kept, notes=None, route=None, declined=[], finished=[],
                          newly_rejected=[{"reading": "about money", "instead": None}])
    assert rejected(after) == [{"reading": "angry at her", "instead": "hurt"}, {"reading": "about money", "instead": None}]


def test_a_reading_already_kept_is_not_added_twice():
    kept = {"rejected": [{"reading": "angry at her", "instead": "hurt"}]}
    after = with_outcomes(kept, notes=None, route=None, declined=[], finished=[],
                          newly_rejected=[{"reading": "angry at her", "instead": "sad"}])
    assert rejected(after) == [{"reading": "angry at her", "instead": "hurt"}]


def test_a_turn_with_no_rejection_keeps_the_list_and_adds_no_key():
    kept = {"rejected": [{"reading": "angry at her", "instead": "hurt"}]}
    assert rejected(with_outcomes(kept, notes="n", route=None, declined=[], finished=[])) == kept["rejected"]
    assert "rejected" not in with_outcomes({}, notes=None, route=None, declined=[], finished=[])
    assert rejected({}) == []
```

- [ ] **Step 2: Run to see them fail**

Run: `pytest tests/unit/test_record.py -v`
Expected: FAIL (`rejected` cannot be imported).

- [ ] **Step 3: Implement** `REJECTED`, `rejected` and `newly_rejected` in `record.py` as in Interfaces; update its
ABOUTME to name rejected readings. In `turn.py` `_updates`, pass
`newly_rejected=[r.model_dump(mode="json") for r in reply.rejected]`.

- [ ] **Step 4: Run to see them pass**

Run: `pytest tests/unit -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git commit -m "Record: rejected readings are kept by code and never dropped" -- backend/mani/chat/record.py backend/mani/chat/turn.py backend/tests/unit/test_record.py
```

---

### Task 3: The facts: no old guesses, rejected readings last

**Files:**
- Modify: `backend/mani/chat/facts.py` (`PICTURE`, `route_line`, new `rejected_line`, `facts`)
- Test: `backend/tests/unit/test_facts.py`

**Interfaces:**
- Consumes: `rec.rejected(record) -> list[dict]` (Task 2).
- Produces: `rejected_line(rejected: list[dict]) -> str`, used only by `facts`; the line is the **last** item of the
  facts block when the list is non-empty, and absent otherwise.

Exact copy of the line (one reading shows as `"<reading>" (they said instead: <instead>)`, or `"<reading>"` when
`instead` is null; readings joined with `; `):

```
Readings they rejected earlier in this conversation: {readings}. Don't bring these back yourself, and build on what they said instead. If they come back to one in their own words, follow them. Never mention these corrections to them.
```

The route line keeps `goal`, `helps`, `doesnt_fit`, `where`/`why`, `tried`, `related`, `next`, in today's order, and
drops `feeling`, `underneath`, `keeps_going` and `needs`.

- [ ] **Step 1: Update and write the tests**

Change the expected string in `test_the_route_from_the_last_turn_is_handed_back` to:

```python
    assert ("Your route from your last turn: goal: stop replaying the call; helps: she apologises; "
            "doesn't fit: does the bare minimum; handed it in half done; "
            "where: stuck (same guilt twice); tried: where it started (nowhere), her side (opened); related: yes; "
            "next: angle.") in told
    assert "afraid of becoming her dad" not in told and "shame" not in told
```

Replace `test_a_route_without_needs_or_what_doesnt_fit_still_reads` and
`test_a_route_without_the_working_picture_still_reads` with:

```python
def test_a_route_without_helps_or_what_doesnt_fit_still_reads():
    route = {"goal": None, "where": "moving", "why": "w", "tried": [], "next": "listen"}
    told = facts_for(ctx(), record={"route": route})
    assert "helps: not yet" in told and "doesn't fit: nothing yet" in told


def test_rejected_readings_are_the_last_fact():
    record = {"rejected": [{"reading": "angry at her", "instead": "hurt"}, {"reading": "about money", "instead": None}],
              "route": {"goal": None, "where": "moving", "why": "w", "tried": [], "next": "listen"}}
    told = facts_for(ctx(), record=record, event="They tapped Not sure.")
    assert told.rstrip().endswith(
        'Readings they rejected earlier in this conversation: "angry at her" (they said instead: hurt); '
        '"about money". Don\'t bring these back yourself, and build on what they said instead. If they come back to '
        "one in their own words, follow them. Never mention these corrections to them.")


def test_no_rejected_readings_no_line():
    assert "Readings they rejected" not in facts_for(ctx(), record={})
```

- [ ] **Step 2: Run to see them fail**

Run: `pytest tests/unit/test_facts.py -v`
Expected: the three changed tests FAIL.

- [ ] **Step 3: Implement** in `facts.py`: `PICTURE` becomes `(("helps", "helps"),)` placed after `goal` in the line;
`rejected_line` as above; `facts` appends it after every other line, including the event and title lines.

- [ ] **Step 4: Run to see them pass**

Run: `pytest tests/unit -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git commit -m "Facts: old guesses are not handed back; rejected readings are the last thing read" -- backend/mani/chat/facts.py backend/tests/unit/test_facts.py
```

---

### Task 4: The link check, recorded in the trace

**Files:**
- Create: `backend/mani/chat/link.py`
- Modify: `backend/mani/chat/turn.py` (`_apply`'s trace dict, about line 260)
- Test: `backend/tests/unit/test_link.py`

**Interfaces:**
- Consumes: `Route.link: Link | None` (Task 1).
- Produces: `said_before(earlier: str, theirs: list[str]) -> bool` in `link.py`. Content words are lowercase words of
  four or more letters (`[a-z']+`, curly apostrophes folded to `'`). True when one message in `theirs` holds at least
  half of `earlier`'s content words (rounded up); False when `earlier` has no content words or `theirs` is empty.
  Its own tokenizer, not `echo._words`: `echo.py` is deleted in stage 2.
- The trace gains `"link": said_before(reply.route.link.earlier, earlier_theirs)` only when `reply.route.link` is not
  None, where `earlier_theirs` is `[m.content for m in window.messages if m.role is MessageRole.USER]` (their messages
  before this one). The trace's filter keeps `False`.

- [ ] **Step 1: Write the failing tests**

```python
from mani.chat.link import said_before


def test_a_point_they_made_earlier_is_found():
    assert said_before("staying late most days", ["I've been staying late almost every day", "my boss"])


def test_a_point_they_never_made_is_not_found():
    assert not said_before("her father left", ["work is a lot", "my boss never listens"])


def test_nothing_to_compare_is_not_found():
    assert not said_before("", ["anything at all"]) and not said_before("staying late", [])
```

- [ ] **Step 2: Run to see them fail**

Run: `pytest tests/unit/test_link.py -v`
Expected: FAIL (no module `mani.chat.link`).

- [ ] **Step 3: Implement** `link.py` (ABOUTME: whether a link's earlier point is something the person said; plain
code, logged only) and add the `"link"` key to the trace in `_apply`.

- [ ] **Step 4: Run to see them pass**

Run: `pytest tests/unit -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git commit -m "Link check: whether a link's earlier point is theirs, recorded in the trace" -- backend/mani/chat/link.py backend/mani/chat/turn.py backend/tests/unit/test_link.py
```

---

### Task 5: The prompt

**Files:**
- Modify: `backend/content/prompts/mani.md` (lines named below)

No unit test: the prompt is content. Verified by reseeding and by Task 6's browser round.

- [ ] **Step 1: Swap the lines.** Each edit keeps the line's length about the same.

- Line 32, "Show you heard them": replace the sentences from "The reflection that helps most" to the end of the line
  with: `The reflection that helps most adds what they didn't say: what sits under it, as a guess ("It sounds like the
  worst part is not knowing which version of her you'll get."), or, when something they said earlier gives this
  meaning, the two linked (\`link\`).`
- Line 34, "Take a correction at once": replace "and never go back to the reading they corrected." with "and put the
  reading they rejected in \`rejected\`. Never go back to it yourself, and never remind them of it."
- Line 36, "Validate the feeling": replace "own how it landed and keep the point." with "own how it landed and keep
  the point; if it still doesn't land, don't argue it again: come at it from their side. Their disagreement is not a
  correction."
- "Your working picture": after the `doesnt_fit` bullet, add one bullet: `- \`link\`: something they said earlier
  that gives this meaning, as \`latest\`, \`earlier\` (one point, never a summary) and \`adds\`; null in most replies.`
- "What you fill in": replace the `corrected` bullet with: `- \`rejected\`: readings of yours they rejected in their
  latest message (what they feel, mean or want, or what happened), each with what they said instead. A fair point they
  disagree with is not one. Usually empty.`
- `notes` bullet: remove "anything they corrected, ".

- [ ] **Step 2: Reseed and check**

Run: `python scripts/seed.py`
Expected: completes with no error. Then `grep -n "corrected" content/prompts/mani.md` prints nothing.

- [ ] **Step 3: Commit**

```bash
git commit -m "Prompt: rejected readings, a link that adds, a challenge not argued twice" -- backend/content/prompts/mani.md
```

---

### Task 6: Whole turns, then the browser round

**Files:**
- Test: `backend/tests/integration/test_turn.py`
- Create: `docs/reviews/<date of the round>-stage-1-review.md` (after the browser round)

**Interfaces:**
- Consumes: everything above; `said(...)` accepts `rejected=` and `route=` (fixtures pass extra fields through).

- [ ] **Step 1: Write the integration tests**

```python
REJECTED = [Rejected(reading="angry at your sister", instead="hurt")]


async def test_a_rejected_reading_reaches_every_later_turns_facts(alice, model):
    scripted = model(said("Go on."), said("I hear you.", rejected=REJECTED), said("Okay."), said("Right."))
    thread = await start(alice)
    for message in ("my sister forgot my birthday", "i'm not angry, i'm hurt", "she always forgets", "yeah"):
        await send(alice, thread.id, message)
    assert "angry at your sister" in scripted.sent[2][-1]["content"]
    assert "angry at your sister" in scripted.sent[3][-1]["content"]


async def test_an_edit_takes_its_rejected_reading_with_it(alice, model):
    scripted = model(said("Go on."), said("I hear you.", rejected=REJECTED), said("Okay."))
    thread = await start(alice)
    await send(alice, thread.id, "my sister forgot my birthday")
    await send(alice, thread.id, "i'm not angry, i'm hurt")
    await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "i'm hurt")
    assert "angry at your sister" not in facts_of(scripted)


async def test_a_rewritten_reply_keeps_only_its_own_rejected_readings(alice, model):
    copying = said("My sister never once asked how I was doing, that hurts.", rejected=REJECTED)
    rewritten = said("That hurts.", rejected=[Rejected(reading="about the party", instead=None)])
    scripted = model(copying, rewritten, said("Go on."))
    thread = await start(alice)
    await send(alice, thread.id, "my sister never once asked how I was doing")
    await send(alice, thread.id, "yeah")
    assert "about the party" in facts_of(scripted) and "angry at your sister" not in facts_of(scripted)


async def test_a_link_is_traced_as_theirs_or_not(alice, model):
    def linked(earlier: str) -> Route:
        return ROUTE.model_copy(update={"link": Link(latest="boss ignores it", earlier=earlier, adds="unseen effort")})
    model(said("Go on."), said("That's a lot.", route=linked("staying late most days")),
          said("Hm.", route=linked("her father left")))
    thread = await start(alice)
    await send(alice, thread.id, "I've been staying late almost every day")
    assert (await send(alice, thread.id, "my boss barely looks at it")).trace["link"] is True
    assert (await send(alice, thread.id, "yeah")).trace["link"] is False
```

Import `Rejected`, `Link` from `mani.chat.reply` and `ROUTE` from `tests.routes`.

- [ ] **Step 2: Run the whole suite**

Run: `pytest -v` (from `backend/`, local Supabase running)
Expected: PASS, no warnings, and the integration tests ran (not skipped).

- [ ] **Step 3: Commit**

```bash
git commit -m "Whole turns: rejected readings last the conversation, go with an edit, follow a rewrite; link traced" -- backend/tests/integration/test_turn.py
```

- [ ] **Step 4: Ask muhammad before the browser round.** It costs about $0.36 of OpenRouter credit. Wait for his yes.

- [ ] **Step 5: Run the browser round** as in `docs/reviews/review-set.md`: the eight conversations in chat-tester
on the local backend, each played and reviewed reply by reply by a Claude (Opus) reviewer in Claude Code. Score
**Heard**, **Understood** (the right feeling, the right issue, seeing what doesn't fit) and **Helped** as separate
columns, and count: corrections the person had to make, corrected readings that came back, challenges repeated after
they didn't land, replies that mention an earlier correction, and links traced `false`. Then the blind comparison
against round 4, both orders, as in `docs/reviews/2026-11-20-blind-comparison.md`. Write the result to the review
file above and commit it with its transcripts.

---

### Task 7: Records and journal

**Files:**
- Create: `mani-vault/Journal/<what-it-showed>-<date>.md` (what stage 1 showed; `summary:` and, if anything failed,
  `failed:` in the frontmatter)
- `backend/PORT-STATUS.md`: drafted only

- [ ] **Step 1: Draft the PORT-STATUS and "Decisions in force" text** for the rejected-readings record, the facts
without guesses and the link trace. Show muhammad the exact text and wait for his yes before writing it.

- [ ] **Step 2: Write the journal note** with the browser round's findings and what they mean for stage 2.

- [ ] **Step 3: Commit** the journal note (and PORT-STATUS once approved), each with `git commit -- <paths>`.
