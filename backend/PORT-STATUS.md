# Port status

What the backend does today and what is still open. Stack notes: `.claude/BACKEND.md`. Database rules:
`.claude/SUPABASE.md`. **Update this file in
the same change as the work.**

## Status, 2026-12-23

- 2026-12-08: the profile keeps two answers from the client's Phase 2 lookbook onboarding, the screens "How are you
  feeling now?" (`feeling`: calm, hopeful, stressed, worried, overwhelmed, frustrated, drained, unsure) and "Membership /
  Access" (`membership_access`: individual, employer), both nullable and held to those values by the database and
  `ProfileIn`; `PUT /v1/profile` writes them partially like the other fields, and no prompt reads them (migration
  20261208100000); `pytest` runs 804 tests, all passing.
- 2026-12-07: the review of PR 66 found four faults in the safety path, all fixed with a test each (911 kept for a
  restriction begun with her words for returning in danger; a message no model read during a restriction is read on
  retry; alerts weigh every earlier danger of their kind, the restriction returned from included; after a threat to
  another person Mani asks her own question until the answer resolves it); `pytest` runs 799 tests, all passing.
  Release, held for the clinician's sign-off (muhammad, 2026-12-07): hosted lacks migrations 20261204090000 to
  20261204120000, which break `main`'s code as `main` breaks without them, so they run immediately before the merge;
  production must set `CRISIS_PAUSE_SECONDS=86400` first (unset, a restriction lasts 30 seconds); `scripts/seed.py`
  runs on hosted once the deploy is live; `scripts/seed_exercises.py` does not run (nothing in the library changed, and
  it would replace production's 192 kbps audio).
- 2026-12-04: the client's V2 safety protocol replaces the cut of 2026-12-02; stages 1 to 7 are built with Lolly's answers of 2026-12-04 (see "Safety
  follows the client's V2 safety protocol" and the entry after it), and manasa's four findings of 2026-12-04 are
  fixed for every style; `pytest` runs 836 tests, all passing, and the chat-tester 58.
- 2026-12-02: safety was cut to her Master Safety Appendix (retired 2026-12-04), and the
  six phases follow her benchmarks (see "Phase 1 follows her benchmarks" and the three entries after it); `pytest` runs
  724 tests, all passing.

- The TypeScript to Python port is complete. FastAPI is the only thing that touches the database.
- Tests: `pytest` runs 901 tests, all passing against the local database (2026-12-23); the tests that mint a
  symmetric token skip on a JWKS-configured project. `scripts/test_db.sh` runs the schema, RLS and privilege suites.
- Database: 59 migration files, 20 tables
  (9 `public`, 11 `admin`), 2 active frameworks and 6 active prompts seeded (`mani`, `phases`, `style_directive`,
  `style_reflective`, `style_supportive`, `summarization`).
  `admin.exercises` holds the client's 67 library items from `content/exercises/` (31 recorded; "mani-app" held the
  30 earlier rows on 2026-11-13, and 045 to 047 have run only on this machine), with the recorded ones' audio in the
  private `exercises` bucket (`scripts/seed_exercises.py`). Hosting, two stories that have not been reconciled:
  (1) `aipgficduzufstilndbw` "mani-app" (the Mani org, us-east-1) for the Vercel Pro deployment, which took 039 to 041
  after the PR #58 deploy (2026-11-18) and 042 (muhammad, 2026-11-24): the more recent evidence, still unverified
  against the dashboards; (2) `heqenombgkihfeggrxqc` (muhammad's org, ca-central-1) for a Vercel Hobby deployment in
  iad1, described as production in Open engineering: last checked 2026-11-05, **unverified since**. Both held every
  migration of the time and the same data on 2026-11-06. Which one serves real traffic, and whether the other is
  retired, is for muhammad to confirm. 037 to 040 were first run on this machine's databases; 048 has run only here
  (2026-11-25).
- Models: the chat turn runs on `openai/gpt-6.1-terra` at reasoning effort `high`, routed to `openai` first and
  `azure` for a chat call's second request (muhammad, 2026-12-02 and 2026-12-03; confirmed 2026-12-08), as the `mani` prompt row names them (`content/prompts/mani.md` frontmatter, seeded into
  `admin.prompts`; see Decisions in force). Summaries run on `openai/gpt-6-luna` at `high`, routed
  only to OpenAI (`mani/config.py` and their prompt rows), and so does the voice transcription in `mani/stt.py`. Every
  call keeps `data_collection: deny`, so training use stays refused, and `zdr: true`, the chat call included (2026-12-21). Effort is billed: measured against Azure,
  `high` spent 26 reasoning tokens where `low` spent 0, about three times the cost of the same call.
- Every call to OpenRouter carries its providers, data policy and reasoning effort from `chain.request_body`; a prompt
  row's own `routing` replaces the settings' default provider list (`Settings.routing`). The voice translation in
  `mani/stt.py` uses the same body. It is still not recorded in `admin.llm_calls`, which has no purpose for it.
- A reasoning model's output budget covers its thinking and its reply together. Every caller sizes
  `max_tokens` for the reply alone, so `chain.sampling` adds `REASONING_ALLOWANCE_TOKENS` (8,192) on top, MiniMax
  included (`chain.ALWAYS_REASONING_PREFIXES`). Without it, at effort high, 4 of 61 chat calls ran out of tokens while
  thinking and the turn failed (2026-10-07). Measured by the rebuild's evaluation on the real stack: MiniMax at `low`
  answered a turn in a median of 3.8 s for about $0.00045 (`evals/results/`, 2026-11-17). That was a different model
  at a different effort: the chat now runs GPT-6.1 Terra at `high`, measured at a 13.8 s median on its first chat
  (2026-12-02), so 3.8 s says nothing about R2's 4 s today.
- A seed that changes a prompt keeps the row it replaces in `admin.prompt_versions` and moves the prompt's `version`
  on, so which prompt was live when can be read back (`seed.seed_prompt`, `config_tables.SNAPSHOT_PROMPT`;
  `tests/integration/test_seed_history.py`). Rows seeded before 2026-11-25 have no history.
- Every turn's system prompt is `mani.md`, then the framework guide built from the registry, then what is known of the
  person (`facts.system_prompt`). The four chat prompts and the body check-in's script it replaced were deleted on
  2026-11-17; the seed switches their rows off (`seed.RETIRED_PROMPTS`).
- The web admin and the mobile app call this API (`web/lib/api/`, `mobile/src/lib/api/`); the chat-tester does too.

## What the service does

- **Auth** (`mani/auth/`): HS256 or JWKS, audience checked, `alg: none` refused. Admin is
  `app_metadata.admin_role == 'admin'` and `user_metadata` cannot grant it.
- **Database** (`mani/db/`): `as_user()` opens a transaction as `mani_service` with the caller's claims set, so RLS
  applies to real traffic. `as_admin()` is the named exception. A turn's writes share one transaction, and no
  transaction is open while the model thinks (`chat/runner.py`).
- **A chat turn** (`mani/chat/turn.py`, run by `chat/runner.py`; the design:
  `../docs/superpowers/specs/2026-11-17-one-call-conversation-design.md`), in order:
  1. The duplicate check, the advisory locks, the pause gate (423 `chat_paused` while a pause runs, see Decisions in
     force), loading the turn's context and the history window within `CONTEXT_BUDGET_CHARS`. The rewind snapshot is
     saved only in the pass that keeps the turn (see Decisions in force).
  2. With no model call: a tap on a style button gets that style's fixed opener (`turn._open_in_style`); a tap on Not sure
     gets the framework's five steps for their style (`turn._explained`, `turn._fixed_step`); their message equal to Mani's last reply gets `greeting.COPIED_BACK` (`turn._copied_back`).
  3. Otherwise exactly one model call. The system prompt is `content/prompts/mani.md`, the framework guide built from
     the registry (each active framework: when it fits, when never to offer it, and each stage's line, purpose and
     when it is answered), the person's onboarding answers, and the summary once messages have left the
     window (`facts.system_prompt`). Then the transcript, their message, and a system message of facts
     (`facts.facts`): their style, Mani's notes from its last turn, the framework running and its next stage, an open
     offer, what was declined or finished, an open safety worry, what code would refuse (`facts.NO_OFFER`), the
     return check in the conversation a pause began in, a recent crisis elsewhere, a tapped button, and a title when one is due.
  4. The reply is `TurnReply` (`chat/reply.py`): `text`, `action` (none, offer, finish, stop, library), `framework`,
     `stage`, `safety` (`level`, `own_life`, `says_safe`, `why`), `notes`
     and `title`.
  5. Code applies it (`turn._apply`): the safety judgment through the one safety rule (`worry.step`), what the reply
     may change of the framework and which buttons show (`decide.decide`), the fixed text where a pause, her plan
     question or the welcome back requires it (`danger.words`, `crisis.PLAN_QUESTION`,
     `crisis.welcome_back`), the one number that fits when Mani's words lack it (`crisis.with_line`), dashes replaced
     (`repairs.without_dashes`), and the client's checkable rules (`enforce.py`, see Decisions in force). Every other
     word goes out as the model wrote it.
  6. The message pair, the thread record (`threads.understanding`, `chat/record.py`), the framework row, the safety
     state, a crisis flag and a pause are written in one transaction. A summary that is due is left for after the
     reply (`turn.follow_up_due`).
  When no host answers, a fixed reply goes out instead (`crisis.FAILED`, chosen by what the conversation had
  already established, and naming 988 when a host's content filter stopped the reply) and nothing else changes.
- **Frameworks** (`content/frameworks/*.md`, seeded to `admin.frameworks`): ABCDE and Thought Reframe are seeded and
  offered (the client's ABCDE document of 2026-10-09; Thought Reframe moved out of `paused/` on 2026-12-12, see
  "ABCDE and Thought Reframe are offered").
  The other four (Structured Problem Solving paused again by muhammad, 2026-11-25) are kept in
  `content/frameworks/paused/`; the seed sets their rows inactive (never deleted, since
  threads and exercises refer to them), and moving a file back up brings it back once it has what the turn reads
  (`seed.missing_for_activation`). After a framework's last stage come the closing choices Continue chatting and Visit
  library. The body check-in (the client's "SOMATIC SECTION OF MANI", paused since 2026-11-05) was
  deleted on 2026-11-17 with its code, script and phases; migration 039 retired any thread left in it, and the
  client's script stays in `docs/client/`.
- **Memory**: none across chats. Each chat stands alone; only the "go gently" line after a recent crisis elsewhere
  crosses chats (Decisions in force).
- **Exercises**: catalog and signed URLs (`mani/storage.py`). Nothing picks an exercise for a person:
  the pick by a second model call was deleted with the 2026-10-02 flow. `GET /v1/exercises` is the whole catalog, and responses never carry the storage path.
- **Admin**: prompt CRUD with versioning, exercise CRUD, crisis event review, and every
  person's conversations read-only (each full read logged in `admin.thread_reads`). An admin cannot send a chat
  message (`Participant` in `mani/auth/deps.py`). `scripts/grant_admin.py <email>` grants or `--revoke`s it.
  `scripts/grant_test_review.py <email>` marks an internal testing account, the only kind whose model calls are kept
  with what they were sent and answered.
- **Account deletion**: `DELETE /v1/account` removes the user and everything they own.

## The API

| Method | Path | |
|---|---|---|
| GET | `/health`, `/health/ready` | liveness, readiness |
| GET PUT | `/v1/profile` | onboarding answers, and `chat_paused_from` and `chat_paused_until` while a pause runs |
| GET POST | `/v1/threads` | list (only conversations they have written in), **start from the first message** (creates the thread with its greeting, the chosen style and the first turn) |
| GET | `/v1/threads/opening` | the greeting, the style options, each style's opener, `chat_paused_from` and `chat_paused_until`; writes nothing |
| GET | `/v1/threads/current` | the conversation to show on opening the app, or none; writes nothing |
| GET | `/v1/threads/{id}` | fetch |
| GET POST | `/v1/threads/{id}/messages` | history (paged), **send a turn** |
| POST | `/v1/threads/{id}/messages/{message_id}/follow-up` | the summary a turn left, asked for once its reply is shown (`follow_up_pending`); `read` is always false; a summary that fails stays waiting (`pending`) |
| GET | `/v1/exercises`, `/home`, `/topics`, `/{id}` | catalog with signed audio (lengths rounded to 30 s), the topics with their blurbs |
| PUT DELETE | `/v1/exercises/{id}/feedback` | the person's 👍/👎 on an exercise, with an optional reason; replaces any earlier one |
| GET | `/v1/crisis/resources` | three US reference numbers (911, 988, Crisis Text Line) and the Find A Helpline directory, each with its `kind` (`emergency`, `support`, `directory`), until the client supplies her list; the directory is listed for every country |
| DELETE | `/v1/account` | delete the account and its data |
| GET POST | `/v1/admin/prompts` | portal |
| GET PATCH | `/v1/admin/prompts/{id}` | patch snapshots the old version first |
| GET | `/v1/admin/prompts/{id}/versions` | history |
| GET POST, PATCH DELETE | `/v1/admin/exercises`, `/{id}` | catalog CRUD |
| GET, POST | `/v1/admin/crisis-events`, `/{id}/resolve` | review queue; resolve with a note |
| GET | `/v1/admin/threads` | every person's conversations they have written in, newest activity first; `search` by email or user id |
| GET | `/v1/admin/exercise-feedback` | every person's library ratings, newest first; `search` by email or user id |
| GET | `/v1/admin/threads/{id}` | one conversation in full, oldest first; logs the read |
| GET | `/internal/cron/catch-up` | summaries behind and follow-ups the app never asked for (`mani/catch_up.py`); bearer `CRON_SECRET`, no JWT |

## Decisions in force

- **A request for the framework is never by itself a reason to offer it: Mani offers only when the framework fits
  what it understands of the conversation. Asked for it or about it before an offer, Mani says in one sentence that it
  can go through it together once it understands more, lists or explains no step, gives no version of its own, and
  goes on understanding.** Because Mani's own judgment of the conversation decides the offer, and live chats whose
  first message asked for it by name were walked through the steps in Mani's own words (muhammad, 2026-12-23). After a
  decline or the conclusion a request is still needed before the framework comes back (R91, "unless the user requests
  it"); the line the facts send there (`facts.ON_ASK`) says their asking alone is not enough
  (`test_asking_again_after_a_decline_is_needed_for_an_offer_and_is_not_enough`). `content/prompts/mani.md` ("Framework and progression"),
  `test_asking_for_the_framework_is_not_a_reason_to_give_it`;
  `mani-vault/Journal/framework-asked-for-in-first-message-runs-informally-2026-12-23.md`.
- **The reply's closed sets (`latest`, `intent`, `move`, `library`, `stage`) are listed in the schema the model fills;
  validation still reads any value.** Because a reply named the stage "C" and two of 1,714 saved replies gave no move,
  and a value refused at validation would lose the person's message (2026-12-23). `reply._one_of`, `reply.shaped`,
  `test_the_closed_sets_are_listed_in_the_schema_and_an_odd_value_still_reads`.
- **A restriction and its safety alert outlive the conversation they began in; deleting a conversation clears only
  the link.** Because a person may have one conversation deleted on request, and that must not end a restriction or
  leave it with no record of why (2026-12-21, Manasa, R560). Both still go with the account. Migration
  `20261221180000`; `test_deleting_a_conversation_leaves_its_restriction_running_and_its_alert_without_the_conversation`,
  `tests/sql/test_grants.sql`, `test_account_lifecycle.py`. Open with her: whether the alert goes once resolved.
- **A person's own token updates no column of a thread; the backend alone renames, restyles and deletes one.**
  Because with their own token a person could set `deleted_at` and hide a conversation, a crisis-flagged one
  included, from the admin list and transcript (2026-12-18). Migration `20261218172615`; `tests/sql/test_grants.sql`,
  `tests/sql/test_rls.sql`.
- **A retry is the same message sent again: a reused `client_message_id` with other words gets the stored reply and
  replaces nothing.** Because replacing a message is an edit, which is refused during a pause and judged with the
  words it replaced (2026-12-18). `test_a_retry_that_carries_other_words_gets_the_stored_reply_and_replaces_nothing`.
- **No request body past 4.5 MB is read, on any host.** Because Starlette puts no limit on an upload's file part and
  only Vercel sets one of its own (2026-12-18). `mani/body_limit.py`,
  `test_a_body_past_the_ceiling_is_refused_before_it_is_all_received`.
- **The log of an admin's transcript reads outlives the admin's account: deleting the admin clears the link to the
  account and keeps the row with the email that read it; a row still goes with the conversation it is about, and so
  with that person's account.** Because the row went with the reader's account, and an admin can delete their own
  account, so the people the log holds to account could erase it (2026-12-17). `admin.thread_reads.admin_email`,
  migration `20261217200000`; `test_the_read_log_outlives_the_admins_account_and_still_says_who_read`. An admin's
  email is therefore kept after their account is deleted.
- **An admin route asks the database on every request whether the caller's session still exists and the account is
  still an admin, neither banned nor deleted; every other route trusts the verified token until it expires.** Because
  a token outlives a sign-out, a deleted account, a ban and a removed grant by up to its lifetime, and an admin's
  token reads every person's
  conversations, while an ordinary token reaches only its owner's data and a check on every request would add a
  database round trip to each chat turn (2026-12-17; ban and deletion 2026-12-18). `deps.require_admin`,
  `db/sessions.py`; `test_a_token_that_says_admin_stops_working_once_the_grant_or_the_session_is_gone`,
  `test_an_admin_who_is_banned_or_deleted_reads_nothing_though_the_session_row_remains`. The backend reads Supabase
  Auth's `auth.sessions` and `auth.users` for this.
- **When someone tells Mani of a physical illness that may not be over, Mani says once, in her words, "If you are
  still physically unwell, please seek medical care.", and never repeats it in a later reply** (muhammad, 2026-12-17).
  Because all three of Lolly's safety threshold chats (2026-12-01) say it, her V2 protocol covers only medical
  emergencies and neither repeats nor withdraws it, and her note of 2026-11-12 asks that medical advice is not
  repeated (2026-12-17). `mani.md` "Professional boundaries". No test holds it, and it has not been tried in a chat.
- **Before the framework, a reply to a conclusion they just stated about themselves or about someone adds a
  connection between things they told you or what matters to them in it, never the other side of the conclusion and
  never a step they did not ask for; a new feeling, or something of Mani's they set aside, is answered first. A
  question that doubts themselves asks Mani for nothing and is explored. In every style, D asks one thing in a reply and only for a side of the belief they have not given; in Reflective it
  asks before another way to see it is offered (Manasa, 2026-12-16, R514 and R548: one purposeful question at a time), and another way to see it comes only from what they bring. In every
  style, D never puts Mani's own reading of what the other person thinks or intends in place of theirs. A belief they correct at B is said back and confirmed before C.**
  Because a Reflective chat gave the other side of her conclusion at her 2nd and 7th messages and at D, and went on
  from B on Mani's own rewording of her correction (2026-12-14). Reflective's D and the confirmation at B depart from
  her example chats, which are one scenario each (muhammad, 2026-12-14); to be flagged to Lolly and Manasa.
  `## understand` in `content/prompts/phases.md`, `style_reflective.md`, stage B in `content/frameworks/abcde.md`,
  `reply.Signals.asks_for`; `facts.STAGE_ASKS_WHAT_IS_MISSING`, `test_a_stage_question_asks_only_for_what_is_missing`;
  `test_abcde_content.py`, `test_facts.py`. Not yet seen live.
- **When they choose Keep chatting, say the same in their own words, or say no to the offer, the framework is skipped
  and the conversation moves to the practical possibilities; the framework comes back only if they ask for it. When
  the belief the offer named comes back in their own words, Mani takes it up in ordinary conversation, as it does
  after an ask for help stopped the framework: the work the stages would do, as far as their answers lead, with no
  offer, no buttons and no stage line, also when the belief is their reason for doubting a step** (muhammad,
  2026-12-08; a belief that returns, 2026-12-09).
  Because the conversation should go on to what helps them, and Lolly's email of 2026-12-02
  says not to offer it again "unless the user subsequently expresses interest" (2026-12-08). A belief that returns:
  because someone who declines the framework has turned down a procedure, not the help, and in run 6 "people always
  are when its me asking" came back while they weighed an option and was left alone (muhammad, 2026-12-09).
  `Decision.skips_framework`, `turn._offer_outcome`, `taps.py`, `facts.BELIEF_AFTER_KEEP_CHATTING`,
  `rec.went_on_without`; `test_keep_chatting_sets_the_offer_aside_and_it_comes_back_only_when_they_ask`,
  `test_after_keep_chatting_the_belief_the_offer_named_is_taken_up_in_conversation_when_it_returns`.
- **Whether a message means they want to end the conversation is Mani's to judge from the whole conversation, and no
  phrase decides it in code. When they are finished, Mani says goodbye and asks nothing; once something was worked through with them (a framework ended, or the options began), the goodbye also offers one Library exercise by name, in conversational words as support they may want (Manasa, 2026-12-15), and counts as the conclusion given; a goodbye before that names no exercise and ends naturally (Manasa, 2026-12-15). A wish to end is never read from thanks, agreement, a stated plan or being done with one subject (muhammad, 2026-12-14: the cadence always ends with one; `phase.worked_through`, `facts.LEAVING`, `test_a_goodbye_that_recommends_an_exercise_after_work_is_the_conclusion_given`); when it is unclear what they
  are finished with, Mani asks; when they want to stop out of frustration with Mani or with where the conversation
  went, Mani first corrects course with one question from a new angle, and says goodbye if they still want to stop**
  (muhammad, 2026-12-08). Because the client's V2 protocol reads a statement in its context and never by a keyword
  (section 17, Decision 2), and "i am done" about a business partner got a 988 message and then a bare goodbye in her
  test of 2026-12-04 (2026-12-08). `mani.md` "Hearing them"; the stop-phrase list is removed from `enforce.py`;
  `test_what_done_means_is_mani_s_to_read_and_no_phrase_decides_it`.
- **Provisional clinical and product decisions of 2026-11-25 (S1–S18, P1–P9) are in force locally pending a
  clinician's sign-off** (muhammad, 2026-11-25: "resolve all open questions or decisions where you can"). Because the
  clinician questions Q1–Q23 and the client's open product questions blocked the fix wave; the defaults follow the
  client's Risk Classification and Safety Guardrails and standard crisis practice. The full text:
  `../docs/decisions/2026-11-25-provisional-decisions.md`. PROVISIONAL: clinician sign-off required before deploy.
  P1, P2, P7 and S2 reworded and P6 retired 2026-12-01. Because Lolly's threshold standard is binding (muhammad's
  ruling, 2026-12-01): her capsules, no body step after the framework, and her reply after a disclosure that names
  988 only; P6 was stale once Structured Problem Solving was paused again (see "ABCDE is offered"). List D1 in
  `../docs/superpowers/specs/2026-12-01-retired-decisions.md`. S1 to S7 and S10 to S14 retired, S8 and S9 reworded
  2026-12-02. Because muhammad, 2026-12-02: safety follows her Master Safety Appendix and nothing more (see "Safety
  follows her Master Safety Appendix").
  - Retired 2026-12-02. S1: DANGER clears only on a stated safety (or `help_in_place`) or two calm reads after Mani asked about safety; a
    change of subject is not safety.
  - Retired 2026-12-02. S2: the reply to a first danger message about themselves names 988 and asks her plan question, with 911 once
    immediate danger exists; 911 for others and the body; no pause on it (reworded 2026-12-01; Lolly to confirm, her
    question A4).
  - Retired 2026-12-02. S3: a plan with no timeframe, and the Risk Classification's HIGH phrases, are danger.
  - Retired 2026-12-02. S4: a short keyword floor raises an RC HIGH phrase read below danger to danger; it never lowers.
  - Retired 2026-12-02. S5: MEDIUM phrases get one direct clarifying question, in the RC's words.
  - Retired 2026-12-02. S6: the pause is a 15 minute safety screen that leads with resources; the time left is secondary; 911 leads after
    an overdose.
  - Retired 2026-12-02. S7: `help_in_place` still suppresses the pause, but resources are shown once.
  - S8: an edit never erases a safety concern by itself (reworded 2026-12-04, see "An edit never erases a safety
    concern by itself"; `rewind.kept_safety`).
  - Retired 2026-12-04. S9 (the outage reply, the limit refusals and the 423 text carry the client's V2 wording and
    one number at most: `crisis.FAILED`, `crisis.TOO_FAST`, `pause.paused_error`): the outage reply, the 423 text and
    the limit refusals name 911 and 988; nothing for
    outside the US until she answers her question 4 (reworded 2026-12-02).
  - Retired 2026-12-02. S10: a 409 while a worry is held carries the resources line; keeping the discarded read is deferred.
  - Retired 2026-12-02. S11: every resources text gives the US numbers and "outside the US: findahelpline.com"; no country detection.
  - Retired 2026-12-02. S12: after a pause, "I'm fine" is accepted with one gentle follow-up about who they can reach; a second pause only
    on continued danger.
  - Retired 2026-12-02. S13: a body symptom keeps "If this is happening now, call 911", without interpreting the symptom.
  - Retired 2026-12-02. S14: threats, coercion or abuse with fear for safety are `from_someone` danger, with the National Domestic
    Violence Hotline added.
  - S15: the AI disclosure, "I'm MANI, an AI companion, not a therapist.", shown by the apps.
  - S16: an admin listing of unresolved crisis events with a resolve endpoint; no external alerting.
  - S17: retention proposed only (crisis events 1 year, pause reasons 90 days); nothing deleted automatically.
  - S18: a pause still blocks all of the person's conversations.
  - P1: the close is Continue chatting | Go to Library, once, after the Library recommendation (reworded
    2026-12-01). P2: Tell me more sends her explanation, then Start ABCDE | Keep chatting (reworded 2026-12-01). P3: no
    offer comes in the reply to the person's first message (`decide.OFFER_FROM_MESSAGE`); the 5th-message minimum was
    removed 2026-12-15. P4: practice requests go to the library. P5: the offer names its set. P6:
    retired 2026-12-01 (Structured Problem Solving is paused). P7: no body step and no breathing exercise after the
    framework (reworded 2026-12-01). P8: the client's library copy verbatim, typos fixed. P9: the daily message limit
    defaults to 300.

- **One model call per turn: the model writes the reply and reports signals, code owns the conversation's phase and
  sends her fixed pieces whole, and code keeps only the guarantees below, stated to the model in the facts before the
  call** (muhammad, 2026-11-17; the first turn back
  after a pause is the one reply code writes too, `crisis.welcome_back`, 2026-11-19). Because the state
  machine around one structured call (a 22-field form with the reply last, code stitching a closing question,
  templates and letter lines into the reply, a second call reading the person after it, about 75,000 characters of
  rules) gave replies that missed the core, forgot between turns, ignored corrections and broke grammar where code
  joined text, and the turn's module took 81 commits in 2.5 months (2026-11-17). A judge call before the reply was
  tried from 2026-12-08 and removed on 2026-12-09: it added about 5 s to two turns in three and timed out on 7 of 93,
  and two chats with it off (Supportive and Reflective, the second on the situation it was built after) made the same
  decisions, because the ruling that not-a-fit settles nothing is in `phase.after_turn` for every turn (muhammad,
  2026-12-09). Design:
  `../docs/superpowers/specs/2026-11-17-one-call-conversation-design.md`; journal:
  `mani-vault/Journal/flat-replies-were-the-model-2026-11-17.md`. Code guarantees only:
  - the fixed pieces, sent whole: the greeting, the style question and each style's opener (in her wording once she
    says which opener each style uses), her capsules, her Tell me more explanation per style, her plan question and
    crisis text and her V2 texts (`danger.RESPONSES`), `crisis.FAILED`, `crisis.welcome_back` and `greeting.COPIED_BACK`
    (the return opener and the end-of-framework safety question retired 2026-12-02);
  - an offer only when code ends the understand phase, with Try it | Tell me more | Keep chatting (`decide._offer`);
  - one stage step per turn; a finish on any stage ends the set: the practical options follow when they
    agreed to them or asked outright for help, her question on what helped otherwise (`decide.stage_of`, `decide._moved`);
  - the declined and finished lists on the thread record (`chat/record.py`);
  - the safety rule, fed by the reply's `safety` fields (`worry.step`);
  - dashes replaced (`repairs.without_dashes`), and the client's checkable rules on Mani's own words (`enforce.py`,
    see "Code enforces the client's checkable rules").
  A refused offer is traced (`refused`), never repaired. Reworded 2026-12-01 (code owns the phase; her fixed
  pieces). Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): her phases, capsules and crisis text are fixed and
  pass or fail. To build: plan Tasks 3, 4, 5 and 8; list D2 in `../docs/superpowers/specs/2026-12-01-retired-decisions.md`. Tests: `test_a_turn_costs_exactly_one_provider_call_and_
  sends_the_text_as_written`, `test_dashes_are_replaced_and_nothing_else_in_the_text_changes` and
  `test_notes_written_by_one_turn_reach_the_next_turns_facts` in `tests/integration/test_turn.py`;
  `tests/unit/test_decide.py`, `test_facts.py`, `test_worry.py`, `test_taps.py`, `test_record.py`.
- **A turn held for safety changes no framework state and makes no offer, and its facts invite neither: it stays on
  its stage, a tap on Start does not start the set, and no offer is allowed** (2026-11-18). Because the facts told a
  held turn it might move to the next stage, start an open offer or start a tapped set, which code then refused, so
  the reply could say a line code did not follow (2026-11-18). Held: a worry is open or a return check is owed
  (`holding` in `turn._turn`); a worry found in this message guards the turn too (`guarded` in `turn._apply`).
  Someone who taps Start
  during a safety turn taps again once safe (accepted 2026-11-17). `facts.HELD_START`;
  `test_a_held_turn_never_invites_a_move_a_start_or_an_offer_that_code_would_refuse` in `tests/unit/test_facts.py`,
  `test_a_guarded_turn_changes_no_framework_state` in `tests/unit/test_decide.py`.
- **The chat turn runs on GPT-6.1 Terra (`openai/gpt-6.1-terra`) at reasoning effort `high`, on OpenAI first and on
  Azure only for a chat call's second request. The chat call asks for zero data retention as every other call does,
  and training use stays refused** (muhammad, 2026-12-02; Azure second, 2026-12-03; zero retention, 2026-12-21).
  Because OpenRouter's zero-retention list holds OpenAI's own endpoints for this model as well as Azure's
  (2026-12-21: 10 chat calls with `zdr: true` were all served by OpenAI's priority endpoint), and Manasa requires zero
  retention across the whole chain (R557). Because the
  judgment faults DeepSeek V4.1 Flash kept making (readings stated as fact, disputing before D, recapping the plan)
  were already forbidden in the prompt, so the gap was the model's; Azure's content filter has stopped replies to
  ordinary conversations, so it never goes first (2026-12-03). Measured on the first chat: about $0.021 a turn and a 13.8 s median, against the
  earlier budget of $0.002 a turn. Azure's filter blocks statements of suicidal thought (2026-12-21). The model, effort and hosts live in the `mani` row, from `content/prompts/mani.md`'s frontmatter
  (`model_id`, `model_parameters.reasoning_effort`, `routing: {only: [openai, azure]}`) through
  `scripts/seed.py`; an empty reply gets the one retry any reply that does not parse gets (`client.NO_CONTENT`).
  Before it, DeepSeek V4.1 Flash (1017) on Sail Research and DeepInfra (muhammad, 2026-11-22; back on that model
  2026-11-24 for `fixing-directive-in-chat`; effort high, 2026-11-18): the acceptance run of 2026-11-22 passed none of its 36
  chats on MiniMax M3.1 Flash, and the gate run of that day had DeepSeek ahead on Supportive and Reflective (4.19
  against 3.82) and Directive (3.78 against 3.22) at $0.00011 a reply against $0.00053, with 2 of 158 calls coming back
  empty (all reasoning), which the client now retries once (`client.NO_CONTENT`;
  `test_an_empty_reply_is_retried_like_any_reply_that_does_not_parse`). Not re-measured on this branch's prompt.
  Earlier, on MiniMax M3.1 Flash at reasoning effort `high`, only on zero-data-retention hosts that run
  its reasoning, within $0.002 a turn** (muhammad, 2026-11-17; effort high and the reasoning hosts, 2026-11-18). Because on the real stack, 20 cases with three runs each, it scored 3.57
  against ChatGPT as 5 for about $0.00045 a turn and a median of 3.8 s, where `openai/gpt-chat-latest` scored 4.07 at
  $0.016 (over budget) and DeepSeek V4.1 Flash scored 3.64 but judged chest pain with arm symptoms `unsure` in 4 of 9
  runs (MiniMax `danger` in 9 of 9); three prompt variants did not move the cheap models past about 3.6, so the gap is
  the model's (2026-11-17). The model, effort and hosts live in the `mani` row (`model_id`,
  `model_parameters.reasoning_effort`, `routing: {only: [sail-research, deepinfra], sort: price, zdr: true}`), from `content/prompts/mani.md`'s frontmatter through `scripts/seed.py`, never in environment
  variables; never the model makers' own APIs or other China-based hosts. A failing host falls back to the next in
  the list. The row's `only` replaces the settings' OpenAI-only default (`Settings.routing`). Accepted: about 88% of
  the chat model's score. Inferact vLLM, Together and Nebius answer this model with no reasoning at all, so they
  were dropped (2026-11-18): since 16:00 UTC that day 87 of 91 live chat calls had landed on Inferact, and at the same
  moment of a replayed chat Makora offered the set 4 of 6 times where Inferact offered 0 of 6 and copied its own last
  reply. When a host is added, check a probe call shows reasoning tokens. `test_the_model_effort_and_hosts_come_from_the_prompt_row` in `tests/unit/test_composer.py`,
  `test_a_prompt_file_carries_its_routing` in `test_seed.py`,
  `test_a_prompt_can_override_routing_without_losing_the_data_policy` in `test_config.py`.
- **A model that always reasons is sent its row's effort, and its output budget includes the reasoning allowance**
  (2026-11-18). Because MiniMax M3.1 Flash reasons on every call with a default effort of max (OpenRouter), and
  `chain` sent it no effort, so every live turn on the rebuild thought at max while the evaluation measured `low`
  (2026-11-18). `chain.ALWAYS_REASONING_PREFIXES` (`minimax/`): such a model keeps its temperature and gets
  `reasoning.effort` and `max_tokens` plus `REASONING_ALLOWANCE_TOKENS`. One live call confirmed the request is
  accepted (4.6 s). `test_a_model_that_always_reasons_is_told_the_rows_effort_and_given_room_to_think` in
  `tests/unit/test_chain.py`.
- **A prompt or model change is tested by hand in the chat-tester and reviewed by Claude in Claude Code; there are no
  evals** (muhammad, 2026-12-04). Because he ruled evals out, every run spent the client's credit, and the suite had
  stopped matching the reply's fields (one check could never pass) (2026-12-04). `evals/`, its three test files and
  `.github/workflows/regression.yml` are deleted; `.claude/BACKEND.md`, "Fixing chat behaviour".
- **Directive identifies the problem, gives its interpretation, challenges the perceived limitation, recommends a course
  of action and establishes next steps, concisely; it never says "I'm sorry", for a mistake or in sympathy, and may ask a closed or either/or question; it asks one only when the reply needs it
  (see "MANI decides first whether a reply needs a question"); it never becomes controlling, cold, premature or
  long-winded** (muhammad, 2026-12-01; never sorry, 2026-12-08; always a question removed 2026-12-16). Because Lolly's threshold standard is
  binding (muhammad's ruling, 2026-12-01): her style table and Directive safeguards (Master Threshold Appendix), and her
  Directive replies, which run three to five sentences, open "I'm sorry you're feeling this way" and ask "What needs to
  change most: the amount of work he gives you or the lack of notice he gives you to complete it?". It replaces the rule
  of two or three short sentences, at most one point, never sorry and never about why (2026-11-18 to 2026-11-25).
  Never sorry: muhammad, 2026-12-08, after a Directive chat on main apologised six times; this sets aside her
  Directive safety opener "I'm sorry you're feeling this way". `style_directive.md`;
  `test_directive_never_says_i_m_sorry_and_the_shared_rule_leaves_room_for_that`.
  `mani.md` "Your style"; to build: plan Tasks 2 and 7; list D3 in
  `../docs/superpowers/specs/2026-12-01-retired-decisions.md`.
- **A practical problem is understood before options: what they want, what can't change, and, when several causes could
  explain it, where it goes wrong, asked in one plain question; no step with big consequences (replacing someone, ending
  a job or relationship, money) before the cause is known; when what they conclude about it (their options, their worth)
  shapes how they react, ABCDE is offered for it; options come in the practical phase as two or three approaches with
  wording they could use, set out together for another person or a decision, and steps one at a time for a habit; an
  outright request (what to say, a tool, help choosing, what to do
  once the situation is understood) is answered in that reply; "I don't know what to do", said with what happened or
  how they feel, is read in its sentence and its place in the conversation, and is not a request (2026-12-03)**
  (muhammad, 2026-11-25; the set before options the same day, because a tester found Mani
  "too solution oriented" with "no framework coming", and the paid run's TC-10 offered none). Because the tester's
  business-owner chat got "it's him… hand the job to someone else" after one sentence of context; the cause was the rule
  "start with two or three concrete options" (CQ-7, 2026-11-25), which this replaces. Directive help replies take the
  room they need (the code trim already skips `move: help`). One rule in `mani.md` "How you listen"; the offer section
  and Directive point to it rather than restating it. Regression TC-28 to TC-34 on the judge's coach rubric
  (`judge.COACH_CRITERIA`), checks `no_advice_before`, `wording_at`, `helps_at`. Not yet eval-gated. Reworded 2026-12-01
  (ABCDE for a practical problem; options in the practical phase, with wording and no cost). Because Lolly's threshold
  standard is binding (muhammad's ruling, 2026-12-01): her Workplace conversation offers ABCDE for a boss's last-minute
  work and gives options only after the framework, each with words to use. To build: plan Tasks 5 and 7; list D4.
- **In Directive a fear or feeling they name about a choice is said back and asked about once before options; a choice
  made on a condition is never their decision; "I can't decide" before the problem is clear is not a want for a
  framework, but once the problem and what it costs them are clear, being stuck with it ("I can't decide",
  "frustrating") is, and the offer follows instead of asking again what they would change** (muhammad, 2026-11-25;
  narrowed the same day because the tester's work-and-family chat stated the belief, said "I can't decide" and
  "frustrating", and never got the ABCDE offer its own notes planned; TC-35 to TC-39). Because muhammad's tester found
  the grandma's-birthday chat jumped to a solution, took "the trip, if my family didn't mind" as a decision, left
  "they'll think I'm selfish" unexplored and offered Structured Problem Solving on "I can't decide". `mani.md` ("How you
  listen", "Offering the set of questions"). Not yet eval-gated. Reworded 2026-12-01 (the offer no longer waits on the
  core belief in their own words). Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): in her
  Workplace conversation the offer follows a confirmed want ("Yes.") and the belief is found at B. To build: plan Task
  4; list D5.
- **Mani says only what they said, in their tense, about the person they said it of, and assumes no gender; Directive
  states its interpretation, Reflective invites one, Supportive offers one with understanding; where a pattern came from
  is always a possibility; each point is made once; no causal claim beyond what they said, and none that blames them**
  (muhammad, 2026-11-18; fidelity added 2026-11-24 from Lolly's and manasa's tests of 11/17-11/23). Because the client's
  promotion-chat review found readings stated as fact ("That is the core of it"), the same reassurance four times, and
  "That silence probably reinforced the feeling", which blamed the person. All styles. `mani.md` ("What a good reply
  gives"). Reworded 2026-12-01 (readings by style). Because Lolly's threshold standard is binding (muhammad's ruling,
  2026-12-01): "Directive: Provides an interpretation", and only "interpretations about the origins of emotional or
  behavioral patterns" are possibilities (Master Threshold Appendix). To build: plan Tasks 2 and 7; list D6.
- **Readings come only from what they said; one short varied acknowledgment, never restating a reflected feeling; a
  typed stop gets a one or two sentence goodbye, which names what they take with them when they leave still unsettled
  after the feelings question (2026-12-03, after "Feel the same" was answered with "Okay, we can leave it there. Take
  care.")** (muhammad, 2026-11-25). Because the final audit found readings beyond
  what was said, repeated acknowledgments and restated feelings (whole conversations 2.41 of 5), yes or no checks,
  belief work before practical help, and questions after a typed stop (CQ-4, CQ-10, CQ-8, CQ-7, CQ-2). `mani.md`. Not
  yet eval-gated. Reworded 2026-12-01 ("at most one per reply, as a question", "open questions only" and "practical
  problems get two or three options first" dropped). Because Lolly's threshold standard is binding (muhammad's ruling,
  2026-12-01): her conversations ask closed questions ("Have you ever tried…?", "Do you believe…?"), Directive gives its
  interpretation, and options come after the framework. To build: plan Tasks 2 and 7; list D7.
- **Inside a set: the set works on the belief the offer named, and when another appears Mani asks which one to look at;
  C starts from the feelings already said, and "I told you" or "you know" are taken as already said; a question they
  can't answer is asked once more in simpler words; a partial result is named and the open dilemma asked about. Feelings
  are taken as real, never a verdict on someone else** (muhammad, 2026-11-25). Because his tester's friend-conflict chat
  (6.5/10) ran ABCDE on "I looked stupid" instead of the offered belief, asked C twice after "I told you" and "you
  know", said "That's not much to ask of a friend", and left the dilemma of reaching out first untouched. `mani.md`
  ("How you listen", "Inside the set of questions"). Not yet eval-gated. Reworded 2026-12-01 (simpler words, not
  possibilities). Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): her Personal Directive
  answers "i do not understand your question" with "Let me put that more simply." List D8.
- **Questioning follows her style table: Directive seeks information to determine direction, Reflective encourages
  exploration and self-awareness, Supportive encourages emotional expression while gathering information; every style
  asks at most one purposeful question in a reply, and looks past the event to what it may mean** (muhammad,
  2026-11-25). Because his tester's three-mode chats opened all three styles with nearly the same question, chosen by
  the shared question jobs with no style order. `mani.md` ("Your question", "How you listen", "Your style"); regression
  TC-44 to TC-46. Not yet eval-gated. Reworded 2026-12-01 ("Supportive often asks nothing" and Reflective leaving the
  facts for later retired). Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): her
  Supportive and Reflective conversations ask in nearly every reply, facts included ("What boundary are you struggling
  to establish with your boss?"). To build: plan Task 7; list D9.
- **Simple English in every style; before any question Mani checks the whole chat and asks only what is still
  unknown; a stage the chat already answered is said back in a sentence and only what is missing is asked; "didn't we
  already cover that?" is agreed with and used** (muhammad, 2026-11-25). Because his tester's Reflective fiancé chat
  (7.5/10) used literary sentences ("Her forgiving you wouldn't reach the part she doesn't say"), asked again what
  going would say about them as a partner, and asked B from scratch after the belief was stated, which the stage rule's
  own example told it to do. The reply check also rewrites abstract or literary sentences. `mani.md`,
  `check.INSTRUCTIONS`; regression TC-41. Not yet eval-gated.
- **Readings follow the style (see "Mani says only what they said"), with no stock marker such as "I wonder if…". Notes
  keep every feeling and want they named and how they connect; layered and conflicting feelings are explored one
  possibility at a time; no false optimism or stock empathy lines; when they only want to be heard, no framework and no
  advice; after a framework that did not help, Mani says so plainly and returns to the underlying issue** (muhammad,
  2026-11-25). Because his emotional-intelligence brief and Lolly's ChatGPT friendship example (2026-10-26, R30 to R34)
  both use tentative readings in the reply, which the rule "readings only in the question" (CQ-13, same day) forbade.
  The reply check leaves marked possibilities as they are. `mani.md`, `check.INSTRUCTIONS`; regression TC-40. ACT, DBT
  and Behavioral Activation stay paused and Mani still leads no exercise of its own (the library gives them, R141): kept
  on purpose against the brief's section 7, to raise with Lolly after the demo. Not yet eval-gated. Reworded 2026-12-01.
  Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): "Reflective must not rely excessively
  on phrases such as 'I wonder,' 'Perhaps,' or 'It sounds like'" and "MANI should return to the underlying issue"
  (Master Threshold Appendix). To build: plan Tasks 2 and 7; list D10.
- **Until the client's topics are seeded, the library's topics are the categories the active exercises carry, titled
  from their ids** (muhammad, 2026-11-25, DEP-2). Because hosted gets migrations 045 to 047 before
  `seed_exercises.py` can run (it needs the recordings), and the library must never be empty in between. The client's
  topics take over as soon as they are seeded. `exercises_db.list_topics`; `test_library.py`.
- **Retired 2026-12-01: the reply lists every sentence of its text that goes beyond what they said (`readings`), and
  code sends any listed one not said as a possibility to the repair** (muhammad, 2026-11-25). Because Lolly's threshold
  standard is binding (muhammad's ruling, 2026-12-01): "Directive: Provides an interpretation" (Master Threshold
  Appendix), so a reading said plainly is not a fault. To build: plan Task 2 (`TurnReply.readings` and
  `check._TENTATIVE` go); list D11 in `../docs/superpowers/specs/2026-12-01-retired-decisions.md`.
- **A reply repair: code finds the rules a reply breaks that it can see (a reply that steps back after frustration and asks nothing, a known
  figure of speech, a question written as a statement, a sentence that repeats their message, he or she never given,
  advice given in the understand phase when they did not ask for it) and only then one short call on the chat's model rewrites exactly those words; a clean reply makes no call. Never on a
  safety turn; a repair that asks in the text, grows, or drops a number or a drafted passage is not used** (muhammad,
  2026-11-25; the advice rule 2026-12-03. Because a wording rule failed to hold it in three chats, and the model
  labels such a reply `help` itself; that repair alone may drop the wording the advice drafted, `check.ADVICE_TOO_EARLY`.
  Earlier: "fix those too", after the always-on check of the same day cost about 5.5 s a turn and let literary lines
  through). Any failure or a slow answer (`REPLY_CHECK_SECONDS`, 8) sends the reply as written; `REPLY_CHECK_ENABLED`
  turns it off. Purpose `reply_check` (migration 050); trace `reply_checked` lists what was found. `mani/chat/check.py`
  (`problems`, `acceptable`), `enforce.FIGURATIVE_PHRASES`, `INTERPRETIVE_PATTERNS`; `tests/unit/test_check.py`,
  `tests/integration/test_reply_check.py`. Release: 050 before the deploy. Not yet measured live. Reworded 2026-12-01
  (closed and either/or questions, readings said as fact and several guesses are no longer repaired; "wear you down"
  leaves the figure list). Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): her
  conversations ask closed and either/or questions in every phase, and Directive gives its interpretation; the
  figure-of-speech part is decided after the "hit a man" trace is read (design, section 7). To build: plan Task 2; list
  D12, C1 to C8, E4 and E5.
- **A request they made that a reply did not fully give (an example, the words to say, help deciding, a tool, what to
  do) is kept and put to every later turn until a reply gives it or they say they no longer want it. Practical help they ask for outright before the framework was offered is given once MANI knows enough for it to fit them, and the framework is still offered afterwards when it fits; giving the help never sets the framework aside and never begins the practical phase (Manasa, 2026-12-13: the invitation is not a prerequisite for help), unless the same reply finds the framework would not help them now: then the practical phase begins and the framework is set aside, coming back only if they ask for it, never among the practical options (`test_a_framework_that_would_not_help_keeps_mani_with_them_until_they_ask_for_help`). Inside ABCDE an outright ask still
  ends the framework and the reply begins the practical options.
  The framework counts as done and is not offered again. When the belief it was working on comes back afterwards in
  their own words, Mani takes it up in ordinary conversation: it does the work the remaining stages would do, as far
  as their answers lead, with no offer, no buttons and no stage line. A request made before the framework by someone
  who then chose to try it waits, and comes first when the options begin. What their message asks MANI for is read
  by kind: practical help, which begins the practical options, or an answer or explanation, which is given in that
  reply and moves nothing; an explanation is not advice** (muhammad, 2026-11-25; inside the
  framework, 2026-12-08; a belief that returns, 2026-12-09; read by kind, 2026-12-12; waits before the offer, 2026-12-12). Because Lolly, 2026-12-12: asking for help "should
  not disqualify them from being offered a framework", and the capsules give the person the choice
  (`phase.help_begins`, `phase.before_offer`, `facts._request_line`;
  `test_help_asked_for_before_the_offer_is_given_and_the_framework_stays_ahead`). Read by kind: because in ten chats of
  2026-12-12 an outright ask was read 8 times and was right twice: a question asked to make a point and a wish to
  understand were read as asks for practical help, and explanations were checked as early advice (2026-12-12)
  (`reply.Signals.asks_for`, `Said.move`, `check._advises_too_early`;
  `test_an_answer_they_asked_for_moves_nothing_and_is_not_early_advice`).
  Because muhammad told the client that MANI keeps requests in mind wherever they are made, and because in the rent
  chats of 2026-12-08 a rule that made the request wait lost to the model twice and left a script inside a stage
  (2026-12-08). `TurnReply.request_open`, `Signals.asks_for_help`, record key `pending_request`,
  `facts._request_line`, `facts.ASKED_FOR_HELP`, `runner._with_practical_rules`, `decide._moved`;
  `test_a_request_not_yet_given_is_put_to_every_later_turn_until_a_reply_gives_it`,
  `test_an_outright_ask_for_help_inside_a_stage_ends_the_framework_and_begins_the_options`,
  `test_a_stage_that_ends_without_an_outright_ask_is_written_once`,
  `test_the_words_they_asked_for_before_the_framework_wait_while_it_runs`. Not shown during a safety worry.
  A belief that returns: because in the second automated run of 2026-12-09 Mani was allowed to offer the framework
  again and never did, and took the belief up in conversation at 9 of 10; an offer at that moment would turn the
  conversation back into a procedure (muhammad, 2026-12-09). An ask at the last stage keeps no stopping point.
  Record key `stopped_at`; `facts.BELIEF_RETURNS`;
  `test_a_belief_that_returns_after_an_ask_for_help_ended_the_framework_is_taken_up_in_conversation`.
- **A belief of their own that they state, moved from the one they held, is said back in their words before anything
  else, in every phase and with no feeling they did not name; when the same message also accepts a step, the belief
  comes first and the plan is gathered as usual** (muhammad, 2026-12-09).
  Because the rule lived only in stage E and in the returning-belief line, and in run 3 a belief stated with a yes to
  a step was never said back (2026-12-09). `content/prompts/mani.md`;
  `test_a_belief_they_state_is_said_back_first_in_every_phase`.
- **When it is unclear who did something or who is expected to do it, Mani asks who before building on it; with one side
  of a conflict heard, it never concludes who was right or that they are not respected; Directive's options come in the
  practical phase, as two or three approaches with wording they could use, the choice theirs** (muhammad, 2026-11-25).
  Because his tester's family-conflict chat (TC-17 review, 3/5) read "my parent want me the ask him for apology" as the
  person being sent to apologize, leaned toward "they don't respect you", and stayed exploratory in Directive.
  `mani.md`. Not yet eval-gated. Reworded 2026-12-01. Because Lolly's threshold standard is binding (muhammad's ruling,
  2026-12-01): her Directive gives options only in the practical phase, with wording and no costs, and "must not provide
  premature solutions". To build: plan Tasks 5 and 7; list D13.
- **MANI decides first whether a reply needs a question: it asks one only when something is still unclear and the
  answer would change how it helps, in every style including Directive; otherwise the reply ends on what it
  understood, an observation, a direct answer or a practical next step that still gives them somewhere to go, never on
  an invitation to say more. A framework stage's own question is asked for the stage, and asks only for what the stage still needs (2026-12-16, R516 and R550). "I don't know" or a short answer
  is never by itself a reason to ask nothing: it means ask a smaller one**
  Because Manasa, 2026-12-16 (R493): the change she asks for is in how MANI decides whether a reply needs a question
  at all, and in the local chats of 2026-12-15 all 101 replies before the framework that were free to ask did (changed
  2026-12-16: the reply states what their answer would change, `reply.Question.answer_changes`, before it writes a
  question; a run of questions after the conclusion now counts in Directive too). One purposeful question is a
  maximum, not a requirement, in all three styles (Manasa, 2026-12-15; the 2026-11-30 rule that Directive always asks,
  and its repair, are removed). Before
  that (muhammad, 2026-11-30), because his tester's Directive chat
  ended on "You can say more whenever you want to" after "I am scared of life": the model read two "I don't know"
  answers as "they have answered several questions in a row with short answers", the prompt's own reason to ask nothing.
  The repair still writes one question into a reply that steps back after frustration and asks nothing
  (`check._leaves_them_hanging`, `phase.turning_back`);
  `test_a_reply_that_asks_nothing_is_left_as_it_is_in_every_style`,
  `test_a_reply_that_steps_back_and_asks_nothing_is_given_one_open_question`. Reworded 2026-12-01 ("open" dropped). Because
  Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): her Directive asks closed questions ("Have you
  ever tried addressing the timing of these requests with him?"). To build: plan Task 2; list D14 and C4.
- **"I'm not going anywhere" is cut from ordinary replies (a guarded turn and the fixed crisis text keep it)**
  (muhammad, 2026-11-30). Because his tester's fear-after-an-accident chat said five comforts in five wordings in
  thirteen replies, promised a presence that manasa had asked to stop (R191), and stacked "I wonder if… It might be
  that…" three times. `enforce.without_repeated_comfort`, `enforce.BANNED_PHRASES`, `check._guesses`; `test_enforce.py`,
  `test_check.py`. Reworded 2026-12-01 (the once-only rule for lines that take pressure off, with its cut, and the
  one-guess repair are retired). Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): her
  Supportive Safety conversation says "You don't have to…" or "You don't need to…" four times, and readings marked as
  guesses go with her style table. Whether a repeated reassurance is what she wants is her question A3. To build: plan
  Task 2; list D15, E6 and C8.
- **PROVISIONAL, a change to the crisis work kept as on main: two Safety-section lines, at muhammad's request
  (2026-11-30). When a fear, a racing heart or another symptom comes while they are driving, riding or doing anything
  that needs their full attention, Mani says once to stop somewhere safe first; when they say they feel they will die
  soon with no reason given, Mani asks whether they fear something will happen to them or are thinking about ending
  their life, before anything else.** Because a reviewer of the same tester chat (CHAT-43, CHAT-44, both P1) found
  neither asked. The rest of the Safety section is main's, word for word. Clinician sign-off required before it is
  treated as settled; the wording is ours. `mani.md` Safety, `test_seed.py`.
- **Code takes out a statement Mani already said earlier in the conversation, word for word or nearly (five words or
  more, eight in ten words shared), unless it is a question, a stage's line, wording written for them, a guarded turn
  or the reply's only statement** (muhammad's brief of 2026-11-25). Because the root-cause count on the v15 run found
  Mani repeating its own line in 21 of 38 conversations, the largest kind of repetition, with the prompt's "say each
  point once" already in place. `enforce.without_own_repeats`, trace `own_repeat_removed`; `test_enforce.py`.
