# Handoff: the sessions of 2026-12-14 and 2026-12-15, on `fix/goodbye-names-exercise-at-feelings-check`

Written 2026-12-15 for whoever picks this up next. It covers two days of chat work answering Manasa's emails of
2026-12-14 and 2026-12-15. The branch has three commits, `d6fb952f`, `2647cb9c` and `bcbeb105`, **all pushed, not
merged, and nothing from it is deployed**. No pull request is open: muhammad opens and merges his own.
It replaces the handoff that covered 2026-12-12 and 2026-12-13 (PR #71, merged as `bf0c8c59`): that history is in
the commit messages, in `backend/PORT-STATUS.md` ("Decisions in force") and in the journal. This page points to
detail and does not repeat it.

## 1. The goal

PR #71 was merged, deployed and seeded to hosted on 2026-12-14. Manasa then tested Directive and Reflective on
hosted and sent four emails over two days. Together they set what this branch has to reach:

1. **No count of messages decides when a framework is offered**, in any style, except that none comes in the reply
   to the first message. The five-message minimum and the wait after an answer were ours and are removed.
2. **Readiness is what MANI has established, not the number of exchanges.** Before a framework MANI considers what
   the person has tried, how they are responding and what they want, recognizing what was already given. These are
   **principles that guide its judgment, never another mandatory exchange.**
3. **A reply adds a meaningful observation when appropriate**, and never largely repeats what the person said. An
   observation is not required before every invitation.
4. **Directive stays efficient and the three styles stay distinct.** Directive may do both in one reply: an
   observation and the question toward what is unknown.
5. **One purposeful question per reply is a maximum**, in every style, Directive included.
6. **Help already given is carried forward after step E**: wording, a step or a plan is named and adapted, and an
   open worry about it is taken up in the same reply.
7. **The goodbye and the conclusion**: a goodbye at the feelings check names an exercise; none at an early exit;
   the Library line is conversational, personal and tied to what is ahead of the person.
8. **Supportive shows warmth through understanding**, not by calling the experience "painful" in reply after reply.
9. **The invitation is concise**: the central belief and how the framework could help, never a long summary.
10. **Her threshold documents govern**, and a new governing rule goes to her for review before it is built.

How the work is done has not changed: Claude reads the trace to find the cause and shows the exact wording;
muhammad approves; only then is it applied. Nothing in a prompt, a decision or a client record changes without that
approval, and no paid run starts without it. There are no evals.

## 2. Current state

**Committed and pushed.** The working tree is clean apart from this file.

**Hosted runs PR #71, not this branch.** Hosted was seeded on 2026-12-14 with PR #71's prompts (target
`aipgficduzufstilndbw`, API `mani-api-mymani.vercel.app`). Manasa's Streamlit link shows that version, with the
five-message minimum. The local database is seeded with the branch (mani v77, phases v62, style_supportive v11,
style_directive v14).

**Tests.** 855 backend tests pass. Chat-tester and mobile tests were not run; nothing in them changed.

**Prompt sizes.** The limit is **31,300** characters (`test_facts.PROMPT_BUDGET`), plus 2,650 for the reply that
ends the framework. Measured room in the largest prompt of each style: Directive 573, Reflective 71,
**Supportive 20**. The limit rose six times in two days, each for an approved sentence. Measure with the test
before adding a rule; never trim a rule to fit.

**Chats run on the final build (`bcbeb105`), locally, one each: an impression, not a measurement.**

| Chat | Result |
|---|---|
| Manasa's Directive, word for word | Sentence given at her 3rd message with "When your boss has changed priorities before, how have you handled it?"; ABCDE offered at her 4th in two sentences |
| Supportive, a presentation criticised in front of the team | A feeling word in 3 of 17 replies; wording given at the 4th; offer at the 6th on one belief; wording carried forward after E; conclusion with the Library line in its own paragraph, tied to the person's meeting |

**Run on the build before it (`2647cb9c`, where code held the offer), not rerun since:** Manasa's Reflective chat
word for word. Offer at her 7th, ABCDE worked through, wording carried forward after E, conversational goodbye.

**How her Directive chat moved**, since it drove most of the work: offered at her 7th on hosted; her 4th, then her
2nd, on two wordings; her 2nd again once the minimum was gone (a Directive line said to introduce it as soon as the
belief could be named); her 4th with code holding the offer; her 4th with the hold turned into guidance.

**Seen in a live chat and not fixed**

- **Every reply still ends with a question.** Allowing a reply to end without one is built and has had no visible
  effect in seven chats. Her first email asked for varied endings.
- **One question taken from the list** in the Reflective chat ("What would you most want from your manager now?"
  after "I felt stupid"), and a stage A question about what the person wants, not the event (Supportive).
- **Two Reflective replies in a row opened "I'm sorry you felt…"** (before the feeling-word fact was built).
- **The colleague comparison at D**, which Manasa wants preserved, did not come from MANI in the last Supportive
  chat; the person raised it.
