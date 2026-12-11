# Automated run 7: a belief that comes back after Keep chatting, Reflective, a check of two changes

2026-12-09. Branch `fix/practical-requests-wait-for-practical-phase` at `e0aaf164`, local backend, no judge. Claude
played the person in the chat-tester through a visible Chrome and read each turn's trace before the next message.
One run of one scenario, stopped on purpose after the reply to an ask for the framework: an impression, not a
measurement.

Conversation: `ce509f66-1b54-450c-b522-2a5992e1d40c` (account `user3`). Traces are kept 14 days.

## Why this run

`e0aaf164` changed two things, neither seen in a chat:

- After Keep chatting, when the belief the offer named comes back in their own words, MANI takes it up in
  conversation (the work the framework's stages would do), also when it is their reason for doubting a step.
- An offer they ask for by name says yes in one sentence, names the belief and asks nothing.

## The brief

The same person and messages as run 6 (someone new to a city whose housewarming drew one guest out of six), so the
two can be compared. Moves made on purpose: Keep chatting on the offer; the belief coming back as the reason for
doubting an option; two more answers on the belief; then asking for the framework by name.

## Result

**Both changes held.** The first seven replies (understand, the offer, the reply after Keep chatting) ran as in
run 6 and were not scored one by one. This run's offer named the whole belief, where run 6's named half: "you came
to believe people don't want you around and worry you'll always be on the outside".

| Their message | MANI | Score | What worked, what failed |
|---|---|---|---|
| "maybe. but shell probably say shes busy. people always are when its me asking" | "You're worried that asking them could lead to another disappointment. They did come to your housewarming, though that doesn't tell you whether they'd be free another time. Has she said she was busy when you asked her to do something before, or is that what you expect might happen?" | 9.5 | The belief taken up before the step goes on; what happened kept real; asks what they have seen; no stage line, no mention of the framework. In run 6 this message got a line for if she is busy and nothing on the belief |
| "no ive never asked her anything. its just what i expect" | "Expecting another disappointment could make even one invitation feel like a risk. When you imagine asking her, what do you notice yourself wanting to do?" | 9 | Stage C's work in conversation; "disappointment" is MANI's word, used twice, and they have not named it |
| "not ask at all. same as the after work drinks, i said no twice. figured they were only asking to be polite" | "After people at uni didn't show up, it may be hard to trust an invitation. The drinks invitations were real, even if their reasons for asking aren't clear. What was it about the drinks invitations that made them seem like politeness to you?" | 9.5 | Stage D's work: the invitations kept as real, their reading of the others questioned, the other view as a "may" |
| "nothing really. i just assumed. can we try that abcde thing after all" | "Yes, we can use the framework to explore your assumption that the after work drinks invitations were only out of politeness." with Try it, Tell me more and Keep chatting | 9 | One sentence, a yes, no question. It names the latest assumption, narrower than the belief the first offer named |

## What the log confirms

- Both new lines (`facts.BELIEF_AFTER_KEEP_CHATTING` and the reworded `facts.ON_ASK`) were in what MANI was given
  from the first turn after Keep chatting, and on no turn before it.
- The conversation still moved to the practical phase after Keep chatting, as the client's point 2 asks (R221).
- MANI's notes on the first of the four replies read "Take up their expectation before returning to a practical
  step."

## Findings

1. **"Disappointment" stated twice** for a person who has not named it. The first offer of it, in reply 2, was put
   as "may have felt disappointing"; after that it is used as theirs.
2. **The offer they asked for named a narrower belief** than the one the conversation had been about.

## What this run does not show

- Directive and Supportive with these lines.
- The older case, an ask for help that stops the framework: it lost the sentence "Never while they are choosing or
  working through a practical step" in the same commit and was not exercised here.
- What the framework does when started from that narrower assumption: the run stopped before Try it.

## Running it

11 chat calls answered; three more timed out and were asked again by the backend, more than in the day's earlier
runs. One reply-check call. $0.23. No other account chatted on the backend during the run.
