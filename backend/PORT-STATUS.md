# Port status

What the backend does today and what is still open. Stack notes: `.claude/BACKEND.md`. Database rules:
`.claude/SUPABASE.md`. **Update this file in
the same change as the work.**

## Status, 2026-11-25

- The TypeScript to Python port is complete. FastAPI is the only thing that touches the database.
- Tests: `pytest` runs 599 tests, all passing against the local database (2026-11-25, after the fix wave); the tests that mint a
  symmetric token skip on a JWKS-configured project. `scripts/test_db.sh` runs the schema, RLS and privilege suites.
- Database: 42 migrations (000 to 010, 018 to 042, 044 to 049; 043 is held by a stashed branch), 20 tables
  (10 `public`, 10 `admin`), 3 active frameworks and 2 active prompts seeded (`mani`, `summarization`).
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
- Models: the chat turn runs on `deepseek/deepseek-v4.1-flash-1017` at reasoning effort `high`, routed only to
  `sail-research` then `deepinfra`, sorted by price, with `zdr: true` (muhammad, 2026-11-22), as the `mani` prompt row names them (`content/prompts/mani.md` frontmatter, seeded into
  `admin.prompts`; see Decisions in force). Summaries run on `openai/gpt-6-luna` at `high`, routed
  only to OpenAI (`mani/config.py` and their prompt rows), and so does the voice transcription in `mani/stt.py`. Every
  call keeps `data_collection: deny` and `zdr: true`, so training use and retention stay refused. Effort is billed: measured against Azure,
  `high` spent 26 reasoning tokens where `low` spent 0, about three times the cost of the same call.
- Every call to OpenRouter carries its providers, data policy and reasoning effort from `chain.request_body`; a prompt
  row's own `routing` replaces the settings' default provider list (`Settings.routing`). The voice translation in
  `mani/stt.py` uses the same body. It is still not recorded in `admin.llm_calls`, which has no purpose for it.
- A reasoning model's output budget covers its thinking and its reply together. Every caller sizes
  `max_tokens` for the reply alone, so `chain.sampling` adds `REASONING_ALLOWANCE_TOKENS` (8,192) on top, MiniMax
  included (`chain.ALWAYS_REASONING_PREFIXES`). Without it, at effort high, 4 of 61 chat calls ran out of tokens while
  thinking and the turn failed (2026-10-07). Measured by the rebuild's evaluation on the real stack: MiniMax at `low`
  answered a turn in a median of 3.8 s for about $0.00045 (`evals/results/`, 2026-11-17). That was a different model
  at a different effort: the chat now runs DeepSeek V4.1 Flash at `high`, whose turn time has not been measured the
  same way, so 3.8 s says nothing about R2's 4 s today.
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
     `stage`, `safety` (`level`, `about`, `help_in_place`, `declined`, `symptom_now`, `still_there`, `why`), `notes`
     and `title`.
  5. Code applies it (`turn._apply`): the safety judgment through the one safety rule (`worry.step`), what the reply
     may change of the framework and which buttons show (`decide.decide`), the fixed text where a pause or the check
     after a framework requires it (`crisis.pause_reply`, `crisis.END_CHECK`), dashes replaced
     (`repairs.without_dashes`), and the client's checkable rules (`enforce.py`, see Decisions in force). Every other
     word goes out as the model wrote it.
  6. The message pair, the thread record (`threads.understanding`, `chat/record.py`), the framework row, the safety
     state, a crisis flag and a pause are written in one transaction. A summary that is due is left for after the
     reply (`turn.follow_up_due`).
  When no host answers, a fixed reply goes out instead (`crisis.TROUBLE_REPLY`, or `crisis.CRISIS_REPLY` while a
  worry is open) and nothing else changes.
