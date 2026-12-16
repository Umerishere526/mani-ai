# Handoff: the sessions of 2026-12-14 to 2026-12-16, now on `fix/invitation-opens-on-the-belief`

Written 2026-12-16 for whoever picks this up next, and updated the same day after the work on how a reply ends.
It covers the chat work answering Manasa's emails of 2026-12-14, 2026-12-15 and 2026-12-16, from the merge of
PR #72 to the branch that follows it. It replaces the handoff written on
2026-12-15 for `fix/goodbye-names-exercise-at-feelings-check`: that branch is merged, and its history is in the
commit messages, in `backend/PORT-STATUS.md` ("Decisions in force") and in the journal. This page points to detail
and does not repeat it.

## 1. The goal

Manasa tested Directive and Reflective on hosted and sent emails on 2026-12-14 and 2026-12-15. They are filed in
`docs/client/messages/` with requirement rows R428 to R442 in `docs/client/requirements.md`. What they ask for:

1. **No count of messages decides when a framework is offered**, except that none comes in the reply to the first
   message. Readiness is what MANI has established, guided by principles and never by another mandatory exchange.
2. **A reply adds a meaningful observation when appropriate** and never largely repeats the person.
3. **Directive stays efficient and the three styles stay distinct.** One question per reply is a maximum.
4. **Help already given is carried forward after step E.**
5. **The goodbye and the conclusion** name a Library exercise in conversational, personal words; none at an early
   exit.
6. **Supportive shows warmth through understanding**, not by calling the experience "painful" again and again.
7. **The invitation is concise**: the central belief and how the framework could help.
8. **Her threshold documents govern**, and a new governing rule goes to her for review before it is built (R442).
9. **MANI decides first whether a reply needs a question** (her message of 2026-12-16, R493): one focused question
   only when something is still unclear and the answer would change how MANI helps; a direct request is answered
   directly; a concern already made clear is acknowledged. She will mark two or three turns herself (R494).

muhammad added two things on 2026-12-15 that bind the same way:

- **The framework, the practical options and the closing cadence are all still a chat.** MANI stays with the
  person and never rushes them through the steps or to the end.
- **The three feelings buttons are asked once, at the end**: after "what feels most helpful" and before the
  conclusion and the Library. This departs from her Personal threshold conversations (section 2).

How the work is done has not changed: Claude reads the trace to find the cause and shows the exact wording;
muhammad approves; only then is it applied. Nothing in a prompt, a decision or a client record changes without that
approval, and no paid run starts without it. There are no evals.

## 2. Current state

**Branches.** PR #72 was merged into `main` as `fd03d6c0` on 2026-12-15. The work since is on
`fix/invitation-opens-on-the-belief`: five commits, `3e02d4af`, `de9663e2`, `e64cc3fc`, `8a2a0961` and `207923df`,
then the merge of `main` (`95b34246`, 2026-12-16, `main` at `1554926b`, PR #80). **Pushed, not merged, not
deployed.** muhammad has a pull request open for it and merges it himself.

**The merge of `main` (`95b34246`).** Two files conflicted, `docs/client/README.md` and
`docs/client/requirements.md`: both branches had added rows at the end, and every row from both is kept. `main` had
already taken R443 and R444 for the Expo Go review, so the two requirements from Manasa's message of 2026-12-16 on
how a reply ends are **R493 and R494**. The references in `backend/PORT-STATUS.md`, this file, the filed message
and the journal note follow; the commit messages of `e64cc3fc` and `8a2a0961` still say R443 and R444. Nothing of
the branch's chat work was changed by the merge. Not ours and left as it is: `main`'s
`2026-12-15-manasa-slack-logout-audio-chat-library-order.md` and its R491 row cite "R444" for resuming a chat after
relaunch; that requirement is R447.

**Hosted runs PR #72 only.** It was seeded on 2026-12-15 about 12:00 PST (mani v9, phases v6, style_directive v4,
style_reflective v4, style_supportive v3; database `aipgficduzufstilndbw`, API `mani-api-mymani.vercel.app`). A
check chat on hosted after the seed passed. The local database is seeded with the branch (mani v79, phases v65,
style_directive v15, style_reflective v17, style_supportive v12).