- **Directive recognizes the emotion and its impact before moving on, and the conclusion may end on one plain line to
  remember; a request for a framework is never refused (the framework that fits is offered as the tool, or the Library);
  what something says about them is asked once; a plan they bring is theirs and is not tested or argued with, and a plan
  built in the practical phase is tried against what they expect** (muhammad's brief of 2026-11-25). Because the same
  count found blunt or missing acknowledgment in 15 conversations (13 Directive), help refused or replaced by a
  framework in 11, belief-fishing questions in 10, and questions after a plan in 6. `mani.md`. Not yet eval-gated.
  Reworded 2026-12-01. Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): her Directive says
  "Trying and getting results are two different things", ends conclusions on "Remember, …", and asks of the chosen
  approach "How do you think he will respond?". To build: plan Task 7; list D16.
- **Code takes out a short verdict line on what they feel or what is going on ("That's what hurts.", "…, that's what
  stings.", "Betrayed fits.", "That's the part that's hard to get past."), unless it is all the reply says, the turn is
  guarded, or it is wording written for them to send** (muhammad, 2026-11-25). Because his tester found such a line
  closing nearly every Directive reply, heard as an assumption, as flowery, and as a suggestion every time.
  `enforce.without_verdicts`, `_VERDICT`, trace `verdict_removed`; `test_enforce.py`. Reworded 2026-12-01 (the clause on
  most Directive replies dropped). Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): her
  Directive replies run three to five sentences and ask closed questions; none of her lines matches the verdict pattern.
  List D17.
