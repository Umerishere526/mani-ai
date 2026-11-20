# What the therapist review found: fixes

Date: 2026-11-19. Approved by muhammad, 2026-11-19. Size: a small change, to the prompt
(`backend/content/prompts/mani.md`) and one field of the route (`backend/mani/chat/reply.py`). Built on
`feat/directive-moves-forward`, after `2026-11-19-mani-drives-toward-their-goal-design.md`.

## Intent

muhammad asked for MANI's replies to be reviewed the way a therapist would, in a real conversation, not by the eval.
The review (`docs/reviews/2026-11-19-maid-of-honour-reflective.md`, 18 replies, average 7.1/10) found MANI strong on
reframes, help when asked and practice, and weak in five places. This change fixes those five.

## What the review found, and what the client's own documents say

1. **It invents details:** "the silence has lasted weeks", "twenty-two years" (twice), "she told you", "in one
   afternoon". None of it was said.
2. **Stages the chat already covered make the person repeat themselves.** In Supportive and Reflective, the prompt says
   to give back what was understood for the stage and ask them to confirm it. The person answered "I told you
   already". The client's sequence document (2026-11-18) never does this: each stage is a short acknowledgment and the
   next question ("That is a clear activating event. Now, pinpoint 'B'…"). R110 (each letter asked, even when the chat
   touched it) still holds.
3. **It refused a request nobody made:** "I'm not going to write the message for you", after "how do I bring it up?".
4. **It offered the set right after relief** ("I feel a bit lighter just having a plan") without marking that first.
5. **It never related** in 18 replies (the blind conversation test: 3 of 12 chats). The client's own example relates:
   "Yes, that can happen with anybody. Life can be like that."

## Goals

1. **No invented details.** Never add an age, a number, a length of time or an event they didn't give, and never
   work one out from what they said.
2. **A stage the chat already covered, in every style:** a few words that show it landed, then the stage's question,
   going one layer further than what they already said. Never say it back and ask them to confirm it. A asks for one
   moment, not a list of everything that happened.
3. **Refuse to write words only when asked for words.** When they ask for words to send, say plainly that you won't
   write them and help them think it through, as today. Otherwise, never mention it.
4. **After relief, mark it first.** When they say they feel lighter, clearer or have a plan, say what that means in a
   sentence before anything else. An offer of the set then comes as a choice they can leave for another day.
5. **Relating is owed until it has happened.** The route gains `related`: whether MANI has related yet in this
   conversation (said a feeling like theirs is common, or given an example about other people). The model writes it
   and gets it back each turn; code never acts on it. While it is false and they have told what happened, relating is
   owed where it fits.

## Non-goals

- Any code rule on when to relate, offer or move.
- Changing the stages, their lines or the client's buttons.

## Anti-goals

- Relating as a stock line, or relating in the first reply or right after something painful.
- A stage asked so briefly it loses what the chat already gave it.

## Approaches

- **The changes above (chosen).** Prompt lines plus one route field, each aimed at one finding.
- **Relating from a code fact** ("you haven't related yet") — rejected: code would be pushing a move, which the route
  design keeps out of code (muhammad, 2026-11-19: moving the conversation is the model's job).
- **Relating by wording alone** — rejected: three rounds of wording stalled at 6 to 7 of 12.

## How we know it worked

- Eval rule cases, written fresh about other people: no invented detail (a history that invites one, such as "friends
  since we were eleven"); a covered stage in Reflective that doesn't restate and confirm; relief marked before an offer.
- The gate, back to back with the prompt before this change, judged by Sonnet 5.5 at medium.
- The blind conversation test: relating above the baseline's 5 of 11, the other checks not worse.
- Another live therapist review in chat-tester, a new scenario in Supportive, scored per reply and compared with 7.1.

## Left to the builder

- The exact prompt wording and where each line sits.
- The eval cases' histories and judge wording, calibrated with a passing and a failing reply.
- The second review's scenario.
