# Fix what the code does to every conversation: implementation plan

> Executed natively (superpowers:executing-plans), test first, one commit per task.

**Goal:** remove the faults code causes on every conversation (design:
`docs/superpowers/specs/2026-11-23-code-causes-design.md`).

**Global constraints:** no change to the safety section or behaviour; `evals/` untouched; every code change test first;
suite green before each commit; commit only own paths; no paid model calls except the final measured round.

## Task 1: notes and the reading of the moment leave the facts

- Files: `mani/chat/facts.py`, `mani/chat/turn.py`, `mani/chat/reply.py`, tests `test_facts.py`, `test_reply.py`,
  integration `test_turn.py`.
- `facts.memory(record) -> str | None`: "What you noted before their latest message (your notes and guesses, not
  facts): …" with the notes and the route line; `facts.facts` no longer carries them.
- `turn.py`: messages are system prompt, then the memory system message (when any), then the conversation, their
  message, then the facts.
- `route_line`: "your guess at the core / at what they want" until confirmed; no "not seen yet" / "not clear yet";
  on_now as "before their latest message they were on: …".
- `reply.py`: `notes` = what they have already told you and the points you have made, never a list of things to ask;
  `wants`/`core` = plain from their words, as a guess.
- The start tap: no lead-in line beside the start (`turn.py` passes no `open_offer` when `tap.starting`).

## Task 2: the set skips what the chat already holds

- Files: framework files (`skippable` per stage), `mani/chat/techniques.py` (`skippable(framework, stage)`),
  `mani/chat/decide.py` (`stage_of`, `_started`), `mani/chat/facts.py` (`_running_line`, `_offer_line`,
  `first_stage_opening`), `scripts/seed.py` if it validates stage keys; tests `test_decide.py`, `test_facts.py`,
  `test_techniques.py`, `test_abcde_content.py`.
- `stage_of(framework, reported, current)`: forward to `reported` when every stage from the next one up to but not
  including `reported` is skippable and `reported` is reachable that way; never backward; on the start, the same from
  the first stage.
- Facts: held means said in their own words in this conversation; one short line per skipped stage; ask only the first
  stage not held; never "Never move further than that".
- muhammad 2026-11-23: a pattern or something still ahead that they described is the situation and is never asked
  again; a recent time only when nothing specific was described (`abcde.md` activate, `mani.md`).

## Task 3: one path after the set, and closing

- Files: `mani/chat/decide.py`, `mani/chat/record.py` (`LEFT`, `FEELINGS_ASKED`), `mani/chat/reply.py` (action
  `feelings`), `mani/chat/facts.py`, `mani/chat/turn.py` (last reply's buttons, the Finish for Now tap); tests.
- `stop` while a stage runs: next step, recorded `left`; never offered again; facts say Mani left it because it did not
  fit.
- Action `feelings` outside a set: feeling buttons; record `feelings_asked`; facts: never ask again.
- Closing buttons on `finish` with no set running or offered, in any conversation, except under a reply ending in a
  question, on the reply to Finish for Now, or when Mani's last message carried them. The closing line is sent only when
  no set runs, and says to finish only when they are done or the conversation has reached its end.

## Task 4: the rewrite becomes a targeted stock-phrase edit

- Files: `mani/chat/runner.py`, `mani/chat/check.py` (new; stock phrases), remove `mani/chat/echo.py` and its uses and
  tests; `mani/chat/turn.py` (`echo_against`/`echo_framed` replaced by `check`); tests.
- `check.stock_phrase(text) -> str | None`; the edit request carries the draft and asks for the same reply with only
  that phrase replaced; the edit is used only when its text is non-empty and action, stage and safety level are equal
  to the draft's; draft and edit in the trace.

## Task 5: one host, and what each turn ran on

- `content/prompts/mani.md` frontmatter: `routing.only: [crusoe]`, no fallback; the setting that builds routing must
  not add others (`config.py`).
- `turn.py`: the trace records `prompt` (short hash of the mani prompt content) and `frameworks` (short hash).

## Task 6: the prompt agrees with the code (small edits, no new rules)

- `mani.md`: one rule on saying their words back; `notes` and route fields as in task 1; the `feelings` action; leaving
  a set; skipped stages; the first-stage rule as decided. Remove what contradicts.

## Task 7: records and the measured round

- Show muhammad the PORT-STATUS and requirements text before writing.
- Fixed set: four openings, three runs each, blind review, against DeepSeek 4.7 (Hearing 3.8).