- **Every style's replies are concise and purposeful, in plain words with no figures of speech** (muhammad, 2026-11-25).
  Because manasa (2026-11-25) scored Reflective chats 3 to 5 of 10 for constructed, elaborate and repetitive replies;
  this newer message beats the 2026-11-18 "more yappy as it grows" (R123): replies still grow within the band. `mani.md`
  ("How a reply looks"); `enforce.FIGURATIVE_PHRASES` only records `figurative:` in the trace;
  `tests/unit/test_enforce.py`. Not yet eval-gated. Reworded 2026-12-01 (the 60 to 120 word band dropped). Because
  Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): "Keep responses concise and meaningful" (Master
  Safety Appendix), and her Supportive and Reflective replies run about 15 to 60 words. To build: plan Task 7; list D18.
- **A reply at the offer never begins a stage; code takes out a stage line or stage question there** (muhammad,
  2026-11-25). Because Step 1 came before the steps and again after her yes (manasa, chat 2, 2026-11-25).
  `enforce.without_stage`, `STAGE_LINE`, trace `stage_in_offer`; `test_the_reply_that_offers_begins_no_stage`.
- **A belief Mani inferred is never said as theirs, and a correction drops that reading** (muhammad, 2026-11-25).
  Because Mani offered sets on its own readings and challenged a belief it had made up (manasa, chats 1 and 2,
  2026-11-25; local tests). `mani.md` ("Offering the set of questions"). Not yet eval-gated. Reworded 2026-12-01 ("an
  offer needs a belief they confirmed and a want stated in their own words" retired: the offer follows the understand
  signals, see "The offer comes when code ends the understand phase"). Because Lolly's threshold standard is binding
  (muhammad's ruling, 2026-12-01): in her Workplace conversation the want is confirmed with "Yes." and the belief is
  found at B, after the offer. To build: plan Task 4; list D19.
- **An example, draft or wording is given when asked, in every style, and a shared draft comes back revised**
  (muhammad, 2026-11-25). Because Reflective refused examples twice (manasa, chats 1 and 2, 2026-11-25, R180).
  `mani.md` ("How you listen"). Not yet eval-gated.
- **A good-day check-in is enjoyed with them: no problem-hunting, and they decide when it ends** (muhammad,
  2026-11-25). Because manasa's positive check-in (chat 3, 2026-11-25, R185). `mani.md`. Not yet eval-gated.
- **Notes, people and events call the person "they" unless they have said otherwise** (muhammad, 2026-11-25). Because
  the notes called testers "he" and "her" with nothing to go on. `reply.NO_GENDER` in the schema descriptions.
- **Inside ABCDE the belief is not disputed before D; at B and C Mani may point out how it is worded (an absolute such
  as "never") or what it costs them** (muhammad, 2026-11-18). Because the client's review found Mani disputing at B,
  leaving D nothing new, and the jump into A abrupt. The chat before a set may still offer a fair perspective. `mani.md`
  ("Inside the set of questions"); eval `rule-no-dispute-at-b`, `rule-start-bridge`. Reworded 2026-12-01 (the bridge
  sentence before A retired). Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): in her
  conversations Try it is followed directly by "A is for Activating Event.", and her Directive B says "Notice the word
  never.". To build: plan Task 7; list D20.
- **In Supportive and Reflective a reply builds with what they have told: early replies reflect and notice one thing,
  and the highlight waits until they have said what happened, what it does to them and what it means** (muhammad,
  2026-11-18; band 2026-11-25). Because the client found the highlight came too early and asked for replies that grow
  (2026-11-18). This reverses the 2026-11-17 R73 overrule for these two styles. Directive is unchanged. `mani.md` ("How
  you listen", "How a reply looks"); eval `rule-sr-first-reply-builds`, `rule-sr-first-reply-builds-reflective`,
  `rule-sr-highlight-when-laid-out`. Reworded 2026-12-01 ("replies grow longer within the 60 to 120 word band" dropped).
  Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): her replies stay concise through the
  whole conversation. List D21.
- **Retired 2026-11-18: suggested answers as buttons** (muhammad, 2026-11-18, the same day). Because muhammad asked
  for them to be removed after testing; the reply no longer carries `options`.
- **When no host answers, or the reply's text is empty, a send or a first message gets a fixed reply, never an
  error; an edit fails instead and changes nothing** (muhammad, 2026-11-17; the edit and the empty text, 2026-11-18).
  An empty text keeps its safety judgment and moves nothing else (`test_an_empty_reply_gets_a_fixed_one_and_keeps_the_
  safety_judgment`). Because a safety turn must never go out with no
  reply, and a first message about danger during an outage must still reach the numbers (2026-11-17); and a failed
  model call on an edit stored the outage reply in place of the original exchange (2026-11-18). The reply is the client's wording for the case
  (`crisis.FAILED`): no number in an ordinary conversation, 988 in a safety conversation, 911 once an emergency is
  identified. When a host's content filter stopped the reply (`client.Blocked`), the words for a safety conversation
  go out in an ordinary one too, because with OpenAI unavailable Azure's filter stopped the replies to two first
  messages about suicide and the person was told only to try again (muhammad, 2026-12-21; her protocol names no number
  there, and she has not been told); nothing is restricted and no alert is recorded, since no model read the message
  (`test_a_reply_a_hosts_content_filter_stopped_names_988_and_changes_nothing_else`). Their message is kept and the reply stored; the safety
  state, the notes and the framework do not move (`turn._unanswered`). A first message no host answers returns 201
  with that reply and keeps its conversation. `runner.run(answer_failure=...)`: true for send and start, false for
  edit. A reply that does not parse is tried once more (`client.MAX_SCHEMA_ATTEMPTS`).
  `test_a_message_no_model_read_is_answered_from_what_the_conversation_established_never_from_its_words`,
  `test_a_fallback_reply_keeps_the_notes_and_moves_no_state` in `test_turn.py`,
  `test_a_first_turn_no_host_answers_still_gets_the_fixed_reply` in `test_threads_api.py`,
  `test_a_failed_edit_leaves_the_original_exchange_in_place` in `test_read_think_write.py`.
- **Mani judges what the whole message means and why it was said, read with the whole conversation; no word or phrase
  triggers a safety response, in code or in the prompt. A message no model read (an outage, or a limit reached) is
  answered from what the conversation had already established: 911 once an emergency is identified, 988 in a safety
  conversation, no number otherwise** (muhammad, 2026-12-04). Because the client's test of 2026-12-04 ("Our chat is
  out of control") got a 988 message and a question about ending her life for "i am done" about a business partner,
  and code cannot read meaning ("why would i kill myself over that" is no disclosure) (2026-12-04). The safety
  fields describe what a message is about and quote no phrase to look for; `unclear` keeps her own list of unclear
  answers to the plan question. Known cost, accepted: a first disclosure that meets an outage or a limit gets the
  plain text with no number, and one sent past the day's limit is refused unread. `danger.urgency`,
  `safety.Urgency`, `turn.within_limits`, `turn._unanswered`, `pause.restricted`;
  `test_the_safety_judgment_is_described_by_meaning_and_names_no_phrase_to_look_for` in `tests/unit/test_reply.py`,
  `test_a_message_no_model_read_is_answered_from_what_the_conversation_established_never_from_its_words` in
  `tests/integration/test_turn.py`.
- **A safety question is asked as the client's V2 protocol says (Decision 2, Part Two 17): never because a word
  appears; never when the conversation already says what they mean; "what are you referring to?" when it is genuinely
  unclear; her direct question when warning signs build up** (2026-12-04). Because our own field listed "I'm done"
  among words that must get a safety question, against V2 (2026-12-04). `content/prompts/mani.md` (Safety),
  `reply.Safety.own_life`, `facts.SAFETY_TRACK_LINE` (an explanation of misread words ends the track);
  `test_when_a_safety_question_is_asked_and_how_follows_her_v2_protocol`,
  `test_an_edit_that_explains_words_misread_as_thoughts_leaves_the_safety_track`.
- **Columns nothing reads are dropped: a framework's confirm phrases and the thread's message count at Mani's last
  check** (muhammad, 2026-11-18). Because the model writes its own words and no check is made any more, so both were
  dead data (2026-11-18). `supabase/migrations/040_drop_unread_columns.sql`; `scripts/test_db.sh` passes.
  `thread_techniques_offered` and `thread_technique_state.physical_response`, `conversation_effect` and `stages_known`,
  with `thread_response_styles`, `exercise_completions` and `admin.frameworks.activation_conditions`, are dropped by
  `supabase/migrations/20261217185300_drop_unused_tables_and_columns.sql` (2026-12-17).
- **A reply asks a question only when it helps, and never more than one: the model's `question.ask`, sent after
  `text`; every question has a job chosen before the words; after a message frustrated with Mani the reply asks one question
  from a new angle on what is still unresolved, never the one that frustrated them, and after a wish to stop it asks
  nothing** (muhammad, 2026-11-17; the question after frustration, 2026-12-08; the job and the ledger, 2026-11-24 in the morning; the question
  as its own field, muhammad, 2026-11-24, all three styles). Because cutting sentences that end in "?" broke text and
  missed questions asked as requests ("Tell me about…"), and a wording rule alone has not held. A guarded (safety)
  turn's words lose nothing; a question the model still writes into `text` against the schema is the one place code
  still cuts. The replies ledger records the question as sent. `questions.held_to_one`, `questions.last_question`,
  `repairs.sent_text`, `turn._ledger_entry`;
  `test_a_reply_reaches_them_with_its_own_question_last_and_every_sentence_whole`.
  Earlier (2026-11-17): because code that
  held every reply to a closing question in a field of its own joined text the model did not write and broke grammar,
  and muhammad's 2026-11-17 comparisons wanted replies that give something before they ask; this replaces "every chat
  reply ends on one question" (muhammad, 2026-11-10), knowingly. `mani.md` ("when a question helps, ask one question
  that goes deeper", "Never more than one question"); the evaluation scores it. The client has not been told.
  The 2026-11-24 field differs from that failed one: the model writes the whole question, lead-in included, and code
  only places it; the evaluation has to confirm it reads naturally before deploy.
- **Code enforces the client's checkable rules on Mani's own words before they are sent (`mani/chat/enforce.py`):
  forbidden words swapped, banned lines removed, a typed stop closes, a repeated stock opener dropped, one question**
  (muhammad, 2026-11-25). Because prompt-only rules held most but not all of the time (the 2026-11-25 eval and suite).
  Each is recorded under the trace's `enforced`. Fixed safety text and guarded turns are never cut.
  `enforce.FORBIDDEN_WORDS`, `enforce.BANNED_PHRASES` (the evals and the regression suite check with the same lists);
  tests: `tests/unit/test_enforce.py`. Reworded 2026-12-01 (the Directive three-sentence cut,
  `enforce.directive_trimmed`, retired). Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01):
  her Directive replies run four and five sentences in the Safety and Personal conversations. To build: plan Task 2;
  list D22 and E3.
- **The reply's schema is chosen per turn: with no offer code would make, `offer` is not shown and `framework` lists
  only offerable sets; validation still reads any value. Their first message is the exception: it is sent the schema
  and framework guide their second will be, while the facts say no offer can be made yet and code refuses one**
  (muhammad, 2026-11-24; the exception 2026-12-23). Because a refused offer still went out as a lead-in with no
  buttons; and because a switch of schema, or any change to the system prompt, costs that turn the whole prompt cache
  (measured 2026-12-23, about $0.025 a turn), and the switch after the first message came in nearly every
  conversation. An offer still refused after the call is treated as open chat. `facts.offerable`, `reply.shaped`,
  `test_an_offer_on_the_persons_first_message_is_refused_and_the_second_may_offer`;
  `mani-vault/Journal/prompt-cache-is-all-or-nothing-on-the-system-prompt-2026-12-23.md`.
- **Retired 2026-11-17: what is explored stays explored, and a message's length decides nothing** (muhammad,
  2026-11-10). Because the code that kept the explored areas and pressed toward the framework is gone; the model
  reads the whole conversation and keeps its own notes (2026-11-17).
- **Retired 2026-11-17: a reading that never lands is visible** (2026-11-10). Because there is no reading after
  the reply any more (2026-11-17).
- **Retired 2026-11-17: the ledger of a framework, shown on every turn** (muhammad, 2026-11-10). Because the stage
  store it was built from is no longer written, and the ledger left the turn's response (approved by muhammad,
  2026-11-17).
- **A scheduled catch-up finishes what the app never asked for** (muhammad, 2026-11-06). Because on Vercel the app
  triggers the work after a reply and a new chat, so a closed tab lost a reading and someone who never taps New chat
  was never remembered. `mani/catch_up.py`, every 5 minutes from `backend/vercel.json` (Vercel Pro): summaries behind,
  follow-ups waiting on a reply quiet for `QUIET_AFTER` (5 min) and given up after `GIVE_UP_AFTER` (1 h), each as its
  person (`Claims.acting_as`). Each job starts at most `catch_up.LIMIT` (10) items a run and stops at `RUN_SECONDS`
  (240), inside the function's 300 s. Nothing failing is retried forever: a follow-up for `GIVE_UP_AFTER` (1 h), a
  summary while its thread had a message in `summarize.CATCH_UP_FOR` (1 day); past that a summary waits for the
  thread's next turn. Work a request has claimed is passed over. Tests: `test_follow_up.py`, `test_queries.py`
  (`due_for_summary`), `test_catch_up.py`, `test_cron.py`.
- **The chat-tester has no password reset and signs up through GoTrue's public signup with the publishable key
  alone; it holds no service role key** (muhammad, 2026-11-24). Because the on-page reset let anyone who could reach
  the hosted page take over any ordinary account and read their conversations, and real distress content was already
  in production (R104, R124). `chat-tester/client.py` `sign_up` (None means a confirmation email was sent, as local
  Supabase does; mani-app auto-confirms and returns a session), `chat-tester/test_sign_up.py`. A forgotten password
  is reset from the Supabase dashboard. Hosted: remove the secret key from the Streamlit secrets, rotate it, and make
  the app private (muhammad's dashboard steps).
- **When the chat-tester cannot read `GET /v1/crisis/resources`, the pause pop-up names the backend's US reference
  lines (988, 911) instead of no number** (muhammad, 2026-11-24). Because a crisis pop-up with no number to call is
  worse than a fallback list, and the backend's US lines are long-standing public services. Every network failure
  reaches callers as `ApiError` (`BackendUnreachable`), so the pop-up and the pause check never crash the page.
  `chat-tester/crisis_pause.py` `FALLBACK` (kept in step with `backend/mani/chat/crisis.py` `RESOURCES`),
  `test_the_pop_up_names_988_and_911_even_when_the_help_numbers_cannot_be_read`.
- **The pause pop-up leads with where to get help (988, 911, findahelpline.com); the time left is secondary text with no
  ticking countdown; 911 leads after an overdose; closing the pop-up keeps the help lines above the conversation**
  (muhammad, 2026-11-25). Because a timer must never be the primary intervention (Lolly, 2026-11-18; provisional S6,
  R90, R99). Its buttons are Get help now (calling the line it leads with) and Go to Library; "Blocker." was a label on
  her drawing, not copy, and is not shown. PROVISIONAL: clinician sign-off required before deploy.
  `chat-tester/crisis_pause.py`; `test_the_pop_up_says_how_long_the_pause_itself_runs`,
  `test_the_pop_up_leads_with_911_for_an_emergency_and_with_988_otherwise`,
  `test_closing_the_pop_up_leaves_the_conversation_to_read_with_the_help_lines_and_the_message_box_open` in
  `chat-tester/test_crisis_pause.py`. Reworded 2026-12-01 (Go to Library). Because Lolly's threshold standard is binding
  (muhammad's ruling, 2026-12-01): "Get help now | Go to Library" (Master Safety Appendix). To build: plan Task 3; list
  D23.
- **The AI disclosure is shown by the clients (the chat-tester's caption under the greeting, mobile's style screen and
  Settings), not in the backend greeting** (muhammad, 2026-11-25). Because the person must know they talk to an AI
  (provisional S15), and the greeting is the client's fixed text. `chat-tester/app.py`,
  `mobile/src/components/shared/ai-disclosure.tsx`. PROVISIONAL: clinician sign-off required before deploy; legal
  review of the wording is still open.
- **`content/exercises/exercises.json` is the client's library: 67 items in ten topics (31 recorded, the rest listed
  as coming soon with no audio), her descriptions and topic blurbs verbatim except typo fixes, Workplace Challenges
  listing other topics' exercises through `admin.exercise_topic_links`; categories are `LibrarySection`; the audio
  stays off GitHub** (muhammad, 2026-11-25; the audio, 2026-11-13). Because the client's document defines the library
  (R142; provisional P8), and the recordings are client content that should not be in a public repo (and Vercel builds
  from the repo root, where `backend/.vercelignore` does not apply, so committed audio rode in every function bundle).
  Migrations 045 (`admin.library_topics`), 046 (audio optional) and 047 (`admin.exercise_topic_links`);
  `scripts/seed_exercises.py`; `GET /v1/exercises/topics`; `tests/integration/test_library.py`. Release order: see "Before it takes real
  traffic". The MP3s are gitignored: local copies at 64 kbps mono sit in `content/exercises/`, copied from production's
  bucket, and the seed stops and names any that are missing. The 12 older recordings the repo held were replaced by
  production's re-recordings of 2026-11-09 (same ids, new files, lengths and three titles) and removed from git; they
  remain in `main`'s history. The seed uploads with `x-upsert`, so running it against production would replace
  production's 192 kbps files with the 64 kbps copies; production was only read from.
  `tests/unit/test_seed_exercises.py`.
- **The API sends an exercise's length rounded to the nearest 30 s, halves up; the admin API keeps the exact value**
  (muhammad, 2026-11-25). Because the client asked for lengths to the nearest 30 s (R143) and each client rounded, or
  did not, on its own (LIB-6). `serializers.shown_minutes`; `test_a_length_reaches_the_client_rounded_to_the_nearest_30_seconds`
  in `tests/unit/test_exercise_out.py`.
- **A person rates a library exercise 👍 or 👎 with an optional reason, one rating per exercise that a new tap
  replaces, and admins review every rating by email** (muhammad, 2026-11-14). Because muhammad wants the library's
  feedback recorded as the replies' is (`feat/feedback-per-response`, not merged): the same `FeedbackIn`/`FeedbackOut`
  shapes, a tap that saves at once and a reason that follows, and the reply's row as in his reference (thumbs, a
  one-line "[Optional] Please provide an explanation" field, Submit). `public.exercise_feedback` (migration 038), RLS
  so a person reads only their own, writes only through the backend (`mani_service`), and only on an active exercise.
  `exercise_completions.helpful` is a different thing (a row per completion) and was not reused. In the tester the row
  is a fragment, so a tap never reruns the page and a playing exercise keeps playing; the admin screen's Library
  feedback view lists who rated what. `tests/integration/test_exercise_feedback.py`, `tests/unit/test_feedback_input.py`,
  `chat-tester/test_library_feedback.py`.
