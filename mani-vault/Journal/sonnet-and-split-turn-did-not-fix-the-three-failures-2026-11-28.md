---
date: 2026-11-28
summary: Sonnet 5.5 as the chat model scored 3.29 against Haiku 3.15 on main's sheet (interpretation and Reflective up, Directive and repetition not), and splitting the turn into read, write and check on Haiku scored 2.97 because the writer lost the thread and the reviewer stripped their words.
failed:
  - "Tried Sonnet 5.5 as the one-call chat model (effort medium, 12 scenarios); failed to move repetition (2.50 on every model) or Directive (2.78), at $0.013 a turn against the $0.002 decision"
  - "Tried splitting the turn on Haiku into read (plan), write (words) and check (reviewer with a rule sheet); failed because the writer re-asked answered questions (context_retention 3.67 to 2.92) and the reviewer rewrote 60 of 81 turns, removing the words the Directive decision asks for"
  - "Tried a reviewer with a no-echo rule beside the Directive decision 'a few of their own words'; failed because the two contradict and a cheap reviewer applies its rule every turn"
---

# Sonnet and a split turn did not fix the three failures

Reports: `docs/testing/reports/2026-11-28-sonnet-chat-trial/` and `docs/testing/reports/2026-11-28-haiku-split-turn-trial/`,
run like [[patching-the-prompt-stopped-working-2026-11-25]]'s Haiku trial (main's code at 7160624, no database, Sonnet
person and judge, main's 1-to-5 sheet).

What held across four models (DeepSeek, Haiku medium and high, Sonnet 5.5) with the same prompt:

- **repetition 2.50 everywhere.** The judge quotes their words handed back with a verdict ("Two jobs, and not a word
  about it. That would wear on anyone."). The Directive decision in force asks for exactly that ("a few of their own
  words to show it heard them"), and the sheet marks it down. Either the sheet or the decision has to change; the
  model will not fix it.
- **Directive stays at questions.** Sonnet followed the two-or-three-sentences-and-one-question rule more literally
  and the judge marked it 2.78 for never giving a way forward when the person raised a decision (TC-46).

What a small reviewer can do: catch readings said as fact that code cannot see (unsupported_interpretation 2.92 to
3.33 on Haiku, Sonnet's level) for about $0.0003 a turn. What it must not do: rewrite on an echo rule, or be allowed
to add a question. Main's `check.acceptable` lets a repair add a question to a reply that asked none; one junk `ask`
went out in the trial through that gap.

Not tried: Sonnet at its default effort high; DeepSeek on the same judge (OpenRouter credits).
