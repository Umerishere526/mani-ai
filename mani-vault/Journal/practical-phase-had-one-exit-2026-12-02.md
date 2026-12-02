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