- **The conclusion is plainer than muhammad's example ending.** Her six threshold conclusions in the style prompts
  say "I recommend…", so MANI may still copy that.
- **D opens with MANI's own counterpoint in Directive**; the "being agreeable" insight in muhammad's promotion chat
  was not picked up.
- Carried from the last handoff, not rechecked: `belief_shown` grows into a summary; one or two more model calls
  per chat than replies.

**Not seen in a live chat**

- Her two remaining scenarios: little context at the start, and something painful just before the offer.
- A goodbye at the feelings check, and a goodbye before any work (unit tests hold both).
- A reply that ends without a question.
- Thought Reframe on this branch. A safety conversation on this build; safety code did not change.

**Local setup a new session will trip on**

- **After an edit in `backend/content/`**, run `python scripts/seed.py` from `backend/` and `touch backend/main.py`.
- **To seed hosted:** from `backend/`, `set -a && source .env.hosted && set +a && python scripts/seed.py`. Print
  the target host first and ask muhammad. Never run `seed_exercises.py` against hosted. **Deploy and seed
  together**: this branch's prompts name report fields the deployed code does not have.
- **Hosted traces:** `scripts/trace.py --latest` or `--thread <id>`, with `--raw` or `--prompts`, after the same
  `source .env.hosted`. The saved traces and her transcripts hold her words: keep them off any outside service.