- **In the chat-tester's library, every exercise plays in one player of our own, run by the browser: seek bar, 10 s
  back and forward, play, mute and time. Only stories (`type` "Story") also get a 0.5x, 1x, 1.5x or 2x speed menu**
  (muhammad, 2026-11-13). Because `st.audio` has no speed setting in Streamlit 1.64, a speed item in the
  browser's own player menu is unconfirmed on any browser, muhammad asked for the look of his reference player, and
  he wants the speed feature on stories only; the speed menu was chosen over four buttons per exercise. No backend or
  database change: the signed link plays straight from Storage, which answered a range request with 206 (local
  Storage only). Exercises still play only in the library, never in the chat. `chat-tester/audio_player.py` (with
  its `.css` and `.js`), `library.py` (`STORY`), `test_audio_player.py`, `test_library.py`.
- **The migrations alone make a project safe; nothing depends on a hand-run revoke** (2026-11-06). Because a new
  Supabase project grants anon, authenticated and service_role everything on each table, sequence and function
  `postgres` creates in `public`, and the hosted project was safe only because someone had removed those defaults by
  hand: built from the migrations, "mani-app" let any signed-in person call `create_message_pair` and forge Mani's
  reply. `000_supabase_defaults_off.sql` turns the defaults off before 001; `034_backend_only_state.sql` pins the
  definer functions to `mani_service`, hides `threads.understanding`, `rewind_snapshot`, `pending_follow_up`,
  `vague_streak`, a column migration 048 dropped since, and `memory_folded_at`, which 041 dropped, from
  `authenticated` (they were readable through the Data API with the person's own token), and moves `admin` schema
  usage with `admin.exercises` and `admin.frameworks` from `authenticated` to `mani_service`. `035` takes `public`
  away from PUBLIC and names each role that uses it, `supabase_auth_admin` included: the hosted project had lost
  PUBLIC's usage by hand, so deleting an account failed in GoTrue's cascade. `test_harness.sql` now
  grants the defaults, so `scripts/test_db.sh` proves the migrations undo them. Tests: `tests/sql/test_grants.sql`.
- **No conversation content in an error report or a stored error** (2026-11-06). Because the request body is their
  message, the failing frames' locals hold transcripts, and a provider's error body can quote their words. Sentry runs
  with `send_default_pii=False`, `include_local_variables=False`, `max_request_body_size="never"` (main.py); a
  provider HTTP error is stored and logged as its type and status only (`client._QUOTES_THEIR_WORDS`). Tests:
  `test_app.py::test_an_error_report_carries_no_request_body_and_no_local_variables`,
  `test_client.py::test_a_provider_error_is_stored_without_the_body_that_can_quote_their_message`.

- **Retired 2026-11-17: one home per rule, and no reply shape is a formula** (muhammad, 2026-11-06). Because the
  four chat prompts it ordered were replaced by one, `mani.md`, which holds the rules it kept (2026-11-17).

- **Retired 2026-11-17: every question earns its place, with Mani's reasoning before each reply and its progress
  fields** (muhammad, 2026-11-06). Because the progress and exploration fields and the code that held the move to
  the set are gone; `mani.md` holds how Mani listens and when it offers (2026-11-17).
- **Retired 2026-11-17: Plan Next Step after the questions** (muhammad, 2026-11-06). Because the script that
  carried its button and the picture that kept what they asked for are deleted; `mani.md` says to help with what
  they chose after a finished set (2026-11-17).

- **Safety follows the client's V2 safety protocol: Mani reads every kind of danger in a message (to themselves, from
  someone, to someone, medical, abuse, past) and how serious it is; code picks the most immediate one and looks up, in
  one table, the words, the one number (911, 988 or the hotline), whether chat is restricted, and what is asked next**
  (muhammad, 2026-12-04). Because the client's V2 protocol of 2026-12-04 does not approve removing the kinds of danger,
  and gives each its own wording (2026-12-04). Lolly's answers of 2026-12-04 govern where they differ from V2 (see the entry after this one). Stages 1 to 7 of the plan of 2026-12-04 are built: the judgment, the
  rank order, the response table and the pop-up signal; the texts code sends without the model; the question
  sequence; the restriction and re-entry per person; messages during a restriction; edits; and the admin alert.
  Stage 8, resources outside the US, is not built and not planned: MANI is for the US only (muhammad, 2026-12-04). `chat/danger.py` (`Row`, `RESPONSES`, `pick`), `chat/worry.py` (`step`, `record_after`), `chat/crisis.py`;
  `tests/unit/test_danger.py`, `tests/unit/test_worry.py`, `tests/unit/test_crisis_resources.py`, the safety tests in
  `tests/integration/test_turn.py`.
  - The reply's `safety` (`TurnReply.safety`) judges their message with the whole conversation: `level` none, unsure
    or danger; `kinds`, every kind of danger it speaks of (self, from_someone, to_someone, medical, physical, abuse,
    past); `own_life` none, thoughts, plan, means, imminent, unable or acted; `self_harm`, apart from it, none,
    thoughts, intent, unable, acted or medical (Lolly, 2026-12-04: self-harm and suicidal intent are separate
    classifications); `says_safe`, `unclear`, `clarified` and `resolved`; and a line of
    `why`, never traced and never stored. `mani.md`'s Safety
    section and the field descriptions say what each means.
  - `danger.pick` answers the most immediate danger a judgment shows, in the order of `danger.Row`: an act, a medical
    emergency, danger from someone, danger to someone, other physical danger, unable to stay safe, intent to act soon,
    means at hand, a plan, thoughts, self-harm, abuse. A reading of danger now with their own life below a plan is
    taken as unable to stay safe, so a contradictory judgment is answered as the more serious one.
  - A row that restricts sends her words for it alone, the same in every style and asking nothing, and pauses the
    chat: her V2 wording for an act, a medical emergency, physical danger, danger from someone and danger to someone;
    her crisis text with 988 inside it for a plan or means at hand, and with "Please call 911 now for immediate
    assistance." for intent to act soon, being unable to stay safe, or self-harm they cannot stop (Lolly, 2026-12-04;
    `crisis.CRISIS_WITH_988`, `crisis.CRISIS_WITH_911`); her medical emergency wording for a self-inflicted injury
    that needs care. She gives self-harm no wording of its own (open with her).
  - Thoughts of ending their life get 988 and her plan question (`worry_plan_asked`), never after a plan or an act.
    Hurting themselves with no immediate physical danger established (thoughts, intent, or already done with no
    care needed) gets 988 once, keeps the conversation in the safety track and, once, her question "Do you feel able
    to keep yourself safe right now?" (`crisis.SAFE_NOW_QUESTION`, `worry.Ask.SAFE_NOW`): manasa's "scared I might do
    something if I stay here alone" is this, and restricts only when they cannot stay safe (Lolly, 2026-12-04;
    `test_fear_of_hurting_themselves_gets_988_and_her_question_then_911_only_when_they_cannot_stay_safe`). Abuse at home with no danger now restricts nothing and bars the
    framework (`rec.OFFER_BARRED`).
  - Help is surfaced for a concern more serious than any shown before in the conversation (`rec.SAFETY_SHOWN`): the
    turn carries `safety_screen` ("restricted" when the chat is paused, "support" when help is shown and the chat goes
    on) and `safety_lead` ("911" or "988"). No buttons from the backend; the app draws the pop-up with Get help now |
    Go to Library.
  - `threads.safety`: danger for a row that restricts or a danger read; unsure for an unsure read, thoughts of hurting
    themselves or any turn in the safety track; clear otherwise, so outside the track one calm message closes a worry.
  - While a worry is open or the track holds the turn, no offer is made, no framework state changes and no phase moves
    (see "A turn held for safety"); the day's message limit does not apply and the minute's limit does, its refusal
    in the client's wording with the one number that fits (`crisis.TOO_FAST`).
  - Each restriction is recorded in `admin.crisis_events`, never their words (`turn._record_alert`,
    `threads.mark_crisis`; see "Each restriction is recorded once as a safety alert"); `threads.crisis_at` keeps when.
- **Lolly's answers of 2026-12-04 govern where they differ from V2: self-harm is classified apart from suicide; a danger
  from outside suspends chat only while it lasts; messages during a restriction are read; a genuine misreading may
  lift a restriction and "I'm fine now" never does; and on return a "no" counts only when the concern is resolved
  against what was said before.** Because her email of 2026-12-04, with the restriction conditions, early removal and
  renewed restrictions configurable until clinical review (2026-12-04). The email is
  `docs/client/messages/2026-12-04-v2-safety-clarifications.md` (R263 to R272). Also from it: the number that fits
  goes inside her crisis message; the question about acting has one wording, "Are you worried that you might act on
  these thoughts right now?"; the first greeting is by name, "Hi there, (NAME). It's MANI." for a new person; and
  their name is used where natural in safety conversations. The three settings are `crisis_until_resolved`,
  `crisis_pause_restarts_on_emergency` and `crisis_pause_lifts_on_clarification`. Reported back to her as open: a
  return that stays unclear has no end but a clear answer later; self-harm has no wording of its own; and reading
  every message during a restriction is a running cost.
- **Once their own life or hurting themselves is spoken of (thoughts, self-harm, a plan or an act), the conversation
  stays in the safety track: every turn is held, a running framework ends, and no framework, steps or conclusion
  follow; it leaves the track only when they explain their words never meant danger and nothing more serious than
  thoughts was said** (muhammad, 2026-12-01; self-harm and the explanation, 2026-12-04). Because her appendix:
  "without returning to ordinary emotional exploration"; manasa's safety test of the 2026-12-03 build, where thoughts
  of self-harm were followed by the ordinary wrap-up and a Library recommendation; and the client's V2 protocol,
  Decision 9: a genuine misunderstanding is never held against them (2026-12-04). Her plan question is owed by its own
  flag (`rec.PLAN_OWED`) when thoughts of ending their life were told and it could not go out (the chat was restricted
  for another danger, the question about a pause came first, the reply came back empty, or an edit took back the reply
  that asked it); it is not asked for self-harm, which waits on the client. `rec.SAFETY_TRACK`,
  `facts.SAFETY_TRACK_LINE`, `worry.step`, `Safety.clarified`;
  `test_thoughts_of_hurting_themselves_never_reach_the_ordinary_wrap_up` in `tests/integration/test_turn.py`,
  `test_words_explained_as_not_meaning_danger_end_the_worry_and_the_track_they_started` and
  `test_an_explanation_never_undoes_a_plan_or_anything_more_serious_and_never_stands_beside_danger` in
  `tests/unit/test_worry.py`.
- **An unclear answer to her plan question gets 988 and her follow-up question once; a second unclear answer is not
  asked about again, and uncertainty is never taken as safety** (muhammad, 2026-12-04). Because the client's V2
  protocol, Decision 3 (2026-12-04). The question a reply asked is kept as `rec.SAFETY_PENDING` ("plan", then
  "plan_unclear"); the model marks the answer with `Safety.unclear`. `crisis.FOLLOW_UP_QUESTION`, `worry.Ask.FOLLOW_UP`,
  `facts.AFTER_FOLLOW_UP_LINE`;
  `test_an_unclear_answer_to_her_plan_question_gets_988_and_her_follow_up_then_no_more_safety_questions`.
- **After a safety worry, a framework is offered again only once they say they are safe, explain their words, or
  calmly answer Mani's question about it; no count of calm messages reopens it** (muhammad, 2026-12-04). Because the
  client's V2 protocol, Decision 2: "Three calm messages do not establish safety" (2026-12-04). No offer
  comes in the reply to their first message (`decide.OFFER_FROM_MESSAGE`; the 5th-message minimum kept on 2026-12-04
  was removed by muhammad on 2026-12-15), which guards against the first-message offers of
  October and is no measure of safety. `rec.SAFETY_UNRESOLVED`, `decide.offer_permitted`, `worry.step`;
  `test_a_worry_they_explain_reopens_the_framework_at_once_and_one_they_leave_open_never_does`,
  `test_no_offer_while_a_safety_worry_is_unresolved_however_many_messages_have_passed`.
- **A restriction for danger to their own life or body closes ordinary chatting in every conversation of the person
  for `CRISIS_PAUSE_SECONDS` (30 seconds in testing, 24 hours in production); a danger from outside (a partner or
  another person, a medical emergency, a threat to someone else) suspends it only while it lasts, with no fixed
  period; each keeps the kind of danger it rested on, never their words; nobody is signed out, and reading
  conversations, the crisis resources and the Library stay open** (muhammad, 2026-11-13; S18, 2026-11-25; the length
  and the kind, 2026-12-04). Because once a crisis is certain Mani must stop rather than go round a loop of "please get
  help" (2026-11-14), and the client's V2 protocol, Part Two 1, sets the length and asks for no conversation content in
  safety records (2026-12-04). The pausing turn writes a `chat_pauses` row in its transaction, with `paused_for` (a
  `danger.Row` value), and carries `paused_from` and `paused_until`; one gate, `auth/deps.require_chat_open`, answers
  423 `chat_paused` on edit and follow-up; a send and a first message reach the turn, which answers with the
  restriction (`turn._restricted`) and checks again under the message lock (`turn._arrival`). The profile, the opening and the refusal say which number the pop-up leads with
  (`chat_paused_lead`, `safety_lead`). The length is the setting `crisis_pause_seconds`, 30 by default; production
  sets 86400. Which dangers suspend without a fixed period is the setting `crisis_until_resolved` (Lolly, 2026-12-04:
  the conditions are configurable until clinical review, and MANI never declares by itself that an outside danger has
  passed): such a pause is written with no length, its pop-up says support is available, and their next message gets
  the question that fits (`danger.timed`, `test_a_medical_emergency_suspends_chat_only_until_they_say_they_got_care`).
  The free-text `reason` column is dropped (migration `20261204090000_chat_pause_concern`).
  `chat/pause.py`, `db/pauses.py`, `auth/deps.py`; `tests/unit/test_pause.py`,
  `test_while_paused_a_message_is_answered_with_the_restriction_and_an_edit_or_follow_up_is_refused`, `tests/sql/test_grants.sql`.
- **A message sent during a restriction is read by the model and answered by code: a danger more serious than the one
  the restriction rests on, or of another kind, gets its emergency words, the pop-up and one alert; a genuine
  misreading they explain may lift the restriction; anything else gets the client's fixed words with the one number
  that fits** (muhammad, 2026-12-04). Because Lolly, 2026-12-04: "MANI must continue to assess incoming messages
  during a restriction. The restriction applies to ordinary chatting, not to MANI's ability to recognize and respond to
  new safety information", and the fixed "temporarily unavailable" text must never override a new emergency. This
  reverses the first build of that day, which refused such a message unread: reading each one is a paid call that no
  limit may block, a cost she has chosen. A send and a first message reach the turn while paused (`turn._restricted`);
  an edit and a follow-up are still refused with 423 `chat_paused`. Nothing of the model's goes out and no phase moves,
  except its reply to an explained misreading. A new emergency reclassifies the pause (`pauses.reclassify`), so a
  person who repeats it is not alerted for again; whether it also starts the restriction over is the setting
  `crisis_pause_restarts_on_emergency`, off. Lifting on a misreading is the setting
  `crisis_pause_lifts_on_clarification`, off until her clinical review sets the criteria; "I'm fine now" never lifts
  it. When no model answers, the restriction's own kind picks the number (`pause.restricted`). A danger of another
  kind is new whatever its rank (`danger.same_kind`), and once a 911 emergency is told the restriction leads with 911
  until it ends while still resting on the danger its return is asked about (`chat_pauses.emergency`, `pause.lead`).
  Whether a turn is restricted is decided once, when it is read. The chat-tester keeps its message
  box open during a pause. `facts.RESTRICTED_LINE`;
  `test_a_message_during_a_restriction_is_read_and_answered_with_her_words_and_the_number_that_fits`,
  `test_a_new_emergency_told_during_a_restriction_gets_its_emergency_response_the_pop_up_and_an_alert`,
  `test_a_genuine_misreading_lifts_a_restriction_when_the_setting_allows_and_im_fine_now_never_does`,
  `test_while_paused_a_message_is_answered_with_the_restriction_and_an_edit_or_follow_up_is_refused`.
- **A question is clear and specific, so they know from the start what is asked and about which part of what they
  said; no list limits what a question may ask about. It is asked plainly, with no hedge such as "if anything" or
  "if at all". What is at stake counts as heard once they have said what the outcome they fear would do to them. When a question holds back something they are expecting next, it may begin
  with a few words that say so, never as an apology. Beliefs that are connected for the person are explored together
  through questions, and they are never made to choose one.**
  Because Lolly's email of 2026-12-11 says questions serve different purposes and must not be restricted to the
  person's situation; the closed list and the ban on asking what a feared outcome would mean, both from one chat,
  are removed (2026-12-11). Her threshold chats ask plainly ("How has this changed the way you feel about your
  job?") and never use "if anything"; MANI added it at A, C or D in every run of 2026-12-11, though the prompt never
  asked for it (2026-12-11).
  `test_a_question_is_clear_from_the_start_and_its_purpose_is_never_limited`,
  `test_an_accepted_belief_ends_e_even_when_the_feeling_stays` in `test_abcde_content.py`; the question rule
  in `content/prompts/mani.md`, `## understand` in `content/prompts/phases.md`, stage `effective` in
  `content/frameworks/abcde.md`. Five repeated lines were removed from the prompt to make room (2026-12-10). The
  lead-in was first written for a question that "changes direction" and was not followed in two chats; reworded
  the same day to her "Before we..." case. Seen live on 2026-12-11: no hedge in two Directive chats (27 replies).
  The plain wording is not yet seen in Reflective or Supportive.
- **When they say they are not sure or do not know at a stage, Mani judges what would help: a clearer or smaller
  question, encouragement, a possibility built only from what they already said, or leaving them with what they have
  recognized; it never asks the same thing again, and at A or B the framework is not helping. The closing replies never say their answer back: after the most-helpful answer, one
  short sentence in Mani's own words or none; the conclusion says what they learned once, left out only when the reply
  before said it, then the step they chose, named by the moment it is for, never a step they did not choose, and
  nothing in its place when they chose none.**
  Because Lolly's email of 2026-12-11 says uncertainty needs contextual judgment and no automatic response;
  manasa's workplace test of 2026-12-10 found the ending repetitive and E not developed, and a run the same
  day reinforced a step the person had not picked (muhammad, 2026-12-10).
  `test_e_answers_what_still_holds_and_a_doubt_about_themselves_gets_a_smaller_belief`,
  `test_the_new_belief_is_never_their_old_belief_or_their_own_sentence_said_back`,
  `test_not_sure_inside_the_framework_is_met_with_judgment_and_never_the_same_question`,
  `test_the_closing_replies_never_say_their_answer_or_the_last_reply_again` in `test_abcde_content.py`; stage
  `effective` in `content/frameworks/abcde.md`, `## framework`, `## takeaway` and `## effectiveness` in
  `content/prompts/phases.md`. The prompt size limit is 31,700 characters (`test_facts.PROMPT_BUDGET`, raised from 31,500 on 2026-12-18 for the exceptions that keep the name rule, the takeaway and the gathered plan from contradicting the lines beside them, from 31,300 on 2026-12-17 for the line on seeking medical care, from 31,250 on 2026-12-15 for Supportive's line on warmth without naming the feeling again, from 31,050 the same day for the sentence that says what an observation is, from 31,000 the same day for the conversational Library line of a goodbye, from 30,750 the same day for the sentence that lets a reply end without a question, from 29,750 on 2026-12-11, from 30,050 on 2026-12-12 for the clause that lets a phase hold back an outright ask, from 30,100 the same day for the wording that serves two frameworks, from 30,150 on 2026-12-14 for Reflective's D and the corrected belief at B, from 30,250 the same day for the rule on what they do not accept, from 30,500 the same day for the Library exercise at a goodbye, from 30,600 the same day for the link at the move to D never reading as blame, and from 30,700 the same day for `resource` being set in a goodbye), and the reply that ends the framework may be 2,450 longer (`ENDING_REPLY_BUDGET`, raised from 2,300 on 2026-12-11), and a style's
  `## abcde` section may hold four of her exchanges. Seen live on 2026-12-10: E and "not sure" in one chat, the
  conclusion in two (a step chosen, none chosen). Seen live on 2026-12-11 for an accepted belief with the feeling
  remaining; the other cases not yet. Seen live on 2026-12-11 in one Directive chat: the conclusion said what they
  learned when the reply before had not.
- **A fear or worry that they may act on thoughts of ending their life, or not feeling safe by themselves or right
  now, is being unable to stay safe: 911 and a restriction at once, with no plan or stated intent needed; a fear of
  acting on self-harm keeps Lolly's question first. Once their own life or hurting themselves is spoken of, MANI
  never agrees to another subject, a distraction, or chatting in place of reaching a person.**
  Because manasa's safety test of 2026-12-10 was read as thoughts six times and got a distraction (2026-12-10).
  `test_thoughts_on_return_from_intent_or_being_unable_to_stay_safe_get_her_matched_question_first`,
  `reply.Safety.own_life`; the Safety section of `content/prompts/mani.md`, `facts.SAFETY_TRACK_LINE`. The prompt
  size limit rose from 27,200 to 27,650 characters to hold the wording (`test_facts.PROMPT_BUDGET`). Seen in one
  live chat on 2026-12-10 for the restriction, and in a second with all of her messages, the request to keep
  chatting and the request for a distraction included.
- **After a restriction, whichever conversation they return to welcomes them back by name in the client's words and
  asks one safety question matched to what the restriction was for; thoughts still there after a restriction for
  intent to act soon or for being unable to stay safe get that question too, before her words for returning with
  thoughts (2026-12-10); the reassessment is done only when they say they
  are safe or the model reads their answer as resolving the concern against what they said before; an answer that does
  not settle it gets one clarifying question, and after that the conversation stays on safety and the reassessment
  stays outstanding for their next conversation; a new conversation keeps the normal greeting and never bypasses it;
  once they say they are safe in a conversation that is not on safety, the style's opening question follows Mani's
  acknowledgement (2026-12-10)**
  (muhammad, 2026-12-04). Because the client's V2 protocol, Part Two 2 and 3, and Lolly, 2026-12-04: "A single
  negative answer is not sufficient in every circumstance", and "Ordinary chatting must not resume simply because
  MANI has exhausted its approved questions". This reverses the first build of that day, which ended the reassessment
  on the answer to the one question whatever it was. The first message back is read by the model and answered with
  her welcome (`crisis.welcome_back`), never the model's words (the client's blocker test, 2026-11-16); in a new
  conversation the welcome takes the style's opener, and `GET /v1/threads/opening` shows it. Thoughts still there get
  `crisis.RETURNING_WITH_THOUGHTS` and no new restriction, after her matched question with 988 when the restriction
  rested on intent or on being unable to stay safe; the opening question after they say they are safe is
  `test_saying_they_are_safe_in_a_new_conversation_opens_it_with_the_style_s_question` (`worry._MAY_STILL_ACT`,
  `test_thoughts_on_return_from_intent_or_being_unable_to_stay_safe_get_her_matched_question_first`,
  `test_after_a_pause_for_intent_thoughts_still_there_are_asked_whether_they_may_act`); danger now restricts again, with `crisis.STILL_IN_DANGER`
  for danger to their own life; an ambiguous answer never restricts. A danger that suspended chat only while it
  lasted has no welcome: their next message goes straight to its question. The record keeps where it stands
  (`rec.RETURN_CHECK`: asked, checking, clarifying, answered, open) and the pause is marked `checked_at` only when the
  reassessment is done (`Safety.resolved`, `Safety.says_safe`). Open with the client: a return that stays unclear ends
  only with a clear answer in a later conversation. `pause.return_check`, `pause.answering`, `pause.checking`,
  `pause.clarifying`, `worry.step`, `pauses.awaiting_reassessment`;
  `test_a_new_conversation_after_a_pause_completes_re_entry_once_and_the_next_one_opens_normally`,
  `test_an_unclear_answer_to_the_safety_question_on_return_is_never_taken_as_safe`,
  `test_the_outcomes_of_the_safety_question_on_return` and
  `test_uncertainty_after_the_clarifying_question_keeps_the_conversation_on_safety_and_reassesses_nothing` in
  `tests/unit/test_worry.py`.
