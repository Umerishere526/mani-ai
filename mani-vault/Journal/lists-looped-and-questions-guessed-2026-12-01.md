---
type: journal
date: 2026-12-01
apps: [backend]
tags: [journal, questions, possibilities, supportive]
summary: "A Supportive chat answered 'all of them' with a longer list on every turn because a list reply ended on a question and so kept the run of questions going; a list now ends the run, and every question names the words of theirs it builds on."
failed:
  - "Left 'after N replies that asked, lead with possibilities' unbounded (2026-11-25); failed because the possibilities reply is itself a question, so the run never reset and every later turn was told to offer another list, whatever the person answered."
---

2026-12-01. The chat: friend cancels three times, 'it breaks my heart', then four turns of 'Maybe... Or maybe... Which is closest?'. The person answered
'all of them', 'yes all of them', and the replies got longer. The readings were Mani's, not theirs, and the options at the end ("ask them straight out", "step back")
were Mani's inventions. The car chat before it showed the same fault in another form: it kept asking about the accident after 'i told u'.

## Cause

`facts.question_lines` counts trailing replies that asked; a possibilities reply asks, so the run grows and the instruction
repeats. `mani.md` also said "you keep leading without another open question".

## Changed

- A reply whose move was a list or a reading is stored with its `move`; it ends the run; the next turn's facts tell it to ask one concrete question and give no list or reading (all three styles' `facts.py`, `updates.py`, `apply.py`).
- `Question.builds_on` (their exact words) and `Question.adds` (the new thing it could tell) replace the unread `why_now`; `mani.text.rests_on` checks the words are in what they wrote lately; a miss is traced (`question_off_topic`) and told to the next turn.
- `mani.md`, the Supportive, Reflective and Directive files: a list is not repeated, a highlight is not given in two replies in a row, "all of them" after a list is no information.

## Not measured

Nothing paid was run. muhammad tests live.
