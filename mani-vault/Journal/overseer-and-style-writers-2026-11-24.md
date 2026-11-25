---
type: journal
date: 2026-11-24
tags: [journal, architecture, overseer, writer, safety, review]
summary: "One overseer reads every draft and judges safety, progress, insight, style and the proposed move; the writer only writes; code keeps the lists and owns the guarantees."
failed:
  - "Tried the overseer briefing the writer before the draft; not built, because it is the planner-then-writer split that lost blind on 2026-11-22 (the writer did only what the brief pointed at)"
---

2026-11-24

# An overseer and the writers

Design: `docs/superpowers/specs/2026-11-24-overseer-and-style-writers-design.md`. Built on branch
`feat/overseer-and-style-writers`. Later changes to it: [[reading-and-reflection-2026-11-24]] and
[[one-root-three-voices-2026-11-24]]; the live test of all of it is [[live-test-reading-and-voices-2026-11-24]].

## Why

One call wrote the reply, judged safety, read the moment and proposed the move. Two things kept failing in the chats
muhammad reads: the conversation circled one subject, and there were no insights (the moment where Mani joins two things
the person said). A call that is writing in a voice cannot also stand back and judge whether the chat is moving.

## What it is

- The writer writes a draft and proposes a move. The overseer, a second call, reads the draft with the whole
  conversation and returns a review: safety, the readings it rejects, a verdict (pass or send back once with a short
  note), and the line about help when a worry is open.
- Passing is the normal case. An overseer that sends back every draft to "connect two things" makes Mani a lecturer.
- When safety is the subject of the turn, the overseer writes the whole reply and the draft is discarded. Code decides
  which case applies, not the overseer. When the overseer gets no answer, the fixed reply goes out and an unjudged draft
  never does.
- Chosen by muhammad: the overseer reads after the draft only (the before-and-after shape is the planner shape).
  See [[the-planner-declares-little-2026-11-22]] and [[a-target-and-a-calibrated-reviewer-2026-11-23]].
- Code keeps the rejected list and hands it back, because a model forgets corrections otherwise:
  [[corrections-stick-when-code-keeps-them-2026-11-22]].

## Lessons from building it

- Safety moved to the overseer completely. The writer is told nothing about safety, so no wording of it can be lost in
  a handoff (the 2026-11-22 failure).
- A move the writer proposes can disagree with its text, so the overseer approves or refuses the move with the draft.
- Spec drift to know about: an open "unsure" worry that deepens without reaching danger is not a safety turn, and
  neither help-line condition fits it. Left for muhammad.
- The final review found the stack's real bugs after the tasks passed one by one (an end check never marked done in two
  styles). A whole-branch review is worth its cost here.