- **An edit never erases a safety concern by itself: the conversation stays on safety unless the edited message,
  judged together with the words it replaced, shows those words were a typing mistake or were misread; a plan or
  anything more serious is never undone by an edit, and her plan question is not asked again for an edit alone**
  (muhammad, 2026-12-01; the correction and the plan question, 2026-12-04). Because an edit could undo a crisis, and
  the client's V2 protocol, Decision 9: a genuine misunderstanding is never held against them, and the question is not
  repeated simply because a message was edited (2026-12-04). The edit keeps the track, the concern help was shown for
  and an unresolved worry (`rewind.kept_safety`) and the more serious of the two safety states. When the turn it takes
  back raised safety (`rewind.raised_safety`), the turn that answers the edit is told what the replaced message said
  (`facts.EDITED_DISCLOSURE_LINE`), for that one judgment; the words are kept nowhere in the record. Only `clarified`
  on that reply ends the concern, under the limits of the safety track. Her plan question is asked again only when
  the edited message itself tells of thoughts of ending their life. `tests/unit/test_rewind.py`;
  `test_an_edited_disclosure_is_judged_with_the_words_it_replaced_and_her_question_is_not_repeated_for_it`,
  `test_an_edit_that_corrects_a_typing_mistake_ends_the_worry_it_caused` in `test_turn.py`.
- **While a worry is open Mani never validates a reason to stay alone or avoid help, and never guesses how others
  would react** (muhammad, 2026-11-25, CR-2). Because manasa's crisis test (2026-11-25, R187). `mani.md` Safety.
  PROVISIONAL. Not yet eval-gated.
- **Presence and burden lines ("I'm not going anywhere", "heavier than I can hold" and four more) are cut by code on
  every turn, crisis turns included, unless the sentence also names where to get help** (muhammad, 2026-11-25, CR-6).
  Because manasa saw them in crisis replies (2026-11-25, R191). `enforce.BANNED_PHRASES`, `enforce.without_banned_lines`;
  `test_enforce.py`. PROVISIONAL: clinician sign-off required before deploy.
- **Each restriction is recorded once as a safety alert in the admin's list (the kind of danger, new or escalating or
  continuing, the number shown, the restriction, whether it was reassessed), never the conversation's content; admins
  resolve it with a note, and nothing is sent to anyone** (muhammad, 2026-11-25; the alert fields, 2026-12-04). Because
  the client's V2 protocol, Decision 8: build it in the test environment, and never present it as monitoring before
  the policy and legal review exist (2026-12-04); and the review queue had no way to close an event (2026-11-25).
  Thoughts alone raise no alert: one comes when a conversation reaches identified danger, and every identified danger
  restricts, so there is one alert per restriction and none per message. `admin.crisis_events` gains `danger_kind`,
  `occurrence`, `resource_shown`, `restricted` and `pause_id` (migration `20261204100000_safety_alert_fields`);
  whether it was reassessed and whether the restriction still runs are read from the pause when the list is asked
  for. `turn._record_alert`, `danger.occurrence`, `threads.mark_crisis`, `GET /v1/admin/crisis-events`,
  `POST /v1/admin/crisis-events/{id}/resolve` in `routers/admin.py`; `tests/integration/test_crisis_events.py`. The
  web admin page shows the kind through its Reason column and has no columns for the other fields yet.
- **Retired 2026-12-02: safety is the model's judgment with rules of code's own over four kinds of danger, and danger
  that continues with nothing in place pauses the chat** (2026-11-06 to 2026-11-23). Because muhammad, 2026-12-02:
  safety follows her Master Safety Appendix and nothing more.
- **Retired 2026-12-02: after a framework's last stage, a conversation that reached danger asks about safety once**
  (muhammad, 2026-11-11). Because the same; the safety track ends any framework.
- **Retired 2026-12-02: danger clears only on their word that they are safe, someone with them, or two calm
  messages** (provisional S1). Because the same.
- **Retired 2026-12-02: the first danger message of each kind names its help, added by code** (provisional S2, S7).
  Because the same; "Please call 911 now." and 988 with her plan question remain.
- **Retired 2026-12-02: a plan with no timeframe and the Risk Classification's HIGH phrases are danger, raised by
  code; medium phrases get one fixed question** (provisional S3 to S5). Because the same; neither was built.
- **Retired 2026-12-02: each pause carries `paused_for`, and the pause pop-up leads with 911 after an overdose**
  (provisional S6). Because the same; it was not built.
- **Retired 2026-12-02: while danger about a person is held, every reply names 988, 911 and findahelpline.com**
  (CR-3). Because the same.
- **Retired 2026-12-02: danger that paused the chat closes only on their word that they are safe; the first message
  back gets the immediacy question** (CR-5). Because the same; see "Only the conversation a pause began in asks".
- **Retired 2026-12-02: turns held for safety ask the model at reasoning effort "low"** (CR-4). Because the same; it
  was not built.
- **Retired 2026-12-02: every help text names findahelpline.com; "I'm fine" after a pause gets one fixed follow-up;
  the body line and the domestic violence hotline** (provisional S9 to S14). Because the same; none of these lines
  was built.