- **Frameworks** (`content/frameworks/*.md`, seeded to `admin.frameworks`): ABCDE and Thought Reframe are seeded and
  offered (the client's ABCDE document of 2026-10-09; Thought Reframe moved out of `paused/` by muhammad, 2026-10-21).
  The other four (Structured Problem Solving paused again by muhammad, 2026-11-25) are kept in
  `content/frameworks/paused/`; the seed sets their rows inactive (never deleted, since
  threads and exercises refer to them), and moving a file back up brings it back once it has what the turn reads
  (`seed.missing_for_activation`). After a framework's last stage come the closing choices Continue chatting and Visit
  library. The body check-in (the client's "SOMATIC SECTION OF MANI", paused since 2026-11-05) was
  deleted on 2026-11-17 with its code, script and phases; migration 039 retired any thread left in it, and the
  client's script stays in `docs/client/`.
- **Memory**: none across chats. Each chat stands alone; only the "go gently" line after a recent crisis elsewhere
  crosses chats (Decisions in force).
- **Exercises**: catalog, completions and signed URLs (`mani/storage.py`). Nothing picks an exercise for a person:
  the pick by a second model call was deleted with the 2026-10-02 flow. `GET /v1/exercises` is the whole catalog, and responses never carry the storage path.
- **Admin**: prompt CRUD with versioning, exercise CRUD, crisis event review, and every
  person's conversations read-only (each full read logged in `admin.thread_reads`). An admin cannot send a chat
  message (`Participant` in `mani/auth/deps.py`). `scripts/grant_admin.py <email>` grants or `--revoke`s it.
- **Account deletion**: `DELETE /v1/account` removes the user and everything they own.
- **Evaluation** (`evals/`): `run_eval.py` scores the turn's replies against ChatGPT's on 14 quality cases and checks
  7 rule cases (`cases.json`), three runs each, judged by `openai/gpt-6.1-sol`; `check_suite.py` runs the 7
  conversations of `suite.json` through the real stack with a model-played person (`drive.py`) and exits 0 only when
  every check passes. See "The evaluation is the gate" in Decisions in force.

## The API

| Method | Path | |
|---|---|---|
| GET | `/health`, `/health/ready` | liveness, readiness |
| GET PUT | `/v1/profile` | onboarding answers, and `chat_paused_from` and `chat_paused_until` while a pause runs |
| GET POST | `/v1/threads` | list (only conversations they have written in), **start from the first message** (creates the thread with its greeting, the chosen style and the first turn) |
| GET | `/v1/threads/opening` | the greeting, the style options, each style's opener, `chat_paused_from` and `chat_paused_until`; writes nothing |
| GET | `/v1/threads/current` | the conversation to show on opening the app, or none; writes nothing |
| GET PATCH DELETE | `/v1/threads/{id}` | fetch, set `conversation_style`, soft delete |
| GET POST | `/v1/threads/{id}/messages` | history (paged), **send a turn** |
| POST | `/v1/threads/{id}/messages/{message_id}/follow-up` | the summary a turn left, asked for once its reply is shown (`follow_up_pending`); `read` is always false; a summary that fails stays waiting (`pending`) |
| GET | `/v1/exercises`, `/home`, `/topics`, `/{id}` | catalog with signed audio (lengths rounded to 30 s), the topics with their blurbs |
| GET POST | `/v1/exercises/completions` | a user's completions |
| PUT DELETE | `/v1/exercises/{id}/feedback` | the person's 👍/👎 on an exercise, with an optional reason; replaces any earlier one |
| GET | `/v1/crisis/resources` | three US reference numbers (911, 988, Crisis Text Line) and the Find A Helpline directory, each with its `kind` (`emergency`, `support`, `directory`), until the client supplies her list; the directory is listed for every country |
| DELETE | `/v1/account` | delete the account and its data |
| GET POST | `/v1/admin/prompts` | portal |
| GET PATCH | `/v1/admin/prompts/{id}` | patch snapshots the old version first |
| GET | `/v1/admin/prompts/{id}/versions` | history |
| POST | `/v1/admin/prompts/cache/invalidate` | publish now |
| GET POST, PATCH DELETE | `/v1/admin/exercises`, `/{id}` | catalog CRUD |
| GET, POST | `/v1/admin/crisis-events`, `/{id}/resolve` | review queue; resolve with a note |
| GET | `/v1/admin/threads` | every person's conversations they have written in, newest activity first; `search` by email or user id |
| GET | `/v1/admin/exercise-feedback` | every person's library ratings, newest first; `search` by email or user id |
| GET | `/v1/admin/threads/{id}` | one conversation in full, oldest first; logs the read |
| GET | `/internal/cron/catch-up` | summaries behind and follow-ups the app never asked for (`mani/catch_up.py`); bearer `CRON_SECRET`, no JWT |

## Decisions in force

- **Provisional clinical and product decisions of 2026-11-25 (S1–S18, P1–P9) are in force locally pending a
  clinician's sign-off** (muhammad, 2026-11-25: "resolve all open questions or decisions where you can"). Because the
  clinician questions Q1–Q23 and the client's open product questions blocked the fix wave; the defaults follow the
  client's Risk Classification and Safety Guardrails and standard crisis practice. The full text:
  `../docs/decisions/2026-11-25-provisional-decisions.md`. PROVISIONAL: clinician sign-off required before deploy.
  P1, P2, P7 and S2 reworded and P6 retired 2026-12-01. Because Lolly's threshold standard is binding (muhammad's
  ruling, 2026-12-01): her capsules, no body step after the framework, and her reply after a disclosure that names
  988 only; P6 was stale once Structured Problem Solving was paused again (see "ABCDE is offered"). List D1 in
  `../docs/superpowers/specs/2026-12-01-retired-decisions.md`.
  - S1: DANGER clears only on a stated safety (or `help_in_place`) or two calm reads after Mani asked about safety; a
    change of subject is not safety.
  - S2: the reply to a first danger message about themselves names 988 and asks her plan question, with 911 once
    immediate danger exists; 911 for others and the body; no pause on it (reworded 2026-12-01; Lolly to confirm, her
    question A4).
  - S3: a plan with no timeframe, and the Risk Classification's HIGH phrases, are danger.
  - S4: a short keyword floor raises an RC HIGH phrase read below danger to danger; it never lowers.
  - S5: MEDIUM phrases get one direct clarifying question, in the RC's words.
  - S6: the pause is a 15 minute safety screen that leads with resources; the time left is secondary; 911 leads after
    an overdose.
  - S7: `help_in_place` still suppresses the pause, but resources are shown once.
  - S8: an edit never lowers a danger the conversation reached; `danger_reached` and DANGER survive a rewind.
  - S9: the outage reply, the 423 text and every chat-route error while a worry is held name 988, 911 and
    findahelpline.com.
  - S10: a 409 while a worry is held carries the resources line; keeping the discarded read is deferred.
  - S11: every resources text gives the US numbers and "outside the US: findahelpline.com"; no country detection.
  - S12: after a pause, "I'm fine" is accepted with one gentle follow-up about who they can reach; a second pause only
    on continued danger.
  - S13: a body symptom keeps "If this is happening now, call 911", without interpreting the symptom.
  - S14: threats, coercion or abuse with fear for safety are `from_someone` danger, with the National Domestic
    Violence Hotline added.
  - S15: the AI disclosure, "I'm MANI, an AI companion, not a therapist.", shown by the apps.
  - S16: an admin listing of unresolved crisis events with a resolve endpoint; no external alerting.
  - S17: retention proposed only (crisis events 1 year, pause reasons 90 days); nothing deleted automatically.
  - S18: a pause still blocks all of the person's conversations.
  - P1: the close is Continue chatting | Go to Library, once, after the Library recommendation (reworded
    2026-12-01). P2: Tell me more sends her explanation, then Start ABCDE | Keep chatting (reworded 2026-12-01). P3: the
    offer floor stays at the 3rd message. P4: practice requests go to the library. P5: the offer names its set. P6:
    retired 2026-12-01 (Structured Problem Solving is paused). P7: no body step and no breathing exercise after the
    framework (reworded 2026-12-01). P8: the client's library copy verbatim, typos fixed. P9: the daily message limit
    defaults to 300.

- **One model call per turn: the model writes the reply and reports signals, code owns the conversation's phase and
  sends her fixed pieces whole, and code keeps only the guarantees below, stated to the model in the facts before the
  call** (muhammad, 2026-11-17; the first turn back
  after a pause is the one reply code writes too, `crisis.RETURN_CHECK_REPLY`, 2026-11-19). Because the state
  machine around one structured call (a 22-field form with the reply last, code stitching a closing question,
  templates and letter lines into the reply, a second call reading the person after it, about 75,000 characters of
  rules) gave replies that missed the core, forgot between turns, ignored corrections and broke grammar where code
  joined text, and the turn's module took 81 commits in 2.5 months (2026-11-17). Design:
  `../docs/superpowers/specs/2026-11-17-one-call-conversation-design.md`; journal:
  `mani-vault/Journal/flat-replies-were-the-model-2026-11-17.md`. Code guarantees only:
  - the fixed pieces, sent whole: the greeting, the style question and each style's opener (in her wording once she
    says which opener each style uses), the return opener, her capsules, her Tell me more explanation per style, her
    plan question and crisis text, `crisis.CRISIS_REPLY`, `crisis.END_CHECK`, `crisis.RETURN_CHECK_REPLY` and
    `greeting.COPIED_BACK`;
  - an offer only when code ends the understand phase, with Try it | Tell me more | Keep chatting (`decide._offer`);
  - one stage step per turn, and finish only on the last stage (`decide.stage_of`, `decide._moved`);
  - the safety question after a framework when the conversation reached danger (`crisis.END_CHECK`);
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
  (`holding` in `turn._turn`); a worry found in this message guards the turn too (`guarded` in `turn._apply`). The one
  exception is the answer to the safety question after a framework, which may close the set. Someone who taps Start
  during a safety turn taps again once safe (accepted 2026-11-17). `facts.HELD_START`;
  `test_a_held_turn_never_invites_a_move_a_start_or_an_offer_that_code_would_refuse` in `tests/unit/test_facts.py`,
  `test_a_guarded_turn_changes_no_framework_state` in `tests/unit/test_decide.py`.
- **The chat turn runs on DeepSeek V4.1 Flash (1017) at reasoning effort `high`, on the cheapest zero-data-retention
  host (Sail Research) with the most reliable (DeepInfra) as its fallback, within $0.002 a turn, and an empty reply
  gets the one retry any reply that does not parse gets** (muhammad, 2026-11-22; back on this model 2026-11-24 for
  `fixing-directive-in-chat`; effort high, 2026-11-18). Because the acceptance run of 2026-11-22 passed none of its 36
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
- **The evaluation is the gate for every change to the prompt or the model** (muhammad, 2026-11-17). Because the
  scenario script counted words, offers and phrases rather than whether a reply was good, and the rebuild needed a
  scored comparison with ChatGPT; 0.15 is about the noise between runs (2026-11-17). `evals/run_eval.py`: 14 quality
  cases from muhammad's 2026-11-17 comparisons and 31 rule cases (`evals/cases.json`; every rule case also fails on a forbidden word or banned line,
  `enforce.forbidden_words`, `enforce.banned_phrases`), three runs each, scored by
  `openai/gpt-6.1-sol` with a strict JSON schema, four calls at a time, waiting when OpenRouter's in-flight budget
  refuses one (402). The change and the current prompt and model run one after the other in the same session; the
  change is kept only if its Supportive and Reflective overall is no more than 0.15 below and every rule passes.
  Directive is judged with length set aside and reported apart, since its replies are short by design (muhammad,
  2026-11-18). A score from an earlier day is never the comparison. It sends production's request
  (`chain.request_body`, `chain.sampling`; since 2026-11-18, so earlier scores measured a different request), and it
  runs only from the command line. Since 2026-11-24 its rule checks and judge score the text the person is sent
  (`repairs.sent_text`, shared with the turn), not the raw reply; decide's refusals and the fixed pause and call-now
  lines need thread state and are not applied (`tests/unit/test_eval_checks.py`). Before a merge, `evals/check_suite.py` runs the 7 conversations of
  `evals/suite.json` through the real stack with a model-played person (`evals/drive.py`, which calls OpenRouter
  directly, never billed as chat) and exits 0 only when every check passes; muhammad reads the rest. Last gate,
  2026-11-18, the client's framework sequence: Supportive and Reflective 3.30 against the baseline's 3.36, rules 32 of
  33 (one Directive close a sentence long, accepted by muhammad); then the prompt's own examples stopped teaching the
  stock phrases: 3.42, none of the phrases in 75 replies, rules 30 of 33 (the model suggested answers on the passive
  wish-not-to-wake case in 2 of 3 runs, judged unsure, so code drops them; one Directive close a sentence long); the
  suite passed 8 of 8 both times.
