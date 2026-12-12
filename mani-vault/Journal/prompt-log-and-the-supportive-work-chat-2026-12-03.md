---
summary: Every model call's prompt and reply are now kept in debug (admin.llm_call_contents); the Supportive work chat scored 4.8 because a stated wish for help was read as a request, the framework was judged unfit beside a stated belief, and one choice closed the plan
failed:
  - Tried a wording rule alone to stop advice in the understand phase; failed because the facts told Mani, after three questions in a row, to "give them something and ask nothing", and a move to steps that code refused was never told to the model
  - Tried fitting the new rule under the 20,000-character prompt limit by merging it into another line and cutting a line of her cadence wording; failed because muhammad judged, rightly, that a rule shortened until it is hard to read is worse than a longer prompt, so the wording was restored and the budget raised to 24,000
  - Tried reading the rated chat with scripts/trace.py as it was; failed because it printed keys the trace no longer writes ("moment", "stages"), so every turn showed "?" and the phase and signals had to be parsed from the raw JSON
  - Tried rating the faults as wording slips in the replies; failed because the trace showed each one came from a rule or a signal (the pending request line, framework_unfit, plan_agreed), not from how a sentence was written
---
> Superseded 2026-12-12 — see [[no-framework-in-four-client-chats-2026-12-12]] (the yes/no definition of framework_unfit)

2026-12-03

**The chat.** Supportive, GPT-6.1 Terra, a developer whose client keeps changing requirements. Rated 4.8 out of 10
and 2.3 out of 5 on cadence, the weakest Terra chat so far. It gave advice in five of its first six replies, never
offered ABCDE and reached the conclusion nine turns in.

**What the trace showed.**

- Advice in the understand phase. They wrote "i don't know what to do" and "i also don't know how and what can i do
  to make or capture what the client wants". `mani.md` says to give what they ask for in that reply and lists "what
  to do"; `request_open` then carried "How to capture what the client wants" to the next turn, where the facts said
  "Give it in this reply". So the model followed two decisions in force (2026-11-24 and 2026-11-25) by a fair
  reading, against the 2026-12-01 standard that no style gives premature solutions. The conflict is between
  decisions. muhammad settled it the same day: read the whole sentence, what came before and after it, and where the
  conversation is; said with what happened or how they feel, it shows how stuck they feel, and Mani keeps
  understanding. The rule is a bullet of its own in the understand section of `phases.md` and in `request_open`'s
  description. Not seen live yet.
- No offer. On turn 5 the model set `framework_unfit` with `ready_for_steps` while its own notes said "They think
  the project manager and team lead see them as unable to capture requirements". The description said "no belief
  about themselves, others or what will happen to examine"; it now says "nothing they have said is a conclusion
  about themselves, about what others think of them or about what will happen" (`reply.Signals`,
  `facts.OFFER_WHEN_IT_FITS`). Not seen live yet.
- The plan closed on a choice. "i can do both", answering which of two conversations to start with, set
  `plan_agreed`, and her question and the conclusion followed. Her workplace benchmark has three more exchanges
  there (how the other person may respond, a supporting step, their answer), and R225 says Mani never moves on from
  practical options automatically. This is the fourth fault in when the practical phase ends, after the three in
  [[practical-phase-had-one-exit-2026-12-02]]: the exit rests on one model judgment whose wording is pulled both
  ways (too strict and it never ends, too loose and it ends at once). Not patched. The `architecture-reviewer`
  judged against a code-followed sequence of practical steps (a new gate; it would test a plan they bring and drag
  on someone who is done) and for making the exit Mani's own act: a reply that gathers what was worked through.

**Observability, built the same day.** muhammad asked for a trace of every call and a log of every prompt.

