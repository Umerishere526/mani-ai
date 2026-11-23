# Design: fix what the code does to every conversation

Date: 2026-11-23. Approach A approved by muhammad ("go with A, yes to all three"; "go ahead with A"). On
`feat/framework-as-chat`. Replaces the reply checker
([its design](2026-11-23-reply-checker-design.md)), which failed its offline test (it caught 39% of the replies the
reviewers flagged against a bar of 70%, and 6 of 35 re-asks).

## Why

A read-only review of `backend/mani/` by four reviewers (2026-11-23), each finding tied to `file:line` and to today's
live runs (`docs/reviews/2026-11-23-client-openings-round/`), and a replay of the exact requests:

- Nothing was cut or summarized; the model always had what the person said. The person's words are 4% to 10% of what
  the model reads.
- **Every one of the 7 sets** opened by asking the person to retell what they had said: code starts a set at its first
  stage, moves one stage per reply ("Never move further than that"), and the first stage asks for "the most recent
  time" or "when you picture it".
- **"After the set" exists twice**: the model asked "how do you feel now" 7 times with no buttons; leaving a set is
  recorded as the person declining it, which skips the next step and the feeling check. The fix of `b90da57` over-shows
  the closing buttons (under questions, and again after Finish for Now).
- **MANI's notes come back last as a to-do list** ("Still need: how it feels, what he wants different") with its
  guesses as facts ("what they want: not clear yet", "confirmed" as the model set it, "their latest message was about"
  describing the one before). The replay showed this is a small part of re-asking (22% → 16% of replies on the same
  requests); most re-asking is the model's own chance on each turn. It is still worth removing.
- **The words-handed-back rewrite** asks again without showing the draft: 4 of its 5 rewrites in reviewed runs were
  flagged. The prompt also says three different things about saying their words back.
- **Two hosts**: 9 runs went to Crusoe and 2 to Together (looked up 2026-11-23 from OpenRouter's /generation record);
  the Together runs were sent about 2,000 fewer tokens (the reply's field descriptions, by size). Neither host nor
  prompt version is recorded with a turn.
- Stock lines: nothing in code causes or stops them.

## Goals

Each of the faults above that code causes every time is removed, test first; nothing that depends on the model's
chance is claimed fixed until it is measured on the fixed set.

## What changes

### 1. What comes back to the model each turn (`facts.py`, `turn.py`, `reply.py`, `mani.md` field text)

- MANI's notes and its reading of the moment move out of the facts block into their own system message placed before
  the conversation, headed as what it noted before their latest message. The facts (code's guarantees: stage, offer,
  safety, corrections) stay last.
- `notes` is described as what they have already told you and the points you have made; never a list of things to ask.
- The route line drops "not clear yet" and "not seen yet", says "your guess" for the core and the want until they
  confirmed it, and labels `on_now` as what they were on before their latest message.
- `wants` and `core` are described as plain from their words, as a guess they can correct.
- On the turn a tap starts a set, the lead-in's own line is not sent beside the start (it was sent twice).

### 2. The set skips what the chat already holds (`decide.py`, `facts.py`, `techniques.py`, framework files)

- Each framework stage gets `skippable: true|false` in its file. The early stages (ABCDE: activate, belief,
  consequence; Thought Reframe: thought, painful) are skippable; the stages that do the work (dispute, effective;
  feels_true, alternative, replacement) are not.
- On the start, and on every move, the reply may report a later stage when every stage between is skippable; code
  holds it there. A stage that is not skippable is never passed. Backwards is never allowed.
- The facts: a stage counts as held only when they said it in their own words in this conversation; a skipped stage
  gets one short line in MANI's words, and the reply asks only for the first stage the chat does not hold.
- muhammad, 2026-11-23 ("yes, go with your proposal"): when they have described a pattern or something still ahead,
  that is the situation and is never asked again; a recent time is asked only when they have described nothing
  specific.

### 3. After the set, and closing (`decide.py`, `facts.py`, `record.py`, `reply.py`)

- `stop` while a set runs moves it to the next step, like `finish` on the last stage, and records it under a record key
  `left` (never `declined`, never `finished`). The facts say MANI left the set because it did not fit, and never to
  offer it again.
- A reply action `feelings` ("this reply asks how they feel now") brings the feeling buttons in any conversation; code
  records that it was asked, and the facts say not to ask it again. In the next step, `finish` keeps opening the
  feeling check as today.
- The closing buttons follow a `finish` once no set is running or offered, in any conversation (muhammad: yes, also
  with no set), except: under a reply that ends in a question; on the reply to a Finish for Now tap; or when MANI's
  last message already carried them. The facts' closing line says to finish only when the person is done or the
  conversation has reached its end.

### 4. The rewrite becomes a targeted edit (`runner.py`, `echo.py` → `check.py`)

- The words-handed-back check and its rewrite go (the prompt keeps one rule: say what they said briefly in your own
  words and check it).
- In its place, code looks for stock phrases from a list kept in code (built from the 2026-11-23 reviews). When one is
  found, the model is asked once, with the draft in front of it, to return the same reply with only that phrase
  replaced. The edit is used only if its text is non-empty and the rest of the reply is unchanged in substance (same
  action, stage and safety); otherwise the draft is sent. The draft and the edit go in the trace.
- Not run on a held, crisis or explanation turn, or when less than a full attempt is left of the turn's budget.

### 5. One host, and what each turn ran on (`mani.md` frontmatter, `turn.py`)

- The chat is pinned to Crusoe, with no fallback to other hosts (muhammad: yes; when Crusoe is down, the person gets
  the fixed reply).
- Each turn's trace records the version of the `mani` prompt and of the frameworks it ran on (the content's short
  hash), so a review can name what it tested.

## What does not change

The safety section and safety behaviour, the offer conditions, the buttons' labels, one model call per turn (plus at
most one targeted edit), `evals/`.

## Testing

Unit and integration tests first for every change above. Then the fixed set: the same four openings, three runs each,
blind review against the client's standards, against today's DeepSeek 4.7 (Hearing 3.8). If Hearing is still low, the
next step is one real in-app Sonnet conversation on the same set (about $0.55), before any decision on the model.

## Decided by muhammad

"The first stage asks for one specific recent time" (his decision of this morning, `abcde.md` and `mani.md`). The
reviewers trace the retelling to it: a seven-year pattern was asked for "the most recent time" three times. Proposed:
when they have described a pattern or something still ahead, that is the situation and is not asked again; a recent
time is asked only when they have described nothing specific.

## Approaches considered

- **A, fix the code causes, then measure (chosen).**
- B, rework the prompt again: the loop of the last weeks; code's own hand-back contradicted the prompt.
- The reply checker: failed its offline test.

## Left to the builder

Test names, the stock-phrase list, the exact wording of the facts lines, the hash format.
