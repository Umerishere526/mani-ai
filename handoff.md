# Handoff: the session of 2026-12-11, merged to main as PR #69

Written 2026-12-12 for whoever picks this up next. It covers one session on branch
`fix/practical-requests-wait-for-practical-phase`, which muhammad merged into `main` at the end of it
(`c0f625d2`). It replaces the handoff that covered 2026-12-09: that history is in the commit messages, in
`backend/PORT-STATUS.md` ("Decisions in force") and in the journal. This page points to detail and does not repeat
it.

## 1. The goal

1. **Bring MANI's conversations to the client's threshold standard** in all three styles
   (`docs/client/attachments/2026-12-01-threshold-standard/`).
2. **Act on the client's messages of 2026-12-11**: Lolly's emails on summaries and memory, her message on E and
   absolute rules, the E amendments, and four short answers pasted by muhammad late in the session.

How the work is done, as muhammad set it: Claude rates a chat reply by reply against the client's documents, reads
the trace to find the cause, and shows the exact wording. muhammad approves. Only then is it applied. Nothing in a
prompt, a decision or a client record changes without that approval, and no paid run starts without it. There are
no evals.

## 2. Current state

**Merged and seeded.** PR #69 is merged (`c0f625d2`). The hosted database (project `aipgficduzufstilndbw`, reached
through `backend/.env.hosted`) was seeded at 22:04 on 2026-12-11 and read back: all six prompts and the ABCDE
framework match `main` exactly, and no other prompt is active there. No migration was needed.

**Not confirmed: that the hosted backend runs the merged code.** Claude cannot see the deploy. In production the
backend re-reads its prompts every 300 seconds (`PROD_PROMPT_CACHE_TTL`), so the prompts are live; the code is live
only if the host deployed after the merge. One Supportive chat on the hosted app settles it: a short warm line on
most replies and "I'm glad you feel better." at the conclusion.

**Tests.** 828 backend tests and 58 chat-tester tests pass. The prompt size limit is 30,050 characters
(`test_facts.PROMPT_BUDGET`), and 32,500 for the reply that ends the framework. Measured: Directive 29,716 /
32,171, Reflective 30,019 / 32,474, Supportive 30,044 / 32,499. **Supportive has 6 characters of room and
Reflective 31.** The next rule in either needs repetition removed first or a higher limit.

**The local checkout is on `main`** at the merge commit, clean apart from this file.

**Scores this session, as Claude rated them.** One conversation each: an impression, not a measurement. Four
markdowns in the early chats were wrong against her threshold chats (section 5), so the early numbers run low.

| Chat | Style | Replies | Score /10 |
|---|---|---|---|
| Business partner hired without telling them | Directive | 16 | 8.4 as rated, about 8.8 corrected |
| Sister not speaking since dad's birthday, line hidden after two replies | Supportive | 17 | 8.0 |
| Same person, line always shown, final wording | Supportive | 18 | not scored reply by reply; see the journal table |
| Passed over for team lead | Directive | 14 | 8.1 |
| Daughter said "I hate you" | Reflective | 19 | 8.4 |

**Seen working in a live chat this session**

- Something heavy said at a stage is met before the stage line (Directive, A to B).
- An accepted belief with the feeling remaining ends E: belief said back, "feelings can take time", permission asked
  for practical options (all three styles).
- "Not sure" at E gets a possibility built from their words and "you don't have to fully believe it yet"
  (Reflective).
- Both practical shapes: approaches with words for another person (Directive, Supportive), one step tried there
  and then for a habit (Reflective).
- Reflective shows no acknowledgement; Supportive shows a warm line on about 11 replies in 18 and the glad line at
  the conclusion; a correction is labelled `corrects_you` and its line shown (Directive, a blunt and a softer one).

**Not seen in a live chat**

- **Any safety conversation, or a return after a restriction, on this build.** Safety code did not change, and a
  unit test holds that the acknowledgement always shows on safety.
- A correction in Reflective or Supportive.
- "Keep chatting" and "Tell me more".
- Main's ready-for-steps condition in the advice check (merged in; the check never fired in any chat).
- Carried from the earlier handoff and not rechecked: stage D's further question when they say nothing challenges
  the belief.

