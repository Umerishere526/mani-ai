---
summary: The Lolly and Manasa feedback list of 2026-11-27 put into the prompt files, what needed muhammad's call, and what the prompt cannot fix
---

2026-11-27

# The client's feedback list, in the prompts

The list (`docs/client/messages/2026-11-27-feedback-list-lolly-and-manasa.md`) was checked line by line against
`mani.md`, `set.md`, `offer.md`, `after.md` and each style's files. Most lines were already there in some form; the
gaps were swapped in, and lines the prompt already said twice were cut to pay for them. The total still grew by about
2 KB, the agreed items included.

Eight points changed a decision or an earlier requirement, so muhammad chose each (see Conflicts in
`docs/client/requirements.md`): help in the same reply, Directive's one gentle suggestion, the lead-in tied to what they
want, a known stage asked in their own words (never a yes or no check, never skipped), every reply moving on only from
their words, a next step only when useful, the safety wording, and a question focus per style (never an order).

## What the prompt cannot fix (open, not done)

- The three lead-in buttons all show the same fixed five steps; the list wants three experiences. Built on GitHub main.
- "I need an example" is a fixed example, not their situation.
- The feelings buttons are fixed in code.
- The body check-in: Lolly says mandatory, deleted 2026-11-17.
- `safety/crisis.IN_DANGER` and the fixed crisis replies say "If you're in danger…", which the list calls conditional.
- Done the same day: a wish to stop now silences every question in code, on any turn not held for safety.
- Nothing checks a reply after it is written (main's `enforce.py` and `check.py` do: figures of speech, readings said as
  fact, he or she, echoes).
- People and events are kept only inside Mani's free-text notes, which is where a detail moves from one person to
  another; main keeps them as fields.

Measure before the next change: six prompt changes went in on 2026-11-27 with no eval run.
