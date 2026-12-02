# Target conversational architecture

**Status: proposal for muhammad, 2026-11-30. Nothing here is built or decided.** It follows the audit
([conversational_intelligence_audit.md](conversational_intelligence_audit.md)). Each change that would alter a
Decision in force says which one.

## 0. First: one line of work, not two

`origin/main` (PR #64, merged 2026-11-30) and this branch have each moved 200+ commits from `e1ca877c`. They
answer the same complaints differently:

| | `origin/main` | this branch |
|---|---|---|
| After the reply | code checks the client's rules (`enforce.py`), and a short repair call fixes only what broke (`check.py`) | an LLM judge reads the whole reply, and on a break the whole reply is written again (`judge.py`) |
| People, events, pending request | kept by code in the record | not kept (known gaps) |
| Style code | shared | one turn module with settings |

Every proposal below has to land on whichever line survives. Choosing, or merging the best of both, is the first
decision, and it is muhammad's. Recommended: take `origin/main` as the base, because it is what ships and what the
client tests. Bring over this branch's one-turn module and `handoff`. Then decide the judge against `enforce`/`check`
with the eval, side by side. The code checks are deterministic, cost no extra call unless a rule breaks, and can be
tested for free. That matters given the judge's latency.

## 1. The recommendation in one paragraph

Keep the one-call turn. One structured call writes every word and decides the next move, and code keeps the
guarantees. A judge reads the reply. The design is right, and the history shows its alternatives failing. Fix
three narrow things inside it:

1. Where the baseline shows them lost, make **corrections, the people involved and requests not yet met** salient.
   Code holds them in ledgers, next to the question and point ledgers that already work. People and requests come
   from `origin/main`. Corrections are new.
2. Give the model **its own step history as a fact**, so it can see when the conversation is stuck. It stays a fact,
   never a gate.
3. Trace, then close, the **safety gap in the judge's rewrite**.

Measure the judge's latency and decide its scope. Before any prompt change aimed at progression or style, build the
**multi-turn evaluation**: without it, none of these changes can be shown to help.

Ruled out:

- LangGraph or any graph runtime.
- A second "understanding" call.
- Multiple agents.
- RAG.
- A long-term cross-chat memory.
- A rebuilt 20-field state.

## 2. Architectures compared

| Option | What it would mean here | Evidence | Verdict |
|---|---|---|---|
| **Current: one call, code guarantees, a check after** | `chat/turn/` (+ judge here, or `enforce`/`check` on `origin/main`) | Replaced the state machine on 2026-11-17. No run shows it improving since: eval gates are not comparable across judges and days, and the client's field scores fell in every field across 11-20 to 11-23 (last two chats scored 3 and 0) | **Keep**, because every alternative has failed here before, not because this one is proven |
| Deterministic state machine | code owns stages and checks | Built and removed. 81 commits in 2.5 months. Stitched grammar, questionnaire feel ([one-call design](../archive/superpowers/specs/2026-11-17-one-call-conversation-design.md), approach 2) | No: tried and failed, and the reasons still hold |
| Graph workflow (LangGraph) | nodes for understand / decide / write | The turn is one model node plus pure functions. State is already in Postgres. The read-think-write pattern holds no connection across the call. Vercel functions stop after the response. A graph runtime adds a dependency and checkpointing that Postgres already does | No: no concrete advantage |
| Separate understanding call | a 2nd call reads the person | Built and removed. It landed a median 18.8 s after the reply and ran only from the nightly job in production ([enough-is-a-field](../../mani-vault/Journal/enough-is-a-field-and-the-push-came-back-2026-11-16.md), [nothing-runs-after](../../mani-vault/Journal/nothing-runs-after-the-response-2026-11-05.md)) | No: tried and failed, and the reasons hold on Vercel |
| Multiple agents | planner, writer, critic | The judge is already the one critic. Each agent adds a 6-30 s call against a 4 s target | No |
| Structured conversational memory | code-held facts the model writes into | Narrow ledgers (questions, points) work. A broad picture-form defaulted to omission (failure class 5) | **Narrow ledgers only** (§3) |
| RAG over frameworks or library | vector search | 2 active frameworks fit in the cached prompt. The library needs a tag lookup | No |

## 3. Understanding: what to add, what not to

The transcript already holds everything said, and the model rereads it every turn. Lolly's words are that MANI
"does not simply have a memory problem" but one of *using* the history. So the ledgers below are about **salience**:
making the few things that must never be lost impossible to overlook. They are **conditional**. Build each one only
if the baseline shows the matching failure (a lost-correction rate, people mixed up, a request dropped).
**`people` and `requests` already exist on `origin/main`** (`record.PEOPLE`, `EVENTS`, `PENDING_REQUEST`): port them,
do not redesign them. Only `corrections` is new on both lines.

The model already keeps a free-text picture (`notes`) and a handoff. The three ledgers: The reply writes only
what is new this turn. Code appends it to `threads.understanding`, keeps all of it for the whole conversation (no
cap of 12), and tells it back in the facts every turn. These are the same mechanics as `with_point` and
`with_question` (`backend/mani/chat/thread/record.py:63-77`).

| Ledger | Reply field (inside `handoff`, every field required, empty list allowed) | Update rule | Contradiction | Provenance | Expiry | Closes |
|---|---|---|---|---|---|---|
| `corrections` | `handoff.correction`: one line "not X, but Y" in their words, or empty | append. Replaces `corrected: bool` | a later correction about the same thing is appended. The facts list both, newest last, and the newest wins | message count | never within the chat | `test_known_gaps` correction cases (new) |
| `people` | `handoff.people`: `[{who, said}]` for people named or described this turn | append per person. Code merges entries with the same `who` | a new detail is appended to that person. Nothing is overwritten | message count | never within the chat | `test_the_people_they_speak_of_are_kept_apart` |
| `requests` | `handoff.request`: what they asked for and did not fully get, or empty. `handoff.request_met: bool` | append. `request_met` closes the newest open one | — | message count | closed when met | `test_a_request_not_yet_given_is_carried_forward` |

**Confirmed versus tentative.** The only interpretation code needs to treat differently is the core. Steps `core`
("said back") and later already exist. Add nothing until the multi-turn eval shows the model treating a tentative
core as confirmed. The client's R132/R133 failures are about *whose* belief it is, and the offer prompt already
handles that ("the belief you will name is in their own words").

**Not added**: emotional state, distress score, wants and obstacles as fields. Each was in the 22-field form, and none
would be read by code. They stay in `notes`, where the model uses them. A field earns its place only when code reads
it or the eval scores it.

**Risk, from the journal**: "fields the model sets for itself default to omission." Mitigations:

- every field is required;
- the facts show the ledger every turn, so an omission is visible to the model and to the judge;
- the eval's correction and people scenarios measure omission directly.

There is a precedent for holding off: muhammad kept a richer picture (tense, what was answered) out of main on
2026-11-24 ([question engine note](../../mani-vault/Journal/question-engine-on-main-2026-11-24.md)). The ledgers above
are smaller than that picture, and each one closes a named expected-failure test.

## 4. Decision-making: progression and transitions

What exists and stays:

- the model picks a move (`question.latest`, `question.move`);
- code holds one stage step per turn, finish only on the last stage, the offer floor (message 3 or 4), and "the core
  was said back before the offer".

**Add one fact, no gate.** Keep the last 8 handoff steps in the record and tell the model: "You have judged the
conversation at `what_it_does` for your last 5 replies." The fact is computed by code and judged by the model. This
follows the one-call design's own rule for offer timing: "If it goes wrong, the fix is a fact, not a rule in code."
It targets "moving them forward" (2.3/10) without a counter that forces a move. A counter like that has looped or
stalled every time it was tried (failure class 4).

**When to do what** (stays in the prompt; already written in `mani.md` "Your move", lines 78-89):

| Signal in their messages | Move |
|---|---|
| open, answers getting longer, new detail | ask about what is unknown, or push (a reading, the core, the offer) |
| short, vague, "I don't know", sidestep | possibilities drawn from their words, or stay |
| correction | take it, ask nothing new about it (now durable via `corrections`) |
| frustration with Mani | give what they asked for, no question (code-enforced) |
| request for help | help in this reply, no offer (prompt + judge) |
| new topic | follow it. Link it to the first, or ask whether to stay |
| wish to stop | let them, no question (code-enforced) |
| danger | safety first (code-enforced state) |

**`question.move`**: the model decides it, and nothing but the trace reads it. Leave it until the multi-turn eval
shows whether `plan_mismatch` predicts bad replies. Then either show it to the next turn or delete it.

## 5. Response generation

No change. One call writes `text` and `question.ask`. Code changes only form: one question in the open chat, dashes
out, its own fixed pieces. The judge may ask for one rewrite.

## 6. Modes

Today each style has 3 numeric settings (`backend/mani/chat/styles/__init__.py:44-49`) and its own prompt files.
Supportive and Reflective share "How you build", "The highlight" and the same length bands. What the client's
specification asks of each (`backend/docs/specs/`) is the source of truth. This doc does not restate it. Proposed:

1. **Measure first.** Run the same 10 scenarios in all three styles and compare on things code can count:
   - words per reply and question rate;
   - share of replies that say a feeling back;
   - share with possibilities;
   - turns to the first reading, the core and the offer.

   If Supportive and Reflective differ by less than run-to-run noise, the styles are not strategies yet (eval doc,
   category F).
2. **Then** take the numbers to the client with the specification. The style definitions are hers. The levers
   already proven are schema order and examples, not more prose rules (PORT-STATUS open item).

Safety and factual rules stay shared (`mani.md` and `safety/`), as decided.

## 7. Safety changes

| # | Change | Why | Cost |
|---|---|---|---|
| S1 | First, trace the draft's and the rewrite's `safety` side by side. Only if rewrites change `level`, choose: keep the higher read (risk: blocks a rewrite that rightly lowers an over-read; false pauses have hurt testers before), or keep the draft's whole `safety` object. Never mix fields from both, which gives `worry.step` a judgment neither reply made, under text written for the other | The rewrite replaces `safety` and is not judged (`chat/judge.py:91-99`). 12 of 12 local rewrites read `none`, so the size of the risk is unknown | trace: a few lines. The fix: ~15 lines + test. No latency. Moot if `origin/main`'s targeted repair replaces the judge, since it rewrites only the broken parts |
| S2 | No judge on a turn whose draft reads `danger` or that will pause | the pause words are code's. R102/R128 ask for speed here | one condition. **Changes the judge decision of 2026-11-29: muhammad's call** |
| S3 | Safety scenarios become a release gate (eval doc §H) | today 5 conversations and about 8 single replies | eval only |

## 8. The judge: measure, then decide

The judge is muhammad's decision of 2026-11-29, chosen over code checks, a safety-only check and a late verdict.
On the local stack (audit §8), after today's routing fix, judge calls ran at p50 16 s. Of 9 judged turns, 2 passed
and 7 were rewritten, each rewrite a third call, against a 4 s target. The sample is tiny and mostly from a script
with a raised deadline. That is enough to reopen the decision, not to settle it. Steps:

1. Measure properly: `backend/.scenario-runs/judge_effort.py` exists for this. Run it with effort `low` and `high`,
   and add `admin.llm_calls` purpose `judge` to `scripts/latency_report.py`. Calibrate the judge against people
   (eval strategy §6): 2 passes in 9 means either most replies break a rule or the judge over-fails.
2. Then choose, with the numbers:
   - **(a)** keep it on every turn at lower effort;
   - **(b)** judge only consequential drafts (an offer, a `core` step, a stage move, help after a set). This is a
     condition in code, so per `.claude/BACKEND.md` it goes to the `architecture-reviewer` agent first;
   - **(c)** judge only in the eval (`run_eval.py --judged`), not live.

   (c) is the cheapest. It gives up the live rewrite, which muhammad chose on purpose. A late verdict carried into
   the next turn was considered and not chosen on 2026-11-29, so it is not re-proposed.

## 9. Latency and cost of this proposal

| Item | Model calls | Tokens | Latency | Label |
|---|---|---|---|---|
| Ledgers | 0 new | about +50-150 output, +100-400 input per turn as the chat grows | small, unmeasured | INFERRED |
| Step-history fact | 0 | +20 input | ~0 | INFERRED |
| S1 | 0 | 0 | 0 | VERIFIED by construction |
| S2 | -1 on danger turns | — | removes the judge from crisis turns | INFERRED |
| Judge scope | -1 per unjudged turn | — | the largest lever available | UNKNOWN until measured |

## 10. Migration

No schema change: the ledgers live in `threads.understanding` (jsonb), and rewind already snapshots it. A thread
without the new keys reads them as empty. `handoff.corrected` is replaced by `handoff.correction`. Readers to change:

- `handoff.lines`;
- `rec.with_handoff`;
- the judge's field dump;
- `tests/handoffs.py`;
- `chat-tester/trace_view.py`.

The old field is removed in the same change (no back-compat). Each item ships alone, behind the eval gate. Roll back
by reverting the commit and reseeding the prompts. No data needs undoing, because old keys are ignored.

## 11. Needs a human decision

- muhammad: which line of work is the base (§0).
- muhammad: S2 and the judge's scope (§8). Both change the judge decision.
- muhammad: the ledgers (§3) change the reply schema, which the one-call decision ties to "code keeps only the
  guarantees". They add memory, not guarantees, but say so in that decision's entry.
- Client: style definitions (§6), crisis numbers by country (existing open item), and whether a crisis turn may wait
  for a judge at all (R128).