- **The local tester asks for a sign-in.** muhammad gives the account; it is not written here.
- **The run scripts are not in the repo.** They were in the session's temporary folder and may be gone. One
  browser is opened once and kept open for the whole chat (muhammad's instruction): a session script reads steps
  from a file, and a second script appends a step and waits for the reply. Headed Chrome through Playwright; use
  the page's own wait, never `time.sleep`, or frames stop updating. The hosted tester sits in an iframe whose URL
  contains `/~/+/`, and shows a blank page in headless Chrome. The journal note
  `automated-chat-run-in-visible-chrome-2026-12-09` says how to rebuild the driver.
- **A full chat costs about $0.50 to $0.60**; her Directive replay about $0.22.
- **Expo Go.** `mobile/.env` points at a local backend. Which server Manasa's Expo Go build uses is not known
  from the repo; muhammad has to confirm it.

## 3. Active files

| File | What changed in it |
|---|---|
| `backend/content/prompts/mani.md` | A reply need not ask; what an observation is; the goodbye's Library line; `resource` in a goodbye |
| `backend/content/prompts/phases.md` | Phase 1 considers what they tried, how they respond and what they want; the concise offer; help carried into the practical phase; the conclusion's Library clause |
| `backend/content/prompts/style_directive.md` | "Always ends with one question" removed |
| `backend/content/prompts/style_supportive.md` | Warmth is in what MANI understood, not in a word for the feeling |
| `backend/mani/chat/reply.py` | `Understood` and `signals.understood`; `feeling_named`; wider `heavy`, `disagrees`, `asks_for`, `latest` |
| `backend/mani/chat/decide.py` | `OFFER_FROM_MESSAGE = 2`; `unknown_areas`, `offer_considers`; the goodbye at the feelings check concludes |
| `backend/mani/chat/facts.py` | `OFFER_CONSIDERS`, `AREA_NAMES`, `CONSIDERS_PACE`, `DUE_PACE`; the feeling-word line; `LEAVING`; the last-stage line carries help forward |
| `backend/mani/chat/record.py` | `AREAS_UNKNOWN`, `OFFER_CONSIDERED`; a reply's `feeling` in the ledger |
| `backend/mani/chat/phase.py`, `turn.py`, `check.py` | `worked_through` includes the feelings check; the areas and the feeling word recorded; Directive owes no question |
| `backend/tests/` | `test_facts.py`, `test_decide.py`, `test_reply.py`, `test_check.py`, `test_composer.py`, `integration/test_turn.py`, `integration/test_reply_check.py` |
| `backend/PORT-STATUS.md` | Phase 1, the question entry (2026-11-30), the goodbye, the conclusion, the acknowledgement, help after the last stage, the size line |
| `mani-vault/Journal/no-framework-in-four-client-chats-2026-12-13-reruns.md` | Every change, run, cause and lesson of both days |

`docs/client/` did **not** change: none of her emails of 2026-12-14 and 2026-12-15 is recorded there yet
(section 6).

## 4. Changes made

By what MANI now does differently.

- **No count decides the offer** (`d6fb952f`). None in the reply to the first message; past that MANI decides.
- **A goodbye at the framework's feelings check names an exercise**, and thanks, agreement or a stated plan is
  never read as wanting to leave (`d6fb952f`). **A goodbye before any work names none** (Manasa).
- **Help already given is carried forward after the last stage** (`d6fb952f`).
- **One question per reply is a maximum** (`d6fb952f`). The repair that wrote a question into a Directive reply is
  gone; it stays for a reply that steps back after frustration.
- **A self-judgment said as a doubt is heavy; a worry about a step MANI proposed is a disagreement; wondering
  aloud asks MANI for nothing** (`d6fb952f`).
- **MANI reports what it knows of five areas beside the belief** (`2647cb9c`): what happened, what they tried,
  what is at stake, how it affects them, what they want. That commit had code refuse an offer while one was empty.
- **The refusal is removed and the areas are guidance** (`bcbeb105`). The next reply is told what is unknown, to
  consider; after four replies that asked, it is told to introduce the framework. Code never picks the question.
- **The offer names the central belief in one sentence and how the framework would help** (`bcbeb105`).
- **A feeling word used in two recent acknowledgements is told back**, and the next reply shows what it understood
  instead (`bcbeb105`).
- **The Library line is personal**: its own paragraph in the conclusion, offered as support for what is ahead,
  with what it could help them do there (`bcbeb105`).

## 5. What failed and why

The journal note holds the full story. The ones that will repeat if forgotten:

- **The offer-timing wording missed three times on one chat.** The last miss came from a line of ours telling
  Directive to introduce the framework as soon as it could name the belief. A style line that says "at once"
  overrides everything around it.
- **The hold was built on the stricter reading of her email, before she had answered our question.** A few hours
  later she wrote "principles that guide MANI's judgment", and it was loosened the same night. Where her words
  leave room, wait for her answer.
- **muhammad's ruling changed twice in a day**: the model decides; then code holds the offer; then guidance. The
  one in force is the last: MANI reports, is told what is unknown, and decides. Do not propose a refusal again
  without new evidence.
- **Asking from the list failed on 2026-12-11 and its trace showed again here.** Telling MANI which areas are
  unknown is close to that. Watch each retest for questions that do not start from the person's message.
- **Naming a gap on every reply made MANI ask about it.** `still_missing` pulled "what they tried" past what she
  had just said; it is removed.
- **A wording rule did not stop "painful".** "Never the feeling word your last reply used" was in the prompt and
  not followed. The fix that worked is a fact built by code from MANI's own report.
- **A replay drifts once the offer moves.** Her later messages were written for a chat where the offer came at
  another turn, so they stop answering MANI's question. Judge a replay only up to where it still fits.
- **A feeling "missed" was written and hidden.** In Directive, code hid two acknowledgements MANI had written.
  Read the hidden acknowledgement in the trace before agreeing a feeling was missed.
- **Supportive and Reflective were compared with Directive on different scenarios**, and the email to her said
  "the same build offered in the fifth reply" loosely enough that she read it as the same scenario.
- **The early-exit Library line was built before she was asked**, and removed when she said to hold off.

## 6. Next step

In the order I would take them.

1. **Run her two remaining scenarios locally**: little context at the start, and something painful just before
   the offer would be made. Report the turn and wording of each offer. About $1; ask first.
2. **Rerun her Reflective chat on the final build**, since it was last run with the hold. About $0.50.
3. **Reply to her email of 2026-12-15 (the fourth).** Not drafted. It should give the offer turn and wording in
   each style, the three refinements with examples, and the two scenario results, in plain language.
4. **Deploy and seed hosted, together**, when muhammad says, showing the target first. Then confirm to her that
   Streamlit and Expo Go both use the updated server, once muhammad has checked the Expo Go build.
5. **Record her four emails** in `docs/client/messages/` with their requirement rows in
   `docs/client/requirements.md` (R162 among them), and add a "Decisions in force" entry that her threshold
   documents govern and new rules go to her first. These are muhammad's records: show the text first.
6. **Replies that all end on a question.** Seven chats, no change. Take it as its own item, starting from why the
   allowance has no effect, not from another sentence.
7. Smaller, each seen once or twice: the stage A question about what they want; D opening with MANI's counterpoint
   in Directive; the conclusion against muhammad's example; bold on the exercise title, once it is known how the
   mobile app shows it.
8. Carried and still open: the early-advice repair in `check.py` against the rule that help is given once MANI
   knows enough; "what they now have" against "never recap"; "I wish I was dead" read as unsure;
   `enforce.without_repeated_comfort` deleting E's line; hosted threads possibly left mid-Thought Reframe; three
   Library recordings not on hosted; `belief_shown` growing; the tie-break between ABCDE and Thought Reframe not
   yet put to her.

**Watch for**

- **The patch limit.** When the offer comes has now taken seven changes. Another starts from the design, with the
  journal read first.
- **A late offer is not a fault, and neither is an early one when everything is known.** Manasa accepts an offer in
  the second reply when the person has already given it all. Judge what MANI had established, never the turn.
- **Her examples are one scenario each.** Do not put her quoted lines, or muhammad's, into a prompt: a quoted
  question was copied word for word on 2026-12-11.
- **A score is one reader on one conversation.** Run a scenario twice before trusting a change in it.
- **Paid calls and hosted writes.** Ask muhammad before any run, and show the target before writing to hosted.
- **Supportive has 20 characters of room.** Almost any new sentence in `mani.md` needs the limit raised, with
  muhammad's approval.
