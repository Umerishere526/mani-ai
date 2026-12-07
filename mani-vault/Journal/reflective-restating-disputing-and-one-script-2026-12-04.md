---
date: 2026-12-04
summary: manasa's Reflective tests of the 2026-12-03 build (restating, a conclusion questioned too early, one script, no closing after "I'm not sure yet") traced to shared rules and a gap in the phases; fixed for every style, with a tighter code check on a line that hands their message back.
failed:
  - "Tried fixing the three faults in the Reflective style file only; failed because the faults are about quality, which every style owes alike (muhammad, 2026-12-04), and Lolly's conversations do all three in all three styles"
  - "Tried telling Reflective that a reply never opens by saying their message back; failed because acknowledging and paraphrasing is what Lolly's own replies do in every style, so the ban forbade her standard"
  - "Tried pasting her Reflective three-approach reply into the Reflective file as the example; not done because a test keeps her workplace options word for word in one style file at most, since the model copies examples across styles"
---
> Superseded 2026-12-06 — see [[echo-check-rewrites-made-restating-worse-2026-12-06]] (the tighter code check on a line that hands their message back, since removed)

# Reflective: restating, disputing before the framework, one script (2026-12-04)

manasa rated two Reflective chats 5/10 and 6/10 (`docs/client/messages/2026-12-04-reflective-*.md`, R258 to R261).
muhammad's ruling, after a first version that changed Reflective only: these are faults of quality, so the rules go in the shared prompts for every style, and each style keeps its own way of delivering them.

## What each fault came from

- **Restating before every question.** `phases.md` (understand) says "Each reply first adds something from what they
  just said ... then asks one question", and every style's Length line asks for two to four sentences. Lolly's own
  Reflective benchmark asks many questions alone ("Have you been able to tell him that you need more time to complete
  the work?"). The model filled the required line with their words. The repair in `check.py` only catches near-verbatim
  overlap, so a paraphrase passes.
- **A belief disputed in Phase 1** ("a missed deadline by itself wouldn't prove you can't handle more
  responsibility"). Nothing forbade it before the framework: "never dispute it here" lives in the ABCDE guide, which
  is sent only while the framework runs. Her Reflective Phase 1 does say "But saying yes every time seems to come at
  a price for you as well": it shows what the other choice costs, and never says the conclusion is wrong.
- **One script.** The two-or-three rule is in `phases.md`, but `mani.md` also says "introduce one", every Reflective
  practical example is a single step, and the person had asked how to say one thing.

## What changed

In the shared prompts, for every style:

- `phases.md`, understand: a reply may open by acknowledging or paraphrasing what they said, in Mani's own words,
  and the line then also gives something they did not say; a line that only gives their message back is left out,
  and the same opening shape is not used reply after reply. This replaces "Each reply first adds something ... then
  asks", which required a line before every question.
- `mani.md`: a conclusion they drew is never questioned until Mani understands what is behind it. Lolly's Directive
  line "Someone else's success does not establish your limitations" comes after the person said what happened and
  what she concluded, so it stays.
- `phases.md`, practical, and `mani.md`, cadence: with another person or a decision, two or three approaches go out
  together in one reply before they ask; "introduce one" is now said of habit steps only, where it contradicted this.
- `reply.py`: the reply's text may be empty when the question is enough.

In code (`check.py`): the check for a sentence that hands their message back now ignores word endings and holds the
opening line to half its meaningful words. Measured on manasa's two chats and Lolly's 46 exchanges in the style
files: 9 of manasa's 36 openings are named and none of Lolly's. A named line goes to the existing repair call.

## What is not settled

- The check sees shared words, so a paraphrase in new words passes: about three quarters of the openings in
  manasa's chats would still pass it. Those rest on the rule in the prompt, and wording rules for this fault have
  not held before ([[restating-is-not-reflecting-2026-10-12]]). Nothing here can promise it never comes back.
- Each named line costs one short repair call. Not seen in a live chat.
- The word "cost" may not appear in the understand section except in a "never": an older lesson, held by a test,
  from when the model asked "what does it cost you" turn after turn.

## The "I'm not sure yet" ending (R258), fixed for every style

After "I'm not sure yet" or "Feel the same" the conversation goes back to the practical phase, where only a reply
that gathers new steps could move it on. Someone who answered the follow-up with "it's too soon to tell" added no
step, so nothing could close the conversation, and the prompt there says never to recap the plan. Now a reply that
marks them settled with nothing open (`ready_to_conclude`) in that state is the conclusion: it names the steps or
words they chose and what they said helped, and how they feel is not asked again. muhammad chose to fix it in all
three styles, since the gap is in `phase.py` and not in any style's wording.