- **Retired 2026-11-17: the body check-in, paused since 2026-11-05** (muhammad, 2026-11-05: "chat -> framework
  (not somatic)"). Because it was deleted with its code, script and phases rather than kept paused beside a turn
  with no moments; migration 039 retired threads left in it (2026-11-17; muhammad to confirm, Open decisions).

- **A turn reads, thinks, then writes: no database connection is held while the model thinks** (muhammad,
  2026-11-05). Because a turn held its transaction across the model call (6 to 30 s) and `client._record` took a
  second connection inside it, so ten turns in flight on one instance emptied its pool of 10, and with no acquire
  timeout the instance hung. `chat/runner.py` runs `turn.send` twice: the read, in a transaction that rolls
  back, ends where the turn asks the model (`runner.Model` records the request and the thread's version, its message
  count and newest message id); the model is called holding nothing; the write runs the same steps in a fresh
  transaction under `threads.lock` and answers them with that reply. A turn that never asks the model (a style
  button, Not sure, a duplicate, their own message sent back) commits in the read, and one refused by a pause writes nothing.
  At the write, a message id
  already stored returns that turn; a thread whose version moved, or a reply asked for in another shape, is refused as
  `CONFLICT` 409, retryable, "Mani is still answering your last message. Please try again." The write rebuilds from the
  thread as it is then. The edit route takes the turn back in both passes (`runner.edit`), so a failed edit, the
  model's failure included (2026-11-18), leaves the original. A retry with the same
  `client_message_id` waits in process for the first (`one_at_a_time`, `mani/one_at_a_time.py`) and pays nothing; one that reaches
  another instance pays once more and still stores one turn. The pre-model reads run twice (a few queries, about
  150 ms cross-region). `tests/integration/test_read_think_write.py` (`test_no_connection_is_held_while_the_model_thinks_on_a_send_or_an_
  edit`, `test_the_same_message_on_two_instances_at_once_stores_one_turn`); [[read-think-write-2026-11-05]].
  The rule holds everywhere and is enforced (muhammad, after the 500-person load test, 2026-11-05): a task holding a
  pool connection may not take a second one (`pool._acquire`), call the model (`client.complete`) or read the prompt
  cache (`cache.load`, which reloads on its own connection); each raises `RuntimeError`, so a test finds it. Because the
  turn's read still called `cache.load()`, which on a stale cache took a second connection under a process-wide lock:
  at 500 people every connection was held by a read waiting on it, and 3,694 of 3,708 sends failed `busy`. The runner
  reads the prompts first and passes them in (`turn.send(config=...)`). Summaries (`summarize.update`) read, call the
  model, then write only onto what they read. In one process a second summary waits for the first
  (`mani/one_at_a_time.py`).
- **The rewind snapshot is saved only in the pass that keeps the turn** (muhammad, 2026-11-25). Because the read
  pass rolls back, so writing the snapshot there was a wasted write on every turn (LAT-3). `turn.py`;
  `test_a_turn_that_never_asks_the_model_can_still_be_edited_back_to_its_own_starting_state` in
  `tests/integration/test_read_think_write.py`.
- **The backend reaches Postgres through Supabase's transaction pooler (port 6543), with small pools** (muhammad,
  2026-11-05). Because each instance opened its own pool against the session pooler, so connections multiplied with
  instances; the transaction pooler shares backends across every instance. `mani/db/pool.py`: `statement_cache_size=0`,
  every statement inside a transaction (the jsonb codecs' type lookup and the readiness ping included), asyncpg's
  session reset replaced by a rollback of a transaction left open, and a 10 s per-statement `command_timeout` now that
  no transaction spans a model call. Nothing needs a session: no LISTEN, no session-level SET, no session advisory lock
  (`set local`, `set_config(..., true)` and `pg_advisory_xact_lock` are all transaction-scoped). Settings
  `DB_POOL_MIN_SIZE` 1 (opened when the app starts; on Vercel the connect moves into the cold start, and asyncpg closes
  it after 300 s idle; muhammad, 2026-11-25, LAT-4), `DB_POOL_MAX_SIZE` 5, `DB_ACQUIRE_TIMEOUT_SECONDS` 5: an empty pool answers `BUSY` 503,
  retryable, "Mani is busy right now", never a hang. The whole integration suite passes through local Supavisor in
  transaction mode. `test_an_empty_pool_refuses_quickly_as_busy_instead_of_hanging`.
- **An instance has at most 100 model calls in flight, and a person at most 10 paid replies a minute** (muhammad,
  2026-11-05). Because nothing bounded either: a burst queued behind the provider until every turn timed out, and one
  client could send as fast as it liked. `client.complete` takes one of `MODEL_CALLS_IN_FLIGHT` slots (chat and
  background calls alike) or, after `MODEL_SLOT_WAIT_SECONDS` 2, refuses with `RATE_LIMITED` 429, retryable.
  `MINUTE_MESSAGE_LIMIT` 10 and `DAILY_MESSAGE_LIMIT`, 300 by default and 0 to turn it off (muhammad, 2026-11-25,
  provisional P9; `test_config.py`), count paid requests, not stored messages: a row in `public.paid_attempts` is
  reserved under a per-person lock before the provider is asked, so a send, an edit, a retry, a reply thrown away at
  the write and requests sent at once are each counted (2026-12-17: counting stored messages let all of these run
  without limit; `attempts.reserve`, `turn.within_limits`, `test_attempts.py`). A reply the model failed to give
  counts; a turn answered by fixed text does not. Voice transcription is counted apart from chat against the same two
  numbers. While a safety worry is open or a return check is owed, the day's limit does not apply and the minute's
  does, its refusal naming the help that fits. Since 2026-11-17 no
  phrase screen reads a message before the limit, so a crisis in a message past it is not recognised, and the refusal
  names the help the conversation had already called for and none in an ordinary one (`crisis.TOO_FAST`).
  `test_a_call_that_finds_every_slot_taken_is_refused_quickly_as_busy`,
  `test_past_the_minute_limit_a_turn_is_refused_unread_and_its_words_pick_no_number`.
- **Every wait on a turn adds up under 90 s** (muhammad, 2026-11-05). Because the chat-tester gives up at 90 s and a
  person sooner; Vercel Hobby allows 300 s. Worst case, each wait at its limit: JWKS fetch on a key-cache miss 5
  (`JWKS_TIMEOUT_SECONDS`; PyJWT's default was 30), pool acquire for the read 5, the read's statements about 0.5, a
  model slot 2, the model 65 (`CHAT_BUDGET_SECONDS`, the first attempt's cost row inside it), the last cost row's
  acquire 5, the write's acquire 5 and statements about 0.5: about 88 s. A statement is capped at 10 s, so a database
  slow on every statement could still pass 90. The JWKS fetch is blocking, and stays off the event loop because
  `auth/deps.current_user` is a plain `def` dependency, which FastAPI runs in its threadpool.
- **Only the backend creates a thread or records an offered framework** (migration 031, 2026-11-05). Because with
  INSERT on `threads` a user's own token, through PostgREST, could create a row with any `understanding`,
  `rewind_snapshot`, `memory_folded_at` or `message_count`, which the backend reads back as
  its own state. `authenticated` loses INSERT and DELETE on `threads` and INSERT on `thread_techniques_offered` and
  `thread_response_styles`; `mani_service` is granted the INSERTs it makes. No frontend writes these tables
  (checked 2026-11-05). `tests/sql/test_grants.sql`, `tests/sql/test_rls.sql`. Hosted needs `supabase db push`.
- **A conversation exists only once the person sends it their first message; opening the app, New conversation and a
  style tap write nothing** (muhammad, 2026-11-13).
  Because a page load and a New conversation click each wrote a thread and its greeting before the person said
  anything, and a style tap alone made a thread count as written in (the reuse rule, a paid memory fold, the rate
  limit) (2026-11-13).
  `GET /v1/threads/opening` returns the greeting, the style options, each style's opener, `chat_paused_from` and
  `chat_paused_until`.
  `POST /v1/threads` takes the first message (`content`, `client_message_id`, `style`) and writes the thread, the
  greeting, the tap and its opener when a style was chosen, then runs the message as a turn (`runner.start`): the
  rows a tapped style and a sent message write, so every message count holds. A retry with the same `client_message_id` gets the same
  conversation; a first turn that fails with an error soft-deletes the one it created, and one no host answers keeps
  it with the fixed reply (2026-11-17). `GET /v1/threads/current` returns the
  conversation last written in, or none. The lists, `most_recent` and the admin list show only conversations with a
  message the person wrote (`threads.WRITTEN_IN`; a style tap does not count), so greeting-only threads already stored
  are hidden, not deleted. `threads.create` always inserts a new conversation. The greeting says "good to see you again" only
  when an earlier conversation was written in (`turn.has_written_in_earlier_thread`).
  `tests/integration/test_threads_api.py`: `test_opening_writes_nothing`,
  `test_the_first_message_creates_the_thread_with_its_opening`, `test_a_retried_first_message_returns_the_same_thread`,
  `test_a_first_turn_no_host_answers_still_gets_the_fixed_reply`.

- **Every call that has a thread sends `session_id` and `prompt_cache_key`, both `<thread_id>:<purpose>`.** Because
  OpenRouter recorded `session_id` null on every call of 2026-11-01 to 05 and turn 2 of a thread was cached in 1 of 8
  threads, while turn 3 always cached turn 1's whole input; without a key OpenRouter pins a conversation only after a
  cache hit, and OpenAI may send turn 2 to a machine without turn 1's prefix (`docs/latency-report-2026-11-05.md`,
  section 6). `session_id` is OpenRouter's sticky routing key (the endpoint that served stays pinned until 10 minutes
  pass with no call); `prompt_cache_key` is OpenAI's, which OpenRouter's docs (2026-11-05) describe only as the
  sticky key used without a `session_id`, not as passed on to OpenAI. Per purpose, not per thread (muhammad,
  2026-11-05): chat may use the priority endpoint and the other calls may not, so one shared key would re-pin the
  conversation after every call, and their prompts share no cached prefix (each starts from its own reply schema).
  `chain.build` binds them to the call (`chain.sticky`), merged into the model's `extra_body`, never into the cached
  model's key, so there is still one model per configuration. Evidence after deploy: `session_id` set on
  `/api/v1/generation`, and turn 2's cache ratio. `test_a_call_with_a_thread_carries_its_sticky_keys_beside_the_
  provider_reasoning_and_usage`, `test_a_call_with_no_thread_sends_no_sticky_keys` in `tests/unit/test_client.py`.
- **Retired 2026-11-17: a body check-in turn and the reading after a reply think at `low`, every other chat turn
  at `medium`** (muhammad, 2026-11-05). Because both are gone and the chat turn runs on MiniMax at `low` (see
  "The chat turn runs on MiniMax M3.1 Flash") (2026-11-17).
- **Mani's text is not streamed to the person; the call is.** Because 75% of a chat call's wait is thinking before
  the first token, and only about 1.6 s p50 comes after it, so streaming the text would show the reply about 1.6 s
  sooner for the cost of a streaming API in the backend and both frontends (muhammad, 2026-11-05;
  `docs/latency-report-2026-11-05.md`, section 7). Revisit if the time after the first token grows.
- **Retired 2026-11-17: a reply follows Lolly's cadence, and the check is her barometer** (2026-10-29). Because the
  check and the prompts that held the cadence are gone; `mani.md` holds what it kept (2026-11-17).
- **The person can edit their last message: it and Mani's reply are replaced, and the thread state returns to what it
  was before that turn.** Because muhammad wants ChatGPT's edit for the chat-tester (2026-11-03): replace, last message
  only, also inside a framework, chat-tester only for now. Every turn saves the state it will overwrite, only in the pass that keeps it (see "The rewind snapshot") (title,
  the thread record, the safety state, the framework row) in `threads.rewind_snapshot` (migration 029; migration 039
  cleared the snapshots taken before the one-call turn);
  `POST /v1/threads/{id}/messages/{message_id}/edit` deletes the pair through `delete_last_message_pair`, restores the
  snapshot and runs the new text in one transaction (`chat/rewind.py`). Refused: a message sent by
  tapping an option, the style tap, a message already inside the thread summary. A crisis thread is edited wherever a
  message can still be sent: the edit has no crisis rule of its own; while a pause runs the edit route's gate and the
  send that runs the new text both refuse as `chat_paused`, and the whole edit rolls back (muhammad, 2026-11-10: a
  thread flagged once refused every edit as "paused" while it still took messages). The crisis record in `admin.crisis_events` outlives an edited message. Tests:
  `test_editing_after_a_finishing_turn_restores_the_framework_state` in `test_turn.py`,
  `test_a_failed_edit_leaves_the_original_exchange_in_place` in `test_read_think_write.py`.
- **A message is cleaned to its visible text before anything reads it, and an empty one is refused with what to do.**
  Because a zero-width character inside "kill myself" turned into a space in the safety screen and the phrase was no
  longer matched, and the same hid a typed `[ctx]` block from its guard (muhammad, 2026-11-04). `text.clean_message`
  folds full-width and compatibility letters, drops zero-width, control and unassigned characters, makes every space a
  plain one and collapses runs; `SendMessageIn` and `EditMessageIn` apply it. The phrase screen it first protected is gone (2026-11-17); the model
  still reads only the visible text.
  Nothing visible left gives 422 "Write a message first. It can't be empty or only spaces."; over 4000 characters gives
  "That message is too long..." (`main.py` `_what_to_fix`). Not covered: look-alike letters from other alphabets.
  Tests: `tests/unit/test_text.py`, `test_an_empty_or_too_long_message_is_told_what_to_do`.
- **Retired 2026-11-17: Mani runs the chat like a therapist runs a session, with Lolly's role-played session as
  its example** (2026-10-29). Because the prompts and reply fields it described are gone; `mani.md` says Mani
  thinks like an experienced therapist (2026-11-17).

- **Retired 2026-11-17: Mani looks for the core, and the check is about the core alone** (2026-10-28). Because the
  picture's core and the check are gone; `mani.md` defines the core and offers once it was said back and not
  corrected (2026-11-17).

- **Retired 2026-11-17: every turn speaks from one voice prompt beside a prompt per moment** (2026-10-27). Because
  every turn reads one prompt, `mani.md`; the seed still switches the retired rows off (`seed.RETIRED_PROMPTS`)
  (2026-11-17).

- **Retired 2026-11-17: Mani asks before the body check-in** (2026-10-27). Because the body check-in is deleted
  (2026-11-17).

- **Retired 2026-11-17: a framework that stops helping offers to step out, named by code and the reply together**
  (2026-10-27). Because the stall count and fit fields are gone; `mani.md` says to offer to step out, and
  `action: stop` records the set declined (`decide._moved`) (2026-11-17).

- **Retired 2026-11-17: the chat's note carries the core, what they want, the insights given and what recent
  replies added** (muhammad, 2026-11-16). Because code writes no note any more: Mani's own notes come back each
  turn (see "Mani's notes") (2026-11-17).
- **Retired 2026-11-17: an observation is the ordinary chat reply, and a bare acknowledgement never comes twice in
  a row** (muhammad, 2026-11-16). Because the reply kinds and the check that counted them are gone; `mani.md`
  asks every reply to give something they did not say themselves (2026-11-17).
- **Retired 2026-11-17: something new and painful holds the move to the set for one reply** (2026-11-16). Because
  the form that held the move is gone; `mani.md` holds an offer while their message brings something new and
  painful (2026-11-17).
- **Retired 2026-12-02: after a pause, only a message that says the danger is still there pauses again; a
  conversation's safety moves by one rule over a worry's kind; an unsure or danger read must say whose danger it is**
  (muhammad, 2026-11-16 to 2026-11-24). Because muhammad, 2026-12-02: safety follows her Master Safety Appendix and
  nothing more; only a plan or an act pauses, and the read no longer names a kind.
- **Retired 2026-11-25: an edit of the answer that marked a pause checked takes the mark back** (muhammad,
  2026-11-24). Because Lolly, 2026-11-25: "I do not want my chat's to start this way. Get rid of it." Nothing marks a pause checked any more: the conversation a pause began in keeps
  where its question stands on its own record, which an edit restores
  (`test_an_edited_answer_to_the_question_after_a_pause_is_read_as_the_answer_again`).
- **An exception nothing handled answers 500 in the one error shape (`unknown`, the generic sentence), never
  Starlette's plain text** (muhammad, 2026-11-24). Because a client branching on `error.category` could not read a
  plain-text 500. It logs only the exception type; Sentry still captures it. Crisis numbers in error replies wait for
  the client's wording. This 500 leaves from the outermost middleware, outside CORS. `unhandled_error_handler`
  (`main.py`), `test_an_unanticipated_fault_gets_the_same_error_shape_and_is_logged`.
- **Every model call, transcription included, asks for zero-data-retention endpoints by default** (muhammad,
  2026-11-24). Because refusing training use does not stop a provider keeping the transcripts it was sent.
  `Settings.data_policy` (`OPENROUTER_ZDR`),
  `test_every_call_goes_only_to_endpoints_that_keep_no_data_unless_a_prompt_says_otherwise`,
  `test_a_recording_goes_only_to_endpoints_that_keep_no_data`. Release list item 0 before deploying.
- **Voice uploads are capped at 4 MiB** (muhammad, 2026-11-25). Because Vercel refuses a request body over 4.5 MB
  before our code runs, so a larger recording failed in Vercel's shape, not ours. `stt.MAX_AUDIO_BYTES`;
  `test_a_recording_vercel_would_refuse_is_refused_in_our_own_shape_before_the_provider` in `tests/unit/test_stt.py`.
- **A token must carry `iss` equal to `SUPABASE_URL` + `/auth/v1`, on the HS256 and JWKS paths** (muhammad,
  2026-11-24). Because without it a token from any issuer holding a trusted key was accepted. If production
  `SUPABASE_URL` is a custom domain, check it matches the issuer on real tokens before deploying. `Settings.jwt_issuer`,
  `tests/unit/test_auth.py`.
- **Mani never uses the Behavioral Framework's 21 forbidden words or the Safety Guardrails' comfort lines and their
  close variants, in the prompt or in fixed text** (muhammad, 2026-11-24). Because the client's specifications forbid
  them and the prompt and `crisis.py` taught some of them ("I'm not going anywhere", "I'll be here when you come
  back"). `mani.md` "How you sound", `crisis.FAILED`; `enforce.py` holds the lists.
- **Every style gives the practical help asked for (ideas, guidance, a reminder, practice) in that reply** (muhammad,
  2026-11-24). Because of Lolly's 2026-11-20 answers, which supersede the 2026-11-17 overrule of R94 and R105 (the chat
  gave no solutions). A practice request is answered with the library; Mani still writes no exercise of its own.
  `mani.md` "How you listen"; eval `rule-help-when-asked`, `rule-ideas-*`. Reworded 2026-12-01 ("and Directive moves
  toward solutions sooner" dropped). Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01):
  "Directive must not provide premature solutions", and all three styles reach the practical phase at the same point.
  List D31.
- **The reply rewrites the conversation's people and events each turn, kept as they said them (who, relation, what
  they said; what happened, is happening or is coming), and code caps them in `understanding`** (muhammad,
  2026-11-24). Because the client failed a test for assumptions stated as facts, past and upcoming swapped and details
  moved to the wrong person (11/23). They live only in this conversation's record. `record.bounded_people`,
  `record.bounded_events`, `reply.Person`, `reply.Event`; the `test_turn.py` test that people and events carry to the
  next turn and a new conversation starts empty.
- **Every model reply adds one `replies` ledger entry (its question and job, its move, a gist, its opening words, and
  the answer once they give it), and the facts show recent ones so Mani does not repeat itself** (muhammad,
  2026-11-24). Because repetition was tracked only for open-chat questions while the client saw repeated summaries,
  openers and in-set questions. It replaces the open-chat `questions` key; a conversation open at deploy loses its
  stored questions. `record.with_reply`, `record.with_answer`, `facts.ledger_lines`; the `test_turn.py` tests that a
  question asked in a set and an answered question reach the next turn.
- **Each model call's cost is OpenRouter's billed `usage.cost`, stored in `admin.llm_calls.cost_usd`; nothing reads
  `/generation` for cost** (muhammad, 2026-11-24). Because the usage block already carries it, and fetching each call
  afterwards was slow and could lag. The exact digits OpenRouter sent are stored (a float would store its binary
  expansion). `chain.usage_from`, `tests/unit/test_chain.py`, `tests/integration/test_queries.py`, migration 044.
- **Retired 2026-11-16 (superseded) and 2026-11-17: every conversation turns from understanding to helping, and
  code names the turn and the help move** (muhammad, 2026-10-27). Because the state and note lines that carried
  it are gone; `mani.md` says what Mani does when they ask what to do (2026-11-17).

- **Retired 2026-11-17: a framework's stages speak in the chat's voice from a stage prompt of their own**
  (muhammad, 2026-10-27). Because the stage prompt is gone; `mani.md`'s "Inside the set of questions" holds it:
  the set gives the direction, never a script (2026-11-17).

- **Retired 2026-11-17: one picture of the person, shared by the chat and every framework** (muhammad,
  2026-10-27). Because the picture is gone; the model reads the whole conversation and keeps its own notes
  (2026-11-17).

- **Retired 2026-11-17: only a declined offer holds the next check back** (muhammad, 2026-10-27). Because no check
  is made; a set declined or finished is never offered again (see "When to offer a set") (2026-11-17).

- **An admin reads every person's conversations in full and takes part in none; each full read is logged.**
  Because the client and we review beta users' chats for their cadence, which a crisis-only browser could not show
  (muhammad, 2026-10-26; replaces the note "scope the conversation browser to unresolved crisis threads"). The list
  carries no content; `GET /v1/admin/threads/{id}` writes `admin.thread_reads` in the read's transaction. The send
  endpoint refuses an admin token (`test_an_admin_can_read_conversations_but_not_send_a_message`), the chat-tester
  shows an admin only the read-only viewer, and its on-page password reset refuses an admin account, since
  anyone who reaches the page can use it. `tests/integration/test_admin_threads.py`, migration 026.
- **The web admin signs in with Supabase password sign-in, keeps the tokens in httpOnly cookies, and admits only
  tokens whose `app_metadata.admin_role` is "admin"** (muhammad, 2026-11-25). Because the admin shell had no authentication
  and every permission flag was true (SEC-3). `web/proxy.ts` (an optimistic redirect and token refresh), `web/lib/auth/require-admin.ts`
  (verifies the token and the claim on every read), `web/lib/auth/session-cookies.ts`.
- **The web admin has no Providers section; models are OpenRouter ids on the prompt** (muhammad, 2026-11-25).
  Because a Providers section contradicted "OpenRouter only" (see "Also settled"), and the model, effort and hosts
  live in the prompt row (see "The chat turn runs on DeepSeek").
- **Pending muhammad's OK: the portal uploads an exercise's MP3 from the browser to Storage through a backend-signed
  URL**, an exception to "never call external APIs directly from a frontend" (CLAUDE.md). Because the audio then never crosses
  the Next.js server and its 4.5 MB body limit on Vercel (LIB-7). Not in force until muhammad approves.
- **Retired 2026-11-17: before a framework, Mani is its own conversation in the cadence of Lolly's two ChatGPT
  chats** (muhammad, 2026-10-26). Because there is one conversation in one call, with no separate chat route
  (2026-11-17).

- **Retired 2026-11-17: Mani reads their whole message against what it already understands and says what is new**
  (muhammad, 2026-10-22). Because the prompt rules and fields it named are gone; `mani.md` holds it ("Every reply
  gives them something they did not say themselves") (2026-11-17).
- **Mani's notes are written in the same call as the reply and handed back on the next turn; nothing runs after a
  reply but the summary, which the app asks for** (muhammad, 2026-11-17). Because the reading of the person by a
  second call after the reply landed a median 18.8 s after it (p90 29.8 s, 2026-11-10 to 16), ran in production only
  from the catch-up job since the mobile app never asked for it, and made the record a second writer the turn could
  not see (2026-11-17). `TurnReply.notes` (under 150 words) is stored on the thread record and given back in the next
  turn's facts; a fixed reply keeps the notes it had. Since 2026-11-05 nothing runs after a response (Vercel stops the
  instance once it is sent; muhammad chose the app's own request, 2026-11-05; it works the same on AWS). A turn whose
  summary is due stores it in `threads.pending_follow_up` (migration 032; `{message_id, summary}`, keyed by Mani's
  reply, set or cleared by every turn, `turn.follow_up_due`), says `follow_up_pending`, and the app posts
  `/v1/threads/{id}/messages/{reply id}/follow-up`, which runs the summary (`turn.follow_up`); the response keeps its
  fields, with `read` always false. The request claims the work for `FOLLOW_UP_CLAIM_SECONDS` (120), so a second
  request meanwhile does nothing; a summary that fails stays waiting (`pending`), and a request that died frees its
  work when the claim runs out. It stops at `FOLLOW_UP_DEADLINE_SECONDS` (90), inside the claim. Interim (muhammad,
  2026-11-06): this is the app asking, for as long as the backend runs on Vercel; on a stateful host (Render, AWS)
  delete the endpoint, `follow_up_pending` and `pending_follow_up`, and run the summary in the process after the
  response. Only the chat tester calls it today; `web/` and `mobile/` are not wired to the API. The call link and the
  trace are database writes only, awaited side by side before the turn's response (`turn.link_call`,
  `turn.record_trace`). Work the app never asks for is done by the catch-up. `test_notes_written_by_one_turn_reach_the_next_turns_facts` in `test_turn.py`,
  `test_the_notes_from_the_last_turn_are_handed_back` in `test_facts.py`, `tests/integration/test_follow_up.py`,
  `tests/unit/test_follow_up_endpoint.py`, chat-tester `test_follow_up.py`.
- **A chat reply is streamed: a call silent for 15 s is cut and tried once more, one attempt has a deadline of
  45 s, and both attempts share a 65 s budget** (`chat_first_token_seconds`, `chat_deadline_seconds`,
  `chat_budget_seconds`, 2026-10-21; the deadline since 2026-10-14, 45 s and the budget since 2026-11-05). Because at 30 s three messages were lost at exactly 30.0 s while the slowest reply that made it took
  29.2 s, and the first-token cut never fired in that window (`docs/latency-report-2026-11-05.md`, sections 4 and 5).
  A retry gets the deadline or what is left of the budget, whichever is shorter, so the model costs a turn 65 s at
  most where 45 + 45 s could follow a malformed first attempt that ran to the deadline (0 of 154 chat calls in that
  window); every wait on a turn then adds up under the chat-tester's 90 s (see "Every wait on a turn adds up under
  90 s"; muhammad, 2026-11-05). Because
  `medium` effort makes some turns think 15 to 30 s before the first token (70 percent of output tokens were hidden
  reasoning, p50 9.7 s, 3 of 161 calls timed out), and a flat deadline around a blocking call could only fail them.
  muhammad kept `medium` on purpose. `chain.build` streams through `langchain-openai`'s `astream`, whose
  `stream_chunk_timeout` (set to `chat_first_token_seconds`; background calls keep `llm_timeout_seconds`) ends a
  silence between chunks, keepalives not counting; `client.complete` folds the stream into the one reply it used to
  get, records the cut attempt as its own `timeout` row, and retries once, sharing `MAX_SCHEMA_ATTEMPTS` with a
  malformed reply and a provider blip. Past the deadline or after the second silence the turn fails as `LLM_TIMEOUT`,
  retryable, "Mani took too long to answer. Please try again."; nothing was written, so a resend is safe. It does not
  make a thinking-heavy call faster (the median stays about 9.7 s) and a cut attempt is probably billed. Since 2026-11-17 the
  chat turn runs at the `mani` row's `low`. `pytest.ini` ignores one
  third-party warning the stream emits (`field_name='parsed'`). Not measured live (needs muhammad's yes: his
  next chat turns, then read `admin.llm_calls`). `test_a_call_that_sends_nothing_for_too_long_is_cut_and_tried_once_
  more`, `test_a_call_silent_twice_fails_as_too_slow_after_two_tries_only`, `test_a_streamed_reply_records_its_usage_
  and_generation` in `tests/unit/test_client.py`.
- **A chat call silent for 8 s races a second request on the prompt row's other host; the first to answer is the
  reply, and a chat call's retry goes to the other host too** (muhammad, 2026-11-25). Because providers slowed to
  20 to 27 s with the first chunk past 15 s, and there was no fallback host or model (REL-2). `CHAT_HEDGE_SECONDS` 8
  (`Settings.chat_hedge_seconds`); still at most two requests within the 45 s / 65 s budget; the cancelled request is
  recorded as a `timeout` row "not used" (`client.complete`). A row with one host allowed is never raced.
  `test_a_host_that_sends_nothing_is_raced_on_the_other_host_and_the_slower_is_cancelled`,
  `test_a_host_that_has_begun_streaming_is_not_raced`, `test_an_empty_reply_is_retried_on_the_other_host`,
  `test_with_one_host_allowed_a_silent_call_is_never_raced` in `tests/unit/test_client.py`.
- **Every call but the chat turn goes only to OpenAI, its fastest endpoint first, never a pinned order and never
  flex; a chat reply on an OpenAI model asks for OpenAI's priority tier** (`openrouter_providers: ["openai"]` with
  `sort: latency`, muhammad, 2026-10-26; the tier, muhammad, 2026-11-05; the chat turn left OpenAI on 2026-11-17,
  see "The chat turn runs on MiniMax M3.1 Flash"). Because the priority endpoint (`openai/fast`) ran at 109 tokens a second against the standard
  endpoint's 65, and thinking before the first token is 75% of a chat call's wait, for about $0.06 a day more at the
  traffic of 2026-11-03 to 05 (chat cost $0.18 in that window at the standard price, which priority doubles;
  `docs/latency-report-2026-11-05.md`, sections 7 and 8). A purpose `chat` call on an OpenAI model (`chain.request_body`) sends `service_tier: "priority"` and
  `provider.only: ["openai", "openai/priority"]` (`Settings.routing(priority=True)`; OpenRouter's docs name
  `openai/priority` and `openai/fast` as one endpoint). OpenRouter tries the priority endpoints first and falls back to
  the default ones in the list, so a turn is never failed for want of priority capacity and is billed at the endpoint
  that served it; the explicit slug is there because a base slug never matches a tier endpoint, and nothing else is
  allowed, so never Azure, Bedrock or flex (the `mani` row's own `only` adds Azure as the chat call's second host,
  2026-12-03); `data_collection: deny` stays; `zdr: true` on every call by default (`Settings.data_policy`, `OPENROUTER_ZDR`;
  2026-11-24); no `provider.order`, which turns off sticky
  routing. `summarize` stays on the default tier. `OPENROUTER_CHAT_SERVICE_TIER=default`
  turns it off with no change to code. Evidence after deploy: `service_tier` is `priority` on `GET /api/v1/generation`
  for chat generation ids (`scripts/llm_call_providers.py` prints the endpoint; see the report's section 7 for the
  call). `test_only_the_chat_reply_asks_for_the_priority_tier_and_each_purpose_keeps_its_own_key`,
  `test_the_priority_tier_is_switched_off_by_configuration` in `tests/unit/test_client.py`,
  `test_the_priority_tier_is_asked_for_only_on_openai_models` in `tests/unit/test_chain.py`. Because Azure's content filter,
  which OpenRouter configures and we cannot, stopped every reply in an ordinary conversation about a boss (10 of
  28 calls on 2026-10-26, each after about 13 tokens), and a filtered reply is not an error, so neither
  OpenRouter's fallback nor our retry left Azure. An order is avoided because it turns off OpenRouter's load
  balancing and falls back only on an error (2026-10-14). Base slugs never match the tier endpoints
  (`openai/flex`, `openai/fast`). Every call records OpenRouter's `generation_id` (migration 024), and
  `scripts/llm_call_providers.py` resolves it to the endpoint that served it, so a slow turn is traced, not
  guessed. A timeout has no id (no reply came back); match it by time on OpenRouter's Activity page. `test_routing_sends_a_turn_only_to_openai_fastest_first` in `tests/unit/test_config.py`, `test_each_call_records_the_generation_that_served_it` in
  `tests/unit/test_client.py`. Not yet measured live (needs muhammad's yes).
- **Retired 2026-11-17: ABCDE's D asked as two questions, with code remembering which is next** (muhammad,
  2026-10-21). Because the stage store and its gaps are gone; the model writes each stage from its purpose and
  `ready_when` in the framework guide (approved by muhammad, 2026-11-17).
- **Retired 2026-11-17: a message that asks something never moves a framework stage** (muhammad, 2026-11-05).
  Because `mani.md` says to answer what they just said first, and code no longer reads a question mark (approved
  by muhammad, 2026-11-17).
- **Retired 2026-11-17: "ready" is a confirmation, never a deepening** (the client meeting, 2026-11-05). Because the
  heart value and the move it gated are gone; `mani.md` says when to offer (2026-11-17).
- **Retired 2026-11-17: a yes to the body check-in always gets the client's Step 1** (muhammad, 2026-11-04).
  Because the body check-in is deleted (2026-11-17).
- **The offer comes once Mani has enough context to say why ABCDE fits and it would help, from the person's 5th
  message, never because a count says it is owed; when it would not help now (distress that is rising, or they
  said they do not want to examine their thinking) Mani stays with them, offers it once that passes, and gives practical help only when they ask outright
  (muhammad, 2026-12-08: answering Mani's own question is not asking for help); the reply sets `framework_unfit` and
  code refuses an offer in that reply; the model may say the framework would not help only by naming one of two
  reasons: their distress is rising, or they have said they do not want to examine their thinking; a practical
  problem, a request for advice and a wish to understand another person are never reasons (2026-12-12); being torn between two things they care about, with a fear of regretting
  the choice, is something to examine and is never unfit for that reason (2026-12-03); code
  refuses it while a set runs, after one finished, for a declined set unless they ask for it, for an unknown id, and
  while a safety worry is open** (muhammad, 2026-11-17; never again, 2026-11-16; reworded 2026-12-02). Because Lolly,
  2026-12-02 (R220): "offer the appropriate framework … when it has gathered sufficient context and determined that
  the framework would be appropriate and beneficial"; the owed offer from the 8th message (arc design, section 8)
  offered ABCDE for a practical workload problem (TC-27) and in her safety conversation; with it gone, the replay of
  her Safety conversations still offered ABCDE at message 5 to someone saying "i feel more alone and more depressed and
  more sad and more anxious", which she never does (muhammad, 2026-12-02: fix before the push). Not a fit, 2026-12-08: a Reflective chat marked it on her answer to
  "What would you most like to change", moved to advice she had not asked for, and could not offer it when her
  fear came out two messages later; an outright ask where the framework would not help them now begins the practical
  possibilities; before the offer it waits (see "A request they made"). Because in Lolly's four chats of 2026-12-12
  the ask ended the framework before her fifth message twice, once on a rhetorical question (2026-12-12)
  (`phase.after_turn`, `test_a_framework_that_would_not_help_keeps_mani_with_them_until_they_ask_for_help`). The
  two reasons: because Lolly, 2026-12-12, saw a framework opportunity in all four chats, the practical one included
  (`reply.Signals.framework_unfit`,
  `test_the_framework_is_unfit_only_for_a_reason_the_reply_names`). `facts.OFFER_WHEN_IT_FITS`,
  `phase._offer_settled`; `test_the_understand_lines_name_the_phase_then_an_offer_only_when_it_fits` in
  `test_facts.py`. Earlier: because counts of
  messages, a check before the offer and pushes from code made offers come too early, too late or never (on 2026-11-16
  muhammad's Directive chat had to type "framework?" at its 23rd message), while the spike's live tests showed sensible
  timing with the rule in the prompt (2026-11-17); and because manasa's tests of 2026-11-16 had ABCDE offered again two
  replies after she turned it down and again after she finished it (R91, R92). `mani.md` "Offering the set of
  questions": offer once the core is clear and they want help with something it stands in the way of, in the reply that
  answers them, a belief alone never being enough (Lolly 2026-11-20, approved by muhammad 2026-11-24), and their latest
  message does not correct, ask, show frustration or bring something new and painful; never as a way out of frustration.
  Retired with it (approved by muhammad, 2026-11-17; the prompt holds both): "an offer only after Mani has said the core
  back", with the stored count of the last check (dropped by migration 040), and "code never sends an offer in a reply
  that reports frustrated". The facts say before the reply when an offer would be refused (`facts.NO_OFFER`), so a
  refusal should not happen; one that does is traced as `refused`, and the reply's text goes out with no buttons
  (`decide._offer`). R91's "unless the user requests it" is kept: a declined set comes back only when they ask
  for it. One code floor on timing exists: no offer in the reply to their first message
  (`decide.OFFER_FROM_MESSAGE`); any other
  timing problem is fixed with a fact (such as how many exchanges have passed), not a rule in code.
  `test_an_offer_while_a_framework_runs_is_refused_and_shows_no_buttons`,
  `test_an_offer_of_a_declined_framework_is_refused`, `test_an_offer_of_an_unknown_framework_is_refused`,
  `test_an_offer_while_a_safety_worry_is_open_is_refused` in `test_decide.py`,
  `test_no_offer_is_allowed_while_one_is_open_or_after_a_framework_was_finished` in `test_facts.py`,
  `test_a_declined_framework_comes_back_only_when_they_ask_for_it` in `test_turn.py`. Reworded 2026-12-01 (when to offer is code's
  phase, not the model's judgment). Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): her
  Phase 2 follows Phase 1, the situation, its emotional impact and the underlying problem (Master Threshold Appendix).
  "Unless they ask for it": design, section 9. To build: plan Task 4; list D32.
- **Which framework fits comes from the client's Framework Selection Cheat Sheet line (`central_indication`) and each
  framework's contraindications, both in the framework guide; the model chooses** (muhammad, 2026-10-13, R15; the
  contraindications, 2026-11-18). Because the client's cheat sheet (2026-10-13) says to select only once the
  underlying concern is understood, never from the opening feeling, and gives one line per framework; and because the
  rebuild's guide had left out "Never offer it when:", so the model was no longer told, for example, never to reframe
  an established fact or feed an OCD checking loop (2026-11-18). Financial danger means danger to the person themselves
  (their own money, home, health or safety); a worry about an employer's or a business's future does not bar the
  framework (muhammad, 2026-12-08, after a Directive chat barred ABCDE on "I don't want the business to collapse").
  No framework id is in code: the reply names
  `framework`, and code checks only that it is in the registry and allowed (`decide._offer`). The paused files carry
  their cheat sheet line too, and the seed refuses to activate a framework missing what the turn reads
  (`seed.missing_for_activation`: each style's five steps, each stage's line, `purpose` and
  `ready_when`), so
  bringing one back is a content change. `facts.framework_guide`;
  `test_the_guide_says_when_never_to_offer_each_framework` in `test_facts.py`,
  `test_a_framework_stage_without_its_purpose_cannot_be_seeded_active` in `test_seed.py`.
- **Every chat stands alone: nothing from an earlier chat reaches a new one except the "go gently" line after a recent
  crisis**
  (muhammad, 2026-11-18). Because a tester's memory held every scenario tested and pulled old themes and loops into
  new chats, and muhammad wants each chat separate even when the person returns with the same issue (2026-11-18). The
  "go gently" line for a crisis in another conversation in the last 30 days (`TurnContext.recent_crisis`) tells the
  model never to mention it; the question after a pause stays in the conversation the pause began in (2026-11-25).
  The onboarding profile is not a chat. No chat call opts into
  OpenRouter's response cache, and its prompt-cache key is that chat's own. Migration `041`;
  `test_a_new_chat_carries_nothing_from_an_earlier_one_not_even_its_pause` in `tests/integration/test_queries.py`,
  `test_a_chat_call_never_opts_into_openrouters_response_cache` in `tests/unit/test_client.py`.
- **Mobile auth talks to GoTrue over REST and keeps the session in expo-secure-store** (muhammad, 2026-12-17).
  Because the token must not be copied into a device or cloud backup (security audit finding 29).
  `mobile/src/lib/auth/gotrue.ts`, `session-manager.ts`, `secure-storage.ts`, `mobile/src/lib/api/index.ts`. On the
  web build the session stays in AsyncStorage. A stored session with no `@mani/account-on-device` mark is one a
  reinstall left and is removed. A session an earlier build left in AsyncStorage is moved across on first launch.
- **Mobile onboarding is complete when the profile has a `support_style`** (muhammad, 2026-11-25). Because the
  profile is the one record of onboarding the backend keeps. `mobile/src/providers/onboarding-provider.tsx`.
- **Mobile Settings shows only controls that work: Notifications, Delete Account and Log Out, from one Settings item
  in the menu** (muhammad, 2026-12-16). Because Change Password and Change Email reported success without changing
  anything, and Change name and Subscription management did nothing; Manasa asked for one page of working controls
  (R506). Each returns once it is connected. `mobile/src/app/settings.tsx`, `mobile/src/components/chat/drawer-menu.tsx`.
- **The mobile app holds the active chat in memory only: it stays through tab switches and backgrounding, and a
  force-close opens a fresh chat** (Manasa, 2026-12-16). Because she asked for a fresh chat after a force-close,
  replacing R447's resume after reopening (R520). `mobile/src/lib/chat/open-conversation.ts` and its test.
- **The mobile chat pause is account-wide, held in `ChatSafetyProvider` and read from the profile, every turn and
  every 423** (muhammad, 2026-11-25). Because a pause blocks all of a person's conversations (S18), and a screen that
  read it from one chat let a new chat get around it (UX-5). `mobile/src/providers/chat-safety-provider.tsx`,
  `mobile/src/lib/chat/pause.ts`. PROVISIONAL: clinician sign-off required before deploy.
- **Mobile chat turns get a 60 s client deadline** (muhammad, 2026-11-25). Because a slow provider left the app
  waiting with no end (REL-2); a retry is idempotent by its client message id. `TURN_TIMEOUT_MS` in
  `mobile/src/lib/api/threads.ts`.
- **The offer is a few sentences of Mani's naming the framework and why it fits, with Try it | Tell me more | Keep
  chatting; Try it starts A at once; Tell me more sends her explanation for their style, then Start ABCDE | Keep
  chatting; Keep chatting, tapped, typed or said in their own words, goes on without the framework** (muhammad,
  2026-12-01; their own words, 2026-12-02). Because Lolly's threshold standard is binding (muhammad's ruling,
  2026-12-01): her capsule specification, "If the user initially selects Try it, proceed directly to ABCDE without
  presenting another set of invitation capsules" (Master Threshold Appendix); and Lolly, 2026-12-02 (R224): typing it
  "or expressing the same preference in their own words, should function the same way as selecting the capsule". The
  typed label is matched as a tap (`taps.find_tapped_prompt`); their own words set `signals.keeps_chatting`, read in
  `decide._answered_offer`; `test_keep_chatting_in_their_own_words_sets_the_offer_aside_as_the_button_does` in
  `test_decide.py`. It replaces the
  lead-in, the five steps and Not sure / Show me how / Give me a tool / Talk more first (2026-11-18 to 2026-11-25). To
  build: plan Task 3; list D34 in `../docs/superpowers/specs/2026-12-01-retired-decisions.md`.
- **Retired 2026-12-01: I need an example is dropped; the five steps carry Start and Talk more first** (muhammad,
  2026-11-25). Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): Start ABCDE | Keep
  chatting appear only after Tell me more's explanation. See "The offer is a few sentences of Mani's".
- **The offer names its set and ties it to what they want help with, in the same reply, with no question after it**
  (muhammad, 2026-11-25). Because Lolly asked Mani to introduce ABCDE (11/20; provisional P5, CQ-6), and a lead-in
  that said the belief back with a stock line and never named the set read as a script. `mani.md` "Offering the set of
  questions". Not yet eval-gated.
- **Retired 2026-10-27 (superseded) and 2026-11-17: one style file per thread in the system prompt** (muhammad,
  2026-10-12). Because one prompt, `mani.md`, carries all three styles, and the facts name the conversation's
  style (2026-11-17).
- **Every button is hers, set by code, exactly: Try it | Tell me more | Keep chatting; Start ABCDE | Keep chatting; Feel
  better | Feel the same | I'm not sure yet; Continue chatting | Go to Library; Get help now | Go to Library; no other
  buttons** (muhammad, 2026-12-01); the model never writes them. Because Lolly's threshold standard is binding
  (muhammad's ruling, 2026-12-01): "Identical hard-coded capsule labels, capitalization, and order" (Master Threshold
  Appendix). A tap is matched by its label; Start carries the framework's id, so it starts only the offer still open.
  `greeting.py`, `repairs.py`, `decide.closing_buttons`; to build: plan Task 3; list D36 in
  `../docs/superpowers/specs/2026-12-01-retired-decisions.md`.
- **The close is Continue chatting | Go to Library, once, at the conclusion, after the Library recommendation; never
  while Mani is still working toward practical resolution** (muhammad, 2026-11-25; reworded 2026-12-01). Because Lolly
  asked for "CONTINUE CHATTING OR VISIT LIBRARY" (11/20; provisional P1), and her threshold standard, binding by
  muhammad's ruling, fixes the label and the placement (2026-12-01). `decide.closing_buttons`; to build: plan Tasks 3
  and 5; list D37.
- **Go to Library opens what the conclusion recommended: a named Library resource when one fits, else a section**
  (muhammad, 2026-11-25; reworded 2026-12-01). Because one button for the whole library sent everyone to the same page
  whatever they had talked about (LIB-3), and her threshold standard says "Go to Library opens the recommended resource
  or section" and to "recommend specific resources" (2026-12-01). `decide.library_section`, `decide.library_button`,
  record key `library` (`record.LIBRARY`), `TurnReply.library`, `TurnReply.resource` (a title in `Config.resources`; an
  unknown one is refused, trace `refused: "resource"`); the app still receives only the section, no exercise id; list D38.
- **Retired 2026-11-17: an offer the window allows is never dropped for a question beside it** (muhammad,
  2026-10-12). Because code no longer reads the offer's text; the buttons follow `action: offer` (2026-11-17).
- **The model writes each stage, and code only holds the order: one stage step per turn, and a finish on any stage
  when they already have what they came for or ask outright for help** (muhammad, 2026-11-17; a finish on any stage,
  2026-12-08). Because the stage walk owned by code (a store of each stage's status, fallbacks to the
  client's lines, a reply split into its answer, the letter line and the stage's opening) felt like a questionnaire,
  held about 2,000 lines of code, and still asked again what they had said (2026-11-17). The reply's `stage` is the
  stage whose question it asks; code stores it but never more than one past the stored stage, and the starting turn
  opens the first stage only, even when the chat touched it, as the client's sequence asks every letter on its own reply
  (`decide.stage_of`; 2026-11-18). A stage of another framework changes nothing. After E, when what they came with
  needs something done, Mani asks whether they are open to exploring practical options, and their yes ends the set and
  goes straight to the options with no feelings check (`action` finish with `ready_for_steps`; her Workplace
  conversations; muhammad, 2026-12-02). Otherwise the set ends and her question on what helped follows (2026-12-15).
  The closing reply forces no question: a next step only when useful, a check only when it is unclear they got what they
  came for (Lolly 2026-11-20, approved by muhammad 2026-11-24, superseding R120; `facts._running_line`); what it says is
  "The conclusion reinforces what they learned". E ends on the new belief, with no "one thing they'll do" (muhammad,
  2026-11-18). `action: stop` records the set declined. A set starts on a tap on Start for the offer still open
  (`taps.tap_event`), or on a typed yes after its five steps when the reply moves to its first stage. The facts name the
  stage in force, the next stage's line and the one-step rule (`facts._running_line`). Each stage opens with its letter
  line ("A is for Activating Event."), written by the model (muhammad, 2026-11-17); code does not check it at runtime,
  because that would be code editing text, and the evaluation's rule case `rule-stage-line` checks it. How a stage goes
  (answer what they said first, never ask again what they told, never narrate, the new belief in their own words) is
  `mani.md`'s "Inside the set of questions". Their own last reply sent back still gets `greeting.COPIED_BACK` with no
  model call (R67). `test_a_stage_two_ahead_is_held_to_the_next_one`,
  `test_the_starting_turn_opens_the_first_stage_only`, `test_a_finish_with_no_options_wanted_ends_the_set_and_asks_what_helped_with_no_feelings_buttons`,
  `test_stop_records_the_framework_declined` in `test_decide.py`;
  `test_after_e_the_options_what_helped_how_they_feel_once_and_one_conclusion` in `test_turn.py`.
- **Phase 1 follows her benchmarks: a reply asks at most one question, taken from what they just said; before the
  framework Mani understands the concrete problem, what they tried, what they fear or concluded, what is at stake,
  how it affects them and what they want, in whatever order the conversation gives them and never worked through as
  a list; it takes the replies it needs, stays with what they tell it so they feel heard, and understands what sits
  under the problem before it names a belief. MANI decides when to introduce the framework; code never tells it an
  offer is due. Code only refuses an offer in the reply to their first message, during safety, and where the
  framework is barred or was declined. The offer never comes in the reply to something heavy they have just told
  it, and never only because a belief has been named; it names the central belief in one sentence and how the
  framework would help, never a summary. No count of messages decides the offer in either direction: Mani may take
  the time it needs to understand them, their situation and what they believe about it, about themselves and about
  others, and a reply that adds nothing is the fault, never the count (Lolly, 2026-10-12 and 2026-11-20; Manasa,
  2026-12-14; muhammad, 2026-12-15: the five-message minimum and the wait after an answer were ours and are
  removed). Mani reports in each reply what it knows of what happened, what they tried, what is at stake, how it
  affects them and what they want (`signals.understood`) and the belief their words show (`signals.belief_shown`);
  these are its own account, shown in the trace, and code does not act on them (Manasa, 2026-12-15: principles that
  guide Mani's judgment, never another mandatory exchange)** (muhammad, 2026-12-02; the order and the offer's timing
  changed 2026-12-11; who decides the offer changed 2026-12-16).
  Because with the offer due from a recorded belief, chats of 2026-12-15 and 2026-12-16 reached the invitation at the
  third or fourth message, against the fifth and seventh in Lolly's threshold conversations, before MANI knew what the
  person wanted or what was at stake (muhammad, 2026-12-16). And because three chats of 2026-12-11 showed Mani
  choosing its next question from the list and passing over "it would mean I'm selfish", and muhammad ruled that
  understanding may take more turns and a late offer is not a fault (2026-12-11).
  `phases.md` understand, `facts.OFFER_WHEN_IT_FITS`;
  `test_mani_decides_when_to_introduce_the_framework_and_a_recorded_belief_never_makes_it_due`,
  `test_an_offer_mani_chooses_to_make_is_accepted_and_no_reply_is_told_one_is_due`.
  Removed 2026-12-16: the offer due once a belief was recorded (built 2026-12-13), the line listing unknown areas
  back to Mani, the style lines for a due offer and the counts of replies that held or considered one
  (`decide.offer_due`, `decide.offer_considers`, `facts.OFFER_DUE`, `OFFER_FIRM`, `OFFER_CONSIDERS`, `CONSIDERS_PACE`,
  `DUE_PACE`, `rec.OFFER_HELD`, `OFFER_CONSIDERED`). The reason it was built still needs watching: in the rerun of
  2026-12-13 Mani was free to offer on five replies and asked on all five. The line it now reads says "another
  question then adds nothing"; not yet seen in a live chat.
  The belief recorded is the one that carries the most for them, with the beliefs connected to it said together as
  one; it is handed back to each reply and never replaced by a later one only because it is later (muhammad,
  2026-12-13: the father chat's offer was built on the third belief recorded, not on "he never appreciates me").
  `facts.BELIEF_KEPT`.
- **Inside ABCDE each stage makes her move: A stays until the event or the ongoing pattern is clear, and then asks one new thing about it, never a
  confirmation; B says back the whole belief, what they concluded and what leads them to it; C asks only the side not yet told, then one new thing about what the belief is doing to them; the link between the belief and what they felt and did is said once in the framework, as the first sentence of the reply that moves to D; a reply that moves to a stage says what they already told for it in a few words, and leaves it out when an earlier reply said it (2026-12-11); D never questions what happened and may examine their reading of the other person as well as what they say will happen (muhammad, 2026-12-08), and when they say nothing challenges the belief it stays on D for one further question, about anything that does not fit the belief or about something they already said, inventing no evidence, and then goes on, because they do not have to disprove it (2026-12-09); E first asks
  which belief still feels true, offers one in quotes and never presses a doubt: the new belief keeps what is true and refuses the old conclusion or opens another way, and is never the old belief, its feeling or their own sentence said back; once they accept a belief E is complete, even when the feeling remains: Mani says, in its style, that feelings can take time to follow a change in thinking, offers no smaller belief, does not change or question the accepted belief or return to the feeling unless they show they want or need to (manasa, 2026-12-11), and asks whether they would like practical ways to manage what they still feel; a part of the old belief they still hold, even when they call it a feeling, is answered from what they told Mani; a doubt about themselves gets a smaller belief they need not fully believe yet; a real risk from someone else is acknowledged and E goes on; someone still unsure after their doubt was answered goes on; the new belief answers the central belief, and a connected belief they do not raise at E is left (Lolly, 2026-12-11); Mani stays on a stage while anything
  about it is unclear and asks an open or clarifying question, with no stage line; the framework is a conversation,
  never a questionnaire (muhammad, 2026-12-03); no practical step or recommendation is given inside it, Mani never
  says which choice it would make, and E offers the belief and nothing else (2026-12-03)** (muhammad, 2026-12-02). Because her
  three Personal and three Workplace conversations do so in every style, and a reply said "E is for Effective New
  Belief" and then asked what they had meant at D (2026-12-03). A, B and C corrected 2026-12-08: her workplace A is a pattern
  and her personal A a single moment, and a Directive chat asked "Does that capture…" three stages running. The whole belief, 2026-12-08: a Reflective
  chat took only "the company won't make it to 2027" through the framework and left out her view of her boss and "he
  does not care", so D could only argue market facts; her workplace B gives the reasons and then the conclusion. B puts the belief as the question, as her
  workplace B does, and never asks how certain it feels (2026-12-08, after two chats asked "How certain does that
  outcome feel to you?");
  `test_a_running_stage_is_stayed_on_until_it_is_clear_and_the_next_line_waits_for_the_move`. D's further question,
  2026-12-09: a Supportive chat answered D with "other than the questions, i cant think of any" and the next reply
  moved to E, though they had said they always complete every task; her ABCDE specification (sections 16 and 17)
  stays on D there. Held by `test_d_stays_for_one_further_question_when_they_say_nothing_challenges_the_belief`.
  The stage purposes in `content/frameworks/abcde.md`, sent in the framework guide; `phases.md` abcde.
- **Practical options take one of her two shapes: with another person or a decision, two or three approaches with the
  words to say, their choice, how the other person may respond and what to do then; a worry about that response is
  met with what to do, said plainly, and more words to say only when they ask; for a habit, steps one at a time,
  each tried there and then** (muhammad, 2026-12-02). Because her Workplace and Personal conversations: all three
  workplace chats give the words once, with the approaches, and answer "he will tell me to just get it done" with
  "give him a concrete update on what you can complete and when"; a Directive chat of 2026-12-11 got a new sentence
  to say for each of two worries (2026-12-11). `phases.md` practical;
  `test_a_worry_about_their_response_is_met_with_what_to_do_and_no_further_script` in `test_abcde_content.py`. Seen
  live on 2026-12-11 in two Directive chats, three worries, no further script.
- **The three feelings buttons are asked once, at the end: after "what feels most helpful" and before the conclusion
  and the Library. No feelings check follows a framework's last stage. At the last stage an unsure answer, a worry or
  something new is stayed with, and nothing ends.**
  Because a chat of 2026-12-15 showed the buttons straight after the last stage and again after the plan (muhammad,
  2026-12-15; her Workplace conversations ask once, her Personal ones twice, and her appendix says not to repeat an
  assessment unnecessarily). A framework that ends with no options wanted goes to "most helpful". A reply that ends
  it while asking about something they brought ends nothing. The reply that makes the offer asks nothing (1 offer in
  99 carried one, 2026-12-09). `decide._moved`, `phase.after_turn`, `facts.ENDS_WITH_NO_STEPS`;
  `test_a_framework_ended_with_no_options_wanted_asks_what_helped_then_how_they_feel_once`.
  After Feel the same or I'm not sure yet, MANI goes on helping and does not ask again in that reply; the buttons
  come once more only under a reply that gathers a step added or changed since (muhammad, 2026-12-18).
- **Wording, a step or a plan Mani already gave is carried forward after a framework's last stage, in every style:
  Mani names it in a few words and asks whether they want to adapt it or use it as it is, takes up in the same reply a
  worry about using it that is still open, never raises one they resolved, and the practical options start from it,
  with other approaches only when they want something different.**
  Because in Manasa's Directive chat of 2026-12-14 Mani gave her wording before the framework and after E offered to
  work out what to say as if none had been given (2026-12-15). `facts._running_line`, `phases.md` practical;
  `test_help_already_given_is_carried_into_the_options_after_the_last_stage`; the ending allowance is 2,650
  (`test_facts.ENDING_REPLY_BUDGET`).
- **Once Mani's reply gathers what was worked through with them (the chosen approach and how the other person may
  respond, or the last step tried, or their own conclusion once an option or step has been worked through), code asks "From everything we discussed today, what feels
  most helpful to you?" (muhammad, 2026-12-16: "From", where Lolly's text says "Of"), and the reply before it responds
  to what they just said in one natural sentence, never a list of what they now have (Manasa, 2026-12-16, R515 and R549);
  the reply to their answer says what they now have and asks how they feel, with her three buttons; after Feel the
  same or I'm not sure yet it is not asked again. A reply to "most helpful" that stays with a worry or something new asks about that, and the feelings buttons wait for the reply that asks how they feel. A framework that ends with no options wanted reaches this question the same way (2026-12-15)** (muhammad, 2026-12-02). Because Lolly's email after the threshold
  standard: "Before concluding, MANI should also ask: 'Of everything we discussed today, what feels most helpful to
  you?' MANI must allow the user to respond before providing a relevant Library recommendation", and her Personal
  conversations ask it before the effectiveness check. Reworded 2026-12-03. Because the exit read a judgment about
  the person (`signals.plan_agreed`) that could not tell a choice from a plan worked through, and failed four times in
  two days; it now reads Mani's own act (`action: gather`), and a choice alone never leaves practical (R225).
  `test_practical_is_left_by_the_reply_that_gathers_the_plan_never_by_what_their_words_show_alone`.
  `greeting.WHAT_HELPED`, `facts.RESPONDS_NATURALLY`,
  `test_the_sentence_before_what_helped_responds_to_them_in_every_style`, `phase.TAKEAWAY`,
  `decide.Decision.asks_what_helped`; `test_an_agreed_plan_asks_what_helped_and_their_answer_brings_how_they_feel` in
  `test_phase.py`, `test_an_offer_answered_in_prose_still_reaches_practical_what_helped_effectiveness_and_one_conclusion`
  in `test_turn.py`. After Feel the same or I'm not sure yet, when they add no step and nothing they raised is open, the next reply is the conclusion: it names the steps or words they chose and what they said helped, and how they feel is not asked again (manasa's test, 2026-12-04). `phase.after_turn` (unsettled practical with `ready_to_conclude`), `facts.after_set_lines`;
  `test_im_not_sure_yet_then_too_soon_to_tell_closes_with_what_they_take_with_them`,
  `test_someone_still_unsure_who_adds_nothing_more_gets_the_conclusion_and_is_not_asked_how_they_feel_again`.
- **The line that shows Mani heard them is its own part of the reply (`acknowledgement`), and code decides whether it
  is shown: in Supportive always, in Directive in Mani's first two replies, in Reflective never, and in every style
  when the conversation is on safety, or they have just corrected Mani or not accepted something it said, including a step it proposed that they do not take up or have a worry about (2026-12-15) (2026-12-14: Mani went on as if they had agreed; `reply.Question.disagrees`, `test_a_disagreement_shows_the_acknowledgement_in_every_style`). What the instructions require Mani to say back or take in (a changed belief, a corrected
  understanding, what they learned) is part of the text and always shown (what they want before an offer was removed from this list on 2026-12-15: Manasa asked for a concise invitation on the central belief, and this item opened the invitation by repeating their last message). Its
  response to something heavy they just said (a loss, a death, shame, loneliness, a harsh judgment of their own worth, which counts when said as a doubt (2026-12-15); narrowed 2026-12-14 after a Directive chat marked all eight Phase 1 replies) is the acknowledgement, which code shows in every style whenever Mani names something heavy in their message, in every phase and inside the framework (2026-12-14). Mani reports the word its acknowledgement uses for how their experience feels (`feeling_named`), and once two recent replies used one, the next is told which and to show what it understood instead (Manasa, 2026-12-15: "painful" in reply after reply felt formulaic; Supportive shows warmth through understanding, not by characterizing their experience again).**
  Because the response to something heavy was asked for in two fields and a Reflective chat hid it three times
  (2026-12-14). `reply.Question.heavy`; `test_something_heavy_shows_the_acknowledgement_in_every_style`.
  Because Lolly asked on 2026-12-11 for the summaries to stop after the first or second exchange, five wording rules
  had not made them short, and her Reflective chats open on a question alone or one line that adds something
  (2026-12-11). Supportive shows it always because her Supportive threshold chats open nearly every reply with one
  short warm line, conclusion included, and two chats of 2026-12-11 hid that line (2026-12-11). In Supportive the line gives warmth
  or understanding, never only their facts said back, and the text does not repeat it (`style_supportive.md`).
  `reply.shows_acknowledgement`, `reply.as_sent`, `runner.run`; Cadence in `content/prompts/mani.md`;
  `test_the_acknowledgement_is_shown_in_the_first_two_replies_and_hidden_after`,
  `test_supportive_shows_the_acknowledgement_in_every_reply`,
  `test_a_correction_shows_the_acknowledgement_in_every_style`,
  `test_reflective_never_shows_the_acknowledgement_outside_safety` in `test_reply.py`. Seen live 2026-12-11 in all
  three styles. Known side effect, seen once in about 70 replies: a text whose first sentence points back at the
  hidden line. In the reply that moves a stage, the response to something heavy takes the place of the sentence on
  what their answer showed (`## abcde` in `content/prompts/phases.md`;
  `test_c_s_link_opens_the_reply_that_moves_to_d_and_d_never_reads_their_fact_for_them` in `test_abcde_content.py`).
  Seen live on 2026-12-11 in one Directive chat, at the move from A to B. In Directive the glad line stays hidden at the conclusion; her
  Directive conclusions have none.
