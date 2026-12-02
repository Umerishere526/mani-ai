---
summary: "How the styles branch compares with main (slower per reply from the model, about 3 to 4 times cheaper, quality unproven until a same-judge A/B), and the six fixes that followed: a typed stop, a retried stand-in, readiness, edits past the limit, bounded notes, links in the admin view"
failed:
  - "Tried counting paid calls for the limit on both passes of the turn; failed because the write pass runs after the model call, so its count already held the turn's own call and the turn that reached the limit was refused after paying"
  - "Tried a test of the edit limit that opened the conversation with no style; failed because the first message then became the style choice, which cannot be edited"
---

2026-11-29

# The branch against main, and the fixes

muhammad asked whether the branch is better or worse than main, and faster or slower. Three read-only agents compared
the turn path, reviewed LLM security, and traced the open review issues.

## What the comparison found

- **Speed.** The turn's own work is the same on both sides: one model call, about five transactions, and no connection
  held while the model thinks. The reply is slower (median 9.9 s against MiniMax's 3.8 s) because of the model and its
  hosts, not the code.
- **Cost.** About 3 to 4 times cheaper per reply.
- **Prompt.** The stable system prompt grew 41%. The situational rules sit in the uncached tail.
- **Quality.** Unproven. The only side-by-side (2026-11-22) had each model grade its own replies. A same-judge A/B is
  planned, on his go.
- **Code.** The chat code is 2.8 times main's because of the three style copies. The merge is agreed for later.

## Lessons

- **The read, think, write turn runs its steps twice.** Any count that the model call itself adds to, as the call log
  does, must be read on the first pass only. `runner.Model.reading` says which pass is running, and
  `Incoming.reading` carries it to the turn.
- **Code-side closes beat prompt rules.** A wish to stop that the model read (`question.latest`) but did not act on
  (`action` none) left the set running. Code now closes it the way it closes `action: stop`. A wish to stop on an open
  offer lets the offer lapse instead of declining it (muhammad).
- **Exact-text checks break when code appends to the text.** The call-now line after a stand-in reply stopped the
  retry from recognising the stand-in. The check now matches how the text begins.
- **Not adopted: a crisis keyword screen.** The security agent suggested one to stop notes from steering safety. It
  repeats a failed approach and contradicts "no phrase locks anything". Code bounds the notes' length instead.