- `admin.llm_call_contents` (migration `20261203140920`) keeps what each call was sent (`request`: the messages and
  the call's settings) and what it answered (`reply`), keyed by the call's cost row. It is written by
  `llm.client._record` only with `AI_DEBUG_MODE` on and only for a call on a thread, removed after 14 days
  (`turn_traces.RAW_REPLY_DAYS`), and deleted with the conversation. It sits apart from `admin.llm_calls` because a
  cost row outlives its conversation and their words must not.
- A hosted tracing tool (Langfuse, LangSmith) was set aside: every prompt would leave our system, and they carry
  health data. muhammad chose our own database.
- `llm_call_contents.by_reply` puts each call under the reply it served. Only the answering chat call is linked to
  its message, so a failed attempt and a repair go to the next reply and a summary to the one before.
- `scripts/trace.py` prints each turn's phase and where code moved it, the signals, each call with its cost, and a
  summary (phases passed through, the turn each signal first showed on, repairs, refusals, cost, median reply);
  `--prompts` prints the prompts. The admin transcript returns the same calls and the chat-tester's "Why" shows
  them.
- The repair call's before and after need no field of their own: the chat call's stored reply is the reply before
  the repair, and the repair call's is what replaced it.

**The practical exit, rebuilt the same day** (muhammad's yes). `signals.plan_agreed` is gone. The model marks its
own reply with `action: gather` when it gathers what was worked through, and `phase.after_turn` leaves practical
only on that reply (or on a gathered plan that waited through a goodbye). `ready_to_conclude` no longer leaves
practical: being settled is one of the reasons to gather. The definition has one home, the practical section of
`phases.md`. `not_helped` and its once-only guard are unchanged: the reviewer suggested judging it on the latest
message and deleting the guard, but a stale `not_helped` in takeaway would then send the conversation back to
practical, and nothing here was seen live. Still a model judgment: in the rated chat the model wrote a gathering
reply straight after "i can do both", so watch the first live chats for a gather that comes too early.

**One home for each rule.** What Mani does in a phase is in `phases.md`; what a signal means is in its description
in `reply.py`; the facts say only where the conversation stands and what code does. Removed as repeats: the
practical job, the takeaway job and the conclusion's content from the facts (`facts.JOBS` keeps the two jobs no
phase section covers), the unfit definition from the facts, "I don't understand" from the abcde section, and "never
guarantee an outcome" from the practical section. Left for muhammad: the understand section's "the real issue" in
each reply against the styles' "a reading waits"; the three names for ABCDE (framework, set of questions,
technique); the Safety section's own repeats, which a cleanup should not touch.

**The second run of the same chat** (4.4 out of 10, stalled in understand for seven turns). The prompt log showed
what the trace alone could not:

- From its fourth reply the facts said "Your last N replies each ended on a question. This one gives them something
  and asks nothing". That line is from the question engine of 2026-11-24 ([[question-engine-on-main-2026-11-24]]),
  older than her standard, whose phases 1 and 4 ask in every reply. In understand "something to give" became advice,
  and the seventh reply asked nothing. It now counts a run only after the conclusion (`facts.ledger_lines`).
