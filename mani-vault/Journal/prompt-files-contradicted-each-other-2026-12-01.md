---
type: journal
date: 2026-12-01
apps: [backend]
tags: [journal, prompts, contradictions, examples]
summary: "An audit of the prompt files found rules that said opposite things and examples that broke their own rules; the clear ones are fixed toward the decisions in force, and a test now holds every quoted example to the rules it teaches."
---

2026-12-01. The audit (2026-11-30, run before the revert) read every prompt file. Fixed, all in `backend/content/prompts/` and `backend/content/frameworks/abcde.md`:

- **Frustration.** `mani.md` said to ask for the missing part; the three styles, the question rule and the code say ask nothing. Now it asks nothing.
- **Telling the person what Mani knows.** Ten lines told Mani to say "I have it", "what I understand" or "I have noted"; the judge fails exactly that. Each now says to show it with their words, and `mani.md`'s own ban names it ([[judge-on-the-chat-model-2026-12-01]]).
- **Reflective on a vague reply** now offers possibilities like the other two styles ("which is closest"), as the 2026-11-25 decision says for every style.
- **Pick-from-several.** `mani.md` banned it and Supportive's file recommends it; the ban now makes a feeling-choice question its third exception where a style's file describes one (`mani.md` may not name a style, `test_each_style_reads_its_own_file_and_never_another_styles`).
- **Help.** `offer.md` told Mani to offer the set as its help while `mani.md` told it to give the help itself; the help reply now makes no offer (Decision in force edited, muhammad's answer of 2026-11-30).
- **The offer bar.** `offer.md` also required that they had said they want help, which `mani.md` says never to hold the offer back for; the extra condition is gone.
- **ABCDE stage A** asked for "an ongoing pattern" in the text the model reads; it now asks for one specific moment, as `set.md` and the Directive decision do.
- **Examples** that broke their own rules: "I can see why", "That's understandable", "That is a clear activating event", "without the dread", a belief about what someone else thinks, "going round in circles" (British), invented details ("at work", "for so long", "nobody sees how much"), a yes or no question in Directive's what-if, a recap with "What I don't have yet".

Left open, not decided by me:
- Thought Reframe's last step may end on a practical step; `set.md` says the last stage ends on a new belief, never a plan.
- Three safety questions in one reply (`mani.md` Safety) against "one question": safety wording, so it waits for a live test.
- ABCDE's stage `reach` text (never sent to the model) still says A may be a pattern.
- The Directive decision still says "never a pick-from-several"; the 2026-11-25 decision lets every style offer possibilities.
- Highlight examples are shorter than the word range their own files give.

The test `tests/unit/ops/test_prompt_examples.py` reads each quoted example in the chat prompt files and fails on a dash, semicolon, British spelling, stock sympathy line or a second question. It would have caught "I can see why".