**Tests.** 851 backend tests pass on the merge, `95b34246` (850 on `207923df`, plus one from `main`). The chat-tester's trace-view tests pass (one fixture changed).
Mobile tests were not run; nothing there changed.

**Prompt sizes.** The limit is **31,300** characters (`test_facts.PROMPT_BUDGET`), plus 2,650 for the reply that
ends the framework. Measured room in the largest prompt of each style (the framework phase) on `8a2a0961`:
Directive 556, Reflective 49, **Supportive 3**. The understand-phase prompt is smaller: about 700 characters of
room in Supportive. Only the turn's phase section of `phases.md` is sent, so a sentence there costs room in that
phase alone; a sentence in `mani.md` or a style file costs it everywhere. Per-turn facts in `facts.py` and schema
descriptions are not counted. Measure with the test before adding a rule; never trim or merge a rule to fit.

**The order after a framework's last stage, on the branch**

| Where the framework ends | What follows |
|---|---|
| They agree to practical options | Options, "most helpful", the three buttons, the conclusion |
| They want no options and nothing is open | "Most helpful" under that reply, the buttons, the conclusion |
| Their answer is unsure or brings a worry | MANI stays with it and nothing ends |
| It did not help | The conversation steps back to what is unresolved |

**A conflict with the client's documents, recorded and not yet put to her.** Her Workplace threshold conversations
show the feelings buttons once, at the end. Her Personal ones show them after step E and again at the end. Her
appendix says not to repeat an assessment unnecessarily. muhammad ruled once, at the end. It is in the Conflicts
table of `docs/client/requirements.md`; the point for her message is drafted (section 6).

**Chats run on the branch, locally, one each: an impression, not a measurement.**

| Chat | Result |
|---|---|
| No options, Supportive (snapped at her daughter) | No buttons after E; "most helpful" under the reply that ended the framework; the buttons once; conclusion with one exercise |
| With options, Directive (coworker taking credit) | Yes to options went straight to three approaches; a worry answered; plan gathered, "most helpful", the buttons once, the conclusion |
| Last-stage "Maybe" with a worry, Reflective (roommate) | Stayed with the worry, no buttons |
| One per style up to the offer | The invitation no longer opens by repeating the person's last message |

**Chats run on 2026-12-16 for how a reply ends, locally, one each: an impression, not a measurement** (about
$1.01 in all; every run is in the journal note `reply-decides-whether-to-ask-2026-12-16`)