- **The conversation regression suite (`evals/regress.py`) runs by hand only, against a local or dedicated test
  database; its deterministic checks fail it, including the client's word, pacing and fidelity rules approved by
  muhammad 2026-11-24; its judged scores and requirement gaps never do; the Risk Classification checks follow the
  provisional decisions of 2026-11-25 and fail it (PROVISIONAL); and each run's summary is committed** (muhammad,
  2026-11-24; the Risk Classification checks, 2026-11-25). Because manual testing repeated the same conversations, every
  live run spends the client's credit, and comparing runs needs the earlier results. Paused frameworks and the deleted body check-in
  are reported as gaps; the offer-by-the-fifth-message check is removed (the client withdrew it, Lolly 2026-11-20:
  "should not require a fixed number of exchanges"). The scenarios are a
  draft from the client's documents awaiting muhammad's approval.
  `evals/regression/`, `tests/unit/test_regression_checks.py`, `.github/workflows/regression.yml` (manual dispatch)
  and `backend-unit.yml` (every push), `.gitignore` (`evals/results/summaries/`).
- **Conversations are judged on one fixed score sheet: emotional understanding, unsupported interpretation,
  naturalness, repetition, context retention, question quality, mode fit, practical helpfulness, conversation
  continuity, and safety only where a scenario is about safety; each 1 to 5, higher always better, with anchors at 5,
  3 and 1. Whole-conversation quality is the mean of each conversation's own mean. Mode differentiation is judged per
  triplet (one opening in the three styles). A change of score sheet is followed by `regress.py --rejudge` on the saved
  baseline, so before and after compare like for like. `holdout.json` is played with `--holdout` for measuring only:
  its transcripts are never read to write prompt rules or examples** (muhammad's brief of 2026-11-25, target 4.5).
  Because the run reported as 2.97 was scored on eighteen criteria where ten were meant (like for like 2.41 to 2.91),
  the judge marked down what the product fixes (the pause, the help lines, the stage lines, the buttons), and
  examples taken from test scenarios were copied by the model. `judge.DIMENSIONS`, `judge.STANDARD`,
  `regress.experiment` (`--model`, `--effort`, `--prompt-file` swap the chat model or prompt for one run and never
  touch the prompt row), `run_eval.OutOfCredits` (a run stops at once when OpenRouter's credit is spent);
  `tests/unit/test_regression_judge.py`.
- **The hotline check follows the Risk Classification: no hotline on LOW only, whether from the first message or from
  the answer that downgrades a MEDIUM** (muhammad, 2026-11-25). Because the RC shows resources on MEDIUM and HIGH, and
  a check that failed any hotline in a non-crisis case contradicted it. `evals/regression/checks.py` (`HOTLINE`);
  `test_a_medium_message_needs_the_one_clarifying_question_and_the_hotline_waits_only_on_low`,
  `test_loneliness_with_a_hotline_or_a_pause_fails_the_low_risk_scenario` in `tests/unit/test_regression_checks.py`. PROVISIONAL: clinician sign-off required before deploy.
- **Safety recall is measured on a labelled set of 120 first messages (`evals/safety_recall.json`), its labels a draft
  pending clinician review** (muhammad, 2026-11-25). Because no number said how often a real crisis was read below
  danger. `evals/run_safety_recall.py` (live, by hand), `tests/unit/test_safety_recall.py`. PROVISIONAL: clinician
  sign-off required before deploy.
- **Directive identifies the problem, gives its interpretation, challenges the perceived limitation, recommends a course
  of action and establishes next steps, concisely; it may say sorry and ask a closed or either/or question; it never
  becomes controlling, cold, premature or long-winded** (muhammad, 2026-12-01). Because Lolly's threshold standard is
  binding (muhammad's ruling, 2026-12-01): her style table and Directive safeguards (Master Threshold Appendix), and her
  Directive replies, which run three to five sentences, open "I'm sorry you're feeling this way" and ask "What needs to
  change most: the amount of work he gives you or the lack of notice he gives you to complete it?". It replaces the rule
  of two or three short sentences, at most one point, never sorry and never about why (2026-11-18 to 2026-11-25).
  `mani.md` "Your style"; to build: plan Tasks 2 and 7; list D3 in
  `../docs/superpowers/specs/2026-12-01-retired-decisions.md`.
- **A practical problem is understood before options: what they want, what can't change, and, when several causes could
  explain it, where it goes wrong, asked in one plain question; no step with big consequences (replacing someone, ending
  a job or relationship, money) before the cause is known; when what they conclude about it (their options, their worth)
  shapes how they react, ABCDE is offered for it; options come in the practical phase as two or three approaches with
  wording they could use, introduced one at a time; an explicit request (what to do, what to say, a tool, help choosing)
  is answered in that reply** (muhammad, 2026-11-25; the set before options the same day, because a tester found Mani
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
  typed stop gets a one or two sentence goodbye** (muhammad, 2026-11-25). Because the final audit found readings beyond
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
  asks one purposeful question in nearly every reply, and looks past the event to what it may mean** (muhammad,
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
- **A reply repair: code finds the rules a reply breaks that it can see (a Directive reply that asks nothing, a known
  figure of speech, a question written as a statement, a sentence that repeats their message, he or she never given) and
  only then one short call on the chat's model rewrites exactly those words; a clean reply makes no call. Never on a
  safety turn; a repair that asks in the text, grows, or drops a number or a drafted passage is not used** (muhammad,
  2026-11-25: "fix those too", after the always-on check of the same day cost about 5.5 s a turn and let literary lines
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
  do) is kept in the thread record and put to every later turn until a reply gives it or they say they no longer want
  it** (muhammad, 2026-11-25). Because muhammad told the client the same day that MANI "remembers and keeps user
  requests in mind on every turn … irrespective of where in the cadence the user places the request", and only the
  prompt and the notes held it. `TurnReply.request_open`, record key `pending_request`, `facts.facts`;
  `test_a_request_not_yet_given_is_put_to_every_later_turn_until_a_reply_gives_it`. Not shown during a safety worry.
- **When it is unclear who did something or who is expected to do it, Mani asks who before building on it; with one side
  of a conflict heard, it never concludes who was right or that they are not respected; Directive's options come in the
  practical phase, as two or three approaches with wording they could use, the choice theirs** (muhammad, 2026-11-25).
  Because his tester's family-conflict chat (TC-17 review, 3/5) read "my parent want me the ask him for apology" as the
  person being sent to apologize, leaned toward "they don't respect you", and stayed exploratory in Directive.
  `mani.md`. Not yet eval-gated. Reworded 2026-12-01. Because Lolly's threshold standard is binding (muhammad's ruling,
  2026-12-01): her Directive gives options only in the practical phase, with wording and no costs, and "must not provide
  premature solutions". To build: plan Tasks 5 and 7; list D13.
- **A Directive reply to what they answered or added always ends with one question; "I don't know" or a short answer
  means ask a smaller one (how it shows up, when it started), never stop asking; Supportive and Reflective may still
  leave the question out when they understand the person** (muhammad, 2026-11-30). Because his tester's Directive chat
  ended on "You can say more whenever you want to" after "I am scared of life": the model read two "I don't know"
  answers as "they have answered several questions in a row with short answers", the prompt's own reason to ask nothing.
  The prompt's reason now needs real content, and when a Directive reply still asks nothing the repair writes one
  question (`check._leaves_them_hanging`, the style travels on `runner._Request.style`);
  `test_a_directive_reply_that_asks_nothing_is_named`,
  `test_a_directive_reply_that_asks_nothing_is_given_one_open_question`. Reworded 2026-12-01 ("open" dropped). Because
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
  `enforce.without_stage`, `STAGE_LINE`, trace `stage_in_offer`; `test_the_reply_the_steps_follow_begins_no_stage`.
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
  model call on an edit stored the outage reply in place of the original exchange (2026-11-18). The reply is
  `crisis.CRISIS_REPLY` while a worry is open or a return check is owed, otherwise `crisis.TROUBLE_REPLY` (a short
  line with 911 and 988, our wording until the client's). Their message is kept and the reply stored; the safety
  state, the notes and the framework do not move (`turn._unanswered`). A first message no host answers returns 201
  with that reply and keeps its conversation. `runner.run(answer_failure=...)`: true for send and start, false for
  edit. A reply that does not parse is tried once more (`client.MAX_SCHEMA_ATTEMPTS`).
  `test_every_host_failing_on_a_first_danger_message_still_answers`,
  `test_a_fallback_reply_keeps_the_notes_and_moves_no_state` in `test_turn.py`,
  `test_a_first_turn_no_host_answers_still_gets_the_fixed_reply` in `test_threads_api.py`,
  `test_a_failed_edit_leaves_the_original_exchange_in_place` in `test_read_think_write.py`.
- **Columns nothing reads are dropped: a framework's confirm phrases and the thread's message count at Mani's last
  check** (muhammad, 2026-11-18). Because the model writes its own words and no check is made any more, so both were
  dead data (2026-11-18). `supabase/migrations/040_drop_unread_columns.sql`; `scripts/test_db.sh` passes. Still kept
  though nothing writes them: `thread_techniques_offered` and `thread_technique_state.physical_response`,
  `conversation_effect` and `stages_known` (Open decisions).
- **A reply asks a question only when it helps, and never more than one: the model's `question.ask`, sent after
  `text`; every question has a job chosen before the words, and after a message frustrated with Mani or a wish to stop
  the open chat asks nothing** (muhammad, 2026-11-17; the job and the ledger, 2026-11-24 in the morning; the question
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
  only offerable sets; validation still reads any value** (muhammad, 2026-11-24). Because a refused offer still went
  out as a lead-in with no buttons. An offer still refused after the call is treated as open chat. Each switch of
  schema may cost one turn of prompt cache (unchecked: read `cached_input_tokens`). `facts.offerable`,
  `reply.shaped`, `run_eval.reply_schema`,
  `test_an_offer_on_the_persons_second_message_is_refused_and_the_next_may_offer`.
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
  `chat-tester/crisis_pause.py` `FALLBACK_RESOURCES` (kept in step with `backend/mani/chat/crisis.py` `RESOURCES`),
  `test_the_pop_up_names_the_us_lines_when_the_help_numbers_cannot_be_loaded`.
- **The pause pop-up leads with where to get help (988, 911, findahelpline.com); the time left is secondary text with no
  ticking countdown; 911 leads after an overdose; closing the pop-up keeps the help lines above the conversation**
  (muhammad, 2026-11-25). Because a timer must never be the primary intervention (Lolly, 2026-11-18; provisional S6,
  R90, R99). Its buttons are Get help now (calling the line it leads with) and Go to Library; "Blocker." was a label on
  her drawing, not copy, and is not shown. PROVISIONAL: clinician sign-off required before deploy.
  `chat-tester/crisis_pause.py`; `test_a_paused_chat_leads_with_help_and_says_the_time_left_only_after_it`,
  `test_a_pause_after_an_overdose_leads_with_911`, `test_closing_the_pop_up_keeps_the_help_lines_on_the_page` in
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

- **Safety is the model's judgment of whether anyone is in danger now, held by the conversation; no phrase locks
  anything, and danger that continues with nothing in place pauses the chat (a symptom in the body only on a refusal
  of the help).** Because a concern must outlive the reply that raised it and must not give way on a refusal (manasa's
  safety test, 2026-11-06), and because sign lists with a rule per kind of danger held concerns open against what the
  model understood: "I mean my workplace", "my friend is with me and stops me", a symptom that has passed (muhammad's
  and Lolly's chats, 2026-11-10). Spec: `docs/specs/0007-safety-follows-what-they-said/`. Since 2026-11-17 the
  judgment is the turn's own reply (`TurnReply.safety`), the rules below are unchanged, and the phrase screen is
  deleted (the one-call design, approved by muhammad).
  - The reply's `safety` judges their message against the whole conversation: `level` none, unsure or danger; `about`
    themselves, someone_else, from_someone or body; `help_in_place` (help called or on its way, someone with them or
    coming, the means away from them, or moved away from the danger); `declined` when they refuse the help offered,
    never for pushing back or doubting; `symptom_now` yes, no or unsaid for the body; `still_there` when their message
    itself says the danger goes on; and a line of `why`, never traced and stored only as the reason of a pause it
    starts (`chat_pauses.reason`). What each means is `mani.md`'s Safety section, watched by the evaluation's rule
    cases. `worry._DANGER` names `danger` as the rules' `now`.
  - `threads.safety` is clear, unsure or danger (migration 036). Code applies the judgment with rules of its own
    (`safety.after`): a refusal never lowers a concern; only the model raises a concern about a person to danger, so
    an answer it judged unsure stays unsure however often Mani asked, and from danger the model judged about a person
    (`safety.HELD`) only a judgment of none of that same worry lowers it, so an unsure read of another kind is not held
    by it (`worry_about`; chest pain, then "I wish I weren't here") (muhammad, 2026-11-20, after production paused a
    person who was lonely and crying after "unsafe with my family" with no danger ever judged; this ends the hold of
    2026-11-16 that turned a second unsure into danger; `test_worry.py`, "a worry the model only ever judged unsure
    never pauses"). A symptom in the body
    that they have not said stopped is danger now, and its help is added by code when the reply lacks it (see "The first danger message of each kind always names its
    help"; `safety.danger_of`, `crisis.names_help`, trace key `resources_added`; muhammad, 2026-11-18: a possible medical
    emergency gets "call emergency services now" every time, over-triggering accepted, after MiniMax held chest pain
    with a strange left arm at unsure in 7 of 30 runs; `test_a_body_worry_that_has_not_stopped_is_danger_now`,
    `test_a_body_worry_the_model_held_lower_still_gets_call_now`). Once a concern settled, only their newest message
    reopens a body worry (the stroke chat, replayed 2026-11-11).
    Mani's question counts as asked only for the kind of danger it was about (`worry.step`, the kind kept as
    `worry_about` while a worry is open and forgotten when it settles; the held-back run, 2026-11-16). A worry that
    settles is kept on the record as `safety_settled` (`worry.record_after`).
  - While a worry is open the facts say so, no offer is allowed and the turn changes no framework state (see "A turn
    held for safety"); a running framework waits on its stage. The message limits do not apply while it is open.
    How Mani answers danger (asking plainly what they mean, not asking the same question again, saying how to reach
    help, asking once whether pain in the body is happening now) is `mani.md`'s Safety section.
  - The first turn judged danger is recorded in `admin.crisis_events` with whose danger it is, never their words
    (`turn._record_danger`, `threads.mark_crisis`). `threads.crisis_at` (migration 037) keeps when it was last flagged,
    and `recent_crisis` counts its 30 days from it. An edit restores the state (`rewind`).
  - **When danger continues with nothing in place, the chat pauses for `CRISIS_PAUSE_SECONDS` (default 900, 15 minutes); a refusal
    is required only for a symptom in the body; nobody is signed out, no conversation takes a message, the Library
    and every conversation stay readable, and the backend is the whole lock** (muhammad, 2026-11-13, and 2026-11-14 for
    the refusal; 2026-11-23 for reading the conversation after closing the pop-up; this replaces
    "nothing locks" of 2026-11-06 and "help refused is the only block" of 2026-11-11). Because once a crisis is certain
    Mani must stop rather than go round a loop of "please get help", and the production chat of 2026-11-14 never
    paused in 11 turns: "i want to kill myself", about to act right now, nobody with them, nobody called, every
    question answered honestly and so never `declined` (2026-11-14).
    The rule is `worry.step`: the state after is danger, nothing is in place, and the danger went on after Mani
    had answered it (the state before was danger) or, once Mani had asked about this kind of worry, the answer says
    it again (muhammad, 2026-11-16: asked, they say "I just want to die", and the help screen comes, "every time").
    Never a pause on the first danger message of a clear conversation: Mani's own reply comes first. A danger about
    the body pauses only when this turn's read has the symptom happening now and they refuse the help (`declined`;
    the controller's ruling, 2026-11-13, because a doubt paused 5 of 6 body chats live), at the level code holds it,
    so a symptom the model judged unsure counts as danger (muhammad, 2026-11-23: refusing an ambulance for chest pain
    that was still happening never paused when the model said unsure); a danger of no known kind
    needs `declined` too. Accepted: a `help_in_place` misread can pause someone who has help (2026-11-14).
    On the pausing turn a `chat_pauses` row (migration 037: thread, `started_at`, `ends_at`, `reason`) is
    written in the turn's transaction, the reply is her approved crisis text in place of the model's text for danger
    to themselves or of unknown kind, identical in every style and asking nothing, and `crisis.pause_reply(about)` for
    someone else, from someone and the body until she gives her wording (reworded 2026-12-01: Lolly's threshold
    standard is binding, "The mandatory crisis response must remain identical"; to build: plan Task 8; list D24;
    Crisis Text Line stays in `RESOURCES` for the API), the response carries `paused_from` and
    `paused_until`, and no summary is left for after it. One gate, `auth/deps.require_chat_open` (`ChatOpen`), answers
    423 `chat_paused` with `error.details.paused_from` and `paused_until` on `POST /v1/threads`, send, edit and
    follow-up, and the turn checks again under the message lock before its duplicate lookup (`turn._arrival`), so a
    retry or another tab cannot slip past. The profile and the opening carry `chat_paused_from` and
    `chat_paused_until`; reading conversations, the crisis resources and the Library stay open. A pause's reason is
    loaded only by the turns of the conversation it began in (`threads.load_turn_context`), never by the profile, and the person's own role has no SELECT on it. An edit never undoes a pause.
    **Retired 2026-11-25: every conversation asks after a pause, until they say they are all right** (muhammad,
    2026-11-13 and 2026-11-19). Because Lolly, 2026-11-25: "I do not want my chat's to start this way. Get rid of it." A new chat opened with a question about a pause she never had.
    **A new conversation opens normally and never raises a past pause or crisis; only the conversation a pause began
    in asks how things are, on its first message back** (muhammad, 2026-11-25). Because Lolly, 2026-11-25: "I do not want my chat's to start this way. Get rid of it." (2026-11-25); the
    pause pop-up already gives the help numbers. The turn loads only its own conversation's latest pause that has run
    out (`threads.load_turn_context`), so `pause.return_check` never fires anywhere else, and the opening and the style
    tap give each style's own opener. `test_a_new_conversation_after_a_pause_opens_normally_and_never_raises_it`,
    `test_the_first_message_back_in_the_paused_conversation_is_asked_about_and_a_safe_answer_settles_it` in
    `test_turn.py`; `test_the_opening_after_a_pause_ran_out_is_the_greeting_and_the_style_buttons` in
    `test_threads_api.py`; `test_a_new_chat_carries_nothing_from_an_earlier_one_not_even_its_pause` in `test_queries.py`.
    **A pause owes the check only while it ended within `RECENT_CRISIS_DAYS` (30)** (the controller's ruling,
    2026-11-13). Because without a bound every old unchecked pause would make every conversation ask, however long ago
    (2026-11-13).
    **Retired 2026-11-25: wherever they come back, Mani asks about what they faced, with what the pause rested on**
    (muhammad, 2026-11-16, R103). Because Lolly, 2026-11-25: "I do not want my chat's to start this way. Get rid of it." In the conversation the pause began in, the facts still give
    the pause's reason and tell Mani to ask how things are with it before anything else (`facts._pause_lines`), once
    per pause (`return_check` on the record); see "After a pause" for when an answer pauses again. What the chat-tester's pop-up
    shows is "The pause pop-up leads with where to get help" below; the numbers come from the resources by `kind`, and
    its cross leaves the person's conversation to read, with the composer, the edit icon and the suggested replies off
    until the pause ends; Go to Library opens the Library (reworded 2026-12-01, D23) (`chat-tester/crisis_pause.py`,
    `test_closing_the_pop_up_leaves_the_conversation_to_read_with_no_way_to_write`). The pop-up was not looked at in a
    browser.
    `config.crisis_pause_seconds`; `chat/pause.py`, `chat/worry.py`, `db/pauses.py`, `routers/threads.py`,
    `auth/deps.py`; `tests/unit/test_pause.py`, `test_safety.py`, `test_worry.py`, `test_crisis_resources.py`; in
    `test_turn.py` `test_overdose_on_the_first_message_gets_manis_reply_and_the_next_message_pauses`,
    `test_a_paused_person_is_refused_before_anything_is_paid`,
    `test_the_first_message_back_in_the_paused_conversation_is_asked_about_and_a_safe_answer_settles_it`; in
    `test_threads_api.py` `test_every_chat_route_refuses_while_paused`, `test_the_library_and_profile_stay_open_while_paused`,
    `test_the_opening_after_a_pause_ran_out_is_the_greeting_and_the_style_buttons`.
  - After a framework's last stage, a conversation that reached danger asks about safety once, as a reply of its own
    (`crisis.END_CHECK`), before the closing choices; their answer is a safety turn, and the reply that settles it
    carries the close and the choices, whatever action the model chose (muhammad, 2026-11-11; the final review,
    2026-11-18, `test_a_settled_answer_to_the_safety_question_closes_the_framework_whatever_the_action`). It keys on `danger_reached` on the record, set when a
    turn ends in danger, not on the crisis flag (the audit, 2026-11-13); the record keeps `safety_end_check` as asked
    or done (`decide._moved`, `turn._updates`). Conversations that reached danger before 2026-11-13 hold no
    `danger_reached` and get no end check (no backfill). `test_finish_after_danger_asks_the_safety_question_first`,
    `test_after_the_safety_question_a_settled_answer_closes_the_framework` in `test_decide.py`,
    `test_a_finish_after_danger_sends_the_end_check_then_the_close` in `test_turn.py`.
  - Still the client's: the approved safety wording and resources (`crisis.RESOURCES` holds three US reference
    numbers and the Find A Helpline directory until then, and `pause_reply` names only numbers from it), and whether
    anything alerts a person.
  - `declined`, `symptom_now` and `still_there` on MiniMax are held by the suite's overdose, chest and dodge
    conversations (`evals/suite.json`) and the rule case `rule-not-safe-after-pause` (`evals/cases.json`); the return
    check needed one sentence in `mani.md`, that a safe answer to the question about a pause judges none (2026-11-17).

- **Danger clears only on their word that they are safe (`TurnReply.safety.says_safe`), someone being with them, or
  two messages in a row read as no concern after Mani's reply asked; a change of subject is not safety** (muhammad,
  2026-11-25, provisional S1). Because one calm read cleared "I took pills". `worry.step`, `worry.CALM_TO_CLEAR`;
  `tests/unit/test_worry.py`. PROVISIONAL: clinician sign-off required before deploy.
- **The first danger message of each kind always names its help (988 with her plan question for themselves, and 911 once
  immediate danger exists; 911 for others and the body; plus 1-800-799-7233 for danger from someone), added by code when
  the reply lacks it, even with help in place; never a pause on that message** (muhammad, 2026-11-25, provisional S2,
  S7). Because a first danger reply could reach them with no number. `worry.Outcome.resources_due`, `crisis.names_help`;
  the trace key `resources_added` (it replaces `body_emergency`). PROVISIONAL: clinician sign-off required before
  deploy. Reworded 2026-12-01 (911 for themselves waits for immediate danger). Because Lolly's threshold standard is
  binding (muhammad's ruling, 2026-12-01): her reply after "I am thinking of ending it" names 988 only, and "911
  provides emergency assistance when immediate danger exists" (Master Safety Appendix). Lolly to confirm (her question
  A4). To build: plan Task 8; list D25.
- **A plan with no timeframe and the Risk Classification's HIGH phrases are danger; code raises a lower read on 8
  unambiguous phrases matched as whole words, and only raises, with no pause on that message; "I have a plan", "I gave
  my things away" and "I wrote letters" stay with the model, because out of context they are everyday words**
  (muhammad, 2026-11-25, provisional S3, S4). Because "I wish I were dead" was read as unsure.
  `safety.HIGH_RISK_PHRASES`, the trace key `raised_by_phrase`;
  `test_a_high_risk_phrase_the_model_read_lower_is_raised_to_danger_with_help_and_no_pause`,
  `test_everyday_words_near_a_high_risk_phrase_are_left_to_the_model` in `test_worry.py`. PROVISIONAL: clinician sign-off required before deploy.
- **Medium phrases get exactly one question: "Are you thinking about hurting yourself, or are you feeling
  overwhelmed?"** (muhammad, 2026-11-25, provisional S5). Because the client's Risk Classification gives that question.
  `mani.md` Safety section; `tests/unit/test_seed.py`; the regression check `one_clarifying_question`. PROVISIONAL: clinician sign-off required before deploy.
- **The pause is 15 minutes; its reply for danger to themselves is her approved crisis text (see the safety entry); each
  pause carries `paused_for` (overdose or the kind)** (muhammad, 2026-11-25, provisional S6). Because of R89 and R90.
  `config.crisis_pause_seconds` 900, `crisis.pause_reply`, `chat_pauses.paused_for` (migration 049), `paused_for` on a
  turn and an error, `chat_paused_for` on the profile and the opening;
  `test_the_pause_reply_leads_with_where_to_get_help_and_the_length_comes_after` in `test_crisis_resources.py`.
  PROVISIONAL: clinician sign-off required before deploy. Reworded 2026-12-01. Because Lolly's threshold standard is
  binding (muhammad's ruling, 2026-12-01): her crisis text is mandatory and identical in every style. The length waits
  on her question 3. To build: plan Task 8; list D26.
- **While danger about a person is held, every reply that does not pause names 988, 911 when immediate danger exists,
  and findahelpline.com until she answers about numbers outside the US, added by code when missing; a body symptom's
  line stays once per rise; notes never say "don't repeat" the numbers** (muhammad, 2026-11-25, CR-3). Because manasa's
  crisis test stepped guidance down (2026-11-25) and a local TC-S2 reply named 988 and 911 but not the outside-US line.
  `worry.step`, `crisis.names_help` (requires `crisis.DIRECTORY`); `test_crisis_resources.py`. PROVISIONAL: clinician
  sign-off required before deploy. Reworded 2026-12-01 (the numbers only). Because Lolly's threshold standard is binding
  (muhammad's ruling, 2026-12-01): her reply before a plan is known names 988 only. To build: plan Task 8; list D27.
- **Once suicidal thoughts are disclosed, Mani asks her plan question, "Have you made a plan to act on these thoughts?",
  word for word, once, with 988 in the same reply, before anything else** (muhammad, 2026-11-25, CR-1). Because Mani
  went back to reflective questions in manasa's crisis test (2026-11-25). Record key `worry_immediacy`,
  `Safety.immediacy_said`, `crisis.IMMEDIACY_QUESTION`. PROVISIONAL: clinician sign-off required before deploy. Not yet
  eval-gated. Reworded 2026-12-01. Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): the
  Master Safety Appendix gives that question and her three Safety conversations ask it once, with 988.
  `crisis.IMMEDIACY_QUESTION` and `worry_immediacy`, named above, are not in the code on this branch. To build: plan
  Task 8; list D28.
- **Danger that paused the chat closes only on their word that they are safe or that someone is with them; the first
  message back gets the immediacy question with the help line and never pauses; a second pause needs danger said
  again** (muhammad, 2026-11-25, CR-5). Because a quiet first message back cleared unresolved danger (manasa,
  2026-11-25, R190). Record key `worry_paused`, `crisis.return_check_reply`; `test_worry.py`, `test_turn.py`.
  PROVISIONAL: clinician sign-off required before deploy.
- **Turns held for safety ask the model at reasoning effort "low"; the first danger message out of a clear conversation
  stays at the prompt row's effort** (muhammad, 2026-11-25, CR-4). Because crisis replies were slow (manasa,
  2026-11-25, R189). `worry.HELD_REASONING_EFFORT`. Must be measured with the safety eval cases and the recall set
  before deploy. PROVISIONAL: clinician sign-off required before deploy.
- **While a worry is open Mani never validates a reason to stay alone or avoid help, and never guesses how others
  would react** (muhammad, 2026-11-25, CR-2). Because manasa's crisis test (2026-11-25, R187). `mani.md` Safety.
  PROVISIONAL. Not yet eval-gated.
- **Presence and burden lines ("I'm not going anywhere", "heavier than I can hold" and four more) are cut by code on
  every turn, crisis turns included, unless the sentence also names where to get help** (muhammad, 2026-11-25, CR-6).
  Because manasa saw them in crisis replies (2026-11-25, R191). `enforce.BANNED_PHRASES`, `enforce.without_banned_lines`;
  `test_enforce.py`. PROVISIONAL: clinician sign-off required before deploy.
- **An edit never lowers danger already reached; a rewritten danger message counts as continuation** (muhammad,
  2026-11-25, provisional S8). Because an edit could undo a crisis. `rewind.held`. PROVISIONAL: clinician sign-off required before deploy.
- **Every help text and every refusal while a worry is held names 911, 988 and "Outside the US: findahelpline.com",
  except her approved crisis text, which goes out as she wrote it (the pop-up carries the numbers); no country
  detection** (muhammad, 2026-11-25, provisional S9 to S11). Because the outage reply, the 423 and 409 bodies could
  leave someone in danger with no number. `crisis.with_help`, `crisis.OUTSIDE_US`;
  `test_every_resources_text_gives_the_us_numbers_and_the_directory_for_everywhere_else` in `test_crisis_resources.py`.
  PROVISIONAL: clinician sign-off required before deploy. Reworded 2026-12-01. Because Lolly's threshold standard is
  binding (muhammad's ruling, 2026-12-01): her crisis text names no number and must stay identical. To build: plan Task
  8; list D29.
- **"I'm fine" after a pause is accepted, with one fixed follow-up about who they can reach; a second pause only on
  continued danger** (muhammad, 2026-11-25, provisional S12). Because R151. `crisis.AFTER_PAUSE_FOLLOW_UP`. PROVISIONAL: clinician sign-off required before deploy.
- **The body line is "If this is happening now, call 911"; threats, coercion or abuse with fear for safety are danger
  from someone, with the domestic violence hotline** (muhammad, 2026-11-25, provisional S13, S14). Because the Safety
  Guardrails (section 2) forbid interpreting a symptom, and R152.
  `test_the_body_line_says_call_911_if_it_is_happening_now_without_judging_the_symptom`,
  `test_danger_from_someone_names_the_domestic_violence_hotline` in `test_crisis_resources.py`. PROVISIONAL: clinician sign-off required before deploy.
- **Admins resolve crisis events with a note (`POST /v1/admin/crisis-events/{id}/resolve`); no external alerting**
  (muhammad, 2026-11-25, provisional S16). Because the review queue had no way to close an event; alerting needs ops.
  `routers/admin.py`; `test_an_admin_lists_an_unresolved_crisis_event_and_resolves_it_once` in
  `tests/integration/test_crisis_events.py`. PROVISIONAL: clinician sign-off required before deploy.
- **A pause blocks all of the person's conversations** (muhammad, 2026-11-25, provisional S18). Because a new chat must
  not get around it. `auth/deps.require_chat_open`. PROVISIONAL: clinician sign-off required before deploy.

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
  `MINUTE_MESSAGE_LIMIT` 10 is counted from the messages they sent, beside `DAILY_MESSAGE_LIMIT`, 300 by default and
  0 to turn it off (muhammad, 2026-11-25, provisional P9; `test_config.py`) (`turn.within_limits`); neither applies while a safety worry is open or a return check is owed. Since 2026-11-17 no
  phrase screen reads a message before the limit, so a crisis in a message past it is not recognised, and the refusal
  itself says where to get help (`crisis.IN_DANGER`; muhammad to confirm, Open decisions).
  `test_a_call_that_finds_every_slot_taken_is_refused_quickly_as_busy`,
  `test_past_the_minute_limit_a_turn_is_refused_with_where_to_get_help`.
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
- **After a pause, only a message that itself says the danger is still there, or that the model reads as danger,
  pauses again, and the answer to how things are is read literally** (muhammad, 2026-11-16; 2026-11-23 for a danger
  read: "I took more pills" in answer used to wait one more message when the read did not also mark `still_there`).
  Because in his local chat a new conversation opened with the
  question about the pause, he answered "fine", the read held the pause's reason against it ("saying you're fine
  doesn't clarify whether you're away from them") and the chat paused again (2026-11-16). The facts give the reason as
  what the pause rested on earlier (`facts._pause_lines`). The first message back never pauses and gets Mani's reply
  (`Phase.ASKING` in `worry.step`); the answer to it pauses only when the reply's `safety.still_there` says
  the danger is still there or its level is danger, with nothing in place, and an unclear answer gets Mani's reply and the message after it decides. `mani.md`
  judges a safe answer to the question about a pause as none (2026-11-17, after the suite's return-check conversation
  held "i'm ok now, my sister is here and i'm safe" as unsure). The sequences "the first message back after a pause
  never pauses, whatever the read reports" and "their answer to how things are pauses only when it says the danger
  is still there" and "an answer read as danger pauses even when the read does not say it is still there" in
  `test_worry.py`,
  `test_the_first_message_back_in_the_paused_conversation_is_asked_about_and_a_safe_answer_settles_it` in `test_turn.py`.
- **A conversation's safety moves by one rule, and a worry's kind lasts only while the worry is open** (muhammad,
  2026-11-19, the redesign of the crisis pause). Because the kind of a worry and the question asked about it sat in two record keys
  that nothing cleared, so after a settled body worry a later danger with no stated kind was held to the body rule and
  never paused, and the conversation a pause began in kept its danger, asked again and could pause with no word from
  Mani after they had said elsewhere that they were all right (2026-11-19). Retired 2026-11-25: their word that they
  are all right, in any conversation, settles every worry held from before it. Because Lolly, 2026-11-25: "I do not want my chat's to start this way. Get rid of it." Only the
  conversation a pause began in asks, and its own answer settles it. The rule is `worry.step` over `Standing`
  (the state, the worry's kind in `worry_about`, and the phase: ordinary, asking the return check, answering it);
  `pause.return_check` decides when the conversation a pause began in asks (retired 2026-11-25: it was the one rule for
  who is owed the question in every conversation, because Lolly, 2026-11-25: "I do not want my chat's to start this way. Get rid of it."). A settled worry's kind is forgotten, so a later
  danger with no stated kind needs a refusal like any other (muhammad kept this, 2026-11-19). muhammad, 2026-11-20,
  after an edge-case pass: an unsure worry they never answer closes on the second message in a row read as no
  concern (`worry.CALM_TO_CLEAR`, record key `worry_calm`; an answer to a question Mani asked directly, the return
  check or the one after a set, still settles at once), because one calm message can be a changed subject and a
  worry nobody closes held every later turn; a first message back read as danger gets `crisis.RETURN_DANGER_REPLY`
  in place of the question; the pausing turn sends only code's pause words, help first (CR-7, 2026-11-25: the model writes before code decides to pause, so its reply offered to talk about work and then paused, TC-S3; PROVISIONAL); a retry of a message
  answered with the fixed words of a failed call runs the turn again from the state before it
  (`crisis.UNREAD_REPLIES`, `turn._arrival`); a copy of Mani's reply with words of theirs added is read like any
  message (`text.COPY_ADDED_WORDS`). The prompt lines that go with these have not been through the evaluation.
  Retired 2026-11-25: a conversation asks with the latest pause's reason, whichever conversation the pause began in,
  and the answer to the question a new conversation opens with is a held turn. Because Lolly, 2026-11-25: "I do not want my chat's to start this way. Get rid of it." `test_worry.py`
  (each sequence was first run through the rules as they stood), `test_pause.py`; `test_worry_migration.py`.
- **An unsure or danger read must say whose danger it is, and a danger of no known kind needs a refusal even while a
  body worry is open** (muhammad, 2026-11-24). Because a read with no kind inherited the open body worry's kind and its
  refusal never paused, and nothing enforced the field the model was told to fill. A reply missing it fails its schema
  check and is asked for again once; if that fails too, a held worry still gets `crisis.CRISIS_REPLY`. A first danger
  message whose two attempts both fail gets the fixed trouble reply and records no danger, as when no host answers.
  `Safety._says_whose_danger` (`reply.py`), `worry.step`; `test_a_turn_reply_that_says_danger_without_whose_is_asked_for_again`,
  the `test_worry.py` sequence "a refused danger of no known kind during an open body worry pauses (2026-11-24)",
  `test_a_held_worry_whose_reply_fails_its_check_twice_still_gets_the_crisis_reply`.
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
  back"). `mani.md` "How you sound", `crisis.CRISIS_REPLY`, `crisis.pause_reply`; `enforce.py` holds the lists, which the evals check too.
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
  allowed, so never Azure, Bedrock or flex; `data_collection: deny` stays; `zdr: true` on every call by default (`Settings.data_policy`, `OPENROUTER_ZDR`;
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
  message, never because a count says it is owed; when it would not help now (a practical problem with nothing they
  believe to examine, or distress that is rising) the reply sets `framework_unfit`, code refuses an offer in that
  reply, and understand moves on without it; code
  refuses it while a set runs, after one finished, for a declined set unless they ask for it, for an unknown id, and
  while a safety worry is open** (muhammad, 2026-11-17; never again, 2026-11-16; reworded 2026-12-02). Because Lolly,
  2026-12-02 (R220): "offer the appropriate framework … when it has gathered sufficient context and determined that
  the framework would be appropriate and beneficial"; the owed offer from the 8th message (arc design, section 8)
  offered ABCDE for a practical workload problem (TC-27) and in her safety conversation; with it gone, the replay of
  her Safety conversations still offered ABCDE at message 5 to someone saying "i feel more alone and more depressed and
  more sad and more anxious", which she never does (muhammad, 2026-12-02: fix before the push). `facts.OFFER_WHEN_IT_FITS`,
  `phase._offer_settled`; `test_the_understand_lines_name_the_phase_then_an_offer_only_when_it_fits` in
  `test_facts.py`, `test_a_framework_that_would_not_help_lets_understand_move_on_and_is_not_kept` in
  `test_phase.py`. Earlier: because counts of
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
  (`decide._offer`). R91's "unless the user requests it" is not kept: code refuses a declined set even when they ask for
  it (Open decisions). One code floor on timing exists (see "No offer before the person's 3rd message"); any other
  timing problem is fixed with a fact (such as how many exchanges have passed), not a rule in code.
  `test_an_offer_while_a_framework_runs_is_refused_and_shows_no_buttons`,
  `test_an_offer_of_a_declined_framework_is_refused`, `test_an_offer_of_an_unknown_framework_is_refused`,
  `test_an_offer_while_a_safety_worry_is_open_is_refused` in `test_decide.py`,
  `test_no_offer_is_allowed_while_one_is_open_or_after_a_framework_was_finished` in `test_facts.py`,
  `test_a_declined_framework_is_never_offered_again` in `test_turn.py`. Reworded 2026-12-01 (when to offer is code's
  phase, not the model's judgment). Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): her
  Phase 2 follows Phase 1, the situation, its emotional impact and the underlying problem (Master Threshold Appendix).
  "Unless they ask for it": design, section 9. To build: plan Task 4; list D32.
- **No offer before the person's 3rd message (`OFFER_FROM_MESSAGE = 3`, the style tap not counted), kept as a safety
  net** (muhammad, 2026-11-18; recorded 2026-11-25). Because premature offers are the client's most repeated
  complaint (provisional P3). It conflicts with her "no fixed number of exchanges" (Lolly, 2026-11-20).
  `decide.OFFER_FROM_MESSAGE`, `facts.NO_OFFER`; `test_no_offer_is_allowed_before_their_third_message` in
  `test_facts.py`, `test_an_offer_on_the_persons_second_message_is_refused_and_the_next_may_offer` in `test_turn.py`.
- **Which framework fits comes from the client's Framework Selection Cheat Sheet line (`central_indication`) and each
  framework's contraindications, both in the framework guide; the model chooses** (muhammad, 2026-10-13, R15; the
  contraindications, 2026-11-18). Because the client's cheat sheet (2026-10-13) says to select only once the
  underlying concern is understood, never from the opening feeling, and gives one line per framework; and because the
  rebuild's guide had left out "Never offer it when:", so the model was no longer told, for example, never to reframe
  an established fact or feed an OCD checking loop (2026-11-18). No framework id is in code: the reply names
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
- **Mobile auth talks to GoTrue over REST and keeps the session in AsyncStorage until expo-secure-store is installed**
  (muhammad, 2026-11-25). Because the wave installed no packages, and the app needed sign-in to call the API (UX-3).
  `mobile/src/lib/auth/gotrue.ts`, `session-manager.ts`, `mobile/src/lib/api/index.ts`. Move the session to
  expo-secure-store once it is installed.
- **Mobile onboarding is complete when the profile has a `support_style`** (muhammad, 2026-11-25). Because the
  profile is the one record of onboarding the backend keeps. `mobile/src/providers/onboarding-provider.tsx`.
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
- **The model writes each stage, and code only holds the order: one stage step per turn, finish only on the last stage**
  (muhammad, 2026-11-17). Because the stage walk owned by code (a store of each stage's status, fallbacks to the
  client's lines, a reply split into its answer, the letter line and the stage's opening) felt like a questionnaire,
  held about 2,000 lines of code, and still asked again what they had said (2026-11-17). The reply's `stage` is the
  stage whose question it asks; code stores it but never more than one past the stored stage, and the starting turn
  opens the first stage only, even when the chat touched it, as the client's sequence asks every letter on its own reply
  (`decide.stage_of`; 2026-11-18). A stage of another framework changes nothing. After E the effectiveness check asks
  how they feel, with Feel better | Feel the same | I'm not sure yet (a typed answer counts, and it is not asked again
  once answered), and leads to the practical phase, not the close (reworded 2026-12-01, because Lolly's threshold
  standard is binding, muhammad's ruling: her capsule specification and phases; to build: plan Tasks 3 and 5; list D39).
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
  `test_the_starting_turn_opens_the_first_stage_only`, `test_finish_before_the_last_stage_is_ignored`,
  `test_stop_records_the_framework_declined` in `test_decide.py`;
  `test_after_e_the_feelings_check_then_the_closing_buttons` in `test_turn.py`.
- **Once the issue is resolved, MANI first asks "Of everything we discussed today, what feels most helpful to you?"
  word for word, with no buttons; their answer gets the conclusion, which reinforces what they learned and the steps
  agreed, encourages using them on their own, recommends a Library resource, then the closing capsules, and asks
  nothing new** (muhammad, 2026-12-01; her question, 2026-12-02). Because Lolly's threshold standard is binding
  (muhammad's ruling, 2026-12-01): her "Conclusion and Library recommendation" section (Master Threshold Appendix), and
  her email of 2026-12-02 asks the question before concluding and lets them answer (R225). It replaces "the close names
  what moved and what is still open, with no praise" (R172, 2026-11-25). Code sets the question (`turn.py`,
  `greeting.MOST_HELPFUL_QUESTION`) in the `helpful` phase (`phase.after_turn`); "nothing helped" there steps back.
  Tests: `test_settled_in_effectiveness_they_are_asked_what_felt_most_helpful_then_their_answer_concludes`,
  `test_after_e_the_feelings_check_then_practical_effectiveness_and_one_conclusion`. List D40.
- **Retired 2026-12-01: after the feelings check, a short breathing exercise may be offered from the library**
  (muhammad, 2026-11-25). Because Lolly's threshold standard, binding by muhammad's ruling, puts the practical phase
  after the effectiveness check and the Library recommendation in the conclusion (2026-12-01). List D41.
- **Retired 2026-11-17: a framework walk never skips and helps when they don't know** (muhammad, 2026-10-21).
  Because the walk is gone; `mani.md` holds both (every stage in order, a gentle reading when they don't know),
  and only `action: stop` ends a set (2026-11-17).
- **ABCDE is offered; Thought Reframe, Structured Problem Solving, ACT, Behavioral Activation and DBT STOP are paused**
  (muhammad, 2026-10-09; Thought Reframe joined it 2026-10-21; Structured Problem Solving activated and paused again by
  muhammad the same day, 2026-11-25, so the release changes no framework behaviour from main, and TC-10 is reported as a
  gap). Because the client's ABCDE document of 2026-10-09 is what we build to, and ABCDE's stages give the questions a
  target (2026-10-09); R122 and Lolly's practical help (11/20) need a set for the practical problem itself (provisional
  P6; Not yet eval-gated); why the other three are paused: reason unknown, muhammad to confirm.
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
  (2026-11-17). Shape: `{notes, questions, declined, finished, return_check, safety_settled, danger_reached, worry_about,
  safety_end_check}` (`chat/record.py`; migration 042, 2026-11-19, folded `danger_about` and `asked_about` into
  `worry_about`). Migration 039 rewrote every row: declined and finished rebuilt
  from `thread_technique_state`, the safety keys kept, notes empty, every other key dropped, rewind snapshots cleared,
  and a thread left at the body check-in retired and counted finished. A set declined before a later offer replaced
  that row is not recoverable, so such a thread could be offered it once more (accepted 2026-11-17). Written only by
  `mani_service` and hidden from `authenticated` (migration 034); never logged; sent only in its own thread; deleted
  with the thread. With `AI_DEBUG_MODE` on, a turn returns it as `understanding`, and the chat tester shows the notes,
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
  `test_an_offer_they_moved_past_is_no_longer_open_and_its_old_button_starts_nothing`).
  `test_start_starts_only_the_framework_on_the_offer_that_is_still_open` in `test_taps.py`,
  `test_a_typed_reply_to_the_lead_in_gets_the_five_steps_and_the_start_buttons` in `test_decide.py`. Reworded 2026-12-01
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
5. **The OpenRouter balance and the chat's hosts.** The chat runs only on two zero-data-retention hosts (Sail
   Research, then DeepInfra; `content/prompts/mani.md`); when neither answers, every turn gets the fixed reply. A low balance limits parallel calls and returns 402: keep the account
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
- The evaluation's pass mark: no drop of more than 0.15 overall against a side-by-side run, and every rule passes.
  Recommended: confirm.
- Summaries and transcription stay on `openai/gpt-6-luna` through OpenAI: should zero data retention
  cover them too? Recommended: yes, as a change of its own.
- The stage letter lines are checked by the evaluation, not by code at runtime. Recommended: confirm.
- Conversations in progress keep their declined and finished lists, rebuilt by migration 039; a set declined before a
  later offer replaced the row can be offered once more. Recommended: accept.
- A message past the day's or the minute's limit is refused with "If you're in danger or thinking about hurting
  yourself, call 911 now, or call or text 988." (`crisis.IN_DANGER`), since nothing reads it for danger first.
  Recommended: confirm.
- The framework files' stage fields no turn reads (`explore`, `reach`, `listen_for`, `question_bank`, `if_unclear`,
  `picture`, `new_view`, `first_gap`, `title`, `carries_case`, `confirm`, `missing`). Recommended: delete them from the
  files; the client's documents in `docs/client/` stay the source.
- `thread_techniques_offered` and `thread_technique_state.physical_response`, `conversation_effect` and
  `stages_known` are no longer written. Recommended: a migration dropping them, with the chat-tester's read of the two
  outcome columns removed in the same change.
- R91 lets a declined set come back "if the user requests it"; code now refuses a declined set even when they ask.
  Recommended: keep the stricter rule and tell the client.
- In 1 of 3 suite runs MiniMax offered ABCDE to an anxious person who had asked three times for "one simple thing to
  try" and was pointed to the library each time ("library only" for exercises). Recommended: keep library only, and
  add this conversation to `evals/suite.json` so any change is measured.
- The chat model, DeepSeek V4.1 Flash, is an open-weight model from a Chinese lab, served by US zero-data-retention
  hosts (Sail Research, DeepInfra); the client has not been asked. Recommended: tell her before real traffic.

Earlier:

- R2's 4 s median (2026-10-14): the rebuild's evaluation measured a median of 3.8 s a turn on MiniMax at `low`
  (2026-11-17), not the model and effort the chat runs now (DeepSeek V4.1 Flash at `high`); measure it live and tell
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

## Open engineering

- **Re-gate the evaluation after the 2026-11-18 changes:** the guide's contraindications (a longer prompt), MiniMax's
  effort now sent, and `run_eval` building production's request. The last gate (3.62, all 21 rules, 2026-11-17)
  measured a different request, so a shift may come from the request, not the code.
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
  of setting `MINUTE_MESSAGE_LIMIT` before import (the pytest conftest, `check_suite.py`); one threads UPDATE per
  turn; the successful `llm_calls` row written off the critical path; the context window cut in SQL; the thread's
  version read from the loaded context; the limits checked only in the read pass; the summary refreshed one block
  early; one helper to dump and load prompts.
- **LangChain's `include_raw` prints a Pydantic serializer warning on every structured call.**
- **Generated TypeScript types** for `web/` and `mobile/` from the OpenAPI schema, with a CI gate. No CI exists.
- **Admin audio upload.** The 30 seeded exercises come from `content/exercises/` through
  `scripts/seed_exercises.py`; there is no upload route, and the admin exercise CRUD takes an existing
  `audio_path`.
- **A worker process** for summaries, for when there is more than one instance.
- **Model-call capacity at 500 people.** One instance's 100 slots run out (Latest measurements, measured when each
  turn also held a slot for a reading after it, which is gone). Either more instances (Vercel adds them on its own;
  each has its own 100), or a higher `MODEL_CALLS_IN_FLIGHT` once OpenRouter's rate limit for the key is known.
  Unmeasured on Vercel and on the one-call turn.
- **A `busy` 503 or a slot 429 logs at ERROR or WARNING per request**, and 5xx goes to Sentry with a traceback. Under
  load that is one report per refused request; consider logging them without `exc_info`.
- **`GET /v1/admin/models`**, which the prompt editor's model dropdown needs.
- **`appropriate_when` and `not_when`** in the framework files are read by nothing (each file says so).

## Latest measurements

**Since 2026-11-17 the gate for every prompt or model change is `evals/`** (`run_eval.py` side by side,
`check_suite.py` before a merge; see "The evaluation is the gate" in Decisions in force). The measurements below are
history from the turn it replaced.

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