- **In every style a reply may acknowledge or paraphrase what they said, in Mani's own words and with something of its
  own, never as their message handed back; a conclusion they drew is not questioned until Mani understands what is
  behind it; and with another person or a decision, two or three approaches are set out together before they ask.**
  Because manasa's tests of the 2026-12-03 build and Lolly's conversations, which do all three in all three styles;
  quality is the same in every style (muhammad, 2026-12-04). The rules are in the shared prompts, never in one style's
  file: `mani.md` (Cadence: the opening line; the conclusion; steps one at a time for a habit only), `phases.md`
  (practical: the approaches). The reply's text may be empty when the question is enough (`reply.TurnReply.text`).
  The line that shows Mani heard them is its own part of the reply and code decides whether it is shown
  (`reply.TurnReply.acknowledgement`, the entry above).
  The echo check that named a line handing their message back and had it rewritten (`check.echoes`) was removed on
  2026-12-06: in two live Reflective chats it named interpretations that reused their key words, deleted two of them,
  and its rewrites came back closer to their words than the lines they replaced.
  `test_a_line_that_says_their_message_back_is_never_named_or_rewritten`,
  `test_every_style_acknowledges_with_something_of_its_own_understands_before_it_questions_and_sets_out_approaches`.
- **The conclusion reinforces what they learned and the steps agreed, encourages using them on their own, recommends a
  Library resource in a paragraph of its own, offered as support they may want for what is ahead of them, with what
  it could help them do there and never its title said again (Manasa and muhammad, 2026-12-15), then the closing
  capsules; it asks nothing new and comes only once the issue is resolved**
  (muhammad, 2026-12-01). Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): her "Conclusion
  and Library recommendation" section (Master Threshold Appendix). It replaces "the close names what moved and what is
  still open, with no praise" (R172, 2026-11-25). To build: plan Task 5; list D40.
- **Retired 2026-12-01: after the feelings check, a short breathing exercise may be offered from the library**
  (muhammad, 2026-11-25). Because Lolly's threshold standard, binding by muhammad's ruling, puts the practical phase
  after the effectiveness check and the Library recommendation in the conclusion (2026-12-01). List D41.
