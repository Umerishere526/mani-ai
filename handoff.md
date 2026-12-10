# Handoff: the session of 2026-12-09 on the practical-requests branch

Written 2026-12-10 for whoever picks this up next. It covers one session, on branch
`fix/practical-requests-wait-for-practical-phase`, now open as PR #69. It replaces the handoff that covered
2026-12-08 onward: that history is in the commit messages, in `backend/PORT-STATUS.md` ("Decisions in force") and in
the journal note `practical-requests-wait-for-the-practical-phase-2026-12-08`. This page points to detail and does
not repeat it.

## 1. The goal

1. **Bring MANI's conversations to the client's threshold standard** in all three styles
   (`docs/client/attachments/2026-12-01-threshold-standard/`).
2. **Check quality in a way that can be repeated**, without evals: a real conversation in the chat-tester, typed by
   muhammad or driven by Claude in a visible Chrome, with every reply rated by Claude from its trace.

How the work is done, as muhammad set it: Claude rates a chat reply by reply against the client's documents, reads
the trace to find the cause, and shows the exact wording. muhammad approves. Only then is it applied. Nothing in a
prompt, a decision or a client record changes without that approval, and no paid run starts without it.

## 2. Current state

**The pull request.** PR #69 is open against `main`: 17 commits, 41 files, all four checks passing, no conflict.
Its title and description were rewritten on 2026-12-09 to match what it now holds. muhammad merges his own PRs.

**Main has moved on.** `main` is 16 commits past the point merged into the branch (`a56968cc`). Checked
2026-12-10: it still merges cleanly, and GitHub shows the PR as mergeable.

**Tests.** 811 backend tests pass. The prompt size limits in `backend/tests/unit/test_facts.py` are 27,200
characters, and 29,500 for the reply that ends the framework (the limit plus 2,300). The longest prompt, Reflective
during ABCDE, is 27,088.

**OpenRouter is out of usable credit.** Since 10:26 on 2026-12-09 chat turns are refused with 402 and MANI sends
its fixed words. Small requests still pass, so a tiny test call proves nothing. No chat or run is possible until
muhammad tops the account up. The backend's key cannot read the balance; `/api/v1/key` shows its own spending.

**Seen working in a live chat this session**

- Words MANI writes for them to say carry no feeling they did not name (run 4, run 5, one judge-off run).
- A belief they state is said back first, at E and when the same message accepts a step (runs 5 and 6).
- With the judge off: an answer to MANI's question is taken as an answer, and the framework is offered when the
  belief comes out (two runs); the framework runs from A to E (run 5).
- After Keep chatting, a belief that came back as the reason for doubting an option was taken up in conversation,
  and an offer asked for by name said yes and asked nothing (run 7, Reflective only).

**Not seen in a live chat**

- **Stage D's further question** (`cfe16c47`). It has only its test behind it.
- The Keep chatting changes in Directive or Supportive.
- The older case, an ask for help that stops the framework, since it lost the sentence "Never while they are
  choosing or working through a practical step" in `e0aaf164`.
- An ask for help in understand before any offer; a danger that should bar the framework; a frustrated "I'm done";
  the practical steps one at a time for a habit.

**Scores this session, as Claude rated them.** One conversation each: an impression, not a measurement.

| Chat | Style | Score /10 |
|---|---|---|
| Friend's dinner, automated run 4 (stopped at the words to say) | Supportive | about 9 |
| A parent who shouted at their son, automated run 5 | Directive | 9.1 |
| A housewarming one guest came to, automated run 6 | Reflective | 8.9 |
| Same, automated run 7 (a check of four replies) | Reflective | 9 to 9.5 on the four |
| Cannot focus at work, typed by muhammad (cut off after E: no credit) | Supportive | about 8 |

**Local setup a new session will trip on**

- **Other accounts use this local backend.** A reseed or a reload reaches their chats too. Look in
  `admin.turn_traces` for turns that are not yours before and after a run.
- **After an edit in `backend/content/`**, run `python scripts/seed.py` from `backend/` and `touch backend/main.py`:
  prompts are read from the database. The stage D wording is seeded locally.
