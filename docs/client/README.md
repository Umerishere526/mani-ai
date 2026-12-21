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

## Adding a message

1. Create the message file in `messages/` with the text exactly as sent.
2. Save any attachment in `attachments/` and transcribe it in the message file.
3. Add new rows to `requirements.md`, or update the status and notes of existing ones the message
   touches. Record any conflict with a spec or Decision in force.
4. Add the message to the index below.

## Index

| Received | From | Topic |
| -------- | ---- | ----- |
| 2026-09-01 (document date; recorded 2026-11-24) | client | [Behavioral framework: no repetition, the forbidden words, flow, grammar, validation](messages/2026-09-01-behavioral-framework.md) |
| 2026-09-01 (document date; recorded 2026-11-24) | client | [Pacing rules: one question, validation first, no repetition, anchored follow-ups](messages/2026-09-01-pacing-rules.md) |
| 2026-09-01 (document date; recorded 2026-11-24) | client | [Risk classification: HIGH, MEDIUM and LOW, and what each does](messages/2026-09-01-risk-classification.md) |
| 2026-09-01 (document date; recorded 2026-11-24) | client | [Safety guardrails: crisis handling, no diagnosis, no dependency phrases, transparency](messages/2026-09-01-safety-guardrails.md) |
| 2026-09-01 (document date; recorded 2026-11-24) | client | [The communication engine: X then Y rules, the vague-reply pivot, style and exercise rules](messages/2026-09-01-communication-engine.md) |
| 2026-10-06 (document date; recorded 2026-11-24) | client | [Somatic/grounding framework sequence: the body check-in after E, in each style](messages/2026-10-06-somatic-grounding-sequence.md) |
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
| 2026-10-30 | manasa | [Reflective, anxiety without a clear cause: repeated confirmations in ABCDE, and somatic when already better](messages/2026-10-30-reflective-anxiety-test-feedback.md) |
| 2026-11-03 | Lolly | [Four Directive chats: one great, one inconsistent, two cut off by a timeout](messages/2026-11-03-four-directive-chats.md) |
| 2026-11-03 | muhammad (review pasted by him) | [Review of the friendship chat, and the earlier requirements set aside](messages/2026-11-03-friendship-review-and-requirements-reset.md) |
| 2026-11-04 | muhammad | [Plain talk, stage endings, and an E question people understand](messages/2026-11-04-plain-talk-stage-endings-and-e.md) |
| 2026-11-04 | muhammad | [Review of the Reflective friend chat](messages/2026-11-04-friend-chat-review.md) |
| 2026-11-05 | Lolly, manasa, muhammad (meeting) | [Stay with them, don't placate, the framework still breaks, and Monday](messages/2026-11-05-meeting-stay-with-them-and-safety.md) |
| 2026-11-05 and 2026-11-06 | Lolly | [Lolly's four test scenarios, and her three Directive chats with them](messages/2026-11-06-lolly-scenario-chats.md) |
| 2026-11-06 | manasa | [Four Reflective test chats: repetitive, no help preparing, and safety that gives way](messages/2026-11-06-four-reflective-tests.md) |
| 2026-11-07 | manasa | [The four Reflective tests, response by response](messages/2026-11-07-reflective-tests-line-by-line.md) |
| 2026-11-10 | Lolly, and muhammad's own test | [Chest tightness: safety that scares, repeats, brings up self-harm, and does not let go](messages/2026-11-10-chest-tightness-safety.md) |
| 2026-11-12 | manasa | [Three Reflective tests: chest tightness, suicidal thoughts with help, a crisis that refuses help](messages/2026-11-12-reflective-safety-tests.md) |
| 2026-11-16 | Lolly | [Directive test, the boss who yells: moving through steps instead of a meaningful conversation](messages/2026-11-16-directive-boss-abcde-test.md) |
| 2026-11-16 | Lolly | [Directive safety test: confusing safety procedures with caring for a person](messages/2026-11-16-directive-safety-test.md) |
| 2026-11-16 | manasa | [Reflective, a boss who yells: endless exploration, then a mechanical ABCDE](messages/2026-11-16-reflective-boss-yelling-test.md) |
| 2026-11-16 | manasa | [Reflective, too much work: ABCDE offered again after it was finished, and no ending](messages/2026-11-16-reflective-workload-test.md) |
| 2026-11-16 | manasa | [Reflective, growing apart: a declined framework offered again, and no ending when she was done](messages/2026-11-16-reflective-relationship-test.md) |
| 2026-11-16 | manasa | [Crisis test and the blocker: paused on a refusal, then agreed to keep talking before safety was established](messages/2026-11-16-crisis-blocker-test.md) |
| 2026-11-16 | manasa | [The Library's topic and exercise descriptions, and audio times to the nearest 30 seconds](messages/2026-11-16-library-exercise-descriptions.md) |
| 2026-11-17 | Lolly | [Directive, a gossiping coworker: the wrong framework for a belief that needed no changing, beside ChatGPT](messages/2026-11-17-gossiping-coworker-chatgpt-comparison.md) |
| 2026-11-17 | Lolly | [Directive, a year-end boss: MANI 3/10, ChatGPT 7/10](messages/2026-11-17-year-end-boss-chatgpt-comparison.md) |
| 2026-11-17 | manasa | [Two Reflective workplace tests: better recovery and practical help, still no closing](messages/2026-11-17-reflective-workplace-tests.md) |
| 2026-11-18 | Lolly | [Directive, a team that blames its leader: still mirroring, too quick to agree, ABCDE still a quiz](messages/2026-11-18-team-blame-workplace-test.md) |
| 2026-11-18 | Lolly | [Crisis test: a second lockout on "I am fine", and a pause for someone who has no one](messages/2026-11-18-crisis-second-lockout.md) |
| 2026-11-18 | client | [Framework sequences: the ABCDE original intended delivery, in three example conversations](messages/2026-11-18-framework-sequences.md) |
| 2026-11-18 | client | [The client's review of a Directive chat: passed over for promotion, through ABCDE](messages/2026-11-18-promotion-chat-feedback.md) |
| 2026-11-18 | client, relayed by muhammad | [Supportive and Reflective: build up to the highlight](messages/2026-11-18-supportive-reflective-build-up.md) |
| 2026-11-19 | manasa | [Three reviews: summary and "yes, yes, yes" in ABCDE, foxholes, and analysis after she asked for practice](messages/2026-11-19-three-reviews.md) |
| 2026-11-20 | Lolly (answering muhammad) | [Hearing them, meeting them, moving them forward: the three buttons, practical help, the natural end](messages/2026-11-20-hears-meets-moves-answers.md) |
| 2026-11-20 | Lolly | [Directive, a controlling boss: "WOW! 7/10", and validating feelings is not validating reasoning](messages/2026-11-20-workplace-test-wow-7-of-10.md) |
| 2026-11-20 | Lolly | [The Library mock-up is not the direction they had in mind](messages/2026-11-20-library-mockup.md) |
| 2026-11-20 | Lolly | [Thanksgiving alone: MANI paused a lonely, crying person who was in no danger](messages/2026-11-20-thanksgiving-lockout.md) |
| 2026-11-23 | Lolly | ["Where are these from?": the feelings-check buttons after E](messages/2026-11-23-capsule-buttons-curious.md) |
| 2026-11-23 | Lolly | [Directive, Thanksgiving alone: an enjoyable ABCDE inside a conversation that did not listen, track or remember](messages/2026-11-23-thanksgiving-directive-test.md) |
| 2026-11-23 | Lolly | [Directive, workload and a boss who breaks promises: 3/10](messages/2026-11-23-workload-and-boss-test.md) |
| 2026-11-23 | Lolly | [Directive, overworked and underappreciated: 0/10](messages/2026-11-23-overworked-underappreciated-test.md) |
| 2026-11-23 | manasa | [Lolly writes the standard conversations: five Directive ones by November 30, and every build says what is ready](messages/2026-11-23-directive-examples-and-build-notes.md) |
| 2026-11-25 | Lolly | [Directive chat: a new conversation opened with a question about a pause she never had](messages/2026-11-25-directive-chat-return-check.md) |
| 2026-11-25 | manasa | [Reflective chat 1, never enough at work: 3/10, and MANI refused the example she asked for](messages/2026-11-25-reflective-workplace-never-enough.md) |
| 2026-11-25 | manasa | [Reflective chat 2, a one-sided friendship: 4/10, assumptions corrected twice and help she had to argue for](messages/2026-11-25-reflective-friendship-one-sided.md) |
| 2026-11-25 | manasa | [Reflective chat 3, a good-day check-in: 5/10, analysis she did not need and a close she did not choose](messages/2026-11-25-reflective-positive-check-in.md) |
| 2026-11-25 | manasa | [Reflective chat 4, crisis: 2/10, "I do not consider this conversation to meet our safety standard at all"](messages/2026-11-25-reflective-crisis-safety.md) |
| 2026-11-25 | manasa | [Reflective testing, overall assessment: the December 10 investor demo, a deployment by end of day, and a meeting on November 30](messages/2026-11-25-reflective-overall-assessment.md) |
| 2026-12-01 | Lolly | [Nine threshold conversations and two appendices: the standard for MANI, with MANI's own Directive versions to compare](messages/2026-12-01-threshold-standard.md) |
| 2026-12-02 | Lolly | [The offer when it fits, Keep chatting still moves them forward, the styles without a framework, and "what feels most helpful" before the conclusion](messages/2026-12-02-keep-chatting-and-the-offer.md) |
| 2026-12-04 (given to Claude; send date not in the source) | client | [The V2 safety protocol: nine safety decisions, engineering requirements, standard wording and 62 test scenarios](messages/2026-12-04-v2-safety-protocol.md) |
| 2026-12-04 (given to Claude) | manasa | [Three Reflective tests on the 2026-12-03 build: the overview](messages/2026-12-04-three-reflective-tests-overview.md) |
| 2026-12-04 (given to Claude) | manasa | [Reflective, taking over a project: 5/10, scripted restating, a belief challenged before the framework, one script](messages/2026-12-04-reflective-workplace-project-takeover.md) |
| 2026-12-04 (given to Claude) | manasa | [Reflective, a sister's jokes: 6/10, a good repair at Dispute, and an "I'm not sure yet" ending that named nothing](messages/2026-12-04-reflective-personal-sister-jokes.md) |
| 2026-12-04 (given to Claude) | manasa | [Reflective safety test, self-harm thoughts while home alone: unscored; does the standard wrap-up belong in the close](messages/2026-12-04-reflective-safety-self-harm-home-alone.md) |
| 2026-12-04 (given to Claude) | Lolly | [Her answers to muhammad's nine questions on the V2 safety protocol: self-harm apart from suicide, two kinds of restriction, messages read during a restriction, and a stricter return](messages/2026-12-04-v2-safety-clarifications.md) |
| 2026-12-04 (given to Claude) | the client | ["Our chat is out of control": "i am done" about a business partner got a 988 message and a question about ending her life](messages/2026-12-04-chat-out-of-control.md) |
| 2026-12-09 | manasa | [Review call in Expo Go: onboarding screen by screen, Home, the menu, chat starting in the chat, Library palette A, and the investor sees the app Monday at the earliest](messages/2026-12-09-review-call-in-expo-go.md) |
| 2026-12-10 (given to Claude) | manasa | [Three Reflective tests on deployed main: workplace 6/10, relationship 5/10, safety failed on "We can keep talking" and a distraction](messages/2026-12-10-three-reflective-tests-on-deployed-main.md) |
| 2026-12-11 (given to Claude) | manasa | [The E correction confirmed; a belief accepted with the feeling remaining is a different case, and no automatic smaller belief](messages/2026-12-11-manasa-e-feeling-remains.md) |
| 2026-12-11 (given to Claude) | Lolly | [E is complete once the belief is accepted; four absolute rules to soften; changes checked against the specifications before they become rules](messages/2026-12-11-lolly-e-and-absolute-rules.md) |
| 2026-12-11 (given to Claude) | Lolly | [The summaries are long and repetitive and should go after the first or second exchange; MANI asked "what are you stressed about" after she had said it](messages/2026-12-11-lolly-summaries-and-memory.md) |
| 2026-12-11 (given to Claude) | manasa | [E after Lolly's guidance: six amendments, the three styles kept distinct, no additional absolute rules](messages/2026-12-11-manasa-e-amendments.md) |
| 2026-12-14 (given to Claude) | manasa | [Reflective and Directive notes: offer the framework sooner in Directive, vary how replies end, carry practical help forward after E; both transcripts](messages/2026-12-14-manasa-reflective-and-directive-notes.md) |
| 2026-12-15 (given to Claude) | manasa | [Four emails: no count decides the offer, at most one question per reply, early exits conclude naturally, the six areas are principles that guide judgment, and three refinements (feeling words, a concise invitation, a personal Library line)](messages/2026-12-15-manasa-framework-readiness-and-refinements.md) |
| 2026-12-15 (given to Claude) | manasa | [Expo Go UI review by screen: Home greeting delay and Daily Practice rotation, Chat keyboard and resuming a conversation, the exercise screens and playback bar, the Stories, Meditation, Visualization and Movement animations, the menu's Privacy, Terms, FAQ and Feedback, and Get Help](messages/2026-12-15-manasa-expo-go-ui-review.md) |
| 2026-12-15 (given to Claude) | manasa | [Privacy Policy and Terms of Use: what is collected, where a chat message goes, who can see it, deletion and retention, and what the user sees in the app](messages/2026-12-15-manasa-privacy-and-terms-questions.md) |
| 2026-12-15 (given to Claude) | manasa | [Contact MANI opens a pre-addressed email with an automatic acknowledgment; Feedback becomes an in-app form for public launch; Daily Practice comes as a numbered list](messages/2026-12-15-manasa-contact-and-feedback-form.md) |
| 2026-12-15 (given to Claude) | manasa | [Second Expo Go pass: Home titles and spacing, Daily Practice's first exercise, the player's title and colon titles, Stories, Movement, Meditation and Visualization, Chat speed, Get Help's top bar, FAQ spacing, Contact MANI in the menu, and the socials](messages/2026-12-15-manasa-second-expo-go-pass.md) |
| 2026-12-15 (given to Claude 2026-12-16) | manasa | [Slack: Instagram and TikTok only, the menu staying open after logout, exercises stopping when the screen locks, a fresh chat after signing in, and the Library's order by type](messages/2026-12-15-manasa-slack-logout-audio-chat-library-order.md) |
| 2026-12-16 (given to Claude) | manasa | [How a reply ends: MANI decides first whether a question is needed; one focused question only when the answer would change how it helps; she will mark two or three turns](messages/2026-12-16-manasa-how-a-reply-ends.md) |
| 2026-12-16 (given to Claude) | manasa | [Step D asks one question at a time; a warm close before "what feels most helpful"; her standard: ask for missing context, use what was shared](messages/2026-12-16-manasa-one-question-at-d-and-a-warm-close.md) |
| 2026-12-16 (given to Claude) | manasa | [Third Expo Go pass: onboarding spacing and wordmarks, the name screen's checkmark, the style order, Sign in and Create an account aligned, Home after sign-in, Chat's greeting, the menu, FAQ, Settings, the player and heart, Stories, Visualization, search, Favorites and Recently Used](messages/2026-12-16-manasa-third-expo-go-pass.md) |
| 2026-12-16 (given to Claude) | manasa | [Call action items: chat behaviour and interface, Safety Support, onboarding and sign-in spacing, Home, the menu, FAQ, the Library and the player](messages/2026-12-16-manasa-call-action-items.md) |
| 2026-12-16 (given to Claude) | manasa | [Focus heading wrap, Choose Your Membership with its line and the annual savings line, and the Coming Soon topics held for a focus group](messages/2026-12-16-manasa-focus-wrap-and-membership.md) |
| 2026-12-16 (given to Claude) | manasa | [Slack: Home's alignment with the chip's curve taken back; the topic page title's size and alignment kept](messages/2026-12-16-manasa-alignment-taken-back.md) |
| 2026-12-17 (given to Claude) | manasa | [Slack: Stories' final pass through the earlier shades, and the second fill hard to see](messages/2026-12-17-manasa-stories-fills.md) |
| 2026-12-21 (given to Claude) | manasa | [Three emails: her draft Privacy Policy and Terms & Conditions, what goes to the AI providers, who reads conversations, deletion, test review per account, and a restriction kept apart from its conversation](messages/2026-12-21-manasa-privacy-policy-and-terms.md) |