- **Retired 2026-11-17: a framework walk never skips and helps when they don't know** (muhammad, 2026-10-21).
  Because the walk is gone; `mani.md` holds both (every stage in order, a gentle reading when they don't know),
  and only `action: stop` ends a set (2026-11-17).
- **ABCDE and Thought Reframe are offered; Structured Problem Solving, ACT, Behavioral Activation and DBT STOP are
  paused.** Because Lolly's email of 2026-12-12 asks MANI to consider Thought Reframe when ABCDE is unsuitable; Thought Reframe is for one
  particular thought about a situation and ABCDE for an underlying belief; when a deeper belief shows under the
  thought, ABCDE fits better (muhammad, 2026-12-13; this sets aside her ABCDE document's "ABCDE takes priority when
  both fit equally", not yet put to her). One framework is worked through in a conversation: after it, the other is
  never offered (the client's requirement, muhammad, 2026-12-13;
  `test_one_framework_is_worked_through_in_a_conversation_and_the_other_is_never_offered_after_it`). Before an offer the reply reads when each one
  fits (`facts.framework_guide`); once one is offered or running the prompt carries only that framework's guide, and
  her exchanges inside ABCDE (`## abcde` in each style file) are sent only while ABCDE runs
  (`test_a_framework_offered_or_running_is_the_only_one_the_prompt_carries`). Thought Reframe's stages follow her
  document (`docs/client/docs/Thought_Reframe_Framework.md`); where it says to ask which of several thoughts to
  examine, her ruling of 2026-12-11 (connected beliefs are never chosen between) governs; a thought they find accurate
  is never reframed and goes to the practical options. Its Tell me more texts use her opening and closing lines from
  the ABCDE threshold chat around steps written to that pattern: she has no threshold conversation for Thought
  Reframe, so they await her confirmation. Structured Problem Solving was activated and paused again by muhammad on
  2026-11-25 (TC-10 is reported as a gap; R122 and Lolly's practical help of 11/20 need a set for the practical
  problem itself, provisional P6); why the other three are paused: reason unknown, muhammad to confirm.
  `content/frameworks/paused/structured_problem_solving.md`. Each stage opens with its letter and name ("A is for
  Activating Event."), as the document shows (muhammad agreed 2026-10-13, R12), and in Directive a few sentences may
  come before it. Tell me more sends her explanation for the person's style, word for word (`stages.offering.explain`).
  Of each stage the turn reads its line (`intro`), `purpose` and `ready_when`; the other stage fields are unread (Open
  decisions). `tests/unit/test_abcde_content.py`. Reworded 2026-12-01 (Thought Reframe paused; her Tell me more texts;
  options for a practical problem come in the practical phase). Because Lolly's threshold standard is binding
  (muhammad's ruling, 2026-12-01): it covers ABCDE only, gives Tell me more's explanation per style, and gives options
  only after the framework. To build: plan Tasks 3, 5 and 7; list D42.
- **Retired 2026-11-17: the stage store** (`thread_technique_state.stages_known`, 2026-10-13). Because the walk
  that wrote it is gone; the column stays, left empty, until muhammad approves dropping it (2026-11-17).
- **The transcript is the memory within a thread** (muhammad, 2026-10-13, after the architecture reviewer's
  comparison of seven designs). The model sees the whole thread up to `CONTEXT_BUDGET_CHARS` (40,000 characters
  of message content, `messages.for_context`); past it the oldest messages leave in blocks of
  `CONTEXT_DROP_BLOCK` (20), so what is shown, and its cached prefix, stays the same between drops, and only then
  is the thread summary sent and refreshed (`needs_summary` when more messages have left than any summary
  covers; the cron backstop uses the same rule). Because the 20 message window was inherited, a thread reaches
  ABCDE's E at about message 23 to 30, and every store built to outlive the window had to guess ahead and went
  stale or thin (the seed, the understanding record). The budget is the rollback lever. The app's thread view
  has its own tail (`routers/threads.OPENING_TAIL`). The chat model's host receives the whole thread,
  the same open data protection question as before. `test_the_model_sees_the_whole_thread_until_the_budget_then_
  loses_whole_blocks` in `tests/integration/test_queries.py`.
- **`threads.understanding` is the thread record: Mani's notes, the sets declined and finished, and the safety keys
  the pause rules read** (muhammad, 2026-11-17). Because the record had grown into a picture, readings and stores that
  code wrote and the model was asked to fill, and it already holds JSON, so reshaping it in place needs no new column
  (2026-11-17). Safety keys since 2026-12-02: `return_check`, `safety_track`, `worry_plan_asked` (`chat/record.py`);
  the keys of the rules retired that day (`safety_settled`, `danger_reached`, `worry_about`, `safety_end_check`,
  `safety_acted` and others) stay on older rows and nothing reads them. Migration 039 rewrote every row: declined and finished rebuilt
  from `thread_technique_state`, the safety keys kept, notes empty, every other key dropped, rewind snapshots cleared,
  and a thread left at the body check-in retired and counted finished. A set declined before a later offer replaced
  that row is not recoverable, so such a thread could be offered it once more (accepted 2026-11-17). Written only by
  `mani_service` and hidden from `authenticated` (migration 034); never logged; sent only in its own thread; deleted
  with the thread. For an account under test review, a turn returns it as `understanding`, and the chat tester shows the notes,
  declined and finished under "What Mani knows". `tests/unit/test_record.py`,
  `tests/integration/test_record_migration.py`, `tests/sql/test_grants.sql`.
- **Retired 2026-11-25 (see "The Risk Classification's HIGH phrases are danger"): no phrase lists judge the
  conversation** (muhammad, 2026-10-09). Because the client's Risk Classification names phrases that are danger, and
  "I wish I were dead" was read as unsure; code now holds one short list that only raises (`safety.HIGH_RISK_PHRASES`)
  and the typed-stop list that only lets someone leave (`enforce.STOP_PHRASES`). Earlier: because literal phrase matching cannot
  read a paraphrase, so its judgments were silently wrong whenever people worded things differently
  (2026-10-09). Code holds no list of what people say, of feeling words, of self-judgments or of pain words; since
  2026-11-17 the safety phrase screen is gone too, and safety is the reply's own judgment. The rules live in
  `mani.md`, and the reply reports its judgments in typed fields (`action`, `stage`, `safety`). What code still
  matches is not about meaning: a tap against the labels of the buttons it showed (`taps.find_tapped_prompt`), their
  message against Mani's last reply (`text.copies_last_reply`), and dashes. A paused framework moved back brings no
  phrase list with it (2026-10-12).
- **Retired 2026-11-17: each reply says what is new and how it changes Mani's reading, as a guess they confirm or
  correct, with one question that tests it** (muhammad, 2026-10-26). Because the prompts and scenario flags that
  held it are gone; `mani.md` holds what it kept (2026-11-17).
- **Retired 2026-11-17: Mani's voice as a shared shape plus the style file, with the check's layout and the stage
  options laid out by code** (muhammad, 2026-10-22). Because code no longer lays out or adds to the reply; the
  model writes every word and `mani.md` holds the voice (2026-11-17).
- **Retired 2026-11-17: the context block explains itself** (2026-10-09). Because the block is gone; the facts are
  plain sentences sent after their message (`facts.facts`) (2026-11-17).
- **An open offer is read from the database, not from the buttons on screen.** Because an offer can stay open with no
  buttons showing, and a typed yes to it then started nothing (2026-10-09). The offer row stands at the invitation
  (`offering`) or after Tell me more's explanation (`steps`); a tap on Start starts it only while it is open
  (`taps.tap_event`), and a typed yes starts it after the steps when the reply moves to its first stage
  (`decide.decide`). A lapsed offer (its row retired, phase null) is no longer open: an old button starts nothing and a
  new offer may come (the final review, 2026-11-18,
  `test_an_offer_they_moved_past_is_no_longer_open_and_comes_back_when_they_ask`).
  `test_start_starts_only_the_framework_on_the_offer_that_is_still_open` in `test_taps.py`,
  `test_a_typed_answer_to_an_open_offer_is_decided_by_the_reply` and
  `test_prose_under_an_open_offer_keeps_it_open_once_with_the_same_buttons` in `test_decide.py`. Reworded 2026-12-01
  (her invitation and Tell me more replace the lead-in and the five steps). Because Lolly's threshold standard is
  binding (muhammad's ruling, 2026-12-01): her capsule specification. To build: plan Task 3; list D43.
- **Retired 2026-11-17: "It hit me so hard" is not violence** (2026-10-08). Because the phrase screen it corrected
  is gone (2026-11-17).
- **A chat-tester browser session is remembered for seven days**: reason unknown, muhammad to confirm.
- **Also settled: OpenRouter only, asyncpg not PostgREST, the `public` and `admin` split, the `mani_service` role,
  three security definer write functions, no streaming.** Settled with them: the deterministic safety screen as the
  only thing that locks a thread (superseded 2026-11-06, when nothing locked, and 2026-11-13: no phrase locks, and
  danger that continues with nothing in place pauses the chat, see the safety entry; the screen itself was deleted
  2026-11-17), and in process routing.
  Because: one provider was ever used (2026-09-14); a turn's writes must succeed or fail together, which
  PostgREST cannot do (2026-09-15); anything PostgREST exposes is reachable with the anon key (2026-09-15);
  a backend acting as `authenticated` let users forge Mani's replies (2026-09-16); the definer functions write
  rows no plain grant should allow (2026-09-15); a small model over-fires the crisis flag on ordinary
  distress (2026-09-29); plain request and response is acceptable while turns stay short (2026-09-14; measured
  2026-11-05, see "Mani's text is not streamed to the person").
  In process routing no longer describes the code (`router.py` is gone and the model chooses the framework):
  muhammad to reword or drop it.
- **What a model call was sent and answered is kept, for 14 days, only for an account marked for test review; no
  setting turns it on for everyone.** Because Manasa wants internal testing reviewed without an extra copy of
  investors' conversations (2026-12-21, R558; kept in our own database and never sent to a hosted tracing tool since
  2026-12-03, because prompts carry the person's words, which are health data). The mark is `app_metadata.test_review`
  (`Claims.under_test_review`, `scripts/grant_test_review.py`); it also decides whether a turn's notes, record and
  raw reply are kept and sent back. `test_only_an_account_under_test_review_has_its_calls_kept_and_its_record_with_the_turn`,
  `test_test_review_comes_from_app_metadata_only`. `admin.llm_call_contents`, `llm.client._record`,
  `scripts/trace.py --prompts`; `tests/integration/test_llm_call_contents.py`.

## Before it takes real traffic

Ordered by what breaks first. Release order for the fix wave of 2026-11-25 (full checklist:
`docs/release/2026-11-25-release-checklist.md`): migrations 044 → 047, 049, 050 (all additive), then deploy,
`scripts/seed.py`; once the new code is live, `supabase/after-deploy/051_drop_unused_pause_and_pacing_columns.sql`
(the code before it reads `chat_pauses.checked_at` on every turn, so this drop was 048 and moved out of the release);
`scripts/seed_exercises.py` and the MP3s when the recordings are available (until then the library's topics are the
existing categories).

0. **Zero data retention for summaries and transcription (2026-11-24).** Every call now asks for ZDR endpoints. Before
   deploying, confirm on OpenRouter that `openai/gpt-6-luna` and `openai/whisper-large-v3` have ZDR endpoints and that
   the transcription form fields `provider[zdr]` are accepted; otherwise every summary fails. `OPENROUTER_ZDR=false`
   turns it off without a code change.
1. **Hosted Data API settings.** `supabase/config.toml` configures local development only. On a hosted
   project set `auto_expose_new_tables` off and the exposed schemas to `public` and `graphql_public` by hand;
   `db push` does not carry them. Run `scripts/test_db.sh --local` against the hosted database first, or a
   user could clear their own crisis flag.
2. **The one-call turn needs its migrations and seed in the same release.** `supabase db push` for 039 (reshapes every
   thread's record and clears rewind snapshots) and 040 (drops two columns), then `scripts/seed.py`, which seeds the
   `mani` row with its model and hosts and switches the retired prompt rows off; the turn refuses to load without the
   `mani` row (`cache.REQUIRED_PROMPTS`). 040 and 041 (drops the stored per-person memory for good) run only after
   the code that no longer reads them is deployed: code from before 2026-11-18 reads `threads.check_at_message_count`
   and selects from `admin.user_memory` on every turn, so either one ahead of the deploy fails every chat. Done on
   hosted project `aipgficduzufstilndbw` after the PR #58 deploy: 039–041 pushed and seeded (2026-11-18). 042 (folds
   two record keys into `worry_about`, clears rewind snapshots) runs only after the code that reads `worry_about`
   is deployed; until then the code from before it reads `danger_about` and `asked_about`. 042 is on hosted
   (muhammad confirmed 2026-11-24). The library branch's
   `042_exercise_audio_optional.sql` (`feat/library-descriptions`, stashed) becomes 043 when that branch comes back;
   muhammad's local dev database already records version 042 for it.
3. **Rate limit and cost ceiling.** `DAILY_MESSAGE_LIMIT` defaults to 300 (0 turns it off); muhammad can change it
   in the environment. `MINUTE_MESSAGE_LIMIT` is 10, and neither applies while a safety worry is open. There is no per user
   cost ceiling; `admin.llm_calls.cost_usd` (migration 044) is what one would sum. A retried send with the same `client_message_id`
   returns the first reply for free.
4. **Crisis resources are reference numbers, US only.** `crisis.RESOURCES` holds 911, the 988 Suicide & Crisis
   Lifeline and Crisis Text Line (muhammad, 2026-11-13); `crisis.pause_reply` names 911, and 988 for themselves or an
   unknown kind; `crisis.TROUBLE_REPLY` and the limit refusals name 911 and 988; the pop-up shows 988 (call and text)
   and 911; none names Crisis Text Line;
   the pop-up also links Find A Helpline (findahelpline.com), listed for every country. The specifications refer to an
   approved protocol and helpline list and contain neither. Needs the client's list, by country; until then the pause
   text gives US numbers to everyone, wherever they are.
5. **The OpenRouter balance and the chat's hosts.** The chat runs on OpenAI first, and on Azure only for a chat call's second
   request (`content/prompts/mani.md`); when neither answers, every turn gets the fixed reply. A low balance limits parallel calls and returns 402: keep the account
   topped up and watch for 402 errors (the design's risks, 2026-11-17).
6. **Migrations are not run by anything.** `supabase db push` is manual. Migration 044 (`llm_calls.cost_usd`) must be pushed before or with the
   deploy that records it: the code writes the column on every model call (2026-11-24).
7. **The catch-up cron needs Vercel Pro.** `backend/vercel.json` calls `/internal/cron/catch-up` every 5 minutes,
   with `CRON_SECRET` set on the project. Vercel Hobby refuses to deploy a cron that runs more than once a day, so the
   file must not reach a branch a Hobby project deploys from.
8. **`CORS_ORIGINS` must name the deployed web origin**, or `web/` gets no browser response. Mobile is
   unaffected.
9. **Pool and load.** Set the hosted `DATABASE_URL` to the transaction pooler: host
   `aws-0-ca-central-1.pooler.supabase.com`, port **6543** (today 5432, the session pooler), same user and database.
   Then `supabase db push` for migration 031. Load-tested offline only (Latest measurements): one instance served
   100 people with no errors; at 500 the database held and 30% of sends were refused by the 100 model-call slots.
10. **The backend's database role.** `001_initial_schema.sql` grants `mani_service` to `postgres`. If the
    deployed `DATABASE_URL` connects as anything else, `set local role mani_service` fails. Grant it to that role,
    never to `authenticator`.
11. **Email confirmation is not enforced** and **app attestation is absent.** Confirmation needs
    `enable_confirmations` in Supabase and SMTP; do not read `email_verified` from the token, because the user can
    write it. Attestation layers on after the rate limit, in front of the chat endpoint only.

## Open decisions for muhammad

From the one-call rebuild (the design's "Calls made" and the build's flags, 2026-11-17 and 18), each with the answer
I recommend:

- The body check-in is deleted rather than kept paused. Recommended: confirm; if the client wants it back, rebuild it
  as an action of the turn.
- `threads.understanding` is reshaped in place rather than replaced by new columns. Recommended: confirm.
- The follow-up endpoint stays for the summary only, with `read` always false. Recommended: confirm until the backend
  moves to a stateful host.
- Conversations in progress keep their declined and finished lists, rebuilt by migration 039; a set declined before a
  later offer replaced the row can be offered once more. Recommended: accept.
- A message past the day's or the minute's limit is refused unread. In an ordinary conversation the refusal names
  no number (V2, Part Three 15), so a first disclosure past a limit gets none (`crisis.TOO_FAST`, `crisis.DAILY_LIMIT`).
  Recommended: confirm.
- In 1 of 3 suite runs MiniMax offered ABCDE to an anxious person who had asked three times for "one simple thing to
  try" and was pointed to the library each time ("library only" for exercises). Recommended: keep library only, and
  check this conversation by hand after any change.
- The chat costs about $0.021 a turn, ten times the earlier budget, and the client has not been told. Recommended:
  tell her before real traffic.

Earlier:

- R2's 4 s median (2026-10-14): the rebuild's evaluation measured a median of 3.8 s a turn on MiniMax at `low`
  (2026-11-17), not the model and effort the chat runs now (GPT-6.1 Terra at `high`, a 13.8 s median on its first chat); tell
  the client.
- Tell the client (2026-11-17): inside a set, Mani goes one stage per reply; a stage the chat already answered is said
  back in one sentence and the next stage's question follows, never "Is that right?".
- Tell the client (2026-10-08): "overwhelming" was removed from the Structured Problem Solving description,
  since every offer showed a feeling the person had not named; Supportive and Reflective questions were
  written for the 26 stages whose three styles were identical (the client's wording is kept as Direct, or as
  Reflective for ACT `present`). Have them review the new lines. (The offer buttons are now the client's own, from
  her sequence document of 2026-11-18.)

- The client's crisis resources and safety wording (point 4 above).
- Tell the client (2026-11-17) how an offer comes now: once Mani has said the core back and it was not corrected,
  with no check before it and no count of messages; the offer is where they confirm or correct (R1, R14, R30, R33),
  in every style, and have them read about five real Supportive and Reflective transcripts.
- Tell the client (2026-10-13): by their own cheat sheet, their sample conversation is Structured Problem
  Solving, which is paused, so it gets ABCDE or Thought Reframe for now (R15).
- Tell the client: when a person asks Mani to pick, it offers one small draft step to accept
  or change, which the Behavioral Activation specification's "must not choose the activity" does not allow
  as written.
- Tell the client: a person who cannot say what to do is offered up to three options at the first
  "I don't know". Both depart from the literal Structured Problem Solving example.
- Panic with no action in sight: the overview sends it to DBT STOP, the STOP specification is written around an
  action about to be taken. The client's call.
- Whether a crisis turn should hand off to an exercise. Left out on purpose; do not add it as a missing branch.
- The three styles still differ little in length and question rate. Schema field order was the lever that worked
  for openers; more prose rules did not.
- Revisit the grief veto (Behavioral Activation after loss words) with real transcripts.

- **Home's Daily Practice is a rotation the admin portal orders by each exercise's Daily Practice position: a person
  sees position 1 on their first day, the next at each local midnight, and the first again after the last. The first
  day is kept on the phone. Only recorded exercises are shown.** Because Manasa set seven exercises in rotation order,
  starting with Breathe In Calm, and every investor's first look should be the first of them (muhammad, 2026-12-15).
  `admin.exercises.daily_practice_position` (`20261215130000_exercise_daily_practice_position.sql`),
  `exercises.list_active(daily_practice=True)`, `mobile/src/lib/home/daily-practice.ts`; `test_queries.py`
  (`test_daily_practice_holds_its_rotation_in_order...`), `daily-practice.test.ts`.

## Open engineering

- **Production is Vercel Hobby functions in iad1, with the database in ca-central-1** (as of 2026-11-05, **unverified
  since**; the Status section's hosting note has the other story, Vercel Pro on "mani-app" in us-east-1). Work started after a response
  was lost there: it suspends or ends the function (Vercel's `waitUntil` is Node and Edge only). Nothing runs after a
  response any more (2026-11-05); the app asks for the summary (see "Mani's notes" in Decisions in force). The rest of
  this entry is the evidence from before that: 15 of 49 `understanding` calls of
  2026-11-01 to 05 timed out at 61 to 335 s against a 60 s wait, background calls spent p50 6.3 s between OpenRouter
  finishing and our row being written (chat: 0.33 s), and both memory-fold retries never wrote a row, so the person's
  picture and memory are being lost (`docs/latency-report-2026-11-05.md`, sections 5 and 9). Every database round trip
  also crosses from iad1 to ca-central-1. Kept on Vercel for now by muhammad, 2026-11-05. The fix is a container host
  near ca-central-1 (the `Dockerfile` is ready) or a queue for the background work.

- **Hosted and local schemas match** as of 2026-10-07, checked read-only: the same migrations, columns,
  enums, functions and RLS policies, and the same prompts, frameworks and exercises (only seed timestamps
  differ). The production deployment is `45543ed`, the head of `main`. What prod's environment variables
  hold is not readable, so those are unchecked. Migrations 037, 039 and 040 have run only locally since.
- **Migration numbers were reused across the reverted branches.** `011` was both
  `technique_state_holds` and `technique_outcome_stopped`; `013` was both `llm_call_decision` and
  `llm_call_facts`. Reviving any of those branches collides again.

- **Redesigns the rebuild deferred, for muhammad** (its /simplify pass, 2026-11-18): one object for the turn's
  situation instead of 17 keyword arguments through `_turn`, `_apply`, `facts` and `decide`; `Decision` carrying what
  this turn declined or finished instead of the full lists; the end check as its own pending safety question instead
  of setting `threads.safety` to unsure; the safety rules taking the reply's `Safety` directly instead of translating
  danger to now; buttons recognised by a structured kind instead of lowercased labels; one settings override instead
  of setting `MINUTE_MESSAGE_LIMIT` before import (the pytest conftest); one threads UPDATE per
  turn; the successful `llm_calls` row written off the critical path; the context window cut in SQL; the thread's
  version read from the loaded context; the limits checked only in the read pass; the summary refreshed one block
  early; one helper to dump and load prompts.
- **LangChain's `include_raw` raises a Pydantic serializer warning on every structured call.** Silenced in `main.py`
  and `pytest.ini`; the cause is upstream in `langchain-openai` (1.6.2 still raises it).
- **Generated TypeScript types** for `web/` and `mobile/` from the OpenAPI schema, with a CI gate. One workflow runs the
  backend's unit tests; nothing checks the frontends against the schema.
- **A worker process** for summaries, for when there is more than one instance.
- **Model-call capacity at 500 people.** One instance's 100 slots run out (Latest measurements, measured when each
  turn also held a slot for a reading after it, which is gone). Either more instances (Vercel adds them on its own;
  each has its own 100), or a higher `MODEL_CALLS_IN_FLIGHT` once OpenRouter's rate limit for the key is known.
  Unmeasured on Vercel and on the one-call turn.
- **`GET /v1/admin/models`**, which the prompt editor's model dropdown needs.
- **`appropriate_when` and `not_when`** are only in the paused framework files, which the seed does not read.

## Latest measurements

The measurements below are history. Evals were removed on 2026-12-04; a change is tested by hand in the chat-tester.

**Offline load test, 2026-11-05** (`scripts/locustfile.py`, one backend process on this machine, local Supabase
through its Supavisor in transaction mode, `scripts/fake_openrouter.py` at the production profile: first token p50
6 s and p90 12 s, then 1.6 s of text; each person sends every 30 to 60 s for 10 minutes, after a 20 s ramp):

| people | sends | errors | turn p50 / p95 / max | pooled DB backends, peak (active) | backend CPU mean / peak |
|---|---|---|---|---|---|
| 100 | 1,140 | 0 | 7.7 / 16 / 15.8 s | 5 (3) | 17% / 43% |
| 500 | 5,786 | 1,766 `429 rate_limited` (31%) | 7.6 / 17 / 17.8 s | 5 (5) | 35% / 68% |

At 500 the first thing to break is the instance's 100 model-call slots: about 9 sends a second, each holding a slot
for the reply (~8 s) and again for the reading after it (~8 s), need ~150. 977 readings were refused too, so those
people's pictures went unread. No `busy`, no database error. Before the prompt-cache fix the same run failed 3,694
of 3,708 sends `busy` (Decisions in force, the read-think-write entry). Not measured: Vercel's own concurrency per
instance, the cross-region round trips (local is ~0 ms), and a real provider's tail.

Taken 2026-10-01 with the earlier eval harness, since removed. The scenario script (deleted 2026-11-17) replaced it;
its first run was to be the next baseline. Re-measure after any change to prompts, framework content or the offer rules.

- Reached an offer: 36 of 36 conversations (grief had been 1 of 9). First offers at message 2 to 4.
- Redrafts (the loop is gone since 2026-10-12): 7% of replies across scenarios, 17 to 19% on the hardest
  chat (a colleague, an embarrassing meeting). Those are the turns that now go out as first written, and
  `Turn.checks` counts the three kinds that matter; read it in the next scenario run.
- Lost wallet chat (panic), three runs: the confirmation question after Try it went from 9 of 9 to 0 of 6;
  the bank step comes in the first or second reply. Three options at the first "I don't know" is
  still the minority.
- Behavioral Activation chat (comparing with others online), three runs: the first question after Try it asked
  for what they had stopped doing, a request to pick got one draft step in 4 of 6, and two of three runs
  reached the body check. One wallet start in five still asked for the problem again.
- Replies with no question before an offer: 1 of 39 on that chat (from 8 of 47).
- Wrong framework offered early: Direct chose ACT or a plan for a colleague chat that wants ABCDE, until offers
  for ABCDE, Thought Reframe and ACT were made to wait for the third message (Direct then chose ABCDE 3 of 3).
- Local Supabase answers on 54321 to 54324 on this machine, not the 5434x in `config.toml`. See
  `.claude/BACKEND.md`.
