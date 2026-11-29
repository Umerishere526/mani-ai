# Client communication

Every message the client (Lolly) sends muhammad about MANI, kept verbatim, plus the requirements
drawn from them. This is how muhammad and Claude keep the client's asks in context across sessions.

## Authority

Client messages are requirements, with the same rank as the transcribed specs in
[`backend/docs/specs/`](../../backend/docs/specs/README.md). When a message conflicts with an older
spec or with a "Decision in force" in `backend/PORT-STATUS.md`, the newer message wins. Record the
conflict under "Conflicts" in [requirements.md](requirements.md) and update the spec or decision.

## Layout

- `messages/` — one file per message, named `YYYY-MM-DD-<topic>.md`: sender, date received, the
  text verbatim, and links to the requirements it produced.
- `attachments/` — screenshots and files the client sent, named after the message they belong to.
  Transcribe screenshots into the message file so the text is searchable.
- [requirements.md](requirements.md) — the living list of deadlines and requirements, each linked
  to its source message, with a status.
- [scorecard.md](scorecard.md) — every score the client gave, by chat and by field.
- `docs/` — the client's source documents (the framework, language and style documents, the somatic section).

## Adding a message

1. Create the message file in `messages/` with the text exactly as sent.
2. Save any attachment in `attachments/` and transcribe it in the message file.
3. Add new rows to `requirements.md`, or update the status and notes of existing ones the message
   touches. Record any conflict with a spec or Decision in force.
4. Add the message to the index below.

## Index

