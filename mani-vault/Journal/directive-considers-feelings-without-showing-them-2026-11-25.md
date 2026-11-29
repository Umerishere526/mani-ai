---
type: journal
date: 2026-11-25
apps: [backend]
tags: [journal, styles, directive, questions]
summary: "Directive got the feeling question job back: feelings count in its question and notes, and are left out only of what its words say back."
failed:
  - "Tried dropping `feeling` from Directive's question jobs (2026-11-24); failed because it read as passing the person over, its own prompt examples ask how it feels ('what feels hardest?'), and its reply fields still listed `feeling`, so code filed those questions as `unsaid`"
---
2026-11-25

muhammad: in Directive "we don't make the user feel neglected": feelings are considered in the question and the
context being generated, but not shown in the responses.

- `styles/directive/questions.py` `INTENTS` has all five jobs again, so a feeling question is kept as `feeling`.
- The facts line "In Directive a question's job is situation, belief, wants or step" is gone.
- The rule lives in `content/prompts/styles/directive.md`: how it feels shapes the question and goes in the notes;
  Directive does not say feelings back to them. "Rarely a question about how it feels" is gone.
- The three styles' `questions.py` and `facts.py` now differ only in `QUESTION_RUN`.

It is a prompt change, so it needs the evaluation before it ships. The fault to watch for in chats: Directive
starting to mirror feelings ("it sounds like you feel") now that the question may ask about them.

See [[style-rules-and-shared-safety-2026-11-24]], [[styles-separated-into-their-own-files-2026-11-24]].
