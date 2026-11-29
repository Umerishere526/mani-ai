---
type: journal
date: 2026-11-24
apps: [backend]
tags: [journal, styles, safety, offers, questions]
summary: "Each style got its own code rules (offer floor 3/4/4, Directive's four question jobs, question run 3/2/2, length measured not cut) and safety went back to one shared module that all three styles call."
failed:
  - "Tried giving Reflective an ordered job list starting with belief; failed because mani.md says never steer questions toward a belief and question jobs are information, never an order"
  - "Tried writing Directive as 'proposes the next move'; failed because it read as giving solutions, which mani.md forbids in the chat (R94 and R105 overruled, R82 open with Lolly)"
---
> Superseded 2026-11-25 (Directive's four question jobs) — see [[directive-considers-feelings-without-showing-them-2026-11-25]]

2026-11-24

The style split earlier the same day ([[styles-separated-into-their-own-files-2026-11-24]]) gave each style its own
code folder, but a diff showed the copies identical apart from imports: the styles differed only by prompt, opener and
closing length. muhammad asked for each style to lead the conversation its own way.

What was settled with him:

- Lolly's spec keeps one cadence ("Same cadence. Different conversational behaviour."), so the styles differ in pace and
  in who moves the conversation, never in the order of the steps.
- Safety is one module again (`mani/chat/safety/`: `worry.py`, `pause.py`, `turn.py`, `writes.py`, `facts.py`). A safety
  fix in one copy and missed in another would leave a style less safe. `test_danger_is_met_the_same_way_in_every_style`
  holds it; `test_styles.py` refuses a style folder with its own `worry`, `pause` or `writes`.
- The per-style code copies stay and diverge (his choice over one shared turn with a rules file per style).
- Directive's length is measured (trace `sentences`, eval `max_sentences: 3`), never cut: cutting sentences can drop the
  point.

The rules, each in its own style's files: offer floor 3 (Directive) and 4 (Supportive, Reflective), said in the facts
before the call; Directive's question jobs are situation, belief, wants, step, so a feeling question is recorded as
`unsaid`; the "give something, ask nothing" run is 3 for Directive and 2 for the others.

Supportive and Reflective differ from Directive in code but not from each other: what tells them apart is behaviour,
which is the prompt's job and the next step. Their files are still word for word the same in "How you build" and
"Finding the core".

The safety move was checked to change nothing the model reads: every style's facts and system prompt, across eleven
safety, pause and framework variants, were diffed before and after (identical).

Not measured: no evaluation run, by [[muhammad-tests-live-himself]]; the command was handed over.