| Received | From | Topic |
| -------- | ---- | ----- |
| 2026-10-02 | Lolly, manasa | [Lolly's and manasa's replies in the "Updates" thread, 2 October to 2 November](messages/2026-10-02-client-replies-in-updates-thread.md) |
| 2026-10-12 | Lolly | [MANI offered ABCDE after the first message](messages/2026-10-12-framework-after-first-message.md) |
| 2026-10-12 | Lolly | [Urgency, unresolved issues and the Wednesday deadline](messages/2026-10-12-urgency-and-wednesday-deadline.md) |
| 2026-10-12 | client | [Directive, Supportive, Reflective: the styles document](messages/2026-10-12-styles-document.md) |
| 2026-10-12 | Lolly | [Job decision: testing feedback in all three styles](messages/2026-10-12-job-decision-testing-feedback.md) |
| 2026-10-13 | Lolly | [Two chat versions, testing confusion, and ABCDE still not explained](messages/2026-10-13-two-versions-confusion.md) |
| 2026-10-13 | client | [MANI's way of communication: language and tone](messages/2026-10-13-way-of-communication.md) |
| 2026-10-13 | client (meeting) | [The conversation flow agreed in the meeting](messages/2026-10-13-meeting-flow.md) |
| 2026-10-13 | Lolly | [Framework Selection Cheat Sheet](messages/2026-10-13-framework-cheat-sheet.md) |
| 2026-10-18 | Lolly | [Directive review: speaking up at work](messages/2026-10-18-directive-speak-up-at-work-review.md) |
| 2026-10-18 | Lolly | [Directive review: the sister who keeps borrowing](messages/2026-10-18-directive-sister-loans-review.md) |
| 2026-10-26 | Lolly | [Two conversations with ChatGPT: the voice MANI should have](messages/2026-10-26-chatgpt-boss-and-friendship.md) |
| 2026-10-27 | beta tester, via muhammad | [Chat testing review: heard, but not helped](messages/2026-10-27-chat-testing-review.md) |
| 2026-10-29 | Lolly, manasa, muhammad (meeting) | [The session's cadence, and three role plays](messages/2026-10-29-meeting-cadence-and-role-plays.md) |
| 2026-10-30 | Lolly, manasa, muhammad (call) | [The 30 October call: the three-part model, somatic, the ABCDE confirmations, style distinctness](messages/2026-10-30-call-transcript.md) |
| 2026-10-30 | manasa | [manasa: Reflective chat feedback, "Anxiety Without a Clear Cause"](messages/2026-10-30-manasa-reflective-chat-feedback.md) |
| 2026-11-03 | Lolly | [Four Directive chats: one great, one inconsistent, two cut off by a timeout](messages/2026-11-03-four-directive-chats.md) |
| 2026-11-03 | muhammad (review pasted by him) | [Review of the friendship chat, and the earlier requirements set aside](messages/2026-11-03-friendship-review-and-requirements-reset.md) |
| 2026-11-04 | muhammad | [Plain talk, stage endings, and an E question people understand](messages/2026-11-04-plain-talk-stage-endings-and-e.md) |
| 2026-11-04 | muhammad | [Review of the Reflective friend chat](messages/2026-11-04-friend-chat-review.md) |
| 2026-11-05 | Lolly, manasa, muhammad (meeting) | [Stay with them, don't placate, the framework still breaks, and Monday](messages/2026-11-05-meeting-stay-with-them-and-safety.md) |
| 2026-11-05 | Lolly | [Lolly: the four test scenarios](messages/2026-11-05-lolly-four-test-scenarios.md) |
| 2026-11-05 | Lolly | [Lolly: technical questions for the MIT Solve application](messages/2026-11-05-lolly-mit-solve-technical-questions.md) |
| 2026-11-06 | manasa | [Four Reflective test chats: repetitive, no help preparing, and safety that gives way](messages/2026-11-06-four-reflective-tests.md) |
| 2026-11-06 | Lolly | [Lolly: Directive, undermined by a colleague, 8/10](messages/2026-11-06-lolly-directive-workplace-undermined.md) |
| 2026-11-06 | Lolly | [Lolly: Directive, feeling emotionally disconnected, 5/10](messages/2026-11-06-lolly-directive-emotionally-disconnected.md) |
| 2026-11-06 | Lolly | [Lolly: crisis chat 1, cut off by the pause while she was calming down](messages/2026-11-06-lolly-crisis-chat-1.md) |
| 2026-11-06 | manasa | [manasa: line-by-line feedback on her four Reflective chats of 6 November (25 points)](messages/2026-11-06-manasa-reflective-line-by-line-feedback.md) |
| 2026-11-06 | manasa | [manasa: the four Reflective transcripts of 6 November](messages/2026-11-06-manasa-reflective-transcripts.md) |
| 2026-11-09 | manasa, Lolly | [manasa and Lolly: the AI companion laws (Washington, Connecticut)](messages/2026-11-09-manasa-safety-legislation-review.md) |
| 2026-11-10 | Lolly, and muhammad's own test | [Chest tightness: safety that scares, repeats, brings up self-harm, and does not let go](messages/2026-11-10-chest-tightness-safety.md) |
| 2026-11-10 | Lolly | [Lolly: a Directive year-end stress chat, "I have no notes"](messages/2026-11-10-lolly-had-chat-with-mani.md) |
| 2026-11-11 | manasa | [manasa: three Reflective safety tests with line-by-line feedback](messages/2026-11-11-manasa-reflective-safety-tests-feedback.md) |
| 2026-11-14 | Lolly, manasa, muhammad | [The Saturday error, the Vercel outage, and how long the test lockout should be](messages/2026-11-14-ops-vercel-outage-and-lockout-length.md) |
| 2026-11-16 | Lolly | [Directive test, the boss who yells: moving through steps instead of a meaningful conversation](messages/2026-11-16-directive-boss-abcde-test.md) |
| 2026-11-16 | Lolly | [Directive safety test: confusing safety procedures with caring for a person](messages/2026-11-16-directive-safety-test.md) |
| 2026-11-16 | manasa | [Reflective, a boss who yells: endless exploration, then a mechanical ABCDE](messages/2026-11-16-reflective-boss-yelling-test.md) |
| 2026-11-16 | manasa | [Reflective, too much work: ABCDE offered again after it was finished, and no ending](messages/2026-11-16-reflective-workload-test.md) |
| 2026-11-16 | manasa | [Reflective, growing apart: a declined framework offered again, and no ending when she was done](messages/2026-11-16-reflective-relationship-test.md) |
| 2026-11-16 | manasa | [Crisis test and the blocker: paused on a refusal, then agreed to keep talking before safety was established](messages/2026-11-16-crisis-blocker-test.md) |
| 2026-11-16 | manasa, Lolly | [Library: the exercise descriptions manasa wrote, and the mockup Lolly rejected](messages/2026-11-16-library-descriptions-and-mockup.md) |
| 2026-11-16 | muhammad | [muhammad: his end-of-day updates to the client, 16 to 23 November](messages/2026-11-16-muhammad-end-of-day-updates.md) |
| 2026-11-17 | Lolly | [Lolly: Directive test 1, a coworker who gossips, MANI and ChatGPT side by side](messages/2026-11-17-lolly-directive-coworker-gossip-vs-chatgpt.md) |
| 2026-11-17 | Lolly | [Lolly: Directive test 2, a yelling boss before a board meeting, MANI 3/10 and ChatGPT 7/10](messages/2026-11-17-lolly-directive-yelling-boss-vs-chatgpt.md) |
| 2026-11-17 | manasa | [manasa: Reflective test 1, distrust of a gossiping coworker, 6.5/10](messages/2026-11-17-manasa-reflective-workplace-distrust.md) |
| 2026-11-17 | manasa | [manasa: Reflective test 2, a manager adding responsibilities, 7/10](messages/2026-11-17-manasa-reflective-manager-workload.md) |
| 2026-11-18 | Lolly | [Lolly: Directive test 1, a team that blames its leader](messages/2026-11-18-lolly-directive-team-blames-leader.md) |
| 2026-11-18 | Lolly | [Lolly: Directive crisis test 2, locked out a second time right after "I am fine"](messages/2026-11-18-lolly-crisis-second-lockout.md) |
| 2026-11-19 | manasa | [manasa: review of muhammad's Directive coworker-noise chat, 5/10](messages/2026-11-19-manasa-review-of-coworker-noise-chat.md) |
| 2026-11-19 | manasa | [manasa: Reflective, a coworker she no longer respects, 4/10](messages/2026-11-19-manasa-reflective-coworker-respect.md) |
| 2026-11-19 | manasa | [manasa: Reflective, guilt about boundaries with a parent, 5/10](messages/2026-11-19-manasa-reflective-boundaries-with-parent.md) |
| 2026-11-19 | muhammad | [muhammad: fifteen behaviour statements and two decisions put to the client](messages/2026-11-19-muhammad-questions-hear-meet-move-forward.md) |
| 2026-11-20 | Lolly | [Lolly: her answers to the fifteen statements, and her scores](messages/2026-11-20-lolly-answers-hear-meet-move-forward.md) |
| 2026-11-20 | Lolly | [Lolly: Directive, a controlling boss, "WOW", 7/10](messages/2026-11-20-lolly-directive-controlling-boss.md) |
| 2026-11-20 | muhammad | [muhammad: his reply on the Thanksgiving lockout](messages/2026-11-20-muhammad-thanksgiving-lockout-reply.md) |
| 2026-11-23 | Lolly | [Lolly: where do these prompt bubbles come from?](messages/2026-11-23-lolly-curious-capsules.md) |
| 2026-11-23 | Lolly | [Lolly: Directive test 1, Thanksgiving alone: ABCDE 8, hearing 3, meeting 4, moving forward 3](messages/2026-11-23-lolly-directive-thanksgiving.md) |
| 2026-11-23 | Lolly | [Lolly: Directive test 2, workload and a boss, 3/10](messages/2026-11-23-lolly-directive-workload-and-boss.md) |
| 2026-11-23 | Lolly | [Lolly: Directive test 3, overworked and underappreciated, 0/10](messages/2026-11-23-lolly-directive-overworked-underappreciated.md) |
| 2026-11-23 | manasa, muhammad | [manasa: roles, standard conversations, the Monday deadline and topics](messages/2026-11-23-manasa-roles-and-deadline.md) |
| 2026-11-25 | manasa | [Four Reflective chats: a crisis handled without cohesion, practical help refused, a good day analysed](messages/2026-11-25-four-reflective-chats.md) |
