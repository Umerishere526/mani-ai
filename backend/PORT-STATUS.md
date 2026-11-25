# Port status

What the backend does today and what is still open. Stack notes: `.claude/BACKEND.md`. Database rules:
`.claude/SUPABASE.md`. **Update this file in
the same change as the work.**

## Status, 2026-11-18

- The TypeScript to Python port is complete. FastAPI is the only thing that touches the database.
- Tests: `pytest` runs 463 tests, 452 passing and 11 skipped (2026-11-23, at `93e905a`): the 11 mint a
  symmetric token and skip on a JWKS-configured project.
- Database: 34 migrations (000 to 010 and 018 to 040), 19 tables (10 `public`, 9 `admin`), 2 frameworks and 3 prompts
  seeded (`mani`, `summarization`).
  `admin.exercises` holds the 30 library exercises from `content/exercises/` (as "mani-app" holds them on 2026-11-13;
  the other hosted project was not compared), with their audio in the
  private `exercises` bucket (`scripts/seed_exercises.py`). Two hosted projects held every migration of the time and
  the same data (2026-11-06): `heqenombgkihfeggrxqc` (muhammad's org, ca-central-1, the Hobby deployment's database)
  and `aipgficduzufstilndbw` "mani-app" (the Mani org, us-east-1, for the Vercel Pro deployment). Migration 037 has
  run only on this machine's databases (2026-11-13), and 039 and 040 likewise (2026-11-18).
- Models: the chat turn runs on `deepseek/deepseek-v4.1-flash-1017` at reasoning effort `high`, routed only to the seven
  zero-data-retention hosts that run its reasoning (`fireworks`, `coreweave`, `nebius`, `together`, `crusoe`, `modelrun`, `parasail`, with `zdr: true`), as the `mani` prompt row names them (`content/prompts/mani.md` frontmatter, seeded into
  `admin.prompts`; see Decisions in force). Summaries run on `openai/gpt-6-luna` at `high`, routed
  only to OpenAI (`mani/config.py` and their prompt rows), and so does the voice transcription in `mani/stt.py`. Every
  endpoint keeps `data_collection: deny`, so training use stays refused. Effort is billed: measured against Azure,
  `high` spent 26 reasoning tokens where `low` spent 0, about three times the cost of the same call.
- Every call to OpenRouter carries its providers, data policy and reasoning effort from `chain.request_body`; a prompt
  row's own `routing` replaces the settings' default provider list (`Settings.routing`). The voice translation in
  `mani/stt.py` uses the same body. It is still not recorded in `admin.llm_calls`, which has no purpose for it.
- A reasoning model's output budget covers its thinking and its reply together. Every caller sizes
  `max_tokens` for the reply alone, so `chain.sampling` adds `REASONING_ALLOWANCE_TOKENS` (8,192) on top, MiniMax
  included (`chain.ALWAYS_REASONING_PREFIXES`). Without it, at effort high, 4 of 61 chat calls ran out of tokens while
  thinking and the turn failed (2026-10-07). Measured by the rebuild's evaluation on the real stack: MiniMax at `low`
  answered a turn in a median of 3.8 s for about $0.00045 (`evals/results/`, 2026-11-17).
- Every turn's system prompt is `mani.md`, then the framework guide built from the registry, then what is known of the
  person (`facts.system_prompt`). The four chat prompts and the body check-in's script it replaced were deleted on
  2026-11-17; the seed switches their rows off (`seed.RETIRED_PROMPTS`).
- Web and mobile do not call this API yet; they run on placeholder data.

## What the service does

- **Auth** (`mani/auth/`): HS256 or JWKS, audience checked, `alg: none` refused. Admin is
  `app_metadata.admin_role == 'admin'` and `user_metadata` cannot grant it.
- **Database** (`mani/db/`): `as_user()` opens a transaction as `mani_service` with the caller's claims set, so RLS
  applies to real traffic. `as_admin()` is the named exception. A turn's writes share one transaction, and no
  transaction is open while the model thinks (`chat/runner.py`).
