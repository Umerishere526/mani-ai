---
type: journal
date: 2026-11-25
apps: [backend]
tags: [journal, prompts, styles]
summary: "No prompt set a spelling, so replies mirrored the person's; one line in mani.md now sets American English for all three styles, with the files re-spelled and three eval cases."
---
2026-11-25

muhammad asked for American English in every style. Nothing in the prompts set it, so the model followed the
person's spelling.

- One line in `content/prompts/mani.md` under "How you sound" covers all three styles, since every turn reads `mani.md`
  first. Not repeated in each style file: that would be three copies of one rule.
- Re-spelled what the model reads: `mani.md`, `styles/reflective.md`, `summarization.md`, the framework files (including
  `paused/`) and the field descriptions in `mani/llm/schema.py`.
- Left alone: the reference replies and personas in `evals/cases.json` (client-written text), and comments in
  `chat-tester/`.
- `evals/cases.json`: `rule-directive-american-english`, `rule-supportive-american-english`,
  `rule-reflective-american-english`, each with British spellings in the person's message and `text_excludes` on the
  British forms. Not yet run against the real model: the prompt changed, so seed and run the evaluation first.