- **The local database still knows the judge:** its call purpose and about 90 rows in `admin.llm_calls` remain.
- **The automated-run scripts are not in the repo.** They lived in a session's temporary folder. The journal note
  `automated-chat-run-in-visible-chrome-2026-12-09` says how to rebuild them.
- **The test Chrome signs out when it is closed.** muhammad signs in himself; Claude never handles the password.
- **A local branch `backup/practical-requests-2026-12-09`** points at the merged result. Delete it once PR #69 is
  merged.

## 3. Active files

| File | What changed in it this session |
|---|---|
| `backend/content/prompts/mani.md` | Words written for them to say hold only what they told MANI; a belief they state is said back first |
| `backend/content/prompts/phases.md` | The gather line leaves room for a belief they just stated |
| `backend/content/frameworks/abcde.md` | E's said-back sentence moved to the core prompt; D's purpose and `ready_when` for an answer that nothing challenges the belief |
| `backend/mani/chat/facts.py` | `BELIEF_RETURNS`, `BELIEF_AFTER_KEEP_CHATTING`, `ON_ASK`; the judge's lines removed |
| `backend/mani/chat/record.py` | `went_on_without`: offered a framework and went on without it |
| `backend/mani/chat/runner.py`, `turn.py`, `config.py`, `db/llm_calls.py` | The judge removed: one read, one model call, one write |
| `backend/tests/unit/test_facts.py`, `test_abcde_content.py` | Tests for each rule above, and the size limits |
| `backend/tests/integration/test_threads_api.py` | One assertion corrected to the greeting's "It's Mani." |
| `backend/PORT-STATUS.md` | Decisions: a belief they state; one model call per turn; Keep chatting; ABCDE's stage D |
| `docs/reviews/2026-12-09-*.md` | Runs 4 to 7 and the two runs with the judge off |
| `mani-vault/Journal/` | `automated-chat-run-in-visible-chrome-2026-12-09`, `judge-before-the-writing-tried-and-removed-2026-12-09`, `stage-d-stays-when-nothing-challenges-the-belief-2026-12-09` |

Deleted with the judge: `mani/chat/judge.py`, `content/prompts/judge.md`, its two test files and its migration.

Not changed, but read before judging any behaviour: `backend/docs/specs/framework-abcde.md` (the client's ABCDE
specification) and `docs/client/requirements.md`.

## 4. Changes made

By what MANI now does differently, in commit order.

- **Words MANI writes for them to say hold only what they told it** (`004c3c21`). A feeling in them is one they
  named, in their word.
- **A belief of their own that they state is said back in their words first, in every phase** (`a110d290`). The
  rule lives once, in the core prompt. When the same message also accepts a step, the belief comes first and the
  plan is gathered as usual.
- **A turn is one model call again** (`3e40d9d1`). The judge before the writer is removed with everything that
  served it.
- **After Keep chatting, a belief that comes back is taken up in conversation** (`e0aaf164`): the work the stages
  would do, with no offer, no buttons and no stage line. The conversation still moves to practical possibilities,
  as the client asks (R221). A belief that returns as the reason for doubting a step is taken up before the step
  goes on.
- **An offer they ask for by name says yes in one sentence and asks nothing** (`e0aaf164`), because the buttons
  follow.
- **When they say nothing challenges the belief, D stays for one further question** (`cfe16c47`): whether anything
  has happened that does not fit the belief, or how something they already said fits it, with no evidence
  invented. If they still find nothing, MANI goes on to E. This is the client's ABCDE specification, sections 16
  and 17. The prompt size limit rose from 26,700 to 27,200 to hold it.
- **Main merged in** (`495116d7`). One conflict, in `docs/client/requirements.md`, where both sides added table
  rows; all are kept. Every other file of ours is unchanged by the merge.
- **A test main left failing is corrected** (`7d054946`): one assertion still expected "It's MANI." after main
  changed the greeting.

Reviews, the journal notes and the earlier handoff updates are the other commits (`ea3d6c54`, `9199e648`,
`3f4237f7`, `23e7684d`, `6e98cafe`).

## 5. What failed and why

**Wrong assumptions**