**Local setup a new session will trip on**

- **After an edit in `backend/content/`**, run `python scripts/seed.py` from `backend/` and `touch backend/main.py`.
  Other accounts use the local backend: a reseed reaches their chats too.
- **To seed hosted:** from `backend/`, `set -a && source .env.hosted && set +a && python scripts/seed.py`. Print
  the target host first. Never run `seed_exercises.py` against hosted (it would replace production's audio).
- **The automated-run scripts are not in the repo.** They live in a session's temporary folder and may be gone:
  `drive.py` (new / tap / send through Playwright on Chrome port 9333), `t2.sh` and `short.sh` (send, then print
  the newest row of `admin.turn_traces`), `measure.py` (prompt sizes). The journal note
  `automated-chat-run-in-visible-chrome-2026-12-09` says how to rebuild them.
- **The test Chrome signs out when it is closed.** muhammad signs in himself; Claude never handles the password.
- **The chat-tester drops dollar signs** from a reply with two amounts. Read the trace before judging such a reply
  (journal: `chat-tester-hides-dollar-amounts-2026-12-11`).
- **Local branches** `fix/practical-requests-wait-for-practical-phase` and `backup/practical-requests-2026-12-09`
  can be deleted now that the PR is merged; that is muhammad's call.

## 3. Active files

| File | What changed in it this session |
|---|---|
| `backend/mani/chat/reply.py` | `opening` removed; `acknowledgement` field; `shows_acknowledgement`, `as_sent`; `ALWAYS_ACKNOWLEDGED_STYLE`, `UNACKNOWLEDGED_STYLE`, `CORRECTS_MANI`; `corrects_you` added to the reading of their message |
| `backend/mani/chat/runner.py`, `turn.py` | The acknowledgement joined to the text before the reply check; trace key `acknowledgement` |
| `backend/mani/chat/record.py`, `facts.py` | Opening kinds and the "same kind twice" line removed; the offer line reworded |
| `backend/mani/chat/check.py` | Advice is not too early when they asked outright (ours) or the reply finds them ready for steps (main's) |
| `backend/content/prompts/mani.md` | Cadence: the acknowledgement rule; what must be said back, and the response to something heavy, go in the text |
| `backend/content/prompts/phases.md` | Understand: six things to understand in no order; stage moves meet something heavy; the conclusion's learned line |
| `backend/content/prompts/style_supportive.md` | One line on what Supportive's acknowledgement is for |
| `backend/content/frameworks/abcde.md` | The link at C said once, opening the move to D; E's "as your style does" |
| `backend/tests/` | `test_reply.py`, `test_read_think_write.py`, `test_composer.py`, `test_facts.py`, `test_abcde_content.py`, `test_check.py`, `test_record.py` |
| `backend/PORT-STATUS.md` | The acknowledgement decision, Phase 1, the closing replies, the size line |
| `docs/client/` | Three message records of 2026-12-11; requirements renumbered (below); four open questions for Lolly |
| `mani-vault/Journal/` | `acknowledgement-is-its-own-field-2026-12-11`, `supportive-always-shows-its-warm-line-2026-12-11`, `absolute-rules-from-one-test-2026-12-11`, `chat-tester-hides-dollar-amounts-2026-12-11` |

Read before judging any behaviour: her two full threshold chats (`mani-threshold-workplace-chat.txt`,
`mani-personal-threshold-chat.txt`), all three styles of each, and `appendix-to-threshold.txt`.

## 4. Changes made

By what MANI now does differently, in commit order.

- **An accepted belief ends E even when the feeling stays; four absolute rules became judgment** (`03de5a32`,
  `4e9de3d7`), after Lolly rejected the absolutes of 2026-12-10.
- **Questions are asked plainly; a worry in the practical part is met with what to do** (`21dea891`).
- **The line that shows MANI heard them is its own field, and code decides whether it is shown** (`5b2347dc`).
  Phase 1 stopped asking from an ordered list. The link between belief and consequence is said once.
- **Something heavy is met when a stage moves; the conclusion says what they learned unless the reply before did**
  (`c9ca93e3`, recorded in `08930e94`).
- **Main merged in** (`ceb65407`). Main had its own fix for repeated acknowledgements (`enforce.acknowledged_once`,
  built on the `opening` field). muhammad chose ours; main's is gone. Main's ready-for-steps fix is kept. Both
  sides had used R357 to R384: **main keeps its numbers and ours became R385 to R412.**
- **Supportive always shows its warm line** (`4a259d1a`), because her Supportive chats keep one through to the
  conclusion.
- **A correction shows the acknowledgement in every style** (`9ef10a37`).

Where the line is shown now: Supportive always; Directive in the first two replies; Reflective never; every style
on safety or after a correction.

## 5. What failed and why

The journal notes hold the full story. The ones that will repeat if forgotten:

- **The model puts things that must be seen into the field code hides.** Three times in one day: Supportive's warm
  lines, a response to something heavy, a corrected understanding. Wording in the shared prompt did not stop it.
  What worked was a code rule keyed to a reading of *their* message (safety, a correction). Asking the model to
  label its own line was unreliable before (the old opening kinds).
- **"Your acknowledgement is always shown" made MANI write one on 15 of 17 replies.** "When you write an
  acknowledgement, it is shown" brought it back to 11 of 18.
- **"Never the feeling word your last reply used" is not followed.** It is still in the Supportive file.
- **Scoring from our own rules.** Four markdowns were things her threshold chats do: disputing a harsh
  self-judgment in Phase 1, MANI making the counterpoint at D, asking at A what they want, a Supportive conclusion
  with no learned line. Read her chat in that style before calling something a fault.
- **A flag for "heavy" messages was considered and not built:** nearly every Phase 1 message is heavy, and the
  hidden lines at those moments were mostly say-backs.
- **Judging say-backs by word overlap** stays ruled out (the echo check, removed 2026-12-06).
- **Two prompt-and-code mixes are untested:** old code with new prompts, and new code with old prompts. Deploy,
  then seed at once.

## 6. Next step

In the order I would take them.

1. **Confirm the hosted backend runs the merged code** with one Supportive chat on the hosted app.
2. **Record the four pasted answers** (changed belief: yes; care before a safety question: yes; a correction and
   the conclusion are reworded, never repeated). muhammad has not said who sent them or when; ask, then draft the
   message record and requirement rows for his approval. Two rules could say "reworded, never repeated" outright.
3. **The reply to Lolly is still a draft and was never sent.** It predates the Supportive and correction changes
   and needs both, plus the four open questions in `docs/client/requirements.md`. The draft was written in the
   session and may only survive in its transcript. muhammad also never confirmed that the E amendments message came
   from Manasa.
4. **Watch a safety chat on this build**, since none was run.
5. **A stated goal read as a request for help** (Directive, team-lead chat): "I want to be considered seriously
   next time, or know if I should leave" set `asks_for_help` and `ready_for_steps`, advice came in Phase 1 and the
   framework was never offered. Seen once. Watch before changing anything.
6. **The feeling-word rule:** take it out, or have code tell MANI its last acknowledgement so the rule has
   something to check against. Undecided.
7. **`own_repeat_removed` against the conclusion.** The check removed "Remember, you can care and be afraid at the
   same time." because MANI had said those words when saying her belief back. Seen once.
8. **The question at B runs 32 to 55 words** with several beliefs in it, in every style; hers is under 20 with the
   context in a sentence before it.
9. **muhammad's remark that things meant for all styles get built for one.** He did not say which; ask. "Never
   their facts said back" and "the text does not repeat the line" sit in the Supportive file and belong in the
   shared prompt if Directive shows the same faults.
10. **Unexplained:** in the team-lead chat the trace's phase went from `practical` back to `understand` for three
    replies. The replies were sensible. Not looked into.

**Watch for**

- **A score is one reader on one conversation.** Run a scenario twice before trusting a change in it.
- **Paid calls and hosted writes.** Ask muhammad before any run, and show the target before writing to hosted.
- **The patch limit.** The acknowledgement area took four fixes in one day. A fifth should start from the design.
- **The client's documents are the standard.** A newer client message beats an older one; where two seem to
  disagree (her email on summaries against her Supportive chats), bring it to muhammad with a recommendation.
