---
type: journal
date: 2026-12-09
tags: [journal, testing, chat-tester, playwright]
summary: "How Claude runs a whole test conversation alone: the chat-tester driven in a visible Chrome over Playwright, each reply scored from its trace before the next message."
failed:
  - "Tried letting Mani offer once to pick a stopped framework up when the belief returned ('you may offer'); failed in the next run because a line beside it told Mani to ask a question, and it never offered in three chances. muhammad chose the conversational handling it did instead."
  - "Tried waiting for the page text to stop changing as the sign a reply was finished; failed because the empty Mani bubble appears first and holds still while the model thinks. Wait until the last chat message is Mani's and has text."
  - "Tried blaming Mani's notes for the feeling they never named ('hurt', 'disappointed'); wrong because in run 2 the notes never held the word and the script still said 'I felt hurt'. It enters in the reply that writes the words to say, in all three runs."
  - "Tried recommending that after Keep chatting MANI wait for an ask before practical options (run 6); withdrawn before it was built because Lolly's email of 2026-12-02 (R221) and the decision of 2026-12-08 both say the conversation moves to practical possibilities."
  - "Tried the stMain test id for the chat area; the page has none. Messages are stChatMessage inside stMainBlockContainer, and the composer is stChatInputTextArea, sent with Enter."
---
2026-12-09

# An automated chat run in a visible Chrome

muhammad's idea: the same hand test as before (see [[practical-requests-wait-for-the-practical-phase-2026-12-08]]),
without him copying replies between windows. It stays inside the no-evals decision: a real conversation in the
chat-tester, reviewed by Claude.

- Playwright goes in a scratch environment outside the repo. Chrome is started with its own profile folder and
  `--remote-debugging-port=9333`, visible, on `localhost:8501`; scripts attach with `connect_over_cdp`, so the window
  stays open between steps and muhammad can watch.
- muhammad signs in himself in that window. Claude never handles the password.
- The brief for the person is written and shown before the first message, and held to. Claude knows the rules, so
  without a brief its messages drift toward what Mani handles well.
- After every reply: read the newest row of `admin.turn_traces` with its reply, score, then send the next message.
- The review is saved under `docs/reviews/`, because traces last 14 days.

First run (Supportive, the friend's dinner): 20 turns, $0.43, about 9 of 10. One turn lost both attempts to a
connection error and was sent again. A judge timeout leaves no row in `admin.llm_calls` and no reason in the trace.
The driver scripts were in the session scratchpad and are not in the repo.

## What the two runs changed

Run 1 showed a consequence of the 2026-12-08 decision: a framework ended by an ask for help counted as done, so
when the belief came back Mani could not return to it. The first answer was an offer to pick the framework up at the
stage where it stopped, made once. Run 2 tested it: the belief came back three times, Mani was told each time that
it "may offer", and it never did. A line beside it told it to ask a question, and an instruction beats a
permission. What it did instead was stage D's work in ordinary conversation, at about 9 of 10.

muhammad chose that as the behaviour: no offer, no buttons, no stage line; Mani takes the returning belief up in
conversation and does the work the remaining stages would do, as far as their answers lead. The offer was removed
the same day it was built. Code keeps only where the framework stopped (`stopped_at`), which the line Mani is given
needs. The moves are spelled out in that line because the stage descriptions are not sent outside the framework.

Run 3 saw it live: the belief came back after the plan was settled and Mani took it up over three replies in D's
manner, following their answers, with no offer and no stage line (about 9.2 of 10). New from that run: a feeling
Mani offers ("hurt") gets written into its notes as theirs, and from then on the rule against stating an unnamed
feeling cannot catch it.

**Corrected the same day, from the three runs' traces.** The notes are not the cause. In all three runs the feeling
first appears as theirs in the reply that writes the words to say ("I said it was fine, but I was hurt"), because a
script of that shape needs a feeling word and they gave only "low". Run 2's notes never held "hurt" and its script
still said it; in run 3 the notes only recorded what that reply had just written. The rule against inventing a
feeling read as being about what Mani says of them, not about words written in their voice. One sentence was added
to the core prompt's line on words to say: they hold only what the person told Mani, and a feeling in them is one
they named, in their word. Run 4 (the same scenario, stopped at that reply) came back with no feeling word in either
script and "low" alone in the notes throughout: one run, so it shows the sentence can work, not that it holds.

To attach to the test Chrome when it has no window open, open a tab first (`curl -X PUT
"http://localhost:9333/json/new?http://localhost:8501"`); `connect_over_cdp` fails without one. A reseed reaches a
backend under `fastapi dev` after `touch backend/main.py`.

## A belief they state, said back (same day)

Run 3's second finding looked like a missed rule and was two rules disagreeing. "yeah id add that. huh. maybe its
more about her job than about me" accepts a step and states a belief. The reply that gathers a plan was told to say
what they now have in one sentence, and the returning-belief line told Mani to stand down while they are choosing a
step, so the belief went unsaid until the conclusion. The rule had been put where the first miss happened (stage E,
2026-12-08) and then in the returning-belief line, and a person can state a belief anywhere. muhammad chose one home
in the core prompt, with the copies removed and a clause on the two gather lines; a reply field was set aside until a
chat shows the core rule skipped. When a fix is tied to the place a fault showed up, ask where else the same event
can happen before writing it. Not yet seen in a live chat.

## After Keep chatting, and a recommendation made without reading the client (same day)

Run 6 (Reflective) moved to practical options two messages after Keep chatting. Claude scored that as options
arriving unasked and recommended that MANI wait for an ask, as it does when the framework would not fit. muhammad
agreed. Before building it Claude read the record: Lolly's email of 2026-12-02, point 2 (R221), asks that after Keep
chatting MANI "work toward practical options and next steps", and the decision of 2026-12-08 says the same. The
finding was withdrawn and the contradiction taken back to muhammad.

His answer was a different rule: the conversation still moves to practical possibilities, and when the belief the
offer named comes back in their own words MANI takes it up in conversation, as it already does after an ask for help
stopped the framework. In run 6 that moment was "coffee maybe. but shell probably say shes busy. people always are
when its me asking", which got a line for if she is busy and nothing on the belief. Both cases now say that a belief
which returns as the reason for doubting a step is taken up before the step goes on.

Also from run 6: an offer they ask for by name is made from whatever phase they are in, and the rule that an offer
asks nothing was only in the understand phase's text, so the reply asked a question over the offer's buttons. The
line that is sent on that turn now carries the rule.

Lesson: before calling a behaviour a fault or recommending a change to it, look it up in
`docs/client/requirements.md` and "Decisions in force". A trace explains how something happened, not whether it was
asked for.
