---
summary: The practical phase could only be left by an agreed plan, so options refused for one shared reason looped; "not helped" now steps back from practical once
---

2026-12-02

A Reflective chat about two friends (GPT-6.1 Terra, the first chat on that model) spent eighteen turns in the
practical phase and offered nine options. None was agreed, so it never reached "what feels most helpful", the feelings
buttons or the conclusion. The person refused each option for the same reason, said twice: if the friends reach out
only because they were asked, it does not count. ABCDE had worked on "I'm not important to them" and never met that
belief.

What I first told muhammad was wrong: I said the fix was to offer two or three approaches at once. `phases.md` already
said that. The gap was in code. `phase.after_turn` left practical only on `plan_agreed`, and `not_helped` moved the
phase from every other place (a running set, feelings, takeaway, effectiveness, understand after a set) but not from
practical.

The change: `not_helped` in practical steps back as it does elsewhere (to understand the first time, staying in
practical the second, so it never loops), and the practical section tells the model when to set it: an option turned
down is adjusted once, and when the next meets the same objection no other is offered. Her appendix asks for this:
"recognize it, adjust its approach, and determine what remains unresolved".

Not checked against a model yet; it needs a live chat in the chat-tester.

Same class, fixed the same day: a person already settled in the practical phase was never concluded (the rerun of
2026-12-02, Personal, all styles), because `ready_to_conclude` moved nothing there. It now moves on as an agreed plan
does, to "what feels most helpful" and then how they feel, so neither is skipped. One thing to watch live: someone who
types "I feel better" in practical is still asked how they feel after the takeaway question, which her appendix calls
a repeated assessment. See [[six-phases-from-her-benchmarks-2026-12-02]].

Later the same day, a bug in this change: the signals say "what their words show so far", so `not_helped` stays true
once said. In a relationship chat it was set when ABCDE was dropped at D and stayed true for eleven turns. My new
practical exit read it before `plan_agreed`, so three plain "yes" answers to an agreed step never reached her
question, the feelings buttons or the conclusion. The same would have happened in takeaway and effectiveness, which
read it the same way before today. Now `not_helped` steps the conversation back once and moves nothing after that
(`phase.after_turn`). Open, same class: `ready_for_steps` is cumulative too, so after a step back the conversation
returns to practical on the next reply instead of staying to find what is unresolved. A signal read as an event needs
either a description that says "in their latest message" or code that acts only when it turns true.

Closed the same evening: the first reply after a step back now stays in understand whatever the signals say
(`rec.UNRESOLVED_HEARD`, `facts.STAY_WITH_ANSWER`), since `ready_for_steps` had been true since the offer and sent
the family chat back to steps one reply after it asked what was unresolved. It is a hold of one reply, not a cure for
cumulative signals: from the second reply on, a `ready_for_steps` that is still true moves on. Also: in practical,
their own conclusion after at least one step, with no new worry, counts as the plan agreed, so the family chat's last
message would have reached her question instead of a reply that asked nothing. Neither seen live yet.
