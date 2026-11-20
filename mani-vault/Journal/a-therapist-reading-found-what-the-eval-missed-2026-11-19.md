---
type: journal
date: 2026-11-19
tags: [journal, review, eval, prompt, chat-tester, playwright]
summary: "Reading live chats as a therapist, turn by turn in chat-tester, found invented details, stages that make people repeat themselves and an unprompted refusal that the eval never flagged."
failed:
  - "Tried judging MANI only through the eval; failed because it never flagged invented details, a refusal nobody asked for, or set stages that make the person repeat themselves"
  - "Tried a covered-stage example that said the belief back; failed because it showed the very thing the rule forbids, and the model copies examples"
  - "Tried a gate run while this machine lost its connection to OpenRouter; failed because 187 of 309 calls were ConnectError and the numbers meant nothing"
---

# A therapist reading found what the eval missed (2026-11-19)

muhammad asked whether the scores were mine or the eval's. They were the eval's: Sonnet 5.5 judging single replies
and whole driven chats against our own checks. He asked for MANI to be read the way a therapist would, live, and
improved from that.

## How it was done

- chat-tester on the local backend, driven by Playwright from a scratch virtualenv (not the repo), attached over
  Chrome's remote debugging port so the window stayed open on muhammad's screen between turns.
- A fresh account per run; Claude played the person the way Manasa tests (natural, mid-length, pushing back on
  repeats). After each reply: what works, what doesn't, a score, and a better reply in MANI's voice, saved as it went.
- The reviews: `docs/reviews/2026-11-19-maid-of-honour-reflective.md` (18 replies, 7.1/10) and
  `docs/reviews/2026-11-19-eulogy-supportive.md` (8 replies, 8.3/10, with a short third run through the set).
- muhammad's AXe is an iOS simulator driver, not a browser tool; it would suit the same review on the mobile app.

## What the first reading found that no eval case caught

1. **Invented details:** "the silence has lasted weeks", "twenty-two years" (twice), "she told you".
2. **Set stages that make the person repeat themselves:** in Supportive and Reflective the prompt said to give back
   what was understood and ask them to confirm. She answered "I told you already". The client's own sequence document
   never does this.
3. **A refusal nobody asked for:** "I'm not going to write the message for you" after "how do I bring it up?".
4. **The set offered on top of relief**, with nothing said about the relief.
5. **No relating at all** in 18 replies, though the client's own example relates ("that can happen with anybody").

All five were fixed in the prompt and one route field (`related`); see
`docs/superpowers/specs/2026-11-19-therapist-review-fixes-design.md`. In the second reading four of the five were gone
or much better. Stage B now goes one layer further; stages A and C still ask for what was already said.

## Lessons

- **The eval measures our rules; a reader measures the person's experience.** An invented age or a refusal of an
  unasked request breaks trust and passes every check we had. Read real chats as the person would, before trusting a
  score. Then turn what the reading finds into eval cases, as was done here.
- **The client's documents settle more than we ask them to.** Her sequence document already showed how a stage should
  be asked and that MANI relates. Read her examples for behaviour, not only for wording
  (muhammad, 2026-11-19: take the intent of her documents, not the letter).
- **Examples in the prompt are copied closely.** The relief offer came out as the prompt's example almost word for word,
  and an example that broke its own rule would have taught the break.
- **Check a gate run's failed calls before reading its scores.** A network outage looks like a collapse of the
  prompt: 21 of 225 rule cases passed because 187 calls never reached the model.

## Related

- [[mani-circled-one-subject-and-had-no-route-2026-11-19]], the route design these fixes build on.
- [[loops-came-from-the-host-the-guard-and-memory-2026-11-18]], the earlier lesson that the single-reply eval misses
  what only a whole chat shows.