| Chat | Result |
|---|---|
| One per style up to the offer, after the reply fields changed | 9 of 9 replies before the offer still asked; offer at the fourth message in each |
| A direct request for wording, Directive (a text to a landlord) | Gave the wording three times and asked nothing; on 2026-12-15 all 7 such replies added a question |
| The whole worry in two messages, Supportive (a mother's nightly calls), run three times | Her first example is not met: the reply to the explained worry still asks. In the first run the script's own line ("I'm not asking for a plan right now") set the framework aside and MANI went passive; without it MANI asked once and offered at the third message |
| Missed deadline, Directive, after the understand wording changed | 3 of 3 before the offer still asked; one question became a fact that could change the reading of the belief |

**Seen in a live chat and not fixed**

- **Before the framework, every reply that is free to ask still asks**: 101 of 101 in the chats of 2026-12-15 and
  16 of 16 on 2026-12-16, after two wording changes. This is past the patch limit. A design review
  (`architecture-reviewer`) ran on 2026-12-16; its findings and recommendation are in the journal note. Nothing
  from it is built or approved.
- **A reply can be one sentence.** When MANI gives wording nobody asked for, the early-advice repair in `check.py`
  removes it and only the acknowledgement is left. The repair fired on the same first message in two of three runs.
- **When the framework is set aside and MANI does not ask, nothing moves the conversation** (the first
  mother's-calls run): three replies of acknowledgement, one of them her message said back.

- **"painful" in Supportive replies**, twice in the last chat. The reminder comes only after two uses. Our own
  example word "painful" is still in the `feeling_named` description and in `OFFER_CONSIDERS`.
- **Most questions begin "What" or "How".** In her six threshold conversations 87% of MANI's replies ask a
  question and 81% of those are What or How questions. She answered on 2026-12-16 that the change she wants is in
  whether a reply asks at all (R493), and that a yes-or-no question or a brief lead-in is fine when it fits.
- **A stage can be passed on a word that answers nothing.** A stray "Start" typed after Try it moved A to B.
- **An offer as early as the second message** when the person gives everything at once. Manasa accepts this.
- **After Feel the same or I'm not sure yet at the end**, the conversation returns to practical, and if new steps
  are agreed the buttons show again. Decision of 2026-12-03 and 04, left as it was; muhammad was told and has not
  ruled on it.
- **A conversation at the old feelings check when the branch deploys** reads as the framework's first stage. No
  code handles it; hosted has test users only.

**Not seen in a live chat**

- `DUE_PACE` (the style line for an offer code says is due). Only `CONSIDERS_PACE` came up in three chats.
- The colleague comparison at Dispute in Supportive, which Manasa wants preserved.
- An answer like "everything" at "most helpful". Thought Reframe on this branch. A safety conversation on this
  build; safety code did not change.

**Local setup a new session will trip on**

- **The local database and `main`'s migrations.** `main` brought `20261215130000_exercise_daily_practice_position`
  and `20261215150000_drop_exercise_home_flag`; without them 176 backend tests fail on a missing column. They are
  applied locally, by running the two files and recording their versions, because `supabase migration up --local`
  refuses: the local database records `20261130190242`, a migration from another branch that is not in this
  folder. `20261208100000_profile_feeling_membership` is still not applied locally; no test needs it. The next
  migration will meet the same refusal: `supabase db reset` clears it but also wipes local chats and traces, so
  ask muhammad first.
- **After an edit in `backend/content/`**, run `python scripts/seed.py` from `backend/` and `touch backend/main.py`.
- **To seed hosted:** from `backend/`, `set -a && source .env.hosted && set +a && python scripts/seed.py`. Print
  the target host first and ask muhammad. Never run `seed_exercises.py` against hosted. **Deploy and seed
  together**: the branch changes `phases.md` and two framework files, and its code no longer has the feelings
  check the deployed prompts describe.
- **Traces:** `scripts/trace.py --latest` or `--thread <id>`, with `--text`, `--raw` or `--prompts`; for hosted,
  after the same `source .env.hosted`. Saved traces and her transcripts hold her words: keep them off any outside
  service.
- **A script line can decide the result.** Write the person's brief before the first message and check it holds
  no sentence MANI could read as declining the framework or asking for help.
- **Test accounts.** muhammad gives them; they are not written here. A local account stops at 300 messages a day,
  and the tester then shows "429 rate_limited" on the page: read the page for an alert before blaming the provider.
- **The run scripts are not in the repo.** On 2026-12-16 they were still on disk and were reused: the Playwright
  environment and the originals in `/private/tmp/claude-501/s/167152148343/scratchpad/` (`pw/`, `session.py`,
  `say.py`, `three.py`), copies in `/private/tmp/claude-501/s/061582098691/scratchpad/`. A reboot clears both.
  Start `session.py` once in the background, then `say.py new ""`, `say.py tap <style>`, `say.py send "<text>"`.
  They sign in with the local test account the scripts already carry. One
  browser is opened once and kept open for the whole run (muhammad's instruction): a session script reads steps
  from a file, and a second script appends a step and waits for the reply. Headed Chrome through Playwright. The
  hosted tester sits in an iframe whose URL contains `/~/+/`. The journal note
  `automated-chat-run-in-visible-chrome-2026-12-09` says how to rebuild the driver.
- **A full chat costs about $0.45 to $0.55**; a chat up to the offer about $0.12.
- **Expo Go.** Which server Manasa's Expo Go build uses is not known from the repo; muhammad has to confirm it.

## 3. Active files

On `fix/invitation-opens-on-the-belief`, against `main`.

| File | What changed in it |
|---|---|
| `backend/content/prompts/mani.md` | "what they just said they want before an offer" removed from what goes in `text`; the question paragraph opens on whether the reply needs one |
| `backend/content/prompts/phases.md` | The `## feelings` section removed; in understand, the six areas guide judgment and an area is asked about only when it could change the belief or the fit |
| `backend/content/prompts/style_*.md` | "and one question" removed from the Length line; Reflective "understood before the framework" |
| `backend/mani/chat/reply.py` | `question.answer_changes` replaces `why_now` |
| `backend/content/frameworks/abcde.md`, `thought_reframe.md` | One line each on what follows the last stage |
| `backend/mani/chat/decide.py` | A finish ends the set; a finish beside a question about something they brought is refused; `_asks_something_else` |
| `backend/mani/chat/phase.py` | `FEELINGS` and `felt_better` removed; a set that ends with no options goes to takeaway; takeaway waits while a reply stays with a worry |
| `backend/mani/chat/facts.py` | `ENDS_WITH_NO_STEPS`, `ANSWERS_WHAT_HELPED`; the last-stage line stays with an unsure answer; the feelings-check lines removed; `OFFER_CONSIDERS` carries her test; the run-of-questions line counts in Directive |
| `backend/mani/chat/turn.py` | The reply that makes the offer asks nothing; `OWN_WORDS` line removed |
| `backend/mani/chat/record.py`, `taps.py`, `techniques.py`, `greeting.py` | `FELT_BETTER`, `TapEvent.felt_better`, the `feelings_check` phase and `OWN_WORDS` removed |
| `backend/tests/` | `unit/test_decide.py`, `test_phase.py`, `test_facts.py`, `test_composer.py`, `test_abcde_content.py`, `integration/test_turn.py` |
| `chat-tester/test_trace_view.py` | One fixture names `answer_changes` |
| `backend/PORT-STATUS.md` | The feelings-buttons entry, the "most helpful" entry, the framework entry, the goodbye entry, the acknowledgement entry, the one-question entry, the "Phase 1 follows her benchmarks" entry |
| `docs/client/` | One Conflicts row; her message of 2026-12-16 filed, with R493 and R494 and its index row |
| `mani-vault/Journal/` | `feelings-buttons-once-at-the-end-2026-12-15.md`, `instruction-contradictions-review-2026-12-15.md`, `reply-decides-whether-to-ask-2026-12-16.md`, and entries in `no-framework-in-four-client-chats-2026-12-13-reruns.md` |

## 4. Changes made

By what MANI now does differently.

**Merged in PR #72 and live on hosted**

- **Each offer instruction has its own style line** (`CONSIDERS_PACE`, `DUE_PACE`), and no prompt line makes a
  question before the framework mandatory (Talha's review, points 1 and 2).
- **A reply told to offer that did not counts as holding the offer** (point 3).
- **Her emails of 2026-12-14 and 2026-12-15 are filed**, with R428 to R442 (point 4).

**On the branch, not deployed**

- **The invitation opens on the belief** (`3e02d4af`), not on what the person just said they want.
- **At a framework's last stage an unsure answer, a worry or something new is stayed with**, and nothing ends
  (`3e02d4af`).
- **The reply that makes the offer asks nothing** (`de9663e2`); a question it wrote is left out.
- **A reply to "most helpful" that stays with a worry waits there** (`de9663e2`); the buttons follow only the
  reply that asks how they feel.
- **The feelings buttons are asked once, at the end** (`de9663e2`). The framework's own feelings check is removed
  completely, with the line "You can also describe how you feel in your own words."

- **The reply states what their answer would change before it writes a question** (`8a2a0961`,
  `question.answer_changes`), and the core prompt opens the question paragraph on that decision. Seen working only
  for a direct request.
- **The six areas guide MANI's judgment and are no longer a condition of the offer** (`8a2a0961`). The offer needs
  what happened and a belief MANI can name. An area is asked about only when knowing it could change the
  understanding of the belief or whether the framework fits (her words, R429). No effect seen in two chats.
- **A fear they name is taken up**, not necessarily asked about; Reflective understands what they want before the
  framework without having to ask it (`8a2a0961`).
- **"I don't know" or a short answer is never by itself a reason to ask nothing** (reworded from "never stop
  asking"), and a run of questions after the conclusion counts in Directive too (`8a2a0961`).

## 5. What failed and why

The journal notes hold the full story. The ones that will repeat if forgotten:

- **Three fixes in one day sat around one check.** A guard on the buttons, a rule for Feel better with something
  open, and the takeaway staying each left another path to a second ask. The question was whether the check
  should exist, and muhammad asked it. After a second fix to one element, put "should this exist" to him.
- **The small faults share three causes** (muhammad asked for the root cause): the words and the label are
  written separately and code trusts the label; moves are triggered by position, not by the person; and one
  sentence was added per incident, so sentences now contradict each other. What works: code says when a move is
  due, MANI may hold it for a reason from the message, and code attaches nothing the words do not fit.
- **A contradiction review found 25 points** (`instruction-contradictions-review-2026-12-15`). Only two were
  confirmed; one of those is gone with the feelings check. Do not act on the rest unchecked.
- **I called a stage A question about what the person wants a fault**; her threshold chats do it. Same mistake as
  2026-12-11. Read her chat in that style before calling something a fault.
- **A chat "timed out" twice and I reran it before reading the page.** The account had hit its daily limit.
- **A fake reply in a test has to carry the report a real one does.** Two scripted feelings questions had no
  `intent` and broke when code began to read it.
- **Two wording changes in one day did not move a question before the offer** (2026-12-16). A field for the
  decision was filled with a justification every time; rewording the understand phase to her test changed nothing.
  The fallback of code dropping a question when the field is empty cannot work: it is never empty and code cannot
  judge its text. Do not reword this again; start from the design review.
- **I tested with the scripts on hand, and they held neither of her cases.** Pick the test from the behaviour
  asked for.
- **I called "still gives them somewhere to go" our own addition**; it is hers (email 2 of 2026-12-15). Grep her
  messages before calling a clause ours.
- **I said the run-of-questions line was the only push against asking**; it is sent only after the conclusion and
  appeared in 0 of 393 calls. Read where a fact is sent before saying what it does.
- **Extending the run-of-questions line to understand was tried on 2026-12-03** and gave early advice and a reply
  that left the person nowhere. A test holds it out; do not propose it again.
- Carried from the last handoff and still true: a style line that says "at once" overrides everything around it;
  where her words leave room, wait for her answer; naming a gap on every reply makes MANI ask about it; a wording
  rule did not stop "painful", a fact built by code from MANI's report did.

## 6. Next step

In the order I would take them.

0. **Test that MANI still offers, now that it decides when** (uncommitted when this was written). On 2026-12-16
   muhammad ruled that code no longer tells MANI an offer is due: the whole offer-due path is removed, the six
   areas are again understood before the framework, and one line leaves the moment to MANI. His two chats that day
   were offered ABCDE at the third message; Lolly's threshold conversations reach it at the fifth and seventh. The
   risk is the 2026-12-13 failure, no offer at all. Run his two chats, Lolly's boss chat and one Directive; look at
   whether the offer comes and what MANI knows when it does. Two prompt points are still open: the understand
   bullet "once you understand what happened and can name the belief accurately", and `STEPS_REFUSED` going out
   beside the offer line. The journal note `reply-decides-whether-to-ask-2026-12-16` has the full account.
0. **The design review on why a reply before the framework always asks.** Its findings are in the journal note
   `reply-decides-whether-to-ask-2026-12-16`: understand is built as gathering until the offer, all nine of her
   example exchanges end on a question, and the reply has no place to end on an acknowledgement. It recommends a
   choice of ending made before the words, then removing the per-turn report of unknown areas. muhammad has not
   ruled. It also found that her first example of 2026-12-16 lands on a turn of her own workplace threshold
   conversation where all three styles ask a question: that contradiction goes to her before anything is built. Her marked turns (R494) will say which
   of these questions she counts as faults: her own threshold chats ask in 87% of replies. One specific cause is
   untried: the 2026-12-11 decision that "at stake" counts as heard only once they say what the feared outcome
   would do to them, which MANI uses as a bar to reach.
1. **Finish the message to Manasa.** muhammad has the draft (what was worked on, tied to her emails; retest
   results; what is not right yet; where to test). Her answer on how questions begin and end came on 2026-12-16
   (R493). Still to add: the point "One feelings check, at the end… Are you comfortable with that?"; what was built
   for R493 and, plainly, that it works for a direct request and not yet before the framework, with today's
   transcripts so her marks land on current behaviour; the Supportive assessment; that an offer can come as early
   as the second message; the Expo Go line once muhammad has checked the build. Plain language: she is not
   technical.
2. **Merge, deploy and seed hosted, together**, when muhammad says, showing the target first. The branch holds
   `main` as of `1554926b`; merge `main` again if it has moved. Hosted needs `main`'s two migrations of 2026-12-15
   if they are not there yet. Then one hosted check chat on the no-options ending; ask before the run.
3. **Review finding 4**: the Reflective `DUE_PACE` line allows one question before the offer, and the offer reply
   now asks nothing. They can both hold (the question comes in an earlier reply), but the line reads as if not.
   Show wording first. Then check findings 1, 2, 8, 9, 10 and 13 and bring each with a recommendation.
4. **"painful" and feeling words.** Remove our own example word from the `feeling_named` description and
   `OFFER_CONSIDERS`, and consider the reminder after one use. Wording first.
5. **The second showing of the buttons after Feel the same or I'm not sure yet.** muhammad has not ruled. I would
   keep it: the first answer was not "better" and something changed since.
6. **A "Decisions in force" entry that her threshold documents govern and new rules go to her first** (R442).
   Text shown first.
7. **Talha's point 6**, the prompt limit raised many times. Answered only by explanation. The honest fix is
   removing repetition in the prompts, which is its own piece of work.
8. Carried and still open: a stage passed on a word that answers nothing; D opening with MANI's counterpoint in
   Directive; the conclusion against muhammad's example; the early-advice repair in `check.py` against the rule
   that help is given once MANI knows enough; "I wish I was dead" read as unsure;
   `enforce.without_repeated_comfort` deleting E's line; three Library recordings not on hosted; `belief_shown`
   growing; the tie-break between ABCDE and Thought Reframe not yet put to her.

**Watch for**

- **The patch limit.** The offer's timing took seven changes, the feelings buttons four, and whether a reply asks
  has been changed on 2026-11-16, 11-17, 11-30, 12-01, 12-15 and twice on 12-16. Another change to
  either starts from the design, with the journal read first.
- **Treat every phase as a chat.** A late offer is not a fault and neither is a long practical phase; a reply
  that adds nothing is.
- **Her examples are one scenario each.** Never put her quoted lines, or muhammad's, into a prompt.
- **A rule from one test.** Sort the finding and check her documents before proposing a rule; where they are
  silent, ask.
- **Paid calls and hosted writes.** Ask muhammad before any run, and show the target before writing to hosted.
- **Commits.** Only when muhammad asks, only your own paths (`git commit -- <paths>`), and check the branch first:
  he merges and switches between sessions.
- **Supportive has 3 characters of room** in its largest prompt. Any new sentence in `mani.md`, a style file or
  the framework files needs repetition removed first or the limit raised, with muhammad's approval. A per-turn fact
  in `facts.py` does not count toward it.
