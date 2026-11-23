# Trial: an example-led prompt, on DeepSeek and on Claude

Date: 2026-11-23. A throwaway trial (branch `spike/example-led`, `c9b3b3d`, from stage 1's code) to find out what holds
MANI below 8: the model, the prompt, or both. Target: [muhammad's example conversations](target-conversations/).
Everything here: [2026-11-23-example-led-trial/](2026-11-23-example-led-trial/).

## What was tested

- **The prompt** (`mani-prompt.md`, about 2,900 words): the path (understand, name the core as a guess, offer the
  set, all its stages, back to the conversation with one next step), five moments to read (venting, "I don't know"
  twice, a no to the set, a real constraint, a belief in the way), what each reply does, the three styles, and three
  example conversations plus four off-path moments adapted from muhammad's targets. Safety word for word from stage 1.
  The route became a small reading of the moment; the rewrite pass was off. Two of stage 1's rules were dropped for the
  trial: "never write words for them to say to someone" and "never ask them to pick between things".
- **Seven people** (`people.md`): Pibi, and six from work: someone who wants to vent, someone who says "I don't know"
  twice, someone who says no to the set, a real staffing gap, review anxiety, a flat week. None of the six appears in
  the prompt's examples.
- **DeepSeek arm:** the real app in the browser (chat-tester on the trial backend), DeepSeek V4.1 Flash as today.
- **Claude arm:** the same prompt and framework guide, each reply written by a fresh Claude Sonnet agent, outside the
  app (the app's buttons and stage rules described in text). A probe of what a stronger model does with this prompt.
- **People** played by Claude agents; **reviews** by Claude Opus, blind to the arm, with the
  [rubric](target-conversations/rubric.md).
- **The reviewer was calibrated first:** blind, it scored muhammad's stage 2 Pibi chat 3.4 against his 3.6, exactly
  his on continuity, natural language, framework and progression.

## Scores (out of 10, blind)

| Conversation | DeepSeek | Claude Sonnet |
|---|---|---|
| 1. Pibi (Supportive) | 5.8 | 7.0 |
| 2. Credit taken, wants to vent (Directive) | 7.2 | 7.4 |
| 3. The certification, "I don't know" twice (Supportive) | 7.4 | 8.3 |
| 4. The teammate, says no to the set (Reflective) | 5.4 | 7.3 |
| 5. Two people short, a real constraint (Directive) | 7.0 | 7.4 |
| 6. The review (Reflective) | 7.2 | 8.1 |
| 7. A flat week (Supportive) | 7.7 | 7.7 |
| **Average** | **6.8** | **7.6** |

For reference: stage 2's Pibi chat, 3.4 from the same reviewer (3.6 from muhammad).

| Category | DeepSeek | Claude |
|---|---|---|
| Conversational continuity | 7.6 | 8.3 |
| Natural language | 5.7 | 6.6 |
| Framework execution | 6.1 | 7.3 |
| Understanding the user | 7.3 | 7.9 |
| Recognising contradictory evidence | 7.1 | 7.7 |
| Challenging distorted beliefs | 6.0 | 7.4 |
| Maintaining the style | 7.6 | 8.0 |
| Progression | 7.9 | 8.4 |
| Emotional exploration | 6.1 | 7.0 |

## Spend and calls

- **OpenRouter: $0.1148** of the $0.40 approved ($6.1332 before, $6.2480 after), the DeepSeek arm and one smoke-test
  message. 92 calls: 90 answered, 1 provider error and 1 silence cut, both answered on the retry; nobody got the fixed
  reply. About $0.0013 a turn; median 4.9 s, slowest tenth 10.3 s.
- The Claude arm and every review ran in Claude Code, at no OpenRouter cost.
- Between the stage 2 round and this trial, the key's usage rose $1.92 outside this session.

## What it shows

- **The prompt was most of the problem.** On the same model, Pibi went from 3.4 to 5.8, and progression from 2 to
  about 8. Every conversation ended somewhere concrete, and the off-path moments were mostly handled right: venting
  made room, "I don't know" got the pressure taken off, a no to the set was accepted and never pushed.
- **The model is part of it.** With the same prompt, Claude scored 0.8 higher on average, most in challenging beliefs
  (+1.4), framework (+1.2) and natural language (+0.9). DeepSeek's weakest conversations were the two hardest: Pibi
  (never offered the set) and the Reflective teammate (an interview that never concluded).
- **Neither reaches 9, and what holds both back is shared, so it is the design, not the model:**
  1. **The set reads like a form.** Every conversation that ran it said all five stage labels ("Step 2 is Name What
     Makes It Painful"), 8 of 8. The labels come from the instruction to say each stage's line.
  2. **Stages are filled in for them.** The start of the set fills in the stages the chat already answered
     (stage 1's decision in force), so steps 1 to 3 arrive in one message with MANI stating the thought. muhammad's
     target says Directive "should not shorten the framework by skipping stages or assuming their answers".
  3. **The reply shape is still a template:** say it back, add a meaning, ask, often an either/or question. 127 of
     193 lines of MANI's end in a question (DeepSeek 70 of 98, Claude 57 of 95).
  4. **Feelings get one line inside the set.** Shame or dread is named, then the next stage comes.
- **Pibi lost the set in both arms.** DeepSeek never offered it; Claude offered it and lost it by explaining it as
  "another way to see how your family is acting", which sounded like defending the family.
- **A flat week got no gentle check in either arm** on how low two weeks of "nothing feels worth it" goes; the
  prompt's safety rule raises safety only when their words speak of it.

## Limits

One run per conversation, one reviewer each: differences under about half a point are within their variation. The
people were Claude agents, more cooperative than real people. The Claude arm ran outside the app. The trial prompt is
not stage 1 or stage 2: it changes the prompt and drops the rewrite pass at once.
