---
type: journal
date: 2026-11-19
tags: [journal, prompt, route, eval, conversation-test]
summary: "Mani asked about one feeling again and again because the prompt was mostly brakes with no destination; a route written before each reply fixed circling, relating stayed short of its bar."
failed:
  - "Tried a rule that Mani's C question refers to 'that thought'; failed because DeepSeek still said the belief back (1 of 5)"
  - "Tried telling Mani that inside a set the step is the stage; failed because the in-set echo stayed (2 of 5)"
  - "Tried relating as one angle among ten; failed because Mani related in 2 of 12 driven chats"
  - "Tried relating in the worked example of a later reply; failed because it made no difference (6 of 12 against 7)"
  - "Tried '(in Directive, one idea)' inside the sentence every style reads; failed because Reflective asked-for help went thin (9 of 15 against 9 of 10)"
---

# Mani circled one subject and had no route (2026-11-19)

The client asked that Mani "hear the user, meet them where they are, and move them forward". muhammad's picture: a
self-driving car. The passenger sets the destination, the car drives, takes the road they choose, re-routes on its own
when blocked and never circles. "Meet them" and "move them" never contradict each other.

## What was wrong

- A Reflective replay (`replay-mom-1`) asked six questions before the offer, all aimed at her guilt from inside her,
  each in new words. Her own answers repeated "replaying", "guilty", "awful". She was stuck and Mani kept asking about
  the stuck feeling. Her goal, in her first message, was never named.
- The prompt was about 60 conditions, most of them brakes (wait for the build-up, don't hurry, no unasked
  suggestions, a summary reply before the offer). Every push needed the person to act first. "Never ask the same thing
  in new words" judged sentences, not subjects. The same shape as
  [[enough-is-a-field-and-the-push-came-back-2026-11-16]]: holds with no push.
- This area had been fixed four times in four days by adding rules. muhammad chose to change the approach (design C).

## What was built

- `TurnReply.route`, written before `text`: their goal in their words, moving or stuck with a reason, the angles
  tried and whether each opened anything, the next step. Code stores it (`threads.understanding`), hands it back in the
  facts and never acts on it, so it is not a stored state code applies.
- The middle of `mani.md` rebuilt: "Your route", "How you listen", "Support or practical help", "Angles". A stuck
  feeling re-routes to another subject (a person, the situation, what they want, what others go through), not to the
  feeling's history.
- Every style suggests when practical help is needed; support first after something painful.
- Show me how walks through A to E with their situation; Give me a tool starts the set.
- `evals/chat_suite.py`: model-played people in every style, each whole chat judged by Sonnet 5.5 on six checks.

## Numbers

- Gate (Sonnet 5.5 medium, baseline `4d10562` back to back): Supportive and Reflective quality 3.13 to 3.11, rule
  cases 158 to 176 of 210, failed calls 8 to 0.
- Driven chats, 12 per run (stuck and practical people, every style, twice): circling 6 to 10, re-routes 10 to 11,
  goal 12 to 12, relating 5 to 7, suggestions only when needed 8 to 11, pace 12 to 12. All 635 chat calls reasoned.
- Known gaps muhammad accepted: relating (bar 10 of 12), Directive's in-set echo (`rule-directive-no-echo-in-set`,
  3 of 15 against 7 of 10) and readings stated as fact (`rule-directive-open-question`, 7 of 15 against 11 of 15).

## Lessons

- **The single-reply judge can be wrong about a whole flow.** The conversation judge first counted Show me how's five
  steps as "a list" of advice. Read the reasons before believing a count.
- **A wording meant for one style leaks into the others** when it sits in a sentence they all read.
- **Rate limits in driven chats are an artifact:** the model-played person answers faster than anyone types, so one
  or two Directive chats per run end at 10 replies a minute.

## Open

- Relating: the next lever is a route field that records whether Mani has related yet, not more wording.
- The client's answers to muhammad's email (the checklist, the buttons, the offer's timing).
