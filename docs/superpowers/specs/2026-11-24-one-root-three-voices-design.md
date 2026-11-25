# One root, three voices

2026-11-24. Builds on [2026-11-24-reading-and-reflection-design.md](2026-11-24-reading-and-reflection-design.md) (Tasks 1–7 built on branch `feat/overseer-and-style-writers`). Status: approved by muhammad 2026-11-24.

## Why

muhammad, 2026-11-24: Directive, Supportive and Reflective are only how Mani talks to the person: how it words a reply and phrases a question, nothing more. At the root, everything is and will stay the same. Stop overcomplicating them.

Today the styles are much more than wording:

- **Three full writer prompts.** Directive is 1,211 lines in its own numbered structure; Supportive and Reflective are about 250 each. Each repeats how a conversation works: understanding the person, finding the core, the offer, the set, D and E, the fields. Tasks 6 and 7 wrote the same new rules three times. Every future rule costs three edits and three chances to drift apart.
- **Two flows after a set.** Directive works out a next step, then asks how they feel, with Better / Clearer / About the same / Still struggling. Supportive and Reflective ask how they feel with Stronger / More focused / Still a bit tired, then offer one practical idea with Yes and No (`styles.FLOWS`, the `practical_check` phase).
- **Different behavior around ideas.** Directive suggests sooner, and the overseer reads advice in Reflective as drift.

The client asked for the same thing on 2026-11-23 (R127): the standards "hold regardless of the selected style or conversational path".

## The decisions (muhammad, 2026-11-24)

1. **One root for every style.** How a conversation works is written once and holds in every style.
2. **After a set, every style does the same.** Work out one next step together, then ask how they feel, then close. The `practical_check` phase and its Yes and No go.
3. **Practical ideas are the same in every style.** One idea when they ask, or when Mani judges they need one, always offered as a possibility.
4. **Styles differ only in wording:** how long a reply is, how warm it is, how a question is shaped.

5. **One set of feeling buttons for everyone: Stronger, More focused, I'm not sure yet.** The client liked Stronger and More focused, and only wanted "Still a bit tired" changed to "I'm not sure yet" (muhammad, 2026-11-24). Better, Clearer, About the same and Still struggling are removed.

## Goals

- **One shared writer prompt** (`content/prompts/mani-chat.md`, prompt row `mani-chat`; the names `mani` and `style_*` are retired rows the seed switches off) that never names a style. Its backbone is muhammad's Directive rewrite, because it is the most complete. Every rule from Supportive and Reflective that isn't wording moves into it once. Directive-only wording moves out.
- **Three style files** (`content/prompts/voice-directive.md`, `voice-supportive.md`, `voice-reflective.md`), about 30–60 lines each, covering wording only:
  - the client's definition of the style (a test holds these);
  - reply length;
  - warmth;
  - question shape;
  - the same few moments said in this style's voice: a first reply to a feeling, a tentative reading, a D question, the offer, the next step, the question how they feel.
- **The writer's system prompt is assembled by code:** the shared prompt, then the style file, then the framework guide and what is known of the person.
- **One flow in code.** `styles.py` keeps only what wording needs (the style's file name), or goes entirely. The `practical_check` phase, its taps and its facts lines go. The old path is removed completely.
- **The overseer's Style section** checks only whether a reply sounds like its style. Its cadence step 4 describes the one order.

## Non-goals

- No change to the reading, the overseer's other checks, safety, the sets or the turn's calls.
- No new rule. Content moves and is de-duplicated. Where two styles said the same thing in different words, the clearer wording wins. Where they disagree on behavior, the decisions above settle it.
- No model or routing change. The shared prompt's frontmatter carries the settings the three rows share today: DeepSeek V4.1 Flash, effort high, temperature 0.3, Crusoe then DeepInfra.

## Anti-goals

- **A style mentioned in the shared prompt.** "(in Directive, one idea)" inside shared text is what leaked into Reflective before (journal, 2026-11-19), and is why the styles were split. The shared prompt names no style, and a test holds that.
- **A style file that holds a rule about what Mani does.** If it changes what happens rather than how it is said, it belongs in the root.
- **Losing a rule while moving it.** Every rule in today's three files either lands in the shared prompt or a style file, or is listed as dropped with a reason, for muhammad to see.

## Approaches

| | What it is | Verdict |
|---|---|---|
| **Shared prompt plus a wording file per style** | Code joins them. The root is written once; the style is a thin layer. | **Chosen.** It is what muhammad described. |
| One prompt with a style table inside | Each style's wording as a section of the same file. | Rejected. Every reply reads all three voices, and the leak that split the styles came from exactly this. |
| Keep three files, generated from a shared template | A build step expands the shared parts into three files. | Rejected. It is more machinery for the same result, and the prompts still read as three different documents. |

## What changes

- **Prompts.**
  - New: `mani-chat.md` (shared, prompt row `mani-chat`) and the three `voice-*.md` files (rows `voice-directive` and so on, with content only).
  - The three `mani-<style>.md` files are deleted. Their rows are switched off by the seed, which already does this for rows no turn reads.
  - `REQUIRED_PROMPTS` follows.
  - The prompt version in the trace covers the shared prompt and the style file.
- **Code.**
  - `facts.system_prompt` joins the shared prompt and the style.
  - `decide` and `facts` lose every `flow.next_step` branch and the `PRACTICAL` phase; `taps` loses the Yes and No answer to it.
  - The feeling buttons are one tuple: Stronger, More focused, I'm not sure yet.
- **Overseer prompt.** Its Style section becomes the three voices only. "Reflective: it gives advice" stops being drift. The cadence describes one order.
- **Tests.**
  - `test_prompts` checks the shared prompt once and each style file for its definition and wording.
  - New: the shared prompt names no style, and no style file holds a field name, a stage or an action.
  - The flow tests for Supportive and Reflective after a set become one flow.
- **Records, each for muhammad's approval before writing:**
  - **Decisions in force:** replace "Each conversation style has its own prompt file and its own flow after a set…" and "After the last stage each style has its own order…".
  - **`docs/client/requirements.md`:** R120's and R111's notes get a line: all styles now share the next step, and the feeling buttons are Stronger, More focused and I'm not sure yet (the client's wish, muhammad, 2026-11-24).
  - **Journal:** mark the notes that argued for the split "Superseded 2026-11-24 — see [[one-root-three-voices-2026-11-24]]".

## Order

This comes before the live test (Task 8 of the reading plan), so the live test runs on the structure we keep. Task 8's journal and decision drafts then cover both pieces.

## Testing

- The full unit and integration suites pass.
- The local database is reseeded.
- Then the paid live test, with muhammad's OK as planned: his Imran Directive chat replayed, plus one Supportive and one Reflective run of the same opening, read blind in Claude Code. Two more checks are added: the three styles reach the same next step after a set, and differ only in how they say things.

## Left to the builder

- The order of sections in `mani-chat.md`.
- Which of two equivalent wordings survives, listed in the migration notes.
- Whether `styles.py` survives as a one-function module or folds into `facts.py`.
