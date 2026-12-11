---
date: 2026-12-04
summary: Restating before every question is treated as a design fault; the model now chooses the kind of opening before it writes, code tells it when two in a row were the same kind, and one rule in mani.md replaces the wording in phases.md. Not yet checked live.
failed:
  - "Tried a wording rule in phases.md ('a line that only gives their message back is left out'); failed live the same day because the reply's shape has a slot for words before the question and nothing made the model decide what kind of opening it was writing"
---
> Superseded 2026-12-11 — see [[acknowledgement-is-its-own-field-2026-12-11]]

# The kind of opening is chosen before the words (2026-12-04)

Follows [[live-replay-of-manasas-two-chats-2026-12-04]] and
[[reflective-restating-disputing-and-one-script-2026-12-04]]. muhammad sent a design brief (acknowledgement against
paraphrase, five kinds of recognition, test criteria) and approved adding a choice to the reply's shape.

## What was built

- `TurnReply.opening`, placed before `text` so it is decided before the words: `none`, `feeling`, `meaning`, `impact`,
  `tension`, `concern`, `reflect_back` (`rec.OPENINGS`). Plain text, so an odd value never fails a reply; it is kept as
  "other", and a reply with no text is kept as `none` whatever it chose (`rec.opening_kind`).
- Each kept reply carries its kind. When the last two are the same kind (and not `none`), the next turn's facts say
  so and ask for another kind or none. Information only: nothing is blocked, and there is no cap on acknowledgements.
- One rule, in Cadence in `mani.md`, for every style and phase. The sentence in the understand phase is gone, and so
  is "Never open the way an earlier reply opened" in How you sound, which the new rule and the facts line repeat.
- The kind shows in the turn's trace ("Opening" in the chat-tester's Why) and in the reply ledger.
- The near-copy check in `check.py` is unchanged.

## What was left out of the brief, and why

- Its phrase lists and example sentences are not in the prompt: phrases in the prompt get spoken
  ([[patching-the-prompt-stopped-working-2026-11-25]]).
- "That sounds frustrating" for a feeling they did not name: muhammad's rule stands, an unnamed feeling is offered,
  never stated. He was asked and has not said otherwise.
- Its testing section is not automated (no evals). The seven criteria are the review sheet for live chats.

## Not known yet

- Whether it holds. The model can label a paraphrase "meaning". Only a live chat shows it, and that needs credit.
- The reply that ends the framework now measures up to 26,178 characters; its ceiling in `test_facts.py` is 26,500
  and still waits on muhammad's word. The other prompts fit 24,000 once the repeated line was removed.
