# Conversational intelligence audit

**Status: findings for review, 2026-11-30. Nothing here is a decision.** What binds is "Decisions in force" in
[backend/PORT-STATUS.md](../../backend/PORT-STATUS.md). The proposal that follows from this audit is
[target_conversational_architecture.md](target_conversational_architecture.md).

**What was read.** Branch `feat/cadence-separate-each-mode` at `dc22d67f` plus 137 uncommitted changes (the one turn
module `backend/mani/chat/turn/`, `handoff.py`, `judge.py`, migrations 044 and 045). Everything below describes that
working tree, which is not what production runs. Production runs `main`. No code, prompt, model, routing or schema was
changed for this audit.

**Two lines of work. Read this first.** `origin/main` (head `3578cedc`, PR #64 merged 2026-11-30) has 226
commits that this branch lacks, from the merge base `e1ca877c`. Local `main` (`be85838f`, 11-23) is stale. On
`origin/main`:

- the reply keeps **people** (≤8, with relation and what was told), **events** (with tense) and a **pending request**
  put to every later turn (`backend/mani/chat/record.py`, REQ-1);
- code checks the reply against the client's rules (`chat/enforce.py`), and a short repair call rewrites only the
  parts that break them (`chat/check.py`). There is **no LLM judge**;
- like here, `corrected` is still a one-turn boolean.

This branch instead has a full-reply LLM judge, one turn module for all styles, and the `handoff`. The two lines
solve the same problems in different ways. Several "gaps" below are closed on `origin/main`, and each says so. Only
`origin/main`'s file list and the lines quoted were read. It was not audited.

**What was measured.** The main local database (54342) refused the connection. The cadence branch's own stack
(58442) answered. Two read-only aggregate queries over its `admin.llm_calls` and `admin.turn_traces` gave the figures
marked "local stack" below. They come from test conversations on muhammad's machine, 2026-11-25 to 30, and the
samples are small (15 judge calls). **None of this is production evidence.**

**Labels.** VERIFIED: read in the code or in a run's output. PARTIAL: the code exists, but whether it works is not
shown. INFERRED: follows from the code's shape and is not proven. UNKNOWN: no evidence either way.

---

## 1. Summary

MANI already has most of what the review brief asks for, as one design: **one structured model call** writes the
reply and decides the next move, **code** keeps a short list of guarantees, and **a second model (the judge)** reads
the reply before it is sent. That design replaced a state machine on 2026-11-17. The state machine had 22 reply
fields, a second "understanding" call, code-stitched text and about 75,000 characters of rules, and it failed in the
ways the brief now lists: missed core, forgetting, ignored corrections
([one-call design](../archive/superpowers/specs/2026-11-17-one-call-conversation-design.md)). Most of the "missing"
capabilities in the brief were built before and removed for cause.

The real weaknesses, by evidence:

1. **Moving the person forward is the lowest client score.** "Moving them forward" averages 2.3/10 against 3.7 for
   hearing and 4.0 for meeting them where they are ([scorecard](../client/scorecard.md) §2, 3 chats, Lolly). Lolly:
   *"MANI does not simply have a memory problem. She has a problem with using the conversation's history to decide
   what to say next"* ([history](../history.md), last section). VERIFIED as the client's view. The cause is INFERRED below.
2. **Corrections, people and pending requests have no salience beyond the transcript.** The transcript keeps them,
   and the model rereads it every turn. But code's reminder of a correction lasts one turn, and on this branch people
   and requests are kept only in the ≤200-word `notes`, rewritten whole each turn. Two strict expected-failure tests
   name the people and request gaps. VERIFIED. **`origin/main` already keeps people, events and the pending request.**
   Corrections are one-turn there too. Lolly calls this a problem of *using* history, not of memory, so these are
   salience fixes, and only the baseline's lost-correction rate can show they are needed.
3. **Latency is far from the 4 s target, and the judge rewrites most replies it reads.**
   - Chat calls on the local stack: p50 7.6 s, p95 15.2 s (119 calls).
   - Judge: after today's routing fix (17:00 UTC on), 9 judge calls had p50 16.0 s and a max of 61.9 s. Of 9 judged
     turns, 2 passed and 7 were rewritten, each rewrite a third model call. These turns most likely came from
     `judge_effort.py`, which raises the judge deadline to 170 s, so they are not the live configuration.

   One judged-and-rewritten turn is roughly chat + judge + chat, about 7.6 + 16 + 7.6 s by medians. That is a sum of
   medians, not a measured turn. VERIFIED on the local stack, tiny and mixed sample. Not production.
4. **The judge's rewrite replaces the reply's safety judgment, and nothing judges the rewrite.** VERIFIED in code.
   Whether a rewrite ever lowers a danger read is UNKNOWN.
5. **The evaluation measures single replies well and whole conversations poorly.** The multi-turn suite is 8
   conversations with 7 pass/fail checks, and nothing scores progression, repetition or question quality across a
   conversation. VERIFIED.
6. **Supportive and Reflective are close to the same strategy.** Their prompt files share the same build, the same
   highlight and the same lengths, and their settings are equal. VERIFIED in the files. Whether people can tell them
   apart is UNKNOWN. Reflective scores lowest in the eval (3.00).

---

## 2. The request path, as executed

```
client ──POST /v1/threads/{id}/messages──▶ routers/messages.send
   │                                            │
   │                       runner.send ─ one_at_a_time(user, client_message_id)   (in-process retry dedupe)
   │                                            │
   │   READ  tx#1 ── entry.dispatch.send ── arrival (advisory lock, pause gate, duplicate) ── threads.lock
   │                 ── load_turn_context (thread, profile, technique, summary, recent_crisis, pause)
   │                 ── rewind.save ── messages.for_context (40k-char window)
   │                 ── style tap? ──▶ fixed opener (no model)                     ──▶ COMMIT, return
   │                 ── turn.reply: safety.hold ── tap explain/example, copied-back ─▶ fixed reply (no model)
   │                 ── limits (read pass only, skipped while holding)
   │                 ── facts.facts + facts.system_prompt ── ask(...) raises _ModelNeeded ──▶ ROLLBACK
   │
   │   THINK (no DB connection) ── client.complete(chat, TurnReply)  [≤2 attempts, 45 s each, 65 s budget]
   │                            ── judge.review: client.complete(judge, Verdict) [≤30 s]
   │                                  └─ fail → client.complete(chat) rewrite, not judged again
   │
   │   WRITE tx#2 ── same steps again, under threads.lock; thread version must equal the read's, else 409
   │                 ── apply: safety.guard ── offers.decide ── safety.fixed_text | questions.as_sent
   │                 ── body-emergency line, five steps ── thread_updates (record, safety, technique, title)
   │                 ── messages.create_pair ── threads.apply ── record_danger ── pause_writes ── trace dict
   │                                            ──▶ COMMIT
   ▼
routers/turns.respond ── link_call + record_trace (admin, retried, failures swallowed) ── TurnOut
later: POST .../follow-up ── summarize.update (only when messages have left the window)
```

| Step | Where | Det./LLM | Notes |
|---|---|---|---|
| Route, auth, time zone | `backend/mani/routers/messages.py:70-81` | Det. | `ChatOpen` dependency; JWT gives the user id |
| Retry dedupe | `backend/mani/chat/runner.py:153-159`, `entry/arrival.py:16-50` | Det. | in-process lock plus DB advisory lock; a stored stand-in reply is re-run |
| Pause gate | `entry/arrival.py:22-23` | Det. | a paused person gets `CHAT_PAUSED`, no model |
| Context | `entry/dispatch.py:51-59`, `db/messages.py:75-114` | Det. | newest 1,000 rows, oldest dropped 20 at a time past 40,000 chars |
| Style | `chat/styles/__init__.py:63-65` | Det. | conversation's choice, else profile, else Supportive |
| Safety hold | `chat/safety/turn.py:26-32` | Det. | open worry or owed return check holds the turn |
| Fixed replies | `chat/turn/turn.py:52-60`, `entry/fixed.py:15` | Det. | lead-in tap, example tap, copied-back, style tap: **no safety read** |
| Limits | `chat/turn/turn.py:61-62`, `turn/limits.py:15-27` | Det. | refusal carries 911/988 |
| Prompt | `chat/turn/facts.py:51-61` | Det. | `mani.md` + style file + framework guide + profile + summary (only once messages dropped) |
| Facts | `chat/turn/facts.py:64-111` | Det. | position, date, handoff, stage, question ledger, points, offer state, safety, situation rules |
| Model call | `chat/turn/turn.py:83-112`, `llm/client.py` | LLM | DeepSeek V4.1 Flash, effort high, ZDR hosts (`content/prompts/mani.md:7-18`) |
| Judge | `chat/judge.py:70-112`, `runner.py:131-133` | LLM | Kimi K3.1 Pro, effort high (`content/prompts/judge.md:7-18`) |
| Safety rule | `chat/safety/worry.py:81-131`, `safety/state.py` | Det. on LLM fields | state clear/unsure/danger, pause, body emergency |
| Framework rules | `chat/turn/offers.py:69-167` | Det. on LLM fields | offer allowed, one stage per turn, finish only on last |
| Text form | `chat/turn/questions.py:86-124`, `turn/repairs.py` | Det. | one question in open chat, no question after frustration or a wish to stop, dashes out |
| Writes | `chat/turn/apply.py:78-91`, `turn/updates.py` | Det. | message pair, thread record, technique row, safety state, crisis event, pause |
| Trace | `chat/turn/apply.py:93-106`, `entry/after_reply.py:74-80` | Det. | `admin.turn_traces`, prompt versions, judge verdict, anomalies |
| Summary | `entry/after_reply.py:51-71`, `mani/summarize.py:76-159` | LLM, off the wait | `openai/gpt-6-luna`, default OpenAI routing (not the chat's ZDR list) |

**Every LLM call** (VERIFIED): chat turn (`purpose chat`), judge (`judge`), judge-triggered rewrite (`chat`, counts
toward limits), summary (`summarize`), voice transcription (`mani/stt.py`, not logged in `llm_calls`). Nothing else
calls a model on the request path.

---

## 3. What the one reply carries, and who reads each field

This table is the core of the audit. `TurnReply` is `backend/mani/chat/turn/fields.py:33-51`.

| Field | Read by code? | What code does with it | Persisted | Label |
|---|---|---|---|---|
| `question.latest` | yes | `wants_to_stop` cuts every question and ends a running set or lets an offer lapse (`questions.py:97`, `offers.py:151-153`). `frustrated` cuts questions in the open chat | trace only (debug) | VERIFIED |
| `question.move` | **no** | only `plan_mismatch` in the trace (`questions.py:127-138`) and the judge | trace (debug) | VERIFIED |
| `question.intent` | yes | stored with the question in the ledger and shown to the next turn (`updates.py:21-24`, `facts.py:155-171`) | `understanding.questions` (last 12) | VERIFIED |
| `question.ask` | yes | put after the text; in the open chat other questions are cut | ledger | VERIFIED |
| `point` | yes | ledger; next turn told "never make any of them again" (`facts.py:84-86`) | `understanding.points` (last 12) | VERIFIED |
| `text` | yes | sent after code's form edits | `messages` | VERIFIED |
| `action` | yes | offer / finish / stop / library (`offers.py:69-103`) | technique row, record | VERIFIED |
| `framework` | yes | which set is offered; refused if not allowed | technique row | VERIFIED |
| `stage` | yes | clamped to one step past the current stage (`offers.py:46-53`) | technique row | VERIFIED |
| `safety.*` | yes | `worry.step` decides state, pause and body line | `threads.safety`, record keys, `chat_pauses`, `crisis_events` | VERIFIED |
| `notes` | yes, as text | told back verbatim next turn (`handoff.py:87-88`) | `understanding.notes`, ≤1,500 chars | VERIFIED |
| `title` | yes | thread title when asked | `threads.title` | VERIFIED |
| `handoff.step` | yes | gates the offer: allowed only if the *previous* reply's step was `core` or later (`handoff.py:37-40`, `offers.py:99`) | `understanding.handoff` (last one only) | VERIFIED |
| `handoff.set_state` | yes | `running` on a typed answer after the five steps starts the set (`offers.py:81-83`). Mismatch told back | same | VERIFIED |
| `handoff.corrected` | yes, **one turn** | next turn told "Never bring back what they corrected" (`handoff.py:83-84`); overwritten the turn after | same | VERIFIED |
| `handoff.did` / `next` | yes, as text | told back next turn | same | VERIFIED |

Understanding, decision and response are already separate fields in one call: `notes`/`handoff` (understanding),
`question.latest/move/intent`, `action`, `stage` (decision), `text`/`question.ask` (response). The brief's "keep
them logically distinct" is met in the schema. What is missing is not separation. Most of the understanding is
**free text that code cannot check**, and the decision fields are **self-reports** that code reads in one place
(`step` gates the offer) and otherwise only traces.

---

## 4. Capabilities

"Live" means on the request path today.

| Capability | Where | How | Det./LLM | Live | Persisted | Tests | Effective? | Label |
|---|---|---|---|---|---|---|---|---|
| Conversation understanding | `mani.md` "Your picture of them" (lines 65-76), `notes` | the model rewrites a ≤200-word picture each turn | LLM | yes | `understanding.notes` | `test_notes_written_by_one_turn_reach_the_next_turns_facts` | client: memory 9 → 2 across chats; eval failures on "repeats a point" | PARTIAL |
| Emotional context | `mani.md` lines 65-76, style files | inside notes; Directive never says feelings back | LLM | yes | notes | eval rule cases | UNKNOWN in isolation | PARTIAL |
| Situation identification | step `what_happened`, question job `situation` | model judges | LLM | yes | handoff, ledger | unit tests of the ledger only | UNKNOWN | PARTIAL |
| Underlying issue / core belief | `mani.md` "Finding the core" (171-185), step `core` | model says the core back as a possibility | LLM | yes | `handoff.step` | eval cases | client R132/R133 open (belief from Mani's reading, not theirs) | PARTIAL |
| Wants and obstacles | `mani.md` lines 71, 127 (job `wants`) | in notes and a question job; no field | LLM | yes | notes | none | UNKNOWN | PARTIAL |
| Question generation | `question` field, `mani.md` "Your question" (120-153) | job chosen before words; ledger of 12; one question enforced | hybrid | yes | ledger | `test_questions.py`, eval | eval failures: repeats, broad questions | VERIFIED exists, PARTIAL effect |
| Question progression | `facts.question_lines` (`facts.py:155-171`) | after 3 (Directive) or 2 asking replies, told to offer possibilities | Det. fact | yes | ledger | `test_facts.py` | UNKNOWN over a whole conversation | PARTIAL |
| Stage management (chat steps) | `handoff.step`, `rec.STEPS` | model self-reports one of 8 steps; code checks jumps for the trace | LLM, traced | yes | last handoff only | `test_handoff.py` | `step_anomalies` never aggregated | PARTIAL |
| Framework readiness | `offers.decide` blocked when: set running/offered, before message 3/4, previous step before core; facts say `NO_OFFER` | hybrid | yes | — | `test_decide.py` | client "moving forward" 2.3 | VERIFIED exists |
| Framework selection | framework guide in system prompt (`facts.py:33-48`) | model picks the id; code checks it exists and is not declined | LLM | yes | technique row | eval | 2 frameworks active | VERIFIED |
| Framework transition / stages | `offers._moved`, `set.md` | one stage per turn, finish on last, feelings question, closing buttons | hybrid | yes | technique row | `test_decide.py`, suite | suite `directive-boss`, `reflective-career` | VERIFIED |
| Response strategy | `question.move` | model names a move; **code ignores it** | LLM | yes | trace | none | UNKNOWN | PARTIAL |
| Mode-specific behaviour | `styles/__init__.py:44-49`, `content/prompts/styles/*` | 3 numbers + one prompt file each + set/offer files | hybrid | yes | thread style | `test_styles.py` (settings only) | Reflective lowest (3.00); PORT-STATUS: "differ little" | PARTIAL |
| Summaries | `summarize.py`, `after_reply.follow_up` | off the wait, only once messages left the 40k window | LLM | yes (rare) | `thread_summaries` | `test_follow_up.py` | rarely reached; summary model not on ZDR hosts | VERIFIED |
| Long-term memory | — | **none by decision**: every chat stands alone; `admin.user_memory` dropped (migration 041) | — | no | — | — | — | VERIFIED |
| Repetition prevention | points and question ledgers, `copies_last_reply`, prompt rules | last 12 each; facts say "never again" | hybrid | yes | record | `test_record.py` | eval: "repeats a point" in 3 of 5 samples of `rule-directive-dont-know-no-brake` | PARTIAL |
| Corrections / negation | `handoff.corrected`, `mani.md` line 59 | one-turn boolean + notes | LLM | yes | one turn | eval `rule-a-corrected-reading-stays-dropped` | client: "ignored corrections" | PARTIAL |
| Crisis / safety | `safety/*` | model judges every model turn; code holds the state machine | hybrid | yes | yes | `test_worry.py` (240 lines), `test_safety.py`, suite | see §6 | VERIFIED |

Things that exist as code or schema but are not live: `threads.vague_streak` (written by nothing),
`thread_techniques_offered` and some `thread_technique_state` columns, framework fields `appropriate_when`,
`not_when`, `explore`, `question_bank` and others (read by nothing). Source: PORT-STATUS "Open engineering" and
"Open decisions", which this audit did not re-check line by line. INFERRED still true.

---

## 5. State and memory

What a turn knows, from most to least durable:

1. **Transcript** (`public.messages`), all of it up to 40,000 characters or 1,000 rows (`db/messages.py:21-23`). This
   is the main memory, by decision ("The transcript is the memory within a thread"). VERIFIED.
2. **Thread record** `threads.understanding` (`chat/thread/record.py`): `notes` (1,500 chars), `handoff` (last
   one), `questions` (12), `points` (12), `declined`, `finished`, and the safety keys. VERIFIED.
3. **Technique row** `thread_technique_state`: framework, outcome, phase, the message count it began at. VERIFIED.
4. **Summary** `thread_summaries`: 2-4 sentences plus techniques tried, sent only once messages have left the
   window. VERIFIED.
5. **Profile**: nickname and onboarding topics (`turn/composer.py:11-27`). VERIFIED.
6. **Across chats**: only the safety facts (a recent crisis, an expired pause owing a check). VERIFIED.

Findings:

- **Code's reminder of a correction lasts one turn.** After that, the correction is only in the transcript (always
  reread) and in `notes`, if the model keeps it there. VERIFIED in code. Whether corrections are lost in practice is
  INFERRED. It is consistent with the client's complaint, and the baseline should measure it.
- **People and events can merge on this branch.** No structure keeps one person's details apart from another's.
  Strict expected-failure tests: `test_the_people_they_speak_of_are_kept_apart` and
  `test_a_request_not_yet_given_is_carried_forward` (`backend/tests/integration/chat/test_known_gaps.py`). VERIFIED.
  Built on `origin/main` (`record.PEOPLE`, `EVENTS`, `PENDING_REQUEST`).
- **The ledgers forget after 12.** In a long conversation, a question asked 13 replies ago is no longer listed as
  asked. Points work the same way. VERIFIED in code. Impact UNKNOWN.
- **No step history.** Only the last handoff is kept, so neither code nor the model can see that the conversation
  has sat on one step for six replies. VERIFIED.
- **Rewind** snapshots the record before each turn (`thread/rewind.py`), so an edit restores state. VERIFIED.
- **Truncation.** Past 40,000 characters the oldest messages drop in blocks of 20. The summary covers them only once
  the follow-up runs. A turn whose summary is still pending sees neither. VERIFIED in code. How often this happens is
  UNKNOWN.

Conclusion: the state is adequate for the order of the framework, for safety and for the offer gate. It is thin for
the brief's "confirmed versus tentative", corrections and people. The history argues against a big structured state.
The 22-field form failed, and "fields the model sets for itself default to omission"
([failure classes](../../mani-vault/Journal/failure-classes-from-later-branches-2026-10-21.md), class 5). The gap is
narrow, so the fix should be too (target doc §3).

---

## 6. Safety, traced

- **Detection on every model turn.** The `safety` field is required on `TurnReply` (`fields.py:46`), and
  `worry.step` runs on every applied reply (`safety/turn.py:35-43`). VERIFIED.
- **Turns that get no safety read** (they return before the model): a lead-in button tap, an example tap, a style
  tap, a retried duplicate, a message that copies Mani's last reply with at most 2 added words
  (`text.py:45-71`), and a message refused by the limits. The limit refusal carries 911/988 (`limits.py:21-23`).
  When a worry is open, the taps go to the model instead (`turn.py:52-57`). VERIFIED. Risk LOW, INFERRED.
- **Safety overrides the framework.** A guarded turn changes no framework state and makes no offer
  (`offers.py:77-78`). Its facts invite nothing the code would refuse (`facts.py:96-99`, `safety/facts.py`). VERIFIED.
- **Can crisis interrupt a set?** Yes: `held` keeps the stage, and the feelings question is answered for safety
  first (`facts.py:191-201`). VERIFIED.
- **Provider failure.** No host answers: `fallback_text` sends `CRISIS_REPLY` if the turn was held, else
  `TROUBLE_REPLY`, which names 911 and 988 (`safety/crisis.py:12-25`). On a *first* disclosure no worry is open yet,
  so the person gets the trouble reply, with the numbers. VERIFIED. A retry with the same `client_message_id` re-runs
  the turn (`arrival.py:33-41`). VERIFIED.
- **The judge's rewrite.** `judge.review` replaces the whole reply, `safety` included, with a second chat call
  (`judge.py:91-99`), and the rewrite is not judged. `worry.step` then reads the rewrite's safety fields. A rewrite
  that reads `unsure` where the draft read `danger` would lower the state and skip the pause. VERIFIED that the path
  exists. How often it happens is UNKNOWN: on the local stack all 12 rewritten turns had read `none`.
  `tests/unit/entry/test_judge.py` tests only `level="none"` replies, so no test covers a change of level. The
  opposite case matters as much: a rewrite may *correctly* lower an over-read, and false pauses have hurt testers
  before ([unsure-never-pauses](../../mani-vault/Journal/unsure-never-pauses-2026-11-20.md)).
- **The judge runs on safety turns too.** `runner.run` judges every answered turn (`runner.py:131-133`). That adds
  latency to exactly the turns where the client asks for speed (R102: blocker after 18-20 s; R128). VERIFIED.
- **Persistence.** State in `threads.safety`, keys in the record, `crisis_events` once per thread, `chat_pauses`.
  VERIFIED. `crisis_events` has no owner or alert (PORT-STATUS "Open engineering").
- **Crisis numbers are US-only.** Known gap test. VERIFIED.
- **Model dependence.** Danger detection rests on one reasoning call. DeepSeek read chest pain with arm symptoms as
  `unsure` in 4 of 9 runs (2026-11-17). Code now forces body symptoms to danger (`state.py:19-30`). Other kinds have
  no code backstop. VERIFIED.
- **Safety eval coverage**: 4 suite conversations (overdose, chest, passive-with-help, dodge) plus a return check,
  and about 8 rule cases. The false-positive side (sadness is not danger) has 1 case. VERIFIED. Too small to gate a
  release on.

---

## 7. Frameworks and content: is retrieval needed?

Two frameworks are active (`content/frameworks/abcde.md`, `thought_reframe.md`; the rest are in `paused/`). They are
seeded to `admin.frameworks`, and `facts.framework_guide` compiles each stage's line, purpose and `ready_when` into
the system prompt every turn (`facts.py:33-48`). The library has 30 exercises, reached through a button that opens
the front page only (known gap). **Traditional or agentic RAG has no job here.** The whole corpus the model needs
fits in the prompt and is cached (81% on a conversation's first call and 95% from the third, per the
[pipeline audit](../../mani-vault/Journal/prompt-pipeline-audit-2026-11-30.md)). Pointing the library button at a
section is a lookup by tag, not retrieval. VERIFIED.

---

## 8. Latency and cost

| Measure | Value | Source | Label |
|---|---|---|---|
| Chat call, eval direct, DeepSeek effort high | median 6.2 s, slowest 18.9 s, $0.00019 a reply | `.scenario-runs/phases/p0-baseline.report.md` (HEAD prompts, no judge, not the full stack) | VERIFIED as eval |
| Same, run of 2026-11-28 | median 9.9 s | PORT-STATUS "Open engineering" | VERIFIED as eval |
| Chat call, local stack | p50 7.6 s, p95 15.2 s, max 24.1 s (119 ok calls); plus 9 provider errors, 2 timeouts, 1 schema failure | `admin.llm_calls`, 58442, 2026-11-25 to 30 | VERIFIED local |
| Judge call, local stack, after the routing fix (11-30 17:00 UTC) | p50 16.0 s, max 61.9 s (9 ok). Most likely `judge_effort.py` runs, deadline raised to 170 s | `admin.llm_calls`, by hour | VERIFIED local, mixed settings |
| Judge outcome per turn, same hour | 9 judged turns: 2 passed, 7 rewritten | `admin.turn_traces` | VERIFIED local, n=9 |
| Judge before the fix | 14 turns `skipped: failed` (11-29 Qwen provider errors in about 0.7 s, and the Kimi routing 404 the journal records as fixed today). Not evidence about the judge as configured now | same | VERIFIED local |
| Judge per turn, journal | "about 25 to 35 s" at effort high | journal 2026-11-30, an estimate, consistent with the above | — |
| Turn budget with judge | 75 s (`config.py:72-74`) | code | VERIFIED |
| Target | median 4 s, slowest 10 s (muhammad's, R2 history); R128 open: speed matters most in crisis | `docs/client/requirements.md` | VERIFIED |
| Live DeepSeek turn latency | not measured | PORT-STATUS | UNKNOWN |
| Cost ceiling | $0.002 a turn | Decisions in force | VERIFIED |

The judge doubles the model calls on every turn, and triples them on a rewrite, which was 7 of the 9 turns judged
since the routing fix. On current evidence it is the largest latency cost. Its value is unproven: passing 2 of 9 means
either most replies break a rule, or the judge fails more than the rules do. Only the calibration in the eval strategy
can tell which. It is muhammad's decision of 2026-11-29, chosen over code checks, a safety-only check and a
late verdict ([eval note](../../mani-vault/Journal/eval-vs-main-model-2026-11-29.md)). The local numbers are
enough to reopen it. They are not enough to settle it.

---

## 9. Duplicate, disconnected and drifted

- **Disconnected**: `question.move` is decided by the model and used by nothing but the trace. `step_anomalies`,
  `plan_mismatch`, `question_cut`, `refused` and `judge` are traced on every turn. No aggregate report of them
  was found: `scripts/trace.py` and the chat-tester's "Why" panel show one conversation, and `latency_report.py`
  reads `llm_calls` only. PARTIAL: only those tools were checked.
- **Duplicate rules**: `mani.md` (6,375 words) and each style file (about 1,000 words) repeat the length, question and
  correction rules in two places. Supportive and Reflective share "How you build", "The highlight" and the length
  bands almost word for word. VERIFIED.
- **Documentation drift** (PORT-STATUS describes the tree before today's uncommitted change):
  - "Each fix is made three times while every style keeps its own copy of the turn's code" is stale: the tree has one
    `chat/turn/`.
  - "Generated TypeScript types … No CI exists" is stale: `.github/workflows/backend.yml` runs lint and the suite.
  - "Status" says 14 prompt rows. There are 15 with `mani_judge`.
  - The decision that names the eval judge as Qwen4-max (history 11-29) was replaced by DeepSeek V4 Pro (journal
    11-30).
- **Eval judge and chat model are one family**: eval judge `deepseek/deepseek-v4-pro`, chat
  `deepseek/deepseek-v4.1-flash-1017` (`evals/run_eval.py:37`). The rule "never the chat's own model" is kept to the
  letter. Same-family preference bias is INFERRED, not measured.

---

## 10. Technical debt (from code, with labels)

- `TurnInput` carries 26 fields and `facts.facts` takes 20 keyword arguments. Deferred by muhammad (PORT-STATUS).
  VERIFIED. Not a quality cause.
- The paid-reply limit is counted from `llm_calls`, so a judge rewrite counts as a paid reply. VERIFIED, by decision.
- The summary model routes through the default OpenAI list, not ZDR (open decision for muhammad). VERIFIED.
- `crisis_events` has no owner. VERIFIED.

---

## 11. Not read

- Archive specs 0003-0008, beyond their titles in `docs/history.md`.
- The `-set` and `-offer` style files (only `set.md`, `offer.md` and `after.md`).
- `turn/repairs.py`, `thread/rewind.py` beyond its docstring, `turn/taps.py`, `llm/chain.py` beyond routing.
- Eval transcripts, beyond the p0-baseline failure list.
- `origin/main`'s code, beyond the lines quoted.

Claims that rest on these are marked PARTIAL or INFERRED.

## 12. Confidence

High: the execution path, the field-to-consumer table, the safety paths, the memory layout (all read in code).
Medium: client-facing effect (3 scored chats on "moving forward", one eval run per configuration). Medium-low:
the latency and judge figures (local stack, small samples). None: anything about production.
