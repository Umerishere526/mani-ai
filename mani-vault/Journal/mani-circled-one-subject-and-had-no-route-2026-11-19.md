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
> Superseded 2026-11-23 — see [[the-model-copies-the-examples-2026-11-23]] (the route's fields; its lessons on circling stand)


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

All on the final prompt, back to back with `4d10562`, judged by Sonnet 5.5 at medium.

- Gate: rule cases 159 to 174 of 210, Supportive and Reflective quality 3.08 to 3.05, failed calls 5 to 1.
- Driven chats judged blind (the judge sees only what was said), 12 new against 11 baseline (one baseline judge call
  timed out): circling 6 to 8, re-routes 8 to 12, goal 10 to 12, relating 5 to 3, suggestions only when needed 10 to
  9, pace 10 to 12. All 635 chat calls in the earlier runs reasoned.
- The circling left is mostly in the set and around the offer: a stage asks again what the chat already covered ("we
  already covered it"), the lead-in comes back after Talk more first, and Mani refuses example wording again and again.
- Known gaps muhammad accepted: relating, Directive's in-set echo (`rule-directive-no-echo-in-set`) and readings
  stated as fact (`rule-directive-open-question`).

## Lessons

- **A judge that sees the route grades intent, not behaviour.** Sighted, the same kind of run read circling 6 to 10
  and relating 2 to 7; blind, 6 to 8 and 5 to 3. The final review caught it. Compare runs only with the same view.

- **The single-reply judge can be wrong about a whole flow.** The conversation judge first counted Show me how's five
  steps as "a list" of advice. Read the reasons before believing a count.
- **A wording meant for one style leaks into the others** when it sits in a sentence they all read.
- **Rate limits in driven chats are an artifact:** the model-played person answers faster than anyone types, so one
  or two Directive chats per run end at 10 replies a minute.

## Later the same day

A therapist's reading of two live chats found five problems the eval had not: see
[[a-therapist-reading-found-what-the-eval-missed-2026-11-19]].

## Open

- Relating: the next lever is a route field that records whether Mani has related yet, not more wording.
- The client's answers to muhammad's email (the checklist, the buttons, the offer's timing).
