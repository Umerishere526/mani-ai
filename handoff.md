# Handoff: conversation quality on the practical-requests branch, and test runs Claude drives alone

Written 2026-12-09 and updated the same day after a second session, for whoever picks this up next. It covers
2026-12-08 to 2026-12-09 on branch `fix/practical-requests-wait-for-practical-phase`. It replaces the handoff of
2026-12-08 (the V2 safety protocol, merged as PR #66). Detail lives in the commit messages, `backend/PORT-STATUS.md`
("Decisions in force"), the journal notes and the run reviews named below; this page points to them and does not
repeat them.

## 1. The goal

1. **Bring MANI's conversations to the client's threshold standard** in all three styles
   (`docs/client/attachments/2026-12-01-threshold-standard/`). The work began with one fault, practical help
   written inside a framework stage, and went on through every fault muhammad and the testers found in live chats.
2. **Find a way to check quality that can be repeated**, so a later change does not undo what was reached. Chats on
   this branch score 8 to 9.5 of 10 as Claude rates them against the client's conversations.

How the work is done, as muhammad set it: he pastes a chat or Claude runs one; Claude rates each reply against her
conversations; Claude reads the trace to find the cause; Claude shows the exact wording; muhammad approves; only then
is it applied. Nothing in a prompt, a decision or a client record is changed without that approval.

## 2. Current state

**Code.** Eight commits of work on the branch, on top of `main` at `4a53583c` (PR #68), plus the handoff's own
commits. None pushed, no upstream set, no PR. muhammad pushes, opens and merges his own PRs.

| Commit | What it holds |
|---|---|
| `ece3790c` | The first day: practical requests wait, the judge (since removed), the stage rules, the repetition pass |
| `9c0033db` | Three rules from a tester's Directive chat |
| `ca24952e` | A belief that returns after the framework stopped, three run reviews, the journal note |
| `004c3c21` | Words Mani writes for them to say hold only what they told it; review of run 4 |
| `a110d290` | A belief they state is said back first in every phase, from one rule in the core prompt |
| `3e40d9d1` | The judge is removed: a turn is one model call again; review of the two runs with it off |
| `e0aaf164` | After Keep chatting a belief that comes back is taken up in conversation; an offer they ask for asks nothing |
| `cfe16c47` | When they say nothing challenges the belief, D stays for one further question; the prompt size limit raised |

**Tests.** 811 backend tests pass. The prompt size limits in `tests/unit/test_facts.py` are 27,200 characters and
29,500 for the reply that ends the framework (the limit plus 2,300). The longest prompt, Reflective during ABCDE,
is 27,088.

**The judge is gone.** It was a model call before the writer, on trial behind `JUDGE_ENABLED`. Measured on
2026-12-09 it added about 5 s to two turns in three and timed out on 7 of 93; two chats with it off made the same
decisions, because muhammad's ruling of 2026-12-08 (an answer to Mani's question is not an ask for help, and
not-a-fit settles nothing) is in `phase.after_turn` for every turn. A reply that leaves a framework stage for help
they asked for is written twice, as before the judge. Journal:
`judge-before-the-writing-tried-and-removed-2026-12-09`.

**Scores, as Claude rated them.** One conversation each, so each is an impression, not a measurement.

| Chat | Style | Score /10 |
|---|---|---|
| Friend's birthday dinner, typed by muhammad | Reflective | about 8 |
| Same, typed by muhammad | Directive | 9.3 |
| End-of-year boss, by a tester | Directive | 8 |
| Friend's dinner, automated run 1 | Supportive | about 9 |
| Same, automated run 2 (stopped at 14 turns) | Supportive | about 9 |
| Same, automated run 3 | Supportive | 9.2 |
| Same, automated run 4 (stopped at the words to say, 10 turns) | Supportive | about 9 |
| A parent who shouted at their son, automated run 5, no judge | Directive | 9.1 |
| A housewarming one guest came to, automated run 6, no judge | Reflective | 8.9 |
| Same, automated run 7 (a check of four replies, 11 turns) | Reflective | 9 to 9.5 on the four |
| Cannot focus at work, typed by muhammad (cut off after E: no credit) | Supportive | about 8 |

The two runs with the judge off (Supportive friend, Reflective company) were read for the judge's three decisions
and were not scored reply by reply.

**Seen working in a live chat:** Directive never says "I'm sorry"; the whole belief at stage B; an outright ask for
help in the middle of a stage, with and without the judge; I'm not sure yet; the want question as soon as stakes and
effect are heard; a belief that returns taken up in conversation with no offer; the goodbye that names what they
take with them; scripts with no feeling the person did not name (two runs); an answer to Mani's want question taken
as an answer, and the framework offered when the belief comes out, with the judge off (two runs). In run 5, with
no judge: the framework run from A to E; a belief they state said back first at E, and again when the same message
accepts a step; a two-way fact said as given at D; a conclusion that names a Library exercise. In run 6
(Reflective, no judge): Keep chatting on the offer; the framework asked for by name afterwards; a doubt at D and at
E accepted and not pressed; the said-back rule on the gather reply a second time. In run 7 (Reflective): a belief
that came back after Keep chatting, as the reason for doubting an option, taken up in conversation; an offer they
asked for by name that says yes and asks nothing.

**Not seen in a live chat:** D's further question when they say nothing challenges the belief (`cfe16c47`); the
replies after words to say that were asked for inside a stage, since the feeling
rule; a frustrated "I'm done"; an ask for help in understand before any offer; a danger that should bar the
framework, without the judge; the practical phase's steps one at a time, for a habit or how they see themselves.

**Local setup a new session will trip on:**

- **OpenRouter is out of usable credit.** Since 10:26 on 2026-12-09 chat turns are refused with 402 and MANI sends
  its fixed words. Small requests still pass, so a tiny test call proves nothing. No run is possible until muhammad
  tops the account up. The backend's key cannot read the balance; `/api/v1/key` shows its own spending.
- **Other accounts use this local backend.** On 2026-12-09 a QA tester account and a third account chatted on it
  between Claude's runs. A reseed, a reload or a switch in `backend/.env` reaches their chats too: look in
  `admin.turn_traces` for turns that are not yours before and after.
- **The local database still knows the judge.** Its call purpose (`judge` in `admin.llm_call_purpose`) and about
  90 rows in `admin.llm_calls` remain, and its prompt row is inactive. The migration that added the purpose was
  applied here by hand, was never on `main`, and is deleted from the branch.
- **`supabase migration up` refuses on this machine** on a history mismatch. Apply a new migration directly.
- **The local Library has its exercises** (10 topics, 67 exercises, checked 2026-12-09 after run 5 named one). It
  was empty during runs 1 to 3, whose conclusions ended on the bare line "I recommend the … section of our
  Library." Not checked on the deployed database.
- **The model provider times out now and then.** In the second session two of the three runs had one chat call time out,
  and the backend's second attempt answered each time; in run 1 a turn lost both attempts and was sent again.
- **The automated-run scripts are not in the repo.** They were rebuilt in a session's temporary folder and are gone
  when it is cleared. The journal note says how to rebuild them, and what to do when the test Chrome has no window.
- **The test Chrome signs out when it is closed.** muhammad signs in himself (`user3`); Claude never handles the
  password.

**Carried over from the handoff before this one, not checked this session:** the release is held for the
clinician's sign-off, with its three steps in PORT-STATUS (2026-12-07); zero data retention is off for the chat call,
for local testing only.

## 3. Active files

| File | What it holds |
|---|---|
| `backend/content/prompts/mani.md` | The core prompt. Changed: never ask a general question an earlier answer covers; a concern held for someone else; a no to MANI's question is not a wish to stop; the goodbye; words written for them to say; a belief they state said back first |
| `backend/content/prompts/phases.md` | Each phase's job. Changed: the understand list, the offer, the framework phase, and the line that gathers the plan |
| `backend/content/frameworks/abcde.md` | Each stage's purpose and when it counts as answered. Every stage from A to E was changed; D last, for an answer that nothing challenges the belief |
| `backend/content/prompts/style_directive.md`, `style_reflective.md` | Never "I'm sorry" in Directive; Reflective's "may" or "could" at D |
| `backend/mani/chat/runner.py`, `turn.py` | The turn: one read, one model call, one write; the second writing for a reply that leaves a stage for help |
| `backend/mani/chat/decide.py`, `phase.py`, `record.py` | How a framework ends, what the record keeps (`stopped_at`), where the phase moves; `phase.after_turn` holds the ruling the judge was built beside |
| `backend/mani/chat/facts.py` | The lines MANI is given each turn: `BELIEF_RETURNS`, `BELIEF_AFTER_KEEP_CHATTING`, `ON_ASK`, `OFFER_WHEN_IT_FITS`, and the feelings-check job in `JOBS` |
| `backend/tests/unit/test_facts.py` | The prompt size limits, and the test that the said-back rule reaches every phase once |
| `backend/PORT-STATUS.md` | "Decisions in force". Edited this session: a new entry on a belief they state, and "One model call per turn" |
| `docs/client/requirements.md` | The R220 status note and two conflict rows |
| `docs/reviews/2026-12-09-*.md` | Automated runs 1 to 7 and the two runs with the judge off: brief, findings, cost |

The journal notes with the story: `practical-requests-wait-for-the-practical-phase-2026-12-08` (every fault of the
first day, its cause and its fix), `automated-chat-run-in-visible-chrome-2026-12-09` (how an automated run is done,
the corrected cause of the invented feeling, the belief said back) and
`judge-before-the-writing-tried-and-removed-2026-12-09`, and
`stage-d-stays-when-nothing-challenges-the-belief-2026-12-09` (the D change, and what a 402 from OpenRouter does
and does not show).

After an edit in `backend/content/`, run `python scripts/seed.py` from `backend/` and make the backend reload
(`touch backend/main.py` under `fastapi dev`): prompts are read from the database.

## 4. Changes made

By what MANI now does differently, in commit order.

**First day (`ece3790c`)**

- **Practical help waits for the practical phase.** A request made inside the framework is kept and comes first when
  the options begin. Help they ask for outright ends the framework in that reply.
- **A framework that would not help keeps MANI with them.** It stays in understanding and gives practical help only
  when they ask outright. Before, an answer to MANI's own question moved the conversation to advice.
- **Directive never says "I'm sorry"**, for a mistake or in sympathy.
- **Financial danger means danger to the person themselves.** A worry about an employer or a business does not bar
  the framework.
- **Inside the framework:** A asks one new thing once the event or pattern is clear, never a confirmation; B says
  back the whole belief, what they concluded and what leads them to it; C asks one specific new thing; D takes up
  every part of the belief and may examine their reading of the other person.
- **Nothing that reads as forgetting.** When MANI needs more on something they spoke to, it says what it knows and
  asks for the one new thing by name.
- **From the Reflective friend chat:** a no to MANI's question is not a wish to stop; a first message that names
  only a feeling is asked what has been happening; a fear they name is asked about once in every style; the offer
  takes in what they want and names the whole belief; Reflective puts another view as "may" or "could".
- **Seven repeated sentences removed** from the core prompt and the Directive file.

**From a tester's Directive chat (`9c0033db`)**

- Once what is at stake and how it affects them are heard, the next question is what they want; a worry added after
  that is taken in, not opened with another question.
- A fact they give that could count for the belief or against it is said as they gave it.
- C's link between the belief and what they do opens the reply that moves to D.

**From the automated runs (`ca24952e`)**

- When an ask for help stopped the framework and the belief comes back, MANI takes it up in conversation: the work
  the remaining stages would do, as far as their answers lead, with no offer, no buttons and no stage line. The
  framework counts as done and is not offered again.

**The second session, 2026-12-09 (`004c3c21`, `a110d290`, `3e40d9d1`)**

- **Words MANI writes for them to say hold only what they told it**, and a feeling in them is one they named, in
  their word.
- **A belief of their own that they state is said back in their words first, in every phase.** The rule moved from
  stage E and the returning-belief line to the core prompt. When the same message also accepts a step, the belief
  comes first and the plan is gathered as usual.
- **A turn is one model call again.** The judge is removed.

**The third session, 2026-12-09 (`e0aaf164`)**

- **After Keep chatting, a belief that comes back is taken up in conversation**, as after an ask for help stopped
  the framework: the work the stages would do, with no offer, no buttons and no stage line. The conversation still
  moves to practical possibilities, as the client asks (R221).
- **A belief that returns as their reason for doubting a step is taken up before the step goes on**, in both cases.
- **An offer they ask for by name says yes in one sentence and asks nothing.**

**From muhammad's Supportive chat, 2026-12-09 (`cfe16c47`)**

- **When they say nothing challenges the belief, D stays for one further question:** whether anything has happened
  that does not fit the belief, or how something they already said fits it, with no evidence invented. If they
  still find nothing, MANI goes on to E, because they do not have to disprove the belief. This is the client's
  ABCDE specification, sections 16 and 17; before, D counted as answered whatever they said.

## 5. What failed and why

**Wrong assumptions**

- **"A reply can be scored from its text."** Claude scored a fault and was wrong at least five times in two days.
  Read the turn before and the trace, and check her conversations, before calling anything a fault.
- **"MANI's notes turn a feeling it offered into one they named."** This was the first handoff's cause for the
  invented feeling, and it was wrong. In run 2 the notes never held "hurt" and the script still said "I felt hurt".
  In all three runs the feeling entered in the reply that writes the words to say, because a script shaped "I said
  it was fine, but I was …" needs a feeling word and they gave only "low". The rule against inventing a feeling read
  as being about what MANI says of them, not about words written in their voice.
- **"A rule belongs where its fault showed up."** The said-back rule was put in stage E after the first miss, then
  in the returning-belief line. The second miss was outside both, on a message that accepted a step and stated a
  belief, where the two instructions for that reply disagreed. Ask where else the same event can happen before
  writing the fix.
- **"After Keep chatting MANI should wait until they ask for help."** Claude recommended this from run 6 without
  reading the client's message on exactly that point (R221) or muhammad's decision of 2026-12-08, both of which say
  the conversation moves to practical possibilities. Read `docs/client/requirements.md` and "Decisions in force" for
  the behaviour before calling it a fault or recommending a change.
- **"MANI followed our rule, so it is not a fault."** Claude withdrew the finding that D moved on too soon because
  our stage text said "whatever their answer". The client's ABCDE specification covers that exact answer and stays
  on D. Our prompt text is our reading of her documents: read `backend/docs/specs/` before clearing a behaviour
  as well as before faulting it.
- **"The size test's first failure is the overflow."** It stops at the first style over the limit. Claude reported
  27 characters over when Reflective was 388 over, and muhammad had to approve a limit twice.
- **"The judge is what fixed the chats."** Every chat on the branch ran with it on, and the ruling in
  `phase.after_turn` landed the same day, so nothing could tell them apart until it was run with the switch off.
- **"MANI will offer the framework again if it is allowed to."** It was allowed three times and never did: the line
  said "you may", a line beside it said to ask a question, and an instruction beats a permission. muhammad chose the
  conversational handling it did instead.
- **"Removing repetition will bring the prompt back to 24,000."** The pass found about 340 characters. The growth
  was new rules, not repeats.
- **"The belief the framework examines is its last sentence."** muhammad: the belief is the whole chain, the
  reasons, the reading of the other person and the forecast.
- **"Claude's test messages are a fair test."** One said "no i think thats enough for now", which MANI reasonably
  read as a wish to stop. Another answered a question MANI had not asked. Write the person's brief before the run
  and read each reply before answering it. All four asks for help the judge ever found were one sentence Claude
  wrote.

**Ruled out**

- **A judge call before the reply**: tried and removed, as above.
- **An overseer or observer** that rewrites or reviews every reply: the journal records an always-on second call
  that timed out on most turns.
- **A reply field for a belief they just stated**: set aside by muhammad until a chat shows the core rule skipped.
- **Evals as they were**, with a paid judge model and fixed scripts: still ruled out. The automated run is the same
  hand test without the pasting and stays inside the decision.
- **Shortening or merging a prompt rule to fit the size limit:** remove repetition, then raise the limit and say so.
- **Naming the framework again by an offer once it counts as done,** even when they ask for it by name: unchanged,
  and muhammad has not asked for it.

## 6. Next steps

In the order I would take them.

1. **Top up OpenRouter, then see D's further question live.** Nothing can run until the account has credit. The
   check is muhammad's own move: answer D with "I can't think of any" and see whether MANI stays for one question
   that points at something already said, invents nothing, and goes on to E if they still find nothing.
2. **Finish checking the third session's changes.** Run 7 (Reflective) showed both: a belief that came back after
   Keep chatting was taken up over three replies, and an offer they asked for said yes and asked nothing. Still to
   see: the same in Directive or Supportive, and the older case (an ask for help stopped the framework), which lost
   its sentence "Never while they are choosing or working through a practical step" and has not run since. About
   $0.25 to $0.40 a run: ask muhammad first.
3. **The loose `ready_for_steps` signal.** The reply sets it from a want, before anyone wants to act (runs 5 and 6
   and both judge-off runs). After Keep chatting that is what moves the conversation to practical options, which
   the client asks for (R221), so it is not a fault there; it is worth knowing before relying on the signal.
4. **The practical approaches overlap.** Noted in the earlier runs, again in run 4 (both scripts closed on the same
   sentence) and in run 5, where the two were one message by two channels. In run 6 they differed in kind both
   times. Look at how the practical phase asks for approaches before adding to it.
5. **"What, if anything,"** opened four of Directive's questions in five replies in run 5 and stage A's question in
   Reflective in run 6. Find where the wording comes from (the stage text or the model) before proposing a line.
6. **The moves not yet seen live:** an ask for help in understand before any offer, and a danger that should bar the
   framework (both now rest on the reply's own judgment); a frustrated "I'm done"; steps one at a time for a habit.
7. **Put the automated-run scripts in the repo**, if muhammad wants the runs kept up. Where they go is his call.
8. **Keep OpenRouter's message for a 402.** `error_message` held only "APIStatusError: 402". The guard in
   `_openrouters_own` (`backend/mani/llm/client.py`) drops any message whose error body has `metadata`. Claude's
   guess, unverified, is that the 402 body has it. See the real body first: one turn-sized request of filler text,
   free if refused and about a cent if not. muhammad approved keeping the message; the request is not yet approved.
9. **A pass for repetition in the prompt.** It went from 24,000 to about 27,100 characters in two days.
10. **Smaller items, each seen once or twice:** a fact that arrives inside the framework (a new one at A, a
   behaviour at C) left out of the belief at B and D, and a counter-argument stated at D before the question
   (muhammad's Supportive chat); a general "It can be frustrating" before they named a feeling (same chat); a
   feeling MANI offered once ("disappointing") stated as theirs
   later in the same chat (run 7); an offer they asked for that named a narrower belief than the conversation's
   (run 7); Reflective mirroring their message in understand (run 6, three
   replies); an offer that named half the belief and added advice (run 6); a conclusion without the agreed step or
   what they said helped (run 6; run 5's had both); two replies close together opening "It sounds painful to…"
   (runs 2 and 4); a Directive reply that hands their message back, and one of five sentences (run 5); MANI's notes
   calling the user "she"; two facts lines from code that say the same thing ("No offer can be made yet." and "You
   cannot offer a set of questions in this reply"); stage B candidate 7 from the repetition pass, left until B has
   held in more chats.

**Watch for:**

- **A score is one reader on one conversation.** Run a scenario twice before trusting a change in it.
- **The prompt keeps growing.** A rule that replaces text is better than one that adds.
- **Paid calls.** MANI's own replies cost credit in every run. Ask muhammad before any run, and never use a paid
  model to rate quality: Claude in Claude Code does that.
- **The shared backend.** Testers chat on it. Tell muhammad before a change that reaches their chats.