- **"MANI's notes turn a feeling it offered into one they named."** The earlier handoff said so. The traces showed
  the feeling enters in the reply that writes the words to say, because a script in their voice needs a feeling
  word and the rule read as being about what MANI says of them.
- **"A rule belongs where its fault showed up."** The said-back rule sat in stage E, then in the returning-belief
  line, and was missed a third time outside both. Ask where else the same event can happen before writing the fix.
- **"The judge is what fixed the chats."** Every chat on the branch had run with it on. Two runs with it off made
  the same decisions, because muhammad's ruling was already in code for every turn.
- **"After Keep chatting MANI should wait until they ask for help."** Claude recommended it from run 6 without
  reading the client's message on that exact point (R221) or the decision of 2026-12-08. Withdrawn before it was
  built.
- **"MANI followed our rule, so it is not a fault."** Claude withdrew the finding that D moved on too soon because
  our stage text said "whatever their answer". The client's specification covers that answer and stays on D. Our
  prompt text is our reading of her documents: read `backend/docs/specs/` before clearing a behaviour as well as
  before faulting it.
- **"The size test's first failure is the overflow."** The test stops at the first style over the limit. Claude
  reported 27 characters when Reflective was 388 over, and muhammad had to approve a limit twice.
- **"A small request that passes shows there is credit."** Two tiny requests passed while full chat turns were
  refused with 402. It shows the balance is above zero, not that a chat turn can be paid for.
- **"A plain push will update the pull request."** The local branch had been rebuilt on a later main after its
  first push, so GitHub held one old commit and the push needed `--force-with-lease`.

**Ruled out**

- **A judge call before the reply:** it added about 5 seconds to two turns in three and timed out on 7 of 93.
- **Offering the framework again once it counts as done,** including after Keep chatting: muhammad chose taking the
  belief up in conversation.
- **Keeping D open until they produce a counter-example:** one further question, then on. They do not have to
  disprove the belief, and MANI never pushes a new one.
- **Shortening or merging a prompt rule to fit the size limit:** remove repetition, then raise the limit and say so.
- **Evals with a paid judge model:** still ruled out. Claude in Claude Code rates the chats.
- **Changing the 402 handling from a remembered error body:** not done until the real body is seen.

## 6. Next step

In the order I would take them.

1. **Top up OpenRouter, then see D's further question live.** Answer D with "I can't think of any" and see whether
   MANI stays for one question that points at something already said, invents nothing, and goes on to E if they
   still find nothing.
2. **Finish checking `e0aaf164`:** the Keep chatting behaviours in Directive or Supportive, and an ask for help
   that stops the framework followed by the belief coming back. About $0.25 to $0.40 a run: ask muhammad first.
3. **Keep OpenRouter's message for a 402.** `admin.llm_calls.error_message` held only "APIStatusError: 402".
   `_openrouters_own` in `backend/mani/llm/client.py` drops any message whose error body has `metadata`; Claude's
   guess, unverified, is that the 402 body has it. See the real body first: one turn-sized request of filler text,
   free if refused and about a cent if not. muhammad approved keeping the message; that request is not approved.
4. **A pass for repetition in the prompt.** It went from 24,000 to about 27,100 characters in two days, and a
   model follows less of a longer prompt.
5. **A feeling MANI offers becoming theirs.** In run 7 "disappointing", offered once as a possibility, was later
   stated as theirs; in muhammad's chat the first reply said "It can be frustrating" before any feeling was named.
   This is the same family as the invented feeling, in MANI's own replies.
6. **A fact that arrives inside the framework.** In muhammad's chat a new fact at A and a behaviour at C were left
   out of the belief at B and D. One chat: watch for it before changing anything.
7. **Carried over, each seen in more than one run:** the `ready_for_steps` signal set from a want before anyone
   wants to act; practical approaches that overlap; "What, if anything," opening questions.
8. **Put the automated-run scripts in the repo,** if muhammad wants the runs kept up. Where they go is his call.

**Watch for**

- **A score is one reader on one conversation.** Run a scenario twice before trusting a change in it.
- **Paid calls.** Ask muhammad before any run or request, however small.
- **The shared backend.** Testers chat on it. Tell muhammad before a change that reaches their chats.
- **The client's documents are the standard.** Our prompts and decisions are our reading of them.
