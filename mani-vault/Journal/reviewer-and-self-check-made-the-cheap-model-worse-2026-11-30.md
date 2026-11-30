---
date: 2026-11-30
summary: On main's sheet with a Sonnet judge, DeepSeek 3.16 and Haiku 3.15 are the same class and Sonnet 3.29 is inside the noise; a cheap-model reviewer (main's check.py plus a model finder) scored 2.86, a draft-then-check schema 2.92, both 2.98, so every addition to the one call lost 0.2 to 0.3, mostly context retention.
failed:
  - "Tried main's check.py plus a cheap finder for readings said as fact and bad questions, with a repair call; failed because the finder named problems on nearly every turn (119 on 82) and the repair, seeing one message, rewrote the question and re-asked answered things (context_retention 3.67 to 2.67)"
  - "Tried a draft-then-breaks-then-text schema in the one call (the model checks its own draft); failed because it listed breaks and did not fix them, question_quality 2.67 to 2.42"
  - "Tried both together; failed because only unsupported_interpretation rose (2.92 to 3.33) and the rest fell, 2.98 overall"
---

# A reviewer and a self-check made the cheap model worse

Report: `docs/testing/reports/2026-11-30-reviewer-and-self-check-trial/`. Follows
[[sonnet-and-split-turn-did-not-fix-the-three-failures-2026-11-28]] and [[patching-the-prompt-stopped-working-2026-11-25]].

The lesson across the split turn, the reviewer and the self-check is one lesson: a cheap second pass applies its rule
every turn and does not know the conversation, so it trades the one problem it can see (a reading as fact) for the ones
it cannot (the thread, the question already answered). Only a pass that sees the whole conversation and acts rarely
could help, and that is the chat call itself.

DeepSeek's one real edge over Haiku on the same judge: it offered a set 4 times in 12 conversations (2 accepted);
Haiku offered none in 36.

Next measurement worth paying for: one top-model run (Opus 5.5) on the same 12 to learn whether 3.3 is the ceiling of
the sheet and prompt rather than of the model.
