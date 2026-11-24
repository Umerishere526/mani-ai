---
summary: Why Mani's wording stays constructed ("lands", "sideways", "isn't insane"): replays of one scenario across models, settings and prompts showed it is DeepSeek's own habit, which only naming the habits and a plain-talk prompt reduced.
failed:
  - "Tried writing the reply text before the analysis fields; failed because six replies scored the same (6.0 against 6.2) and the metaphors stayed"
  - "Tried temperature 0.8 and reasoning effort low; failed because the metaphor count and my scores did not move (5.7 against 6.2), and 'There's a tug in what you said' came back with low reasoning"
  - "Tried MiniMax M3.1 Flash alone and as the writer under DeepSeek; failed because it scored lower (5.8), brought back stock lines ('That's a lot to carry') and added a question it was told not to add"
  - "Tried Claude Haiku 5.5 and Meta Muse Ember; failed because neither beat DeepSeek (6.0 and 5.8): Haiku swapped verdicts for stock lines, Muse Ember wrote without contractions"
  - "Tried a generic repeated-word check; failed because over a 17-reply chat it flagged only topic words (anger, belief, snapping)"
  - "Tried an edit of the first habitual figure in a reply; failed as a whole fix because it would fire on 5 of 7 early replies, fixes one phrase per pass, left another habit in 3 of 5, and one edit made a worse verdict ('The answer is a bad daughter')"
---

# The wording is the model's habit, not the pipeline's

2026-11-23. muhammad believed DeepSeek on its own did not write like the Reflective chat he scored (68 points), so the
cause had to be our code or prompt.

**Our code is cleared.** The model's raw reply and the reply shown were identical in all 17 turns: no edit and no
spelling change touched them.

**One scenario, six turns, replayed blind** (the same six messages every time; one judge, my own, so differences under
about 0.5 are noise): the current setup 6.2 of 10, text-first schema 6.0, a 130-word plain prompt 6.3, temperature 0.8 and
reasoning low 5.7 each, MiniMax alone 5.8, MiniMax as writer 5.8, Haiku 5.5 6.0, Muse Ember 5.8. The metaphors ("lands",
"comes out sideways", "sits on top of", "closes the door") and the verdict lines ("isn't insane") appeared in every one.

**What did move.** A prompt that asks for contractions and plain description, names the habitual figures and gives hedged
examples took the metaphors from 7 to 4 in six replies, the verdict lines from 3 to 1, and the hedged readings from 1 to 7.
The plain short prompt hedged readings far more than the 5,700-word one, so the readings-as-fact fault is the part the prompt
controls. Listing a phrase in the prompt also worked for that phrase (the stock lines the file named were at zero).

**The money.** The client adds $20 of credit at a time. DeepSeek V4.1 Flash costs about $0.001 a turn; Gemini 3.8 Flash and
GPT-6.1 Terra at list price about $0.017 to $0.02, which is 15 to 20 times more. The OpenRouter API showed discounted prices
for them that the page did not, so read prices off the page.

**Open.** A check that names the habitual figures and edits them is the only mechanical option left; it needs to name every
figure in the reply at once, and it would fire on most replies. See [[the-model-copies-the-examples-2026-11-23]] for why the
examples in a prompt matter more than its rules.
