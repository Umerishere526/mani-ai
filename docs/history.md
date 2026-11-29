# How MANI got here

One line per turn of the design, from the first commit to now, each linked to where its reasons are. What binds today
is in [PORT-STATUS.md](../backend/PORT-STATUS.md) ("Decisions in force"); this page is the story behind it. J = a
journal note in `mani-vault/Journal/`, A = an archived design in [archive/](archive/), C = a client message.

## September: the port

- **09-11** First commit: the web and mobile frontends.
- **09-15** The FastAPI backend replaces the TypeScript chat; **09-17** LangChain composes the model call, and authored
  content (prompts, frameworks) moves out of the code into `backend/content/`.
- **09-23** The AI layer as it stood, audited (A: [ai-layer-audit](archive/backend/ai-layer-audit.md)). Decisions were
  kept as records in the vault until 10-07 (A: [ADR-012](archive/decisions/ADR-012-prompts-are-structured-rules-and-frameworks-carry-their-own.md));
  since then they live in PORT-STATUS.

## October: the client's flow, built by code

- **10-07** The prompt restructured into rules, with each framework carrying its own (J: prompt-restructure-2026-10-07).
- **10-09** A phrase router chose the framework; it was removed and the model chooses (J: router-removed-model-chooses-the-framework-2026-10-09).
- **10-12** The client's urgency letter and styles document (C: [urgency](client/messages/2026-10-12-urgency-and-wednesday-deadline.md),
  [styles](client/messages/2026-10-12-styles-document.md)). The reply became a set of typed fields (A: [0003](archive/specs/0003-structured-reply-fields/index.md)),
  and code owned when an offer could come (J: offer-window-owned-by-code-2026-10-12).
- **10-13** Code walked ABCDE stage by stage and kept a running understanding of the person (A: [0004](archive/specs/0004-abcde-walk-and-memory/index.md),
  [0005](archive/specs/0005-questions-follow-what-they-said/index.md)); the transcript became the memory (J: transcript-is-the-memory-2026-10-13).
- **10-15** The offer waited for a confirmed belief (A: [0006](archive/specs/0006-pinpoint-confirm-then-offer/index.md)); the scope was agreed ([scope](scope/scope.md)).
- **10-21 to 10-22** Thought Reframe matched to the client's five steps; the body check-in became its own flow, on the
  client's script (J: thought-reframe-matches-the-clients-five-steps-2026-10-21, somatic-check-in-is-the-clients-script-2026-10-22).
- **10-29** The meeting on cadence: a session, not a set of rules (C: [meeting](client/messages/2026-10-29-meeting-cadence-and-role-plays.md);
  J: a-session-not-a-set-of-rules-2026-10-29).

## November: one conversation, then safety, then the styles

- **11-03** muhammad set R1 to R55 aside and restarted the requirements from the client's reviews (C: [reset](client/messages/2026-11-03-friendship-review-and-requirements-reset.md)).
- **11-05** A turn reads, thinks, then writes, holding no database connection while the model thinks; nothing runs
  after a response, since Vercel stops it (J: read-think-write-2026-11-05, nothing-runs-after-the-response-2026-11-05;
  [latency report](../backend/docs/latency-report-2026-11-05.md)).
- **11-06 to 11-13** Safety became a state the conversation holds, judged by the model (A: [0007](archive/specs/0007-safety-follows-what-they-said/index.md);
  J: safety-is-the-models-judgment-2026-11-10); the crisis pause and conversations created by their first message (A: [crisis pause](archive/superpowers/specs/2026-11-13-crisis-pause-and-first-message-threads-design.md)).
- **11-16** A design of "moments", drafted and never confirmed (A: [0008](archive/specs/0008-one-conversation-many-moments/index.md)).
- **11-17** **The one-call turn:** the model writes every word and decides what happens next; code keeps only the
  guarantees, said to the model before the call (A: [design](archive/superpowers/specs/2026-11-17-one-call-conversation-design.md)).
  The body check-in was deleted, and the gap with ChatGPT was the model, not the prompt (J: flat-replies-were-the-model-2026-11-17).
- **11-18** Every chat stands alone; the framework follows the client's sequence document; the build-up before the
  highlight; the call-now line for body emergencies; the session digest (A: [separate chats](archive/superpowers/specs/2026-11-18-separate-chats-design.md),
  [framework sequence](archive/superpowers/specs/2026-11-18-framework-sequence-design.md); C: [sequences](client/messages/2026-11-18-framework-sequences.md)).
- **11-19 to 11-23** The pause became one rule, and 30 seconds for testing, after a tester was locked out over
  loneliness (J: crisis-pause-one-rule-and-the-worry-forgets-its-kind-2026-11-19, unsure-never-pauses-2026-11-20;
  C: [Thanksgiving](client/messages/2026-11-20-thanksgiving-lockout.md)).
- **11-22** The chat moved to DeepSeek V4.1 Flash.
- **11-24 to 11-25** Each style got its own code and prompt files, with safety one shared module; every question has a
  job; American English (J: styles-separated-into-their-own-files-2026-11-24, style-rules-and-shared-safety-2026-11-24).
- **11-27** The client's feedback list went into the prompts; the rules for a set, an offer and the time after one are
  sent only while they apply; what Mani cannot do yet became strict expected-failure tests (C: [list](client/messages/2026-11-27-feedback-list-lolly-and-manasa.md);
  J: client-list-in-the-prompts-2026-11-27).
- **11-28** The evaluation scores what the person reads, with a judge that is not the chat's own model, and logs each
  run against its commit (baseline: rules 117 of 154, gate 3.30). Each reply records its prompt versions, testers can
  rate a reply, Mani is told today's date, sixteen bugs were fixed, and the client's emails of 10-02 to 11-24 were
  filed (R135 to R167); CI runs the suite once per style (J: repo-review-and-cleanup-2026-11-28).

## What keeps coming back

Across fifteen client chats and many prompt changes the same classes return: questions repeated, recovery that changes
only the wording, facts moved between people, the framework aimed at the wrong thing. Lolly put it as *"MANI does not
simply have a memory problem. She has a problem with using the conversation's history to decide what to say next."*
That is a design question, raised in the journal note of 11-28; the scores are in [client/scorecard.md](client/scorecard.md).