- The model set `ready_for_steps` on five turns and code refused each in silence, so the steps came in the text
  anyway. The same lesson as 2026-11-17 (a refusal the reply's text does not know about still reaches them). The
  refusal is now kept for one reply (`rec.STEPS_REFUSED`) and the facts say what comes first
  (`facts.STEPS_REFUSED`).
- The wording rule for "I don't know what to do" did not hold on a message that ended with it as its own sentence.
  Not reworded again: the two changes above remove what pushed toward advice. Not seen live yet.

**The third run** (7.8 out of 10, the first to go through every phase). The refusal note and the gather exit both
held. What it still showed, and what was done:

- Advice in understand on turns 3 to 5, where the model gave it without signalling a move to steps. Wording had
  failed in three chats, so the reply repair now takes it out: in understand with no request waiting, a reply whose
  own `said.move` is `help` and whose `request_open` is empty is named (`check.ADVICE_TOO_EARLY`). The leak that
  remains is the model recording a request they did not make; an outright request is still answered at once.
- The repair itself wrote "I'm here with you" as its "plain warmth". Both forms are now banned lines, and the
  repair's instructions say never to add one.
- "E is for Effective New Belief" was said in a reply that then asked what they meant at D. muhammad's rule
  (2026-12-03): the framework is a conversation, never a questionnaire or an investigation; Mani stays on a stage
  while anything is unclear and asks open or clarifying questions, with no stage line. The abcde section said "one
  stage per reply, in order", which read as "move every reply"; it now says to stay, and the facts give the next
  stage's line only for the reply that moves. Code never forced the move: `decide._moved` only limits it to one
  step.
- The bare Library line was the local database: `admin.exercises` is empty here, so no titles are listed, the model
  takes one from its style examples, and code refuses it. Run `scripts/seed_exercises.py` (it needs the MP3s) before
  judging the conclusion's recommendation locally.

**The brother chat, Reflective** (same day). Two practical replies reached the person as half a quotation
("I'm willing to listen…”"). The prompt log held the model's whole reply: it had drafted "I care about you, but I'm
not going to send money" for them to say to their brother, and `enforce.without_banned_lines` cut the sentence
because "I care about you" is a line Mani never says. Wording written for them to send is now never read as Mani's
own line (`enforce._own_words`), as the verdict rule already spared it. The conclusion never came: one connection
error and two 45 s timeouts with no token back, on consecutive sends. Cause not established (the provider or the
network at that minute, or the call itself); the failed calls' prompts are in `admin.llm_call_contents` to replay.

**The grandma's birthday chat, Reflective** (6.3 out of 10). A choice between a company trip and a 90th birthday.
`framework_unfit` was set on turn 3 although they had said "opportunity of a lifetime" and "I don't want to regret
either decision", so the conversation went straight to options; the signal now says that being torn between two
things they care about, with a fear of regretting the choice, is something ABCDE can examine. The advice repair
fired twice and worked, but once what it left was only their own words said back; its instruction now replaces
such a leftover with one line that adds something. Neither seen live yet.

**The fear-of-being-fired chat, Supportive** (7.3 out of 10; understand, the offer and ABCDE needed no repair).
The first live failure of the gather exit, in the direction expected: they picked two of three options and the next
reply gathered. The practical text said a choice is not the end and also listed "their message says what they will
do" as a reason to gather; that reason now needs an option or step worked through first. The chat then ended on
"Okay, we can leave it there. Take care." after "Feel the same": a goodbye to someone still unsettled now names what
they take with them (`mani.md`; the 2026-11-25 stop decision is edited). Neither seen live yet.

**The job-in-another-city chat, Directive** (6.8 out of 10; understand and the offer at her level).

- The E reply held a verdict ("I'd lean toward taking the job if…"), a list of things to check and, last, the
  belief; C carried "I recommend…". Nothing in the abcde section kept practical help out of the framework, and
  Directive's own line says to recommend a course of action. The section now says steps and recommendations wait
  for the practical phase, Mani never says which choice it would make, and E offers only the belief. The advice
  repair was not extended to the framework: the model labelled five of seven ABCDE replies `help`, most with no
  advice in them, so the label is too noisy there to act on.
- How they feel was asked twice and what helped twice. They declined practical options, so the framework closed
  with its own feelings check; Feel better then sent the conversation through practical, her question and the
  feelings question again, and the Directive repair added "What helped you feel better?" on the way. Now Feel better
  at that check (tapped, typed whole, or their words showing they are settled) goes to effectiveness with her
  question asked at once and no buttons, and their answer brings the conclusion (`phase.felt_better`,
  `rec.FELT_BETTER`). Any other answer there still goes to practical options.

**Azure as the chat's second host** (muhammad's decision, 2026-12-03, after two 45 s timeouts on OpenAI left a
chat without its conclusion). `mani.md` now routes `only: [openai, azure]`. OpenRouter sorts the hosts it is given
by speed, and Azure measured faster than OpenAI that day, so allowing both on one request would have sent most
turns to Azure, as on 2026-10-26 ([[azure-content-filter-dropped-2026-10-26]]). `llm.client._first_host` therefore
sends every call's first request to the first host named alone; the others are for a chat call's second request,
after a failure or a silence of `chat_hedge_seconds`. Not verified against the provider: no call has gone to Azure
yet, and whether its filter still stops ordinary replies on this model is untested. Also seen the same day:
OpenRouter's zero-retention list now shows OpenAI's own endpoints for `openai/gpt-6.1-terra` (it did not on
2026-12-02), so `zdr: true` may work again; untested.

Stack facts are in `.claude/BACKEND.md`; see also [[lolly-threshold-standard-2026-12-01]].

**The prompt budget.** The limit was a test of ours (`test_facts.PROMPT_BUDGET`), not a decision or a client
requirement, written when the chat ran on a small model. muhammad's rule (2026-12-03): say a rule plainly, and make
room by removing contradictions and repetition, never by compressing sentences. The audit of the prompt files found
the same rule stated in up to three homes with different wording: the phase section in `phases.md`, a facts line in
`facts.py`, and a field description in `reply.py` (plan agreed, the takeaway reply, the conclusion, when the
framework is unfit).
