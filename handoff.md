# Handoff: conversation quality on the practical-requests branch, and test runs Claude drives alone

Written 2026-12-09 for whoever picks this up next. It covers one session, 2026-12-08 to 2026-12-09, on branch
`fix/practical-requests-wait-for-practical-phase`. It replaces the handoff of 2026-12-08 (the V2 safety protocol,
merged as PR #66). Detail lives in the commit messages, `backend/PORT-STATUS.md` ("Decisions in force"), the two
journal notes and the three run reviews named below; this page points to them and does not repeat them.

## 1. The goal

1. **Bring MANI's conversations to the client's threshold standard** in all three styles
   (`docs/client/attachments/2026-12-01-threshold-standard/`). The session began with one fault, practical help
   written inside a framework stage, and went on through every fault muhammad and the testers found in live chats.
2. **Find a way to check quality that can be repeated**, so a later change does not undo what was reached. Chats on
   this branch now score 8 to 9.5 of 10 as Claude rates them against the client's conversations.

How the work is done, as muhammad set it: he pastes a chat or Claude runs one; Claude rates each reply against her
conversations; Claude reads the trace to find the cause; Claude shows the exact wording; muhammad approves; only then
is it applied. Nothing in a prompt, a decision or a client record is changed without that approval.

## 2. Current state

**Code.** Three commits of work and this handoff on the branch, replayed on 2026-12-09 on top of `main` at
`4a53583c` (PR #68). None pushed, no upstream set, no PR. muhammad pushes, opens and merges his
own PRs. The working tree is clean.

| Commit | What it holds |
|---|---|
| `ece3790c` | The first day: practical requests wait, the judge, the stage rules, the repetition pass |
| `9c0033db` | Three rules from a tester's Directive chat |
| `ca24952e` | A belief that returns after the framework stopped, the three run reviews, the journal note |

**Tests.** 816 backend tests pass (811 before `main` was taken in). The prompt size limits in `tests/unit/test_facts.py` are 26,700 characters and
29,000 for the reply that ends the framework. They were 24,000 when the session began.

**The judge.** A model call before the writer that decides three things each turn: whether they asked outright for
help, whether the framework is barred, whether it would not help now. It is on trial behind `JUDGE_ENABLED`, which
is off by default and on in the local `backend/.env` only. Its decisions were right on every turn read in five
chats. muhammad keeps it at reasoning effort medium.

**Scores, as Claude rated them.** One conversation each, so each is an impression, not a measurement.

| Chat | Style | Score /10 |
|---|---|---|
| Friend's birthday dinner, typed by muhammad | Reflective | about 8 |
| Same, typed by muhammad | Directive | 9.3 |
| End-of-year boss, by a tester | Directive | 8 |
| Friend's dinner, automated run 1 | Supportive | about 9 |
| Same, automated run 2 (stopped at 14 turns) | Supportive | about 9 |
| Same, automated run 3 | Supportive | 9.2 |

**Seen working in a live chat:** Directive never says "I'm sorry"; the whole belief at stage B; an outright ask for
help in the middle of a stage; I'm not sure yet; the want question as soon as stakes and effect are heard; a belief
that returns taken up in conversation with no offer; the goodbye that names what they take with them.

**Not seen in a live chat:** Keep chatting on the offer; a frustrated "I'm done"; an ask for help in understand
before any offer; Reflective and Directive since the last two commits; the judge switched off (every run had it on).

**Local setup a new session will trip on:**

- **The judge migration was applied by hand.** `20261208090000_llm_call_purpose_judge.sql` was run directly, because
  `supabase migration up` refuses on this machine. Any other database needs it before the judge is switched on.
- **The local Library table is empty** (`admin.library_topics`, 0 rows). MANI gets no list of exercises, names one
  from its style examples, code refuses it, and every conclusion ends on the bare line "I recommend the … section of
  our Library." Not checked on the deployed database.
- **The connection to the model provider was unsteady on 2026-12-09.** One turn in run 1 lost both attempts and
  showed "I'm having trouble responding". Sending the message again worked.
- **The automated-run scripts are not in the repo.** They were written in a session's temporary folder. The journal
  note says how to rebuild them.

**Carried over from the handoff before this one, not checked this session:** the release is held for the
clinician's sign-off, with its three steps in PORT-STATUS (2026-12-07); zero data retention is off for the chat call,
for local testing only.

## 3. Active files

| File | What it holds |
|---|---|
| `backend/content/prompts/mani.md` | The core prompt. Changed: never ask a general question an earlier answer covers; a concern held for someone else; a no to MANI's question is not a wish to stop; the goodbye |
| `backend/content/prompts/phases.md` | Each phase's job. Changed: the understand list (a fear asked about once, when the want question comes, a later worry), the offer, the framework phase |
| `backend/content/frameworks/abcde.md` | Each stage's purpose and when it counts as answered. Every stage from A to E was changed |
| `backend/content/prompts/style_directive.md`, `style_reflective.md` | Never "I'm sorry" in Directive; Reflective's "may" or "could" at D |
| `backend/content/prompts/judge.md`, `backend/mani/chat/judge.py` | The judge's three questions, and how its verdict reaches the turn |
| `backend/mani/chat/runner.py`, `turn.py` | Where the judge is asked and its verdict applied |
| `backend/mani/chat/decide.py`, `phase.py`, `record.py` | How a framework ends, what the record keeps (`stopped_at`), where the phase moves |
| `backend/mani/chat/facts.py` | The lines MANI is given each turn. `BELIEF_RETURNS` and `OFFER_WHEN_IT_FITS` are from this session |
| `backend/tests/unit/test_facts.py` | The prompt size limits |
| `backend/PORT-STATUS.md` | "Decisions in force". Six entries were edited in place this session |
| `docs/client/requirements.md` | The R220 status note and two conflict rows |
| `docs/reviews/2026-12-09-automated-run-*.md` | The three automated runs: brief, scores per reply, findings, cost |

The journal notes with the story: `practical-requests-wait-for-the-practical-phase-2026-12-08` (every fault, its
cause and its fix, in order) and `automated-chat-run-in-visible-chrome-2026-12-09` (how an automated run is done).

After an edit in `backend/content/`, run `python scripts/seed.py` from `backend/` and restart the backend: prompts
are read from the database. A code change reloads by itself under `fastapi dev`.

## 4. Changes made

By what MANI now does differently. The first group is in `ece3790c`, the second in `9c0033db`, the third in
`ca24952e`.

**First day**

- **Practical help waits for the practical phase.** A request made inside the framework is kept and comes first when
  the options begin. Help they ask for outright ends the framework in that reply.
- **A framework that would not help keeps MANI with them.** It stays in understanding and gives practical help only
  when they ask outright. Before, an answer to MANI's own question moved the conversation to advice.
- **The judge**, behind its switch.
- **Directive never says "I'm sorry"**, for a mistake or in sympathy.
- **Financial danger means danger to the person themselves.** A worry about an employer or a business does not bar
  the framework.
- **Inside the framework:** A asks one new thing once the event or pattern is clear, never a confirmation; B says
  back the whole belief, what they concluded and what leads them to it; C asks one specific new thing; D takes up
  every part of the belief and may examine their reading of the other person; E says back a belief they state.
- **Nothing that reads as forgetting.** When MANI needs more on something they spoke to, it says what it knows and
  asks for the one new thing by name.
- **From the Reflective friend chat:** a no to MANI's question is not a wish to stop; a first message that names
  only a feeling is asked what has been happening; a fear they name is asked about once in every style; the offer
  takes in what they want and names the whole belief; Reflective puts another view as "may" or "could".
- **Seven repeated sentences removed** from the core prompt and the Directive file.

**From a tester's Directive chat**

- Once what is at stake and how it affects them are heard, the next question is what they want; a worry added after
  that is taken in, not opened with another question.
- A fact they give that could count for the belief or against it is said as they gave it.
- C's link between the belief and what they do opens the reply that moves to D.

**From the automated runs**

- When an ask for help stopped the framework and the belief comes back, MANI takes it up in conversation: the work
  the remaining stages would do, as far as their answers lead, with no offer, no buttons and no stage line. The
  framework counts as done and is not offered again.

## 5. What failed and why

**Wrong assumptions**

- **"A reply can be scored from its text."** Claude scored a fault and was wrong at least five times in two days.
  The fear rule looked missed, and the trace showed MANI had asked about the fear one turn earlier. Stage B looked
  as if it dropped half the belief, and MANI had treated it as a separate belief, which the rule allows. A bare
  Library line looked like MANI's writing, and it was code standing in for a title it refused. Read the turn before
  and the trace, and check her conversations, before calling anything a fault.
- **"MANI will offer the framework again if it is allowed to."** Built on 2026-12-09 as an offer to pick the
  framework up at the stage where it stopped. In a live run it was allowed three times and never did: the line said
  "you may", a line beside it said to ask a question, and an instruction beats a permission. It handled the belief
  in conversation instead, at about 9 of 10, and muhammad chose that as the behaviour. The offer was removed the day
  it was built.
- **"Removing repetition will bring the prompt back to 24,000."** The pass found about 340 characters. The growth
  was new rules, not repeats.
- **"The belief the framework examines is its last sentence."** Claude proposed the user's own options as the
  belief. muhammad: the belief is the whole chain, the reasons, the reading of the other person and the forecast.
- **"The user's feeling words are the user's."** A word MANI offers once ("disappointing", "hurt") gets written into
  its own notes as theirs. From then on the rule against stating an unnamed feeling cannot catch it. Cause found in
  run 3; not fixed.
- **"Claude's test messages are a fair test."** One said "no i think thats enough for now", which MANI reasonably
  read as a wish to stop. Another answered a question MANI had not asked. Write the person's brief before the run and
  read each reply before answering it.
- **"The judge can run at low effort."** Claude set it on a general approval; muhammad set it back to medium.

**Ruled out**

- **An overseer or observer** that rewrites or reviews every reply: the journal records an always-on second call
  that timed out on most turns. The narrow judge, which decides three things before the writing, was chosen instead.
- **Evals as they were**, with a paid judge model and fixed scripts: still ruled out. What replaced them is the
  automated run, which is the same hand test without the pasting and stays inside the decision.
- **Shortening or merging a prompt rule to fit the size limit:** remove repetition, then raise the limit and say so.
- **Naming the framework again by an offer once it counts as done,** even when they ask for it by name: unchanged
  from before this session, and muhammad has not asked for it.
- **`supabase migration up` on this machine:** it refuses on a history mismatch. Apply a new migration directly.

## 6. Next steps

In the order I would take them.

1. **The invented feeling.** The cause is known: MANI's notes record a feeling it offered as one they named. It
   showed in all three automated runs. Find where the notes are written and told what to keep, show muhammad the
   wording, and test with the same Supportive scenario.
2. **Their new belief said back when they state it.** Missed at stage E in the Directive run and again in run 3,
   where the instruction for gathering a plan won. Second occurrence in one area: look at the design of that
   instruction before adding a line.
3. **Run Reflective and Directive** on the friend scenario with the automated method, since neither has run on the
   last two commits. About $0.40 a conversation: ask muhammad first.
4. **The moves not yet seen live:** Keep chatting on the offer, a frustrated "I'm done", an ask for help in
   understand.
5. **Decide the judge.** It is behind a switch. Either it becomes the way the turn works, with the second writing
   it replaces removed, or it comes out. Also: a judge that times out leaves no row in `admin.llm_calls` and no
   reason in the trace, so it cannot be seen afterwards.
6. **Put the automated-run scripts in the repo**, if muhammad wants the runs kept up. Where they go is his call.
7. **Smaller items, each seen once or twice:** two replies in a row opening "It sounds painful to…" under different
   labels; the two practical approaches overlapping; MANI's notes calling the user "she"; two facts lines from code
   that say the same thing ("No offer can be made yet." and "You cannot offer a set of questions in this reply");
   stage B candidate 7 from the repetition pass, left until B has held in more chats.

**Watch for:**

- **A score is one reader on one conversation.** Run a scenario twice before trusting a change in it.
- **The prompt keeps growing.** Every rule this session added characters. A rule that replaces text is better than
  one that adds.
- **Paid calls.** MANI's own replies cost credit in every run. Ask muhammad before any run, and never use a paid
  model as the judge of quality: Claude in Claude Code does that.
