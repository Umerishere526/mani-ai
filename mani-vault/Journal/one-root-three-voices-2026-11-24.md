---
type: journal
date: 2026-11-24
tags: [journal, prompts, styles, voice, architecture]
summary: "The three styles are only how Mani words a reply; one shared prompt holds everything at the root, a short voice file per style holds the wording, and code guards that no style leaks into the shared prompt."
failed:
  - "Tried three full writer prompts, one per style; failed because every rule had to be written three times and the styles drifted in behavior, not just wording"
  - "Tried one prompt with a style table inside; not built, because every reply would read all three voices and that is the leak that split the styles in the first place"
---

> Supersedes the split in [[three-styles-read-the-same-2026-10-22]] and [[styles-from-client-document-2026-10-12]] (separate prompt files and flows per style); their lessons about the model copying examples stand.

2026-11-24

# One root, three voices

Design: `docs/superpowers/specs/2026-11-24-one-root-three-voices-design.md`; where every rule went:
`docs/superpowers/specs/2026-11-24-one-root-migration-notes.md`. Part of [[overseer-and-style-writers-2026-11-24]] and
follows [[reading-and-reflection-2026-11-24]]. Tested in [[live-test-reading-and-voices-2026-11-24]].

## muhammad's rule

Directive, Supportive and Reflective are only how Mani talks: how a reply is worded and a question phrased. At the root
everything is and stays the same. The client said the same on 2026-11-23: the standards hold in every style.

## Why the split was wrong

Directive was 1,211 lines in its own structure and the other two about 250 each, each repeating how a conversation
works. The reading plan wrote its new rules three times. After a set the styles even did different things (different
feeling buttons, a practical-idea step in two of them), so the styles differed in behavior, not wording.

## What changed

- One shared writer prompt (backbone: muhammad's Directive rewrite) that names no style, plus a voice file per style:
  the client's definition, reply length, warmth, question shape, and a few moments said in that voice. Code joins
  them: shared prompt, then voice, then the framework guide and what is known of the person.
- One flow after a set in every style: work out one next step together, ask how they feel, close. One set of feeling
  buttons for all: Stronger, More focused, I'm not sure yet (the client liked the first two and wanted the third in
  place of "Still a bit tired"). The practical-check phase and its Yes/No are gone.
- A practical idea is the same in every style: one when they ask or Mani judges they need one, as a possibility.
- Rules only two styles had became shared ones, so Directive now holds them too. The migration notes list fifteen calls
  muhammad checks.

## The leak guard and why

A test holds that the shared prompt names no style, and that no voice file holds a field name, a stage or an action.
Reason: "(in Directive, one idea)" inside shared text leaked into Reflective before ([[mani-circled-one-subject-and-had-no-route-2026-11-19]]
and the split that followed). A voice file that changes what Mani does instead of how it says it is a rule in the
wrong place and belongs in the root. A facts line in code that named a style had the same leak and was removed.

## Lessons

- Voice files may not reuse another voice's situation, so side-by-side examples of the three voices were dropped.
- The shared examples are all in Directive's short voice; check that Supportive and Reflective do not come out as
  short as Directive. The live test found them longer, not shorter.
- A thread stored at the removed practical-check phase gets a guard so it closes calmly (muhammad approved this
  backward compatibility).