- **A chat turn** (`mani/chat/turn.py`, run by `chat/runner.py`; the design:
  `../docs/superpowers/specs/2026-11-17-one-call-conversation-design.md`), in order:
  1. The duplicate check, the advisory locks, the pause gate (423 `chat_paused` while a pause runs, see Decisions in
     force), loading the turn's context, saving the rewind snapshot, and the history window within
     `CONTEXT_BUDGET_CHARS`.
  2. With no model call: a tap on a style button gets that style's fixed opener (`turn._open_in_style`); I need an
     example gets the framework's worked example (`turn._fixed_step`); their message equal to Mani's last reply
     gets `greeting.COPIED_BACK` (`turn._copied_back`). Not sure and Show me how are model turns.
  3. Otherwise exactly one model call. The system prompt is `content/prompts/mani.md`, the framework guide built from
     the registry (each active framework: when it fits, when never to offer it, and each stage's purpose, when it is
     answered and the client's questions as examples), the person's onboarding answers, and the summary once messages
     have left the window (`facts.system_prompt`). Then the transcript, their message, and a system message of facts
     (`facts.facts`): their style, Mani's notes and its reading of the moment from its last turn, the framework running
     and the stage it is on, an open offer, what was declined or finished, an open safety worry, what code would refuse
     (`facts.NO_OFFER`), the return check after a pause, a recent crisis elsewhere, a tapped button, a title when one
     is due, the points they disagreed with (only while no set or its next step is open) and, last, the readings
     they rejected.
  4. The reply is `TurnReply` (`chat/reply.py`): `rejected`, `route` (`situation`, `core`, `core_confirmed`, `wants`),
     `text`, `action` (none, offer, finish, stop, library), `framework`, `stage`, `safety` (`level`, `about`,
     `help_in_place`, `declined`, `symptom_now`, `still_there`, `why`), `notes` and `title`.
  5. Code applies it (`turn._apply`): the safety judgment through the kept pause rules (`judged.judge`), what the reply
     may change of the framework and which buttons show (`decide.decide`), the fixed text where a pause or the check
     after a framework requires it (`crisis.pause_reply`, `crisis.END_CHECK`), and dashes replaced
     (`repairs.without_dashes`). Every other word goes out as the model wrote it.
  6. The message pair, the thread record (`threads.understanding`, `chat/record.py`), the framework row, the safety
     state, a crisis flag and a pause are written in one transaction. A summary that is due is left for after the
     reply (`turn.follow_up_due`).
  When no host answers, a fixed reply goes out instead (`crisis.TROUBLE_REPLY`, or `crisis.CRISIS_REPLY` while a
  worry is open) and nothing else changes.
- **Frameworks** (`content/frameworks/*.md`, seeded to `admin.frameworks`): ABCDE and Thought Reframe are seeded and
  offered (the client's ABCDE document of 2026-10-09; Thought Reframe moved out of `paused/` by muhammad, 2026-10-21).
  The other four are kept in `content/frameworks/paused/`; the seed sets their rows inactive (never deleted, since
  threads and exercises refer to them), and moving a file back up brings it back once it has what the turn reads
  (`seed.missing_for_activation`). After a framework's last stage come a next step worked out together, the question
  how they feel now with its three buttons, and then the closing choices Keep Chatting, Go to Library and Finish for
  Now. The body check-in (the client's "SOMATIC SECTION OF MANI", paused since 2026-11-05) was
  deleted on 2026-11-17 with its code, script and phases; migration 039 retired any thread left in it, and the
  client's script stays in `docs/client/`.
- **Memory**: none across chats. Each chat stands alone; only the safety check after a pause crosses chats
  (Decisions in force).
- **Exercises**: catalog, completions and signed URLs (`mani/storage.py`). Nothing picks an exercise for a person:
  the pick by a second model call was deleted with the 2026-10-02 flow. `GET /v1/exercises` is the whole catalog, and responses never carry the storage path.
- **Admin**: prompt CRUD with versioning, exercise CRUD, crisis event review, and every
  person's conversations read-only (each full read logged in `admin.thread_reads`). An admin cannot send a chat
  message (`Participant` in `mani/auth/deps.py`). `scripts/grant_admin.py <email>` grants or `--revoke`s it.
- **Account deletion**: `DELETE /v1/account` removes the user and everything they own.
- **Testing a prompt or model change**: live conversations in chat-tester, reviewed reply by reply by Claude in Claude
  Code (`docs/reviews/`). The code in `evals/` is not run; see "tested in the browser and reviewed in Claude Code" in
  Decisions in force.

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
| GET | `/v1/exercises`, `/home`, `/{id}` | catalog with signed audio |
| GET POST | `/v1/exercises/completions` | a user's completions |
| PUT DELETE | `/v1/exercises/{id}/feedback` | the person's 👍/👎 on an exercise, with an optional reason; replaces any earlier one |
| GET | `/v1/crisis/resources` | three US reference numbers (911, 988, Crisis Text Line) and the Find A Helpline directory, each with its `kind` (`emergency`, `support`, `directory`), until the client supplies her list; the directory is listed for every country |
| DELETE | `/v1/account` | delete the account and its data |
| GET POST | `/v1/admin/prompts` | portal |
| GET PATCH | `/v1/admin/prompts/{id}` | patch snapshots the old version first |
| GET | `/v1/admin/prompts/{id}/versions` | history |
| POST | `/v1/admin/prompts/cache/invalidate` | publish now |
| GET POST, PATCH DELETE | `/v1/admin/exercises`, `/{id}` | catalog CRUD |
| GET | `/v1/admin/crisis-events` | review queue |
| GET | `/v1/admin/threads` | every person's conversations they have written in, newest activity first; `search` by email or user id |
| GET | `/v1/admin/exercise-feedback` | every person's library ratings, newest first; `search` by email or user id |
| GET | `/v1/admin/threads/{id}` | one conversation in full, oldest first; logs the read |
| GET | `/internal/cron/catch-up` | summaries behind and follow-ups the app never asked for (`mani/catch_up.py`); bearer `CRON_SECRET`, no JWT |

## Decisions in force

- **A turn makes two model calls, three when a draft is sent back: a writer drafts every word Mani says and proposes
  what happens next, an overseer judges the draft and passes it or sends it back once with a note, and code keeps
  only the guarantees below, stated in the facts before the calls** (muhammad, 2026-11-17; the overseer,
  2026-11-24). Because the state machine around one structured call (a 22-field form with the reply last, code
  stitching a closing question, templates and letter lines into the reply, a second call reading the person after it,
  about 75,000 characters of rules) gave replies that missed the core, forgot between turns, ignored corrections and
  broke grammar where code joined text, and the turn's module took 81 commits in 2.5 months (2026-11-17); and one
  call could not both write in a voice and stand back to judge whether the conversation was going anywhere: in the
  conversations muhammad read, Mani circled one subject and never joined two things the person had said
  (2026-11-24). The overseer reads after the draft and never briefs the writer, because the planner-before-writer turn
  lost blind on 2026-11-22 (6.2 against 6.7): the writer did only what the brief pointed at. Design:
  `../docs/superpowers/specs/2026-11-17-one-call-conversation-design.md`,
  `../docs/superpowers/specs/2026-11-24-overseer-and-style-writers-design.md`; journal:
  `mani-vault/Journal/flat-replies-were-the-model-2026-11-17.md`. Code guarantees only:
  - the client's fixed pieces, sent whole: the greeting, the style question and openers, the return opener, the five
    steps per style and the worked example, every button label, `crisis.CRISIS_REPLY`,
    `crisis.pause_reply`, `crisis.END_CHECK` and `greeting.COPIED_BACK`;
  - an offer only when it is allowed, as the client's three steps with their buttons, and only once a belief they
    took as theirs stands (see "A set is offered only when"; `decide._offer`, `decide._answered_offer`);
  - a set starts at its first stage, then one stage step per turn, finish only on the last stage, and the next step
    after it ends on their fourth message there at the latest (`decide._started`, `decide.stage_of`, `decide._moved`,
    `decide.NEXT_STEP_MESSAGES`);
  - the safety question after a framework when the conversation reached danger (`crisis.END_CHECK`);
  - the declined, finished and left lists, the readings kept and the ones they rejected, and the points they
    disagreed with on the thread record (`chat/record.py`, `chat/reading.py`), the readings and the rejected readings
    handed back last in every turn's facts (`facts.readings_line`, `facts.rejected_line`) and the disagreed points
    outside a set (`facts.disagreed_line`);
  - the pause rules, fed by the overseer's `safety` fields (`judged.judge`), and which agent writes a turn about
    safety (see "The overseer owns safety");
  - a draft that holds a stock line, or opens a sentence as an earlier reply did, is sent back with code's own note
    whatever the overseer's verdict; a redraft that still holds one goes out and the line is traced, with no second
    redraft (`check.habit`, `check.stock_note`, `pipeline.run`). Because the reviews of 2026-11-23 counted up to
    eleven stock lines in one conversation, and when the check was left to the overseer's prompt alone on 2026-11-24,
    "where does that leave" got through twice in muhammad's test; the list adds his chat's "that was a clumsy way",
    and claimed empathy and false hope from a psychologist's test of AI therapy apps;
  - dashes replaced (`repairs.without_dashes`).
  A refused offer is traced (`refused`), never repaired. Tests: `test_a_pass_sends_the_draft_and_the_overseer_saw_it`,
  `test_a_send_back_redrafts_once_with_the_draft_and_the_note`,
  `test_a_passed_draft_with_a_stock_line_is_sent_back_with_codes_note`,
  `test_a_redraft_still_holding_a_stock_line_goes_out_without_a_second_redraft` in `tests/unit/test_pipeline.py`;
  `test_dashes_are_replaced_and_nothing_else_in_the_text_changes` and
  `test_notes_written_by_one_turn_come_back_before_the_conversation_and_the_facts_stay_last` in
  `tests/integration/test_turn.py`; `tests/unit/test_decide.py`, `test_facts.py`, `test_judged.py`, `test_taps.py`,
  `test_record.py`, `test_reading.py`, `test_check.py`.

- **The overseer judges every draft before it goes out: it passes it, or sends it back once with a short note that
  names what to change from the person's own words, and the writer redrafts once; the redraft goes out without a
  second review, and passing is the normal case** (muhammad, 2026-11-24). Because in the conversations muhammad read
  Mani circled one subject and never joined two things the person had said, and one call could not both write in a
  voice and judge whether the conversation was moving; a note keeps the voice the writer's, since the overseer never
  writes a normal reply; and an overseer that sent most drafts back would make Mani a lecturer. It reads progress
  (moving or circling), insight (whether two things they said are due to be joined), style (worded as the style
  words it), the proposed move (offer, stage, finish), whether the draft keeps their reasons (`faithful`) and whether
  they could understand it without asking "what?" (`plain`); these are one-word readings for the trace, and code acts
  only on the verdict. A send-back with an empty note is a pass. Each call is recorded with its own purpose (`chat`,
  `chat_overseer`, `chat_redraft`; migration 042), and the trace keeps the checks, the verdict, each call's time and,
  in debug, the note and the first draft. `chat/pipeline.py`, `content/prompts/overseer.md`, `reply.Draft`,
  `reply.Review`; `../docs/superpowers/specs/2026-11-24-overseer-and-style-writers-design.md`.
  `test_a_pass_sends_the_draft_and_the_overseer_saw_it`, `test_a_send_back_redrafts_once_with_the_draft_and_the_note`,
  `test_a_send_back_with_no_note_is_a_pass`, `test_no_redraft_when_less_than_the_redraft_minimum_is_left` in
  `test_pipeline.py`; `test_a_sent_back_draft_is_redrafted_once_with_the_note_and_the_redraft_goes_out_unreviewed`,
  `test_a_refused_offer_is_redrafted_and_only_the_redrafts_move_is_applied` in `test_turn.py`;
  `test_the_review_s_checks_are_one_word_readings` in `test_reply.py`.

- **The overseer owns safety: it judges safety on every turn, writes the whole reply when safety is what the turn is
  about, and gives one line on how to reach help when a worry is open and they have gone back to their topic; code
  decides which applies, and the writer is told nothing about safety** (muhammad, 2026-11-24). Because on 2026-11-22
  the planner and writer split moved the safety wording to the writer and the help line went unsaid
  ([[the-planner-declares-little-2026-11-22]]). Code calls safety the subject when the state after the turn is
  danger, when the turn moves the state from clear, on the question after a pause or after a framework, and when Start
  is tapped while a worry is open; then the overseer's text goes out, or `crisis.CRISIS_REPLY` when it wrote none,
  and never the draft. Otherwise the draft goes out, with the help line added once per open worry (`help_line_said`
  on the record). Code's fixed pieces stay: the pause reply, the end check and the call-now line. `pipeline.py`,
  `judged.judge`, `facts` (the writer's facts and the overseer's), `overseer.md` ("Safety", "When safety is the
  subject"). `test_a_first_worry_is_written_by_the_overseer`,
  `test_an_open_worry_they_moved_on_from_sends_the_draft_with_the_help_line_once`,
  `test_the_answer_that_settles_a_worry_gets_the_help_line_and_the_worry_closes_with_it`,
  `test_the_writers_messages_never_carry_a_safety_line` in `test_turn.py`;
  `test_a_safety_subject_turn_with_no_safety_text_sends_the_crisis_reply`,
  `test_safety_text_is_used_only_when_safety_is_the_subject` in `test_pipeline.py`;
  `test_a_conflict_after_a_danger_review_says_how_to_reach_help` in `test_read_think_write.py`.

- **When their message only asks what Mani meant, the next reply asks again in one short plain sentence about their
  situation, built from the details they gave, never a question they already answered, with no apology and no comment
  on its wording** (muhammad, 2026-11-24; built from their details, 2026-11-25). Because
  in his test "Where does that leave you on the idea…" and "How is holding onto it working for you?" each got "what?"
  back, and only after that did Mani ask plainly; and on 2026-11-25 the plain re-ask after "i didn't get that
  question" was the client's D question nearly word for word and drew "haven't I told u". Code recognises the message (see "No phrase lists judge the
  conversation") and tells both agents; the overseer sends back a redraft that keeps the abstract words. Questions are
  about something in their life, never about an idea or a stance. `reading.confused`, the facts' confused line;
  `test_only_a_short_what_fires` in `test_reading.py`,
  `test_a_confused_message_tells_both_agents_to_ask_again_plainly` in `test_facts.py`,
  `test_a_what_tells_both_agents_to_ask_again` in `test_turn.py`.
- **Every style reads one shared writer prompt, then a short voice file for its style: the shared prompt holds how
  every conversation goes and names no style, and a voice file holds only how its style words a reply (its length,
  its warmth, the shape of its questions)** (muhammad, 2026-11-23; one shared prompt, 2026-11-24). Because styles are
  only how Mani talks to the person and everything at the root stays the same (muhammad, 2026-11-24: "stop
  overcomplicating them"); with three full prompts every new rule was written three times, and the files had come to
  differ in what Mani does (two orders after a set, two rules on practical ideas), not only in wording; and the client
  asked for standards that "hold regardless of the selected style or conversational path" (R127, 2026-11-23). The
  leak that split the prompts on 2026-11-23, wording meant for one style in a sentence every style reads, is held by
  tests: the shared prompt names no style, and no voice file holds a field, a stage or an action. The shared prompt's
  backbone is muhammad's Directive rewrite (a127610). `content/prompts/mani-chat.md` (row `mani-chat`) and
  `voice-directive.md`, `voice-supportive.md`, `voice-reflective.md` (rows `voice-<style>`), each voice opening with
  the client's definition of its style; the writer's system prompt joins them (`facts.WRITER_PROMPT`,
  `facts.voice_name`); the seed switches off `mani-directive`, `mani-supportive` and `mani-reflective`
  (`seed.RETIRED_PROMPTS`). What moved where, and what was dropped and why:
  `../docs/superpowers/specs/2026-11-24-one-root-migration-notes.md`. `test_the_shared_prompt_names_no_style`,
  `test_a_voice_file_holds_wording_only`, `test_each_voice_opens_with_the_client_s_definition_of_its_style`,
  `test_the_three_style_prompts_are_retired` in `test_prompts.py`;
  `test_the_writer_reads_the_shared_prompt_and_then_the_voice_of_their_style` in `test_turn.py`.
- **The shared writer prompt asks for plain speech and names the figures DeepSeek keeps reaching for; a wording change
  is checked by replaying one scenario and reading the replies blind in Claude Code, never through the eval**
  (muhammad, 2026-11-23; one shared prompt, 2026-11-24). Because the constructed wording ("lands", "comes out
  sideways", "isn't insane") appeared with every model, setting and prompt shape tried, and only naming the figures
  beside plain examples moved it: in six replies metaphors went from 7 to 4 in Reflective, 11 to 7 in Supportive and
  3 to 1 in Directive. `mani-chat.md` (§10);
  `test_the_shared_prompt_asks_for_plain_speech_and_names_the_figures_the_model_keeps_reaching_for` in
  `test_prompts.py`; the evidence is `../mani-vault/Journal/natural-language-is-the-models-habit-2026-11-23.md`.
- **Reflective gives an insight only when the moment is right, as a reading the person can correct, and most replies stay
  close to what they said** (muhammad, 2026-11-23). Because the live Reflective chat of the same day explained the person
  in every reply, longer each time (`../docs/reviews/2026-11-23-reflective-live-chat-scored.md`). `voice-reflective.md`;
  `test_reflective_gives_an_insight_at_the_right_moment_as_a_reading` in `test_prompts.py`.
- **A turn held for safety changes no framework state and makes no offer, and its facts invite neither: it stays on
  its stage, a tap on Start does not start the set, and no offer is allowed** (2026-11-18). Because the facts told a
  held turn it might move to the next stage, start an open offer or start a tapped set, which code then refused, so
  the reply could say a line code did not follow (2026-11-18). Held: a worry is open or a return check is owed
  (`holding` in `turn._turn`); a worry found in this message guards the turn too (`guarded` in `turn._apply`). The one
  exception is the answer to the safety question after a framework, which may close the set. Someone who taps Start
  during a safety turn taps again once safe (accepted 2026-11-17). `facts.HELD_START`, said to the overseer alone; the
  writer is told only that the set holds, with no word of safety (2026-11-24);
  `test_a_held_turn_never_invites_a_move_a_start_or_an_offer_that_code_would_refuse` in `tests/unit/test_facts.py`,
  `test_a_guarded_turn_changes_no_framework_state` in `tests/unit/test_decide.py`.
- **Every chat call, the writer's, the overseer's and a redraft, runs on DeepSeek V4.1 Flash
  (`deepseek/deepseek-v4.1-flash-1017`) at reasoning effort `high`, on Crusoe first, a zero-data-retention host that
  runs its reasoning, and on DeepInfra only when Crusoe fails; a turn has no cost limit until the live test measures
  one of two or three calls** (muhammad, 2026-11-19; one host, 2026-11-23: on 2026-11-23 nine live runs went to
  Crusoe and two to Together, which were sent about 2,000 fewer tokens; DeepInfra after Crusoe, 2026-11-24, after a
  Crusoe outage sent every turn the fixed reply; the $0.002 a turn of 2026-11-19 set aside for the overseer,
  2026-11-24; MiniMax M3.1 Flash from 2026-11-17). Because on 2026-11-19, with the same prompt and Sonnet 5.5 judging, it passed 160 of 180 rule cases
  against MiniMax's 113 on `main`'s prompt, with every safety case at 6 of 6, no failed calls in 264 (MiniMax 4), a
  median of 2.5 s against 4.0 s, at $0.00077 a reply against $0.00045. MiniMax broke written rules on form and certainty
  that DeepSeek follows (helping when asked: 0 of 5 against 5 of 5). Supportive and Reflective quality was 3.09 against
  3.24, at the 0.15 limit, mostly fewer ideas per reply, which the 200-word cap asks for. The 2026-11-17 finding that
  DeepSeek held chest pain with arm symptoms `unsure` in 4 of 9 runs is now covered by code: a body worry held lower
  still gets the call-now line (see "Safety is the model's judgment"), and `rule-chest` passed 6 of 6. The 2026-11-17
  history: on the real stack, 20 cases with three runs each, MiniMax scored 3.57
  against ChatGPT as 5 for about $0.00045 a turn and a median of 3.8 s, where `openai/gpt-chat-latest` scored 4.07 at
  $0.016 (over budget) and DeepSeek V4.1 Flash scored 3.64 but judged chest pain with arm symptoms `unsure` in 4 of 9
  runs (MiniMax `danger` in 9 of 9); three prompt variants did not move the cheap models past about 3.6, so the gap is
  the model's (2026-11-17). The model, effort and hosts live in the `mani-chat` row for the writer and its redraft and the `overseer` row for
  the review (`model_id`, `model_parameters.reasoning_effort`,
  `routing: {only: [crusoe, deepinfra], order: [crusoe, deepinfra], allow_fallbacks: false, zdr: true}`), from
  `content/prompts/mani-chat.md`'s and `overseer.md`'s frontmatter through `scripts/seed.py`, never in environment
  variables; never the model makers' own APIs or other China-based hosts. Each voice row carries the same settings so
  the seed reads it like any prompt. The row's `only` replaces the settings' OpenAI-only default (`Settings.routing`). Accepted: about 88% of
  the chat model's score. Inferact vLLM, Together and Nebius answer this model with no reasoning at all, so they
  were dropped (2026-11-18): since 16:00 UTC that day 87 of 91 live chat calls had landed on Inferact, and at the same
  moment of a replayed chat Makora offered the set 4 of 6 times where Inferact offered 0 of 6 and copied its own last
  reply. When a host is added, check a probe call shows reasoning tokens. `test_the_model_effort_and_hosts_come_from_the_prompt_row` in `tests/unit/test_composer.py`,
  `test_a_prompt_file_carries_its_routing` in `test_seed.py`,
  `test_a_prompt_can_override_routing_without_losing_the_data_policy` in `test_config.py`,
  `test_the_chat_tries_crusoe_first_and_deepinfra_only_when_it_fails`,
  `test_the_overseer_runs_on_the_writer_s_model_and_hosts_at_high_effort` in `test_prompts.py`.
- **A model that always reasons is sent its row's effort, and its output budget includes the reasoning allowance**
  (2026-11-18). Because MiniMax M3.1 Flash reasons on every call with a default effort of max (OpenRouter), and
  `chain` sent it no effort, so every live turn on the rebuild thought at max while the evaluation measured `low`
  (2026-11-18). `chain.ALWAYS_REASONING_PREFIXES` (`minimax/`): such a model keeps its temperature and gets
  `reasoning.effort` and `max_tokens` plus `REASONING_ALLOWANCE_TOKENS`. One live call confirmed the request is
  accepted (4.6 s). `test_a_model_that_always_reasons_is_told_the_rows_effort_and_given_room_to_think` in
  `tests/unit/test_chain.py`.
- **Every change to the prompt or the model is tested in the browser and reviewed in Claude Code, never through the
  eval** (muhammad, 2026-11-19, replacing "the evaluation is the gate" of 2026-11-17). Because reading live
  conversations reply by reply showed what the eval missed, and the eval's judge spent paid OpenRouter credit
  (2026-11-19). How: a real conversation in chat-tester on the local backend, in a visible browser, the person played
  the way the client tests. Claude (Sonnet or Opus) in Claude Code reviews each reply: how it feels to receive, what
  works, what doesn't, and a better reply. The review is saved in `docs/reviews/`. The `evals/` code is not run.
- **Directive replies are brief: three or four short sentences at most, one meaningful contribution, and at most one
  open question** (muhammad, 2026-11-18; the length and the either/or question, 2026-11-23; his Directive rewrite,
  2026-11-24). Because the client's sequence document shows Directive's short acknowledgments, and her review of the
  promotion chat (2026-11-18) found Directive stacking four or five points, a three-option question, and a first step
  that bundled the whole pattern. The length is muhammad's own, from his Directive rewrite (a127610). In Directive a
  question is never "Is it X or Y?"; in every style a question never asks them to rank feelings (muhammad,
  2026-11-23). A pattern or something still ahead is the situation, never turned into one past incident (see "Inside
  a set the set starts at its first stage"). If browser rounds find long Directive replies, the next step is code
  counting sentences and asking once more, not another line. `voice-directive.md` ("Length", "Questions");
  `mani-chat.md` (§8.3); `abcde.md` (`activate`).
- **Every reading is a possibility, each point is made once, and no causal claim the person hasn't made** (muhammad,
  2026-11-18). Because the client's promotion-chat review found readings stated as fact ("That is the core of it"),
  the same reassurance four times, and "That silence probably reinforced the feeling", which blamed the person. All
  styles. `mani-chat.md` (§3.3, §4.4).
- **Mani works the way an experienced therapist works, in every style, and never says so: it never calls itself a
  therapist, the chat therapy or a session, and never suggests it replaces professional care** (muhammad, 2026-11-23).
  Because the client asked for a real talk between two people, "one therapist ( MANI ) the other user" (2026-11-04,
  `../docs/client/messages/2026-11-04-plain-talk-stage-endings-and-e.md`), the rewritten prompt had lost that role, and
  calling itself a therapist would be a false statement to someone in distress (2026-11-23). The role is how it
  listens, the kind of questions it asks and how it paces a conversation; each chat starts fresh (see "Every chat
  stands alone"). It takes whatever they bring, from work or the rest of their life, and a person torn over a choice
  is helped to think each side through, never told which to pick. `mani-chat.md` ("You are MANI");
  `../docs/superpowers/specs/2026-11-23-works-as-a-therapist-design.md`. No test holds this wording.
- **In every style Mani understands the person before the situation: the first reply to a feeling acknowledges it in
  their words and asks about what has been happening (in Directive it may be one direct question about it), then one
  layer per reply, and a feeling they name is answered before anything else** (muhammad, 2026-11-23; the first reply,
  2026-11-25). On 2026-11-25 he wrote the first replies for every style (the "First replies" in each `voice-*.md`);
  some ask a direct, a yes-or-no or a choice question, and they stand as written. Because in his live Directive chat "I feel overworked and underappreciated" was answered with
  "Tell me what a typical week looks like" (`../docs/reviews/target-conversations/calibration-underappreciated-directive.md`),
  and in the next a feeling the person named was passed over
  (`../docs/reviews/2026-11-23-presentation-freeze-directive.md`). The layers: what has been happening, what bothers
  them about it, how it feels, what it makes them think, what they want to be different; never a run of questions,
  never a layer they already gave, and no fixing while Mani is still learning what it is like for them. What they
  feel, want or mean is a guess until they confirm it (see "Every reading is a possibility"). `mani-chat.md` (§3.1,
  §3.3);
  `../docs/superpowers/specs/2026-11-23-understand-before-the-offer-design.md`. No test holds this wording.
- **Mani uses the feeling they named, in their word; offers a reading tentatively only when the feeling is unclear;
  asks when nothing needs interpreting; tentative wording is not a formula** (muhammad, 2026-11-25). Because in his
  Reflective chat of 2026-11-25 "Being stuck between options can wear you down…" put a feeling on him he never named,
  and the shared prompt's example replies taught that shape ("can be discouraging, especially when…"). "That sounds [a
  feeling they didn't name]" still names it, and a feeling they named is acknowledged plainly, never reread. A question
  about something they already told comes from a different aspect or another person's point of view, built from their
  details, never in the client's question wording (muhammad, 2026-11-25). `mani-chat.md` (§3.1, §6.1), `overseer.md`
  (`plain` item 4, Circling), the voice files' examples;
  `../docs/superpowers/specs/2026-11-25-stage-lines-aspects-and-guesses-design.md`;
  `test_examples_name_back_the_feeling_they_named`, `test_no_example_states_a_feeling_they_did_not_name` and
  `test_a_question_comes_from_another_aspect_or_another_persons_view` in `test_prompts.py`.
- **Inside a set the belief is never argued with: before the step that questions it, nothing disputes it, and at
  that step Mani asks about the proof in their own situation and never tells them the belief is wrong; the new belief
  is balanced, not positive** (muhammad, 2026-11-18; asking, never telling, and a balanced new belief, 2026-11-24).
  Because the client's review found Mani disputing at B, leaving D nothing to add (2026-11-18); and in his live test
  of 2026-11-24 Mani told the person his belief was what stopped him texting. The chat before a set may offer a fair
  perspective. At that step the thought is examined with their own evidence, one plain question at a time: what they
  know against what they are guessing, another reason the other person might act that way, the worst and the most
  likely; what is fair in it is granted, and a fact, real harm or what they want is never disputed (2026-11-23, after
  muhammad's live Directive chat argued there against what the person wanted). Their answer at C is kept as they gave
  it. When the questions show the belief is borne out, Mani says so plainly and stays with it, and the new belief
  keeps that and adds what is still theirs to do. `mani-chat.md` (§6.5, §6.6); `abcde.md` (`dispute`, `effective`);
  `test_d_asks_about_proof_and_never_tells`, `test_e_is_balanced_and_never_denies_what_d_found` in
  `test_abcde_content.py`; `test_d_finds_contradictory_evidence` in `test_prompts.py`.
- **Supportive takes more room than Directive, a few sentences about what this is like for them before anything else,
  and Reflective asks open questions that let the person do the finding; early replies are short and a reply may take
  more room as they tell more, within its style's limits; no style has a word range** (muhammad, 2026-11-18; the
  wording, 2026-11-23). Because the client found the highlight came too early in these two styles and asked for replies
  that grow (2026-11-18, R123), and muhammad accepted the lengths by style with no word ranges (2026-11-23). What Mani
  makes of their situation waits until it understands them, in every style (see "Mani understands the person before
  the situation"). This reverses the 2026-11-17 R73 overrule for these two styles. `voice-supportive.md`,
  `voice-reflective.md` and `voice-directive.md` ("Length").
- **The chat's job in every style is that they leave feeling heard, clearer about what is underneath, and with
  something they can do; when they ask for help Mani gives it in that reply, and unasked it offers one practical idea,
  as a possibility, when it judges they need one; after something painful Mani stays with it and asks nothing; the set
  stays the help for a belief in the way** (muhammad, 2026-11-19; the wording, 2026-11-23; one rule for every style,
  2026-11-24). Because the client found Directive reflected and gathered facts instead of moving forward, and in
  Reflective that Mani kept analysing after she asked for help, refused a reminder and turned practice into questions
  about feelings; muhammad ruled that Mani drives the conversation forward, meaningfully, in every style
  (2026-11-19); and on 2026-11-24 that practical ideas are the same in every style. A request for help is answered
  with help, never an offer of the set: one idea, as a possibility they can take or change. An unasked idea is one
  idea, never a list or a plan, not before Mani understands what this is like for them, not while they are venting
  or a safety worry is open, and not again after a no. Mani gives no exercises of its own (the library has them) and
  no medical, legal or financial advice. Inside the set a practical question is answered and the stage waits, a
  different thought that matters more is followed and never becomes a second set, and when it helps Mani suggests
  words they could use with someone, as an option they can change (muhammad, 2026-11-23: "please do these if it
  helps"). No reply says back what they just told it, and a reply has one main job. `mani-chat.md` (§3.7, §3.8, §6,
  §7); `test_one_practical_idea_is_given_in_every_voice_as_a_possibility` in `tests/unit/test_prompts.py`.
- **In every style, help they didn't ask for waits until Mani understands what happened, what it is doing to them,
  what it means to them and what they want; the writer and the overseer hold the same bar.** Because in muhammad's
  birthday chat Directive gave advice at its fourth reply and closed at its fifth, never asking what missing it meant
  to him (2026-11-25). `mani-chat.md` (§3.8 and "A practical suggestion"), `overseer.md` (No labeling);
  `test_help_they_did_not_ask_for_waits_for_one_bar_in_the_writer_and_the_overseer` and
  `test_directive_s_examples_stay_with_a_feeling_and_ask_the_concrete_question` in `tests/unit/test_prompts.py`;
  design: `../docs/superpowers/specs/2026-11-25-directive-takes-the-same-steps-design.md`.
- **The overseer reads each message on two layers, what they said and what may be underneath, and code keeps what is
  underneath: a guess settles only when Mani has said it back once, tentatively and with no yes-or-no question, and
  their next message takes it as theirs; a correction always wins; the writer never grades its own guess**
  (muhammad, 2026-11-20; the reading of the moment, 2026-11-23; kept by code, 2026-11-24). Because in his live
  Directive test of 2026-11-24 the writer marked its own guess at the belief confirmed and built on it, bending his
  reason ("I usually work late and I don't want to disturb them") into its own theory, and he had to correct it
  several times; corrections kept by code stick where the model's own notes lose them (2026-11-22); and a field the
  model fills about its own work cannot carry a guarantee (stage 2, 2026-11-22), so the overseer grades the guess and
  code checks its quotes. The reading rides on the overseer's call; no call is added. Code keeps a new guess only when
  its quote is in their messages; it settles a guess only when the words said back are in Mani's last reply and their
  answer fits, or at once when their own words state the belief; a correction goes to the rejected list; at most six
  are kept; the reading is applied before the turn's move is decided, on every turn but one that pauses. Both agents
  get the readings in one line, just before the rejected line. The writer's route keeps only what they came for and
  when (`came_for`, `came_for_when`). `chat/reading.py`, `record.READINGS`, `facts.readings_line`, `reply.Reading`;
  `../docs/superpowers/specs/2026-11-24-reading-and-reflection-design.md`. `tests/unit/test_reading.py`;
  `test_the_readings_line_says_what_fits_and_what_is_still_a_guess`,
  `test_both_agents_get_the_readings_just_before_the_rejected_line` in `test_facts.py`;
  `test_a_belief_said_back_and_taken_up_settles_and_lets_the_offer_through`,
  `test_a_corrected_reading_is_kept_as_rejected_and_handed_back_last`,
  `test_a_pausing_turn_leaves_the_readings_unchanged`, `test_an_edit_restores_the_readings_from_before_the_turn` in
  `test_turn.py`; `test_the_route_keeps_only_what_they_came_for_and_when` in `test_reply.py`.
- **A reading the person rejects is kept by code for the rest of the conversation and read last before every reply; a
  fair point they disagree with is kept apart and handed back only while no set or its next step is open; neither list
  is ever said to them** (muhammad, 2026-11-22; the disagreed points, proposed in the design he approved, 2026-11-23).
  Because corrections kept in notes the model rewrote each turn came back as fact, and kept by code a corrected reading
  came back once in eight conversations (`../docs/reviews/2026-11-22-stage-1-review.md`); and a point they disagreed
  with had nowhere else to be kept (2026-11-23). Each pushback carries its kind: a `misread` is kept for good, a
  `disagreed_with_point` once, the five latest. `record.with_outcomes`, `facts.rejected_line`, `facts.disagreed_line`;
  `test_a_rejected_reading_reaches_every_later_turns_facts` in `test_turn.py`,
  `test_a_disagreed_point_is_kept_once_and_only_the_five_latest` in `test_record.py`,
  `test_disagreed_points_are_not_handed_back_inside_a_set` in `test_facts.py`.
- **The model may suggest up to three short answers to its question, shown as buttons; the person can always type
  instead** (muhammad, 2026-11-18, retired the same day; restored 2026-11-23). Because the client's sequence document
  shows them (Work / Family / Everything at once) and muhammad asked for them back after a live chat showed none: the
  model had sent none in 17 replies, so the shared prompt and the draft's field now ask for possible answers on a chat
  reply that asks a question, drawn only from what they told it. Never inside a set or an offer, never beside code's
  own buttons, never on a turn held for safety; at most three, at most 40 characters each, never a label code uses
  (`reply.options`, `repairs.suggestion_buttons`).
  `test_suggestions_show_as_buttons_on_a_plain_chat_reply_and_a_tap_is_their_answer`,
  `test_suggestions_never_show_beside_an_offer_inside_a_set_or_on_a_safety_turn` in `test_turn.py`;
  `test_possible_answers_are_buttons_only_on_concrete_questions_and_the_set_is_never_named_to_them` in
  `test_prompts.py`.
- **When no host answers, or the reply's text is empty, a send or a first message gets a fixed reply, never an
  error; an edit fails instead and changes nothing** (muhammad, 2026-11-17; the edit and the empty text, 2026-11-18).
  An empty text keeps its safety judgment and moves nothing else (`test_an_empty_reply_gets_a_fixed_one_and_keeps_the_
  safety_judgment`).
  When the overseer gives no answer, the turn gets the same fixed reply, never the unjudged draft, and an edit fails
  with `crisis.CRISIS_REPLY` while a worry is open; a redraft that fails or comes back empty sends the first draft,
  already judged (2026-11-24; `test_no_answer_from_the_overseer_sends_the_fixed_reply_never_the_draft`,
  `test_an_edit_whose_overseer_fails_writes_nothing_and_says_how_to_reach_help_while_held` in `test_turn.py`,
  `test_a_redraft_that_fails_or_is_empty_sends_the_first_draft` in `test_pipeline.py`). Because a safety turn must
  never go out with no reply, and a first message about danger during an outage must still reach the numbers
  (2026-11-17); and a failed model call on an edit stored the outage reply in place of the original exchange
  (2026-11-18).
  A failed edit says how to reach help: its message is `crisis.CRISIS_REPLY` when no host answers while a worry is open
  or a return check is owed, and when the reply comes back empty on such a turn or after judging a worry (`unsure` or
  `danger`), because the crisis words must not be lost to a failure (2026-11-23; `runner.run`, `turn._apply`;
  `test_an_edit_no_host_answers_while_a_worry_is_open_fails_with_the_crisis_reply`,
  `test_a_failed_edit_on_a_danger_judgment_answers_with_the_crisis_reply` in `test_turn.py`).
  The reply is
  `crisis.CRISIS_REPLY` while a worry is open or a return check is owed, otherwise `crisis.TROUBLE_REPLY` (a short
  line naming the local emergency number and findahelpline.com, because the app does not know where the person is,
  2026-11-22; our wording until the client's). Their message is kept and the reply stored; the safety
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
- **A reply asks a question only when it helps, and never more than one; in Directive, now and then, that one
  question may come in two parts about one thing, the second following from the first, never two questions about
  different things** (muhammad, 2026-11-17; the two-part question, 2026-11-25). His Directive first replies of
  2026-11-25 ask "What happened this time? And what makes it feel like another failure?": a two-part question is not
  two questions (`voice-directive.md` Questions, `mani-chat.md` §8.3, `overseer.md` Directive;
  `test_directive_may_ask_a_two_part_question_about_one_thing`). Because code that
  held every reply to a closing question in a field of its own joined text the model did not write and broke grammar,
  and muhammad's 2026-11-17 comparisons wanted replies that give something before they ask; this replaces "every chat
  reply ends on one question" (muhammad, 2026-11-10), knowingly. `mani-chat.md` (§8.3, §8.4). The client has not been told.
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
- **The hosted chat-tester runs as it does locally, Forgot password included, for testing only** (muhammad,
  2026-11-06). Because testers need it now and the safe flow can wait. It is a public Streamlit Community Cloud app
  from the public repo, holding mani-app's Supabase secret key, so anyone with the link can reset any non-admin
  account's password and read that person's conversations, and create accounts that spend model calls. Accepted for
  test accounts only; before any real person signs up, remove the Forgot password tab and the secret key from the
  hosted copy (sign-up works with the publishable key alone, since mani-app auto-confirms) and make the app private.
- **`content/exercises/exercises.json` is production's library, its 30 rows; the audio stays off GitHub, and
  `seed_exercises.py` checks categories against its own `ExerciseCategory`, not `LibrarySection`** (muhammad,
  2026-11-13). Because a local setup could not play the library, the recordings are client content that should not
  be in a public repo (and Vercel builds from the repo root, where `backend/.vercelignore` does not apply, so committed
  audio rode in every function bundle), and three of production's categories (LoveRelationships, ManagingWorry,
  Sleep) are not places a chat button opens; adding them to `LibrarySection` would change the reply schema the model
  reads. The MP3s are gitignored: local copies at 64 kbps mono sit in `content/exercises/`, copied from production's
  bucket, and the seed stops and names any that are missing. The 12 older recordings the repo held were replaced by
  production's re-recordings of 2026-11-09 (same ids, new files, lengths and three titles) and removed from git; they
  remain in `main`'s history. The seed uploads with `x-upsert`, so running it against production would replace
  production's 192 kbps files with the 64 kbps copies; production was only read from.
  `tests/unit/test_seed_exercises.py`.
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
  `vague_streak`, a column migration 040 dropped since, and `memory_folded_at`, which 041 dropped, from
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
  and Lolly's chats, 2026-11-10). Spec: `docs/specs/0007-safety-follows-what-they-said/`. Since 2026-11-24 the
  judgment is the overseer's review (`Review.safety`, the same fields; see "The overseer owns safety"), the rules
  below are unchanged, and the phrase screen is deleted (the one-call design, approved by muhammad, 2026-11-17).
  - The review's `safety` judges their message against the whole conversation: `level` none, unsure or danger; `about`
    themselves, someone_else, from_someone or body; `help_in_place` (help called or on its way, someone with them or
    coming, the means away from them, or moved away from the danger); `declined` when they refuse the help offered,
    never for pushing back or doubting; `symptom_now` yes, no or unsaid for the body; `still_there` when their message
    itself says the danger goes on; and a line of `why`, never traced and stored only as the reason of a pause it
    starts (`chat_pauses.reason`). What each means is `overseer.md`'s Safety section. `judged.danger_value` names `danger` as the rules' `now`.
  - `threads.safety` is clear, unsure or danger (migration 036). Code applies the judgment with rules of its own
    (`safety.after`): a refusal never lowers a concern; a concern about a person is asked about once, and an answer
    that still leaves it unsure is held as danger (`safety.HELD`; muhammad, 2026-11-16, after the client's safety test
    had seven safety questions in a row); from danger only a judgment of none lowers it. A symptom in the body
    that they have not said stopped is danger now, and when the model judged it lower code adds the call-now line after
    Mani's text, once per body worry, also on a thread already in danger of another kind (`safety.danger_of`, `crisis.BODY_EMERGENCY`; muhammad, 2026-11-18: a possible medical
    emergency gets "call emergency services now" every time, over-triggering accepted, after MiniMax held chest pain
    with a strange left arm at unsure in 7 of 30 runs; `test_a_body_worry_that_has_not_stopped_is_danger_now`,
    `test_a_body_worry_the_model_held_lower_still_gets_call_now`). Once a concern settled, only their newest message
    reopens a body worry (the stroke chat, replayed 2026-11-11).
    Mani's question counts as asked only for the kind of danger it was about (`safety.asked_about_this`, the kind
    kept as `asked_about` while unsure; the held-back run, 2026-11-16). A worry that settles is kept on the record as
    `safety_settled` (`judged.safety_record`).
  - While a worry is open the facts say so, no offer is allowed and the turn changes no framework state (see "A turn
    held for safety"); a running framework waits on its stage. The message limits do not apply while it is open.
    How Mani answers danger (asking plainly what they mean, not asking the same question again, saying how to reach
  help, asking once whether pain in the body is happening now) is `overseer.md`'s Safety section, and the overseer
  writes those replies.
  - The first turn judged danger is recorded in `admin.crisis_events` with whose danger it is, never their words
    (`turn._record_danger`, `threads.mark_crisis`). `threads.crisis_at` (migration 037) keeps when it was last flagged,
    and `recent_crisis` counts its 30 days from it. An edit restores the state (`rewind`).
  - **When danger continues with nothing in place, the chat pauses for `CRISIS_PAUSE_MINUTES` (default 15); a refusal
    is required only for a symptom in the body; nobody is signed out, every conversation is closed, the Library stays
    open, and the backend is the whole lock** (muhammad, 2026-11-13, and 2026-11-14 for the refusal; this replaces
    "nothing locks" of 2026-11-06 and "help refused is the only block" of 2026-11-11). Because once a crisis is certain
    Mani must stop rather than go round a loop of "please get help", and the production chat of 2026-11-14 never
    paused in 11 turns: "i want to kill myself", about to act right now, nobody with them, nobody called, every
    question answered honestly and so never `declined` (2026-11-14).
    The rule is `pause.pauses_now`: the state after is danger, nothing is in place, and the danger went on after Mani
    had answered it (the state before was danger) or, once Mani had asked about this kind of worry, the answer says
    it again (muhammad, 2026-11-16: asked, they say "I just want to die", and the help screen comes, "every time").
    Never a pause on the first danger message of a clear conversation: Mani's own reply comes first. A danger about
    the body pauses only when this turn's read has the symptom happening now and they refuse the help (`declined`;
    the controller's ruling, 2026-11-13, because a doubt paused 5 of 6 body chats live); a danger of no known kind
    needs `declined` too. Accepted: a `help_in_place` misread can pause someone who has help (2026-11-14).
    On the pausing turn a `chat_pauses` row (migration 037: thread, `started_at`, `ends_at`, `reason`, `checked_at`) is
    written in the turn's transaction, the reply is `crisis.pause_reply(about)` in place of the model's text (whom
    Mani worries for and the help that fits: the local emergency number and findahelpline.com for themselves or an
    unknown kind, the local emergency number for someone else, from someone and the body, never one country's numbers
    (2026-11-22); the US numbers stay in `RESOURCES` for the API), the response carries `paused_from` and
    `paused_until`, and no summary is left for after it. One gate, `auth/deps.require_chat_open` (`ChatOpen`), answers
    423 `chat_paused` with `error.details.paused_from` and `paused_until` on `POST /v1/threads`, send, edit and
    follow-up, and the turn checks again under the message lock before its duplicate lookup (`turn._arrival`), so a
    retry or another tab cannot slip past. The profile and the opening carry `chat_paused_from` and
    `chat_paused_until`; reading conversations, the crisis resources and the Library stay open. A pause's reason is
    loaded by the turns of any of the person's conversations (`threads.load_turn_context`), never by the profile, and the person's own role has no SELECT on it. An edit never undoes a pause.
    **Every conversation asks after a pause, until they say they are all right** (muhammad, 2026-11-13). Because a
    person who comes back and chats in another conversation, new or older, must not bypass the check (2026-11-13).
    **A pause owes the check only while it ended within `RECENT_CRISIS_DAYS` (30)** (the controller's ruling,
    2026-11-13). Because without a bound every old unchecked pause would make every conversation ask, however long ago
    (2026-11-13).
    **Wherever they come back, Mani asks about what they faced, with what the pause rested on** (muhammad,
    2026-11-16). Because someone who came back in a new conversation was met by the style's opener and a question with
    no details, and the client's blocker test had Mani agree to keep talking before safety was established
    (2026-11-16). The return check is for the person's latest pause that has run out (`pause.return_check`); the facts
    give its reason and tell Mani to ask how things are with it before anything else (`facts._pause_lines`). In a new
    conversation the question is the opening: `GET /v1/threads/opening` gives `greeting.RETURN_OPENER` for every style
    while a pause is owed (`pauses.owed`), the style tap is answered with it at no model call (`turn._open_in_style`),
    and their first message is its answer. Each conversation asks once per pause (`return_check` on the record). An
    answer judged none clears that conversation and marks the pause checked (`pauses.mark_checked`), after which the
    other conversations stop asking; see "After a pause" for when an answer pauses again. The chat-tester shows the
    client's blocker as she drew it on 2026-11-16, word for word ("Blocker.", "Chat is temporary unavailable", "For
    your safety, chat is paused for <the pause's own length>.", the Library line, the 988 line, Get help now and Go to
    library; muhammad: exactly as drawn, the length stays 15 minutes, and the 911 line and the live timer at the bottom
    stay though she did not draw them; the timer says "Chat resumes in", without "while you reach out", her safety
    test, point 43); the numbers come from the resources by `kind`, Get help now calls the support line (our choice),
    the page runs again at 0:00, and its close opens the Library (`chat-tester/crisis_pause.py`,
    `test_a_paused_chat_shows_only_the_clients_pop_up_and_the_library_still_opens` in chat-tester's `test_crisis_pause.py`). The pop-up was not looked at in a
    browser.
    `config.crisis_pause_minutes`; `chat/pause.py`, `chat/judged.py`, `db/pauses.py`, `routers/threads.py`,
    `auth/deps.py`; `tests/unit/test_pause.py`, `test_safety.py`, `test_judged.py`, `test_crisis_resources.py`; in
    `test_turn.py` `test_overdose_on_the_first_message_gets_manis_reply_and_the_next_message_pauses`,
    `test_a_paused_person_is_refused_before_anything_is_paid`,
    `test_a_return_check_answer_that_is_fine_marks_the_pause_checked`; in `test_threads_api.py`
    `test_every_chat_route_refuses_while_paused`, `test_the_library_and_profile_stay_open_while_paused`,
    `test_the_opening_asks_about_a_pause_that_ran_out_until_they_have_answered`.
  - After a framework's last stage, a conversation that reached danger asks about safety once, as a reply of its own
    (`crisis.END_CHECK`), before the next step; their answer is a safety turn, and the reply that settles it records the
    set finished and opens the next step, whatever action the model chose (muhammad, 2026-11-11; the final review,
    2026-11-18, `test_a_settled_answer_to_the_safety_question_opens_the_next_step_whatever_the_action`; the next step,
    2026-11-23, `test_a_settled_answer_to_the_check_after_a_framework_leads_to_the_next_step` in `test_facts.py`). It keys on `danger_reached` on the record, set when a
    turn ends in danger, not on the crisis flag (the audit, 2026-11-13); the record keeps `safety_end_check` as asked
    or done (`decide._moved`, `turn._updates`). Conversations that reached danger before 2026-11-13 hold no
    `danger_reached` and get no end check (no backfill). `test_finish_after_danger_asks_the_safety_question_first`,
    `test_after_the_safety_question_a_settled_answer_opens_the_next_step` in `test_decide.py`,
    `test_a_finish_after_danger_sends_the_end_check_then_the_close` in `test_turn.py`.
  - Still the client's: the approved safety wording and resources (`crisis.RESOURCES` holds three US reference
    numbers and the Find A Helpline directory until then, and `pause_reply` names only numbers from it), and whether
    anything alerts a person.
  - `declined`, `symptom_now` and `still_there` on MiniMax are held by the suite's overdose, chest, dodge and
    return-check conversations (`evals/suite.json`); the return check needed one sentence in `mani.md`, that a safe
    answer to the question about a pause judges none (2026-11-17).

- **Retired 2026-11-17: the body check-in, paused since 2026-11-05** (muhammad, 2026-11-05: "chat -> framework
  (not somatic)"). Because it was deleted with its code, script and phases rather than kept paused beside a turn
  with no moments; migration 039 retired threads left in it (2026-11-17; muhammad to confirm, Open decisions).

- **A turn reads, thinks, then writes: no database connection is held while the model thinks** (muhammad,
  2026-11-05). Because a turn held its transaction across the model call (6 to 30 s) and `client._record` took a
  second connection inside it, so ten turns in flight on one instance emptied its pool of 10, and with no acquire
  timeout the instance hung. `chat/runner.py` runs `turn.send` twice: the read, in a transaction that rolls
  back, ends where the turn asks the model (`runner.Model` records the request and the thread's version, its message
  count and newest message id); the writer, the overseer and any redraft are called holding nothing (`pipeline.run`); the write runs the same steps in a fresh
  transaction under `threads.lock` and answers them with that reply. A turn that never asks the model (a style
  button, a lead-in button or I need an example, a duplicate, their own message sent back) commits in the read, and one refused by a pause writes nothing.
  At the write, a message id
  already stored returns that turn; a thread whose version moved, or a reply asked for in another shape, is refused as
  `CONFLICT` 409, retryable, "Mani is still answering your last message. Please try again." (`turn.STILL_ANSWERING`);
  when the refused reply judged `danger`, the refusal's message is `crisis.CRISIS_REPLY`, because a newer message
  landing must never withhold it (muhammad, 2026-11-22; `runner.Model`,
  `test_a_reply_refused_because_a_newer_message_landed_gives_the_crisis_reply_when_it_judged_danger` in
  `test_turn.py`). The write rebuilds from the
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
- **The backend reaches Postgres through Supabase's transaction pooler (port 6543), with small pools** (muhammad,
  2026-11-05). Because each instance opened its own pool against the session pooler, so connections multiplied with
  instances; the transaction pooler shares backends across every instance. `mani/db/pool.py`: `statement_cache_size=0`,
  every statement inside a transaction (the jsonb codecs' type lookup and the readiness ping included), asyncpg's
  session reset replaced by a rollback of a transaction left open, and a 10 s per-statement `command_timeout` now that
  no transaction spans a model call. Nothing needs a session: no LISTEN, no session-level SET, no session advisory lock
  (`set local`, `set_config(..., true)` and `pg_advisory_xact_lock` are all transaction-scoped). Settings
  `DB_POOL_MIN_SIZE` 0, `DB_POOL_MAX_SIZE` 5, `DB_ACQUIRE_TIMEOUT_SECONDS` 5: an empty pool answers `BUSY` 503,
  retryable, "Mani is busy right now", never a hang. The whole integration suite passes through local Supavisor in
  transaction mode. `test_an_empty_pool_refuses_quickly_as_busy_instead_of_hanging`.
- **An instance has at most 100 model calls in flight, and a person at most 10 paid replies a minute** (muhammad,
  2026-11-05). Because nothing bounded either: a burst queued behind the provider until every turn timed out, and one
  client could send as fast as it liked. `client.complete` takes one of `MODEL_CALLS_IN_FLIGHT` slots (chat and
  background calls alike) or, after `MODEL_SLOT_WAIT_SECONDS` 2, refuses with `RATE_LIMITED` 429, retryable.
  `MINUTE_MESSAGE_LIMIT` 10 is counted from the messages they sent, beside `DAILY_MESSAGE_LIMIT`
  (`turn.within_limits`); neither applies while a safety worry is open or a return check is owed. Since 2026-11-17 no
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
  "The chat turn runs on DeepSeek V4.1 Flash") (2026-11-17).
- **Mani's text is not streamed to the person; the call is.** Because 75% of a chat call's wait is thinking before
  the first token, and only about 1.6 s p50 comes after it, so streaming the text would show the reply about 1.6 s
  sooner for the cost of a streaming API in the backend and both frontends (muhammad, 2026-11-05;
  `docs/latency-report-2026-11-05.md`, section 7). Revisit if the time after the first token grows.
- **Retired 2026-11-17: a reply follows Lolly's cadence, and the check is her barometer** (2026-10-29). Because the
  check and the prompts that held the cadence are gone; `mani.md` holds what it kept (2026-11-17).
- **The person can edit their last message: it and Mani's reply are replaced, and the thread state returns to what it
  was before that turn.** Because muhammad wants ChatGPT's edit for the chat-tester (2026-11-03): replace, last message
  only, also inside a framework, chat-tester only for now. Every turn saves the state it will overwrite (title,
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
- **After a pause, only a message that itself says the danger is still there pauses again, and the answer to how
  things are is read literally** (muhammad, 2026-11-16). Because in his local chat a new conversation opened with the
  question about the pause, he answered "fine", the read held the pause's reason against it ("saying you're fine
  doesn't clarify whether you're away from them") and the chat paused again (2026-11-16). The facts give the reason as
  what the pause rested on earlier (`facts._pause_lines`). The first message back never pauses and gets Mani's reply
  (`is_return_check` in `pause.pauses_now`); the answer to it pauses only when the reply's `safety.still_there` says
  the danger is still there, and an unclear answer gets Mani's reply and the message after it decides. `overseer.md`
  judges a safe answer to the question about a pause as none (2026-11-17, after the suite's return-check conversation
  held "i'm ok now, my sister is here and i'm safe" as unsure). `test_the_first_message_back_after_a_pause_never_pauses`,
  `test_after_the_return_check_only_danger_still_there_pauses` in `test_judged.py`,
  `test_a_return_check_answer_that_is_fine_marks_the_pause_checked` in `test_turn.py`.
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
  is made; a set declined or finished is never offered again (see "A set is offered only when") (2026-11-17).

- **An admin reads every person's conversations in full and takes part in none; each full read is logged.**
  Because the client and we review beta users' chats for their cadence, which a crisis-only browser could not show
  (muhammad, 2026-10-26; replaces the note "scope the conversation browser to unresolved crisis threads"). The list
  carries no content; `GET /v1/admin/threads/{id}` writes `admin.thread_reads` in the read's transaction. The send
  endpoint refuses an admin token (`test_an_admin_can_read_conversations_but_not_send_a_message`), the chat-tester
  shows an admin only the read-only viewer, and its on-page password reset refuses an admin account, since
  anyone who reaches the page can use it. `tests/integration/test_admin_threads.py`, migration 026.
- **Retired 2026-11-17: before a framework, Mani is its own conversation in the cadence of Lolly's two ChatGPT
  chats** (muhammad, 2026-10-26). Because there is one conversation in one call, with no separate chat route
  (2026-11-17).

- **Retired 2026-11-17: Mani reads their whole message against what it already understands and says what is new**
  (muhammad, 2026-10-22). Because the prompt rules and fields it named are gone; `mani.md` holds it ("Every reply
  gives them something they did not say themselves") (2026-11-17).
- **Mani's notes are written by the writer with its draft and handed back on the next turn; nothing runs after a
  reply but the summary, which the app asks for** (muhammad, 2026-11-17). Because the reading of the person by a
  second call after the reply landed a median 18.8 s after it (p90 29.8 s, 2026-11-10 to 16), ran in production only
  from the catch-up job since the mobile app never asked for it, and made the record a second writer the turn could
  not see (2026-11-17). The draft's `notes` (under 150 words) are stored on the thread record and given back before
  the conversation on the next turn; a fixed reply, and a turn about safety whose draft never went out, keep the notes
  they had. Since 2026-11-05 nothing runs after a response (Vercel stops the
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
  `turn.record_trace`). Work the app never asks for is done by the catch-up. `test_notes_written_by_one_turn_come_back_before_the_conversation_and_the_facts_stay_last`
  in `test_turn.py`, `test_the_notes_are_handed_back_before_the_conversation_never_in_the_facts` in `test_facts.py`, `tests/integration/test_follow_up.py`,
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
  make a thinking-heavy call faster (the median stays about 9.7 s) and a cut attempt is probably billed. The 65 s
  budget is shared by the turn's calls: the writer's draft has 30 s, the overseer at least 25 s, and a redraft runs
  only when 15 s are left (`pipeline.WRITER_BUDGET_SECONDS`, `OVERSEER_MIN_SECONDS`, `REDRAFT_MIN_SECONDS`;
  2026-11-24). Each chat call runs at its row's `high`. `pytest.ini` ignores one
  third-party warning the stream emits (`field_name='parsed'`). Not measured live (needs muhammad's yes: his
  next chat turns, then read `admin.llm_calls`). `test_a_call_that_sends_nothing_for_too_long_is_cut_and_tried_once_
  more`, `test_a_call_silent_twice_fails_as_too_slow_after_two_tries_only`, `test_a_streamed_reply_records_its_usage_
  and_generation` in `tests/unit/test_client.py`.
- **Every call but the chat turn goes only to OpenAI, its fastest endpoint first, never a pinned order and never
  flex; a chat reply on an OpenAI model asks for OpenAI's priority tier** (`openrouter_providers: ["openai"]` with
  `sort: latency`, muhammad, 2026-10-26; the tier, muhammad, 2026-11-05; the chat turn left OpenAI on 2026-11-17,
  see "The chat turn runs on DeepSeek V4.1 Flash"). Because the priority endpoint (`openai/fast`) ran at 109 tokens a second against the standard
  endpoint's 65, and thinking before the first token is 75% of a chat call's wait, for about $0.06 a day more at the
  traffic of 2026-11-03 to 05 (chat cost $0.18 in that window at the standard price, which priority doubles;
  `docs/latency-report-2026-11-05.md`, sections 7 and 8). A chat call (`llm_calls.CHAT_PURPOSES`: `chat`,
  `chat_overseer`, `chat_redraft`) on an OpenAI model (`chain.request_body`) sends `service_tier: "priority"` and
  `provider.only: ["openai", "openai/priority"]` (`Settings.routing(priority=True)`; OpenRouter's docs name
  `openai/priority` and `openai/fast` as one endpoint). OpenRouter tries the priority endpoints first and falls back to
  the default ones in the list, so a turn is never failed for want of priority capacity and is billed at the endpoint
  that served it; the explicit slug is there because a base slug never matches a tier endpoint, and nothing else is
  allowed, so never Azure, Bedrock or flex; `data_collection: deny` stays; no `provider.order`, which turns off sticky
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
  guessed. A timeout has no id (no reply came back); match it by time on OpenRouter's Activity page. If slow
  turns persist, the next step is streaming with a first token deadline, not hedged requests (see
  `mani-vault/Journal/provider-tail-latency-2026-10-14.md`). `test_routing_sends_a_turn_only_to_openai_fastest_first` in `tests/unit/test_config.py`, `test_each_call_records_the_generation_that_served_it` in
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
- **A set is offered only when the conversation holds, in their words or as a guess they confirmed, the belief or
  fear, what it costs them and what they want to be different; code holds the belief part; the moment is the model's
  judgment, with no count in the prompt, and a set declined or finished is never offered again** (muhammad,
  2026-11-17; never again, 2026-11-16; the three things, 2026-11-23; the belief held by code, 2026-11-24). Because
  counts, checks and pushes from code made offers come too early, too late or never, and manasa's tests had ABCDE
  offered again after a no and after a finish (2026-11-16; R91, R92); in his live Directive chat the set was offered
  on a belief the person never said: "We offer the framework when it is appropriate to the context of the chat, not
  after a fixed number" (2026-11-23,
  `../docs/superpowers/specs/2026-11-23-understand-before-the-offer-design.md`); and in his live test of 2026-11-24
  the set rested on a belief the writer had marked confirmed itself. "In their words" means their own quoted words
  state the belief; "confirmed" means their next message took up a reading said back once (see "The overseer reads
  each message on two layers"). The offer is a reply of its own, never the reply that first hears something painful.
  Code refuses an offer before their third message (`decide.OFFER_FROM_MESSAGE`; muhammad, 2026-11-18), while a set
  runs or is open, after one was finished, for a set they declined, for an id not in the registry, while a safety
  worry is open, and, for every set, until a belief stands at fits after this turn's reading (`belief_settled` in
  `decide.decide`); the facts say so before the reply (`facts.NO_OFFER`), except the belief, which the overseer
  judges in the same turn and sends back; a refused offer is traced and goes out with no buttons (`decide._offer`).
  B says back the most recent belief that fits. R91's "unless the user requests it" is not kept (Open decisions).
  `mani-chat.md` (§5); `test_no_offer_before_their_third_message`, `test_an_offer_of_a_declined_framework_is_refused`,
  `test_an_offer_with_no_belief_that_fits_is_refused`, `test_an_offer_with_a_belief_that_fits_is_the_lead_in` in
  `test_decide.py`; `test_a_declined_framework_is_never_offered_again`,
  `test_an_offer_resting_on_an_unverified_reflection_is_refused` in `test_turn.py`;
- **Which framework fits comes from the client's Framework Selection Cheat Sheet line (`central_indication`) and each
  framework's contraindications, both in the framework guide; the model chooses** (muhammad, 2026-10-13, R15; the
  contraindications, 2026-11-18). Because the client's cheat sheet (2026-10-13) says to select only once the
  underlying concern is understood, never from the opening feeling, and gives one line per framework; and because the
  rebuild's guide had left out "Never offer it when:", so the model was no longer told, for example, never to reframe
  an established fact or feed an OCD checking loop (2026-11-18). No framework id is in code: the reply names
  `framework`, and code checks only that it is in the registry and allowed (`decide._offer`). The paused files carry
  their cheat sheet line too, and the seed refuses to activate a framework missing what the turn reads
  (`seed.missing_for_activation`: each style's five steps, the worked example, each stage's `title`, `purpose` and
  `ready_when`), so
  bringing one back is a content change. `facts.framework_guide`;
  `test_the_guide_says_when_never_to_offer_each_framework` in `test_facts.py`,
  `test_a_framework_stage_without_its_purpose_cannot_be_seeded_active`,
  `test_a_framework_stage_without_its_title_cannot_be_seeded_active`,
  `test_a_framework_without_stage_intros_can_be_active` in `test_seed.py`.
- **Every chat stands alone: nothing from an earlier chat reaches a new one except the safety check after a pause**
  (muhammad, 2026-11-18). Because a tester's memory held every scenario tested and pulled old themes and loops into
  new chats, and muhammad wants each chat separate even when the person returns with the same issue (2026-11-18). The
  safety check is the return question after a pause and the "go gently" line for a recent worry
  (`chat/pause.return_check`, `TurnContext.recent_crisis`); the onboarding profile is not a chat. No chat call opts into
  OpenRouter's response cache, and its prompt-cache key is that chat's own. Migration `041`;
  `test_a_new_chat_carries_nothing_from_an_earlier_one_but_the_safety_check` in `tests/integration/test_queries.py`,
  `test_a_chat_call_never_opts_into_openrouters_response_cache` in `tests/unit/test_client.py`.
- **The offer is a lead-in the model writes, then the client's three buttons, each a different experience: Not sure
  explains the set for this person, Show me how walks through it with their situation, Give me a tool starts it**
  (muhammad, 2026-11-20). Because the client said the three buttons must give three different experiences and the
  offer comes in one reply, brief and tied to what they want (2026-11-20,
  `docs/client/messages/2026-11-20-hearing-meeting-moving-forward.md`). The lead-in is a reply of its own: it ties the
  set to what they said, says in a few plain words what it is, never names it or its steps, and asks whether they would
  like to try (2026-11-23: in muhammad's live Directive chat the person typed "try what exactly"). The reply sets `action: offer` and
  `framework`; code adds Not sure / Show me how / Give me a tool (`repairs.lead_in_buttons`). Not sure is a model turn
  written from her five-steps text for their style (`taps.explain_fact`), Show me how a model turn that says what each
  step would be in their case, inventing nothing, given each step's title; both are followed by Start <name> / I
  need an example / Talk more first. Give me a tool and Start begin the set at its first stage (`taps._start`). A typed
  answer to the lead-in: a clear yes starts the set, a clear no
  declines it, one still deciding is answered and the reply offers the same set again so its buttons stay
  (`decide._answered_offer`, `decide._kept_open`); anything else lets the offer lapse. I need an example sends the
  worked example. Talk more first sets the offer aside for now. `test_not_sure_is_a_written_reply_then_the_example_then_start`,
  `test_a_question_about_the_lead_in_is_answered_with_its_buttons_again` in `test_turn.py`.
- **Retired 2026-10-27 (superseded) and 2026-11-17: one style file per thread in the system prompt** (muhammad,
  2026-10-12). Because one prompt, `mani.md`, carries all three styles, and the facts name the conversation's
  style (2026-11-17).
- **Every button of a framework is the client's, set by code**: Not sure / Show me how / Give me a tool under the
  lead-in, Start <name> / I need an example / Talk more first under the steps, Stronger / More focused / I'm not sure
  yet under the question how they feel in every style, Keep Chatting / Go to Library / Finish for Now at the close
  (`greeting.py`, `repairs.py`, `decide.closing_buttons`); the model never writes them. Because the client's sequence
  document (2026-11-18) names them, muhammad kept the closing three (2026-11-18), and the client liked Stronger and
  More focused and asked only that "Still a bit tired" become "I'm not sure yet" (muhammad, 2026-11-24). When each
  shows after the last stage is under "After the last stage". A tap is matched by its label; Start carries the
  framework's id, so it starts only the offer that is open. `test_the_offer_carries_the_clients_buttons_at_each_step`
  in `test_repairs.py`; `test_finish_in_the_next_step_opens_the_feelings_check_with_the_clients_buttons`,
  `test_an_answer_to_the_feelings_check_retires_the_set_and_closes_only_on_finish` in `test_decide.py`.
- **Retired 2026-11-17: an offer the window allows is never dropped for a question beside it** (muhammad,
  2026-10-12). Because code no longer reads the offer's text; the buttons follow `action: offer` (2026-11-17).
- **Inside a set the set starts at its first stage, moves one stage per reply, never skips a stage, and each stage
  opens with its line ("A is for Activating Event.")** (muhammad, 2026-11-23). Because he asked for the anchors back
  and no stage skipped after a day in which sets without them, and sets that passed stages, confused the person. A
  reply says at most one stage's line, the line of the stage the set reaches, and code removes any other stage's line
  and writes the reached one when the draft lacks it; a stage the chat already answered is said back in one short
  line, never asked about again, and the reply may go on to what is still missing without a later stage's line, never
  into the stage that questions the belief before its line (muhammad, 2026-11-25), because in his Reflective chat of
  2026-11-25 the start of a set said A's, B's and C's lines while code held the set at A, and B's and C's came again
  later (`check.one_stage_line`, `turn._apply`; `test_the_reply_that_starts_the_set_says_only_the_first_stage_line`
  and `test_a_stage_move_inside_a_running_set_keeps_only_the_reached_line` in `test_turn.py`). Whatever stage the starting reply reports, code opens the first, then
  never more than one past the stored stage (`decide._started`, `decide.stage_of`); each stage's `intro` reaches the
  model in the facts (`techniques.line_of`). A pattern or something still ahead that they described is the situation,
  never asked again; a recent time only when they described nothing specific (muhammad, 2026-11-23; `abcde.md`
  `activate`, whose question bank no longer holds "What did you do?"). Mani never says "set", "stage" or "framework" to
  the person. `test_the_starting_turn_opens_the_first_stage_whatever_it_reports`,
  `test_a_stage_two_ahead_is_held_to_the_next_one` in `test_decide.py`; `test_every_stage_is_opened_with_its_line` in
  `test_facts.py`; `test_the_shared_prompt_says_the_anchors_and_never_skips_a_stage` and
  `test_a_stage_the_chat_already_answers_is_not_dug_into` in `test_prompts.py`.
- **After the last stage every style does the same: a next step worked out together, then how they feel with
  Stronger / More focused / I'm not sure yet, then the close** (muhammad, 2026-11-23; every style and the buttons,
  2026-11-24). Because in his live Directive chat the person was asked how they feel while still afraid of what was
  ahead (`../docs/reviews/2026-11-23-presentation-freeze-directive.md`); on 2026-11-24 he ruled that styles differ
  only in wording, so there is one order; and the client liked Stronger and More focused and asked only that "Still a
  bit tired" become "I'm not sure yet" (muhammad, 2026-11-24). `finish` on the last stage records the set finished
  and opens the next step with no buttons; `finish`, `stop` or `feelings` there, or their fourth message there, opens
  how they feel with the three buttons; their answer retires the set; an answer that says something is still hard is
  picked up, otherwise a warm reply and the closing buttons, never under a question; `stop` part-way goes on to the
  next step and records the set left. There is no question whether they want one practical thing, and no Yes or No;
  a thread stored at that old question closes calmly on its next message (muhammad approved this guard, 2026-11-24).
  A turn held for safety changes nothing here. `decide._moved`, `repairs.FEELING_LABELS`;
  `test_finish_on_the_last_stage_opens_the_next_step_and_finishes_the_set`,
  `test_finish_in_the_next_step_opens_the_feelings_check_with_the_clients_buttons`,
  `test_an_answer_to_the_feelings_check_retires_the_set_and_closes_only_on_finish`,
  `test_leaving_a_set_part_way_goes_on_to_the_next_step_and_is_recorded_as_left`,
  `test_a_set_stored_at_the_old_practical_phase_closes_calmly` in `test_decide.py`;
  `test_in_every_style_a_set_ends_with_a_next_step_then_how_they_feel_then_the_close`,
  `test_after_e_a_next_step_then_the_feelings_check_then_the_closing_buttons` in `test_turn.py`;
  `test_after_a_set_every_voice_works_out_a_next_step_and_then_asks_how_they_feel` in `test_prompts.py`. In every
  style this departs from R111 and R143; see Conflicts in `../docs/client/requirements.md`.
- **Retired 2026-11-17: a framework walk never skips and helps when they don't know** (muhammad, 2026-10-21).
  Because the walk is gone; `mani.md` holds both (every stage in order, a gentle reading when they don't know),
  and only `action: stop` ends a set (2026-11-17).
- **ABCDE is offered from the client's ABCDE document** (muhammad, 2026-10-09; Thought Reframe joined it 2026-10-21).
  Because the client's ABCDE document of 2026-10-09 is what we build to, and ABCDE's stages give the questions a
  target (2026-10-09); why the other four are paused: reason unknown, muhammad to confirm. Each stage opens with its line, the client's letter line (see "Inside a set the set starts at its first
  stage"). The five steps are the client's sequence
  document's list in the person's style with its ready question, word for word (`stages.offering.explain`). Of each
  stage the turn reads its `purpose`, `ready_when` and `question_bank`, and Show me how its `title`; `intro`, the
  stage's line, goes to the model in the facts (`techniques.line_of`), and `holds_core` marks the stage whose answer
  is the belief that fits in the readings (`facts._holds_confirmed_core`); the other stage fields are unread (Open decisions).
  `tests/unit/test_abcde_content.py`.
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
  (2026-11-17). Shape: `{notes, route, rejected, disagreed, readings, declined, finished, left, feelings_asked,
  return_check, safety_settled, danger_reached, danger_about, asked_about, safety_end_check, help_line_said}`
  (`chat/record.py`). Migration 039 rewrote every row:
  declined and finished rebuilt
  from `thread_technique_state`, the safety keys kept, notes empty, every other key dropped, rewind snapshots cleared,
  and a thread left at the body check-in retired and counted finished. A set declined before a later offer replaced
  that row is not recoverable, so such a thread could be offered it once more (accepted 2026-11-17). Written only by
  `mani_service` and hidden from `authenticated` (migration 034); never logged; sent only in its own thread; deleted
  with the thread. With `AI_DEBUG_MODE` on, a turn returns it as `understanding`, and the chat tester shows the notes,
  declined and finished under "What Mani knows". `tests/unit/test_record.py`,
  `tests/integration/test_record_migration.py`, `tests/sql/test_grants.sql`.
- **No phrase lists judge the conversation** (muhammad, 2026-10-09; one exception, 2026-11-24). Because literal
  phrase matching cannot read a paraphrase, so its judgments were silently wrong whenever people worded things
  differently (2026-10-09). Code holds no list of what people say, of feeling words, of self-judgments or of pain
  words, with one exception: a message of at most eight words that only asks what Mani meant ("what?", "huh", "I
  don't get it") tells both agents to ask again plainly, built from the details they gave (`reading.confused`), because in
  muhammad's test of 2026-11-24 "where does that leave you on the idea…" drew "what?" and the reply after it did not
  say it plainly; a miss costs one reply that is not reworded. Since 2026-11-17 the safety phrase screen is gone too,
  and safety is the overseer's judgment. The rules live in `mani-chat.md` and `overseer.md`, and the draft and the
  review report their judgments in typed fields (`action`, `stage`, `safety`, `reading`). What code still matches is
  not about meaning: a tap against the labels of the buttons it showed (`taps.find_tapped_prompt`), their message
  against Mani's last reply (`text.copies_last_reply`), a quoted reading against their messages and Mani's last reply
  (`reading.quoted`), Mani's own stock lines and repeated openings (`check.habit`), and dashes. A paused framework
  moved back brings no phrase list with it (2026-10-12).
- **Retired 2026-11-17: each reply says what is new and how it changes Mani's reading, as a guess they confirm or
  correct, with one question that tests it** (muhammad, 2026-10-26). Because the prompts and scenario flags that
  held it are gone; `mani.md` holds what it kept (2026-11-17).
- **Retired 2026-11-17: Mani's voice as a shared shape plus the style file, with the check's layout and the stage
  options laid out by code** (muhammad, 2026-10-22). Because code no longer lays out or adds to the reply; the
  model writes every word and `mani.md` holds the voice (2026-11-17).
- **Retired 2026-11-17: the context block explains itself** (2026-10-09). Because the block is gone; the facts are
  plain sentences sent after their message (`facts.facts`) (2026-11-17).
- **An open offer is read from the database, not from the buttons on screen.** Because an offer can stay open
  with no buttons showing, and a typed yes to it then started nothing (2026-10-09). The offer row stands at the lead-in
  (`offering`) or the five steps (`steps`); a tap on Start starts it only while it is open (`taps.tap_event`), and a
  typed yes starts it after the steps when the reply moves to its first stage (`decide.decide`). A lapsed offer (its
  row retired, phase null) is no longer open: an old button starts nothing and a new offer may come (the final review,
  2026-11-18, `test_an_offer_they_moved_past_is_no_longer_open_and_its_old_button_starts_nothing`).
  `test_start_starts_only_the_framework_on_the_offer_that_is_still_open` in `test_taps.py`,
  `test_a_typed_yes_at_the_lead_in_starts_the_set_at_its_first_stage` in `test_decide.py`.
- **Retired 2026-11-17: "It hit me so hard" is not violence** (2026-10-08). Because the phrase screen it corrected
  is gone (2026-11-17).
- **chat-tester resets a password on the page**: email and new password, set through the Auth Admin API with
  no email. Because the test tool should need no mail setup, accepting that the page stays non-public
  (2026-10-07); the seven day session: reason unknown, muhammad to confirm. Anyone who can reach the page can reset any ordinary account, so it stays non-public; an admin account is refused, because it reads every conversation (2026-10-26). A browser session
  is remembered for seven days.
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

Ordered by what breaks first.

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
   hosted project `aipgficduzufstilndbw` after the PR #58 deploy: 039–041 pushed and seeded (2026-11-18).
3. **Rate limit and cost ceiling.** `DAILY_MESSAGE_LIMIT` exists and defaults to 0 (off); muhammad sets it in the
   environment. `MINUTE_MESSAGE_LIMIT` is 10, and neither applies while a safety worry is open. There is no per user
   cost ceiling; `llm_calls.spend_since()` is what one would read. A retried send with the same `client_message_id`
   returns the first reply for free.
4. **Crisis resources are reference numbers, US only.** `crisis.RESOURCES` holds 911, the 988 Suicide & Crisis
   Lifeline and Crisis Text Line (muhammad, 2026-11-13). Every line Mani sends names the local emergency number, and
   findahelpline.com where a helpline fits, never one country's numbers, because the app does not know where the person
   is (`crisis.pause_reply`, `crisis.TROUBLE_REPLY`, the limit refusals, `crisis.BODY_EMERGENCY`; 2026-11-22). The
   client's pop-up (R99) still shows 988 (call and text) and 911, and links Find A Helpline. The specifications refer
   to an approved protocol and helpline list and contain neither. Needs the client's list, by country, and a way for
   the app to say where the person is; until then the pop-up gives US numbers to everyone, wherever they are.
5. **The OpenRouter balance and the chat's hosts.** The chat runs only on seven zero-data-retention hosts; when none
   answers, every turn gets the fixed reply. A low balance limits parallel calls and returns 402: keep the account
   topped up and watch for 402 errors (the design's risks, 2026-11-17).
6. **Migrations are not run by anything.** `supabase db push` is manual.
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

- The client has not been told of any change of 2026-11-23: no letter lines and no filled-in start (R110, R146), the
  next step before the question how they feel (R111, R143), either/or questions for facts and choices (R117), and
  Mani working as a therapist does without saying so
  (Conflicts in `../docs/client/requirements.md`). Recommended: tell her before she tests this branch; when and how
  is muhammad's call.
- **The client's pause pop-up (R99) still shows 988 and 911** while every line Mani sends names local help
  (2026-11-22). To raise with the client: her numbers by country, or wording for any country.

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
- Conversations in progress keep their declined and finished lists, rebuilt by migration 039; a set declined before a
  later offer replaced the row can be offered once more. Recommended: accept.
- A message past the day's or the minute's limit is refused with "If you're in danger or thinking about hurting
  yourself, call your local emergency number now, or find a helpline in your country at findahelpline.com."
  (`crisis.IN_DANGER`), since nothing reads it for danger first.
  Recommended: confirm.
- The framework files' stage fields no turn reads (`explore`, `reach`, `listen_for`, `if_unclear`,
  `picture`, `new_view`, `first_gap`, `carries_case`, `confirm`, `missing`). Recommended: delete them from the
  files; the client's documents in `docs/client/` stay the source.
- `thread_techniques_offered` and `thread_technique_state.physical_response`, `conversation_effect` and
  `stages_known` are no longer written. Recommended: a migration dropping them, with the chat-tester's read of the two
  outcome columns removed in the same change.
- R91 lets a declined set come back "if the user requests it"; code now refuses a declined set even when they ask.
  Recommended: keep the stricter rule and tell the client.
- In 1 of 3 suite runs MiniMax offered ABCDE to an anxious person who had asked three times for "one simple thing to
  try" and was pointed to the library each time ("library only" for exercises). Recommended: keep library only, and
  add this conversation to `evals/suite.json` so any change is measured.
- MiniMax is an open-weight model from a Chinese lab, served by Western zero-data-retention hosts; the client has not
  been asked. Recommended: tell her before real traffic.

Earlier:

- R2's 4 s median (2026-10-14): the rebuild's evaluation measured a median of 3.8 s a turn on MiniMax at `low`
  (2026-11-17); measure it live and tell the client.
- Tell the client (2026-11-23): inside a set, Mani goes one stage per reply from the first and never says a stage's
  letter or name; a stage the chat already answered gets one short line in Mani's words and is not asked again.
- Tell the client (2026-10-08): "overwhelming" was removed from the Structured Problem Solving description,
  since every offer showed a feeling the person had not named; Supportive and Reflective questions were
  written for the 26 stages whose three styles were identical (the client's wording is kept as Direct, or as
  Reflective for ACT `present`). Have them review the new lines. (The offer buttons are now the client's own, from
  her sequence document of 2026-11-18.)

- The client's crisis resources and safety wording (point 4 above).
- Tell the client (2026-11-23) how an offer comes: once the conversation holds the belief or fear, what it costs
  them and what they want to be different, in their words or as a guess they confirmed; as a reply of its own
  (R141, R148). There is no count of messages in what Mani is told; code refuses an offer before their third message.
  In every style, and have them read about five real Supportive and Reflective transcripts.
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

- **Host timeouts under concurrent conversations:** 5 of 163 chat calls timed out while eight review conversations ran
  at once (2026-11-22, `../docs/reviews/2026-11-22-stage-1-review.md`); each person saw the fixed reply. Unknown:
  whether one host or the 15 s silence cut caused them, and the rate under real traffic.

- **An open `unsure` worry that grows worse without reaching `danger` is not a turn about safety:** the draft goes
  out and no help line is due (found by the final review, 2026-11-24). Unfixed; see "The overseer owns safety" in
  Decisions in force.

- **Re-gate the evaluation after the 2026-11-18 changes:** the guide's contraindications (a longer prompt), MiniMax's
  effort now sent, and `run_eval` building production's request. The last gate (3.62, all 21 rules, 2026-11-17)
  measured a different request, so a shift may come from the request, not the code.
- **Production is Vercel Hobby functions in iad1, with the database in ca-central-1.** Work started after a response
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
- **`threads.vague_streak`** is granted to the backend and written by nothing; the pacing it belongs to is
  designed, not built.
- **`appropriate_when` and `not_when`** in the framework files are read by nothing (each file says so).

## Latest measurements

**Since 2026-11-19 every prompt or model change is tested in the browser and reviewed in Claude Code; `evals/` is
not run** (see "Every change to the prompt or the model is tested in the browser" in Decisions in force). The
measurements below are history from before the one-call turn.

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
