# Design: three style files, main's Supportive and Reflective, and a set that never skips

Date: 2026-11-23. Approved by muhammad ("yes, please go ahead", with the list below). On `feat/framework-as-chat`.
Testing in the browser is muhammad's alone: no live or Chrome runs by Claude, no OpenRouter spend. Local unit and
integration tests (no model) still run before every commit.

## Why

muhammad's live Directive chat of 2026-11-23 on this branch asked for what the chat already held, opened a set at its
examining stage after "Start ABCDE", and confused Thought Reframe and ABCDE. Supportive and Reflective had worked on
`main` (d894d94); this branch's changes reached them too, because all three styles share one prompt and one flow.

His words, 2026-11-23:

- Keep the therapist role: ask like a therapist, pace like a therapist.
- Never ask what can be inferred from the chat. On `main` questions opened the conversation; today they asked for what
  the person had already said.
- Suggestions, highlights, insights and interpretations belong in every style; bring them back.
- The client likes the "yappiness" of Supportive and Reflective; bring it back. Directive: "talk to me as a human, but
  do not repeat."
- A real conversation with a therapist: stay present, engaging, fluid, follow the person.
- Suggestion buttons, and the person can always type.
- The framework anchors ("A is for Activating Event") come back, and no stage is ever skipped.
- All three styles stay on DeepSeek V4.1 Flash (his decision of 2026-11-19, from Claude's benchmark).

The client's definitions (2026-11-23):

- **Directive:** clear, concise, focused; helps them get to the point without sounding cold, abrupt, transactional or
  interrogative.
- **Supportive:** warm, understanding, encouraging; acknowledges what they are experiencing without excessive
  reassurance, repetitive validation or unnecessary questions.
- **Reflective:** thoughtful, curious, exploratory; helps them examine their thoughts and beliefs without sounding
  clinical, intellectual, abstract or overly analytical.

## What changes

### 1. Three prompt files, one per style

`content/prompts/mani-directive.md`, `mani-supportive.md`, `mani-reflective.md` replace `mani.md`. Each is a whole
prompt with its own frontmatter (DeepSeek, its routing and parameters) and opens with the client's definition of its
style. The turn uses the file of the person's style. A change to one file reaches no other style.

- **Supportive and Reflective:** `main`'s `mani.md` (d894d94), kept to that style: the slow build, replies that grow,
  the possibility questions, the highlight once they have told enough, suggestions when they need practical help, the
  anchors and the set as `main` ran it. Its "What you fill in" section is made to match the reply's fields on this
  branch (nothing else is rewritten).
- **Directive:** built from the same `main` text, kept to Directive (one or two things per reply, one open question,
  "talk to me as a human, but do not repeat"), with the lessons of 2026-11-23 that muhammad kept: the therapist role;
  never ask what the chat already holds or makes plain (say it and check it instead); highlights, insights,
  interpretations offered as guesses; suggestions when they need direction; never darker than they brought it; a
  decision is not a new belief; leaving a set that does not fit; the next step after the set.
- **All three:** the therapist role, never asking what can be inferred, suggestions and highlights, staying present and
  following the person, the anchors, no stage skipped, suggestion buttons.

### 2. The set: anchors back, no stage skipped (all styles)

As on `main`: the set opens at its first stage, moves one stage per reply, and each stage opens with its line ("A is
for Activating Event."), sent to the model in the facts as `main` sent it. The passable stages of today (`skippable`)
go. "One specific recent time": a pattern or something still ahead that they described counts as the situation
(muhammad's decision of 2026-11-23 stays).

### 3. After the set, per style

A small table in code, one entry per style (`mani/chat/styles.py`):

| | Supportive, Reflective (as on `main`) | Directive (this branch) |
|---|---|---|
| After the new belief | how they feel now, buttons Stronger / More focused / Still a bit tired, then the close | the next step, then how they feel now, buttons Better / Clearer / About the same / Still struggling, then the close |
| Leaving a set part-way | declined | the next step, recorded as left |
| Stock-phrase edit | off | on |

Everything else in code is shared: the closing buttons and their guards, notes and guesses sent before the
conversation, rejected readings and redirections, the reply's fields.

### 4. Suggestion buttons (all styles)

Restored from 57b02d9 (removed in 453d648 at muhammad's request on 2026-11-18; he asks for them back): the reply's
`options` field, up to three short answers to MANI's question in their own terms, shown as buttons, at most 40
characters each, never a label code uses, never inside a set or an offer, never beside code's own buttons, never on a
turn held for safety. The person can always type instead.

### 5. Host

The failure reply in muhammad's chat was a lost connection from this machine (two attempts failed within 10 ms), not
the host. The chat stays on Crusoe only.

## What does not change

The safety section, word for word, in all three files; the offer conditions in code; the model; `evals/`.

## Testing

Unit and integration tests first for every code change; no model calls. muhammad tests in the browser.

## Records

PORT-STATUS and requirements text shown to muhammad before writing: the three style files; R112 back in force; the
anchors and no skipping (the 2026-11-23 Conflicts row on stage names reversed); the per-style flow.

## Left to the builder

Test names, the wording of the Directive file within the above, how `options` is described.
