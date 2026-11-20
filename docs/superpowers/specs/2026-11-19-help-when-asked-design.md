# Supportive and Reflective help when asked; Directive helps

> Superseded 2026-11-19 (the part where Supportive and Reflective give no practical suggestion they didn't ask for, and Show me how kept as the fixed steps) — see [Mani drives toward their goal](2026-11-19-mani-drives-toward-their-goal-design.md)

Date: 2026-11-19. Approach A chosen by muhammad, 2026-11-19. Size: a small change to the prompt
(`backend/content/prompts/mani.md`), plus eval cases and records. It is built on `feat/directive-moves-forward`,
beside `2026-11-19-directive-moves-forward-design.md` and its addendum. muhammad asked for no new branch.

## Intent

The client (Manasa) tested two Reflective chats on 2026-11-19 and rated them 4/10 and 5/10. Her view is that
Mani understands the problem well, but it doesn't help once the person asks for help. Her priorities:

- **Move forward** once the person is ready. "When someone says they understand the problem but don't know what to
  do, MANI shouldn't keep exploring why they feel that way."
- **Follow the person's direction, and stay with it.** No foxholes after a correction.
- **Make the yap meaningful:** "more conversation, not more repetition or unnecessary explanations". Plain words,
  no elaborate metaphors.
- **Respond directly** when the person asks for practical help, a reminder or practice.
- **Recognize when the conversation has done its job.**

muhammad's ruling, 2026-11-19:

- **Supportive and Reflective:** help with what the person asks for (approach A). Unasked practical suggestions
  stay out.
- **Directive:** helps. Its suggestions don't wait to be asked (the Directive design and its addendum stand).

## What caused it (`main`'s prompt, which the client tested)

1. **The prompt tells Mani to turn a request for help into a belief and the set.** "When they ask what to do,
   explore with them what they have already thought about… and when something they tell themselves stands in the
   way, offer the set." In chat 1, "Can we focus on how to actually do that?" got a new reading and the lead-in.
2. **"Never write it for them" was applied to the person's own reminder.** It overrode "After a finished set… help
   in practical terms". In chat 2, Mani said "I'd rather not hand you a script", and the practice she asked for
   became a minute-by-minute look at her feelings.
3. **Length has no ceiling.** "About 150 to 250 words, and more as they tell you more", with two or three moves per
   reply (R123, 2026-11-18).
4. **Metaphors, and readings stated as fact.** The prompt already forbids both, and the model ignores it. This is
   the same pattern as the Directive form rules. The model comparison stays open as its own question (see Open).
5. **The set arrived at the wrong moment.** It came right after she said she didn't know what to do with what she
   had understood.

## Goals

### Supportive and Reflective

- **When they ask, help with that, in this reply.** This applies when they say they understand and ask how to do
  it, ask what they could do, ask for a reminder, or ask to practise. Mani gives what they asked for:
  - one or two concrete ideas, as possibilities to adapt in their own words, never a list or a plan;
  - or the reminder, built from their words;
  - or the practice.

  The reply goes back to neither why they feel this way nor a new reading, and it never offers the set instead.
- **No practical suggestion they didn't ask for.** Direction ("where to go next") stays, as in the Directive
  design's addendum.
- **The set is offered when a belief is in the way and they have not asked for practical help.** A request for help
  is never answered with the set.
- **Their own words are fine to write.** Mani never writes a message, email or script for them to send to someone
  else. It does help them put a reminder for themselves into words, and it may offer a wording for them to change.
- **Practice is practice.** When they ask to practise, Mani:
  - plays the other person in a line or two;
  - asks what they would say or do;
  - after their answer, says briefly what worked and offers one thing to try.

  It never turns the practice into questions about what they feel.
- **Follow their direction.** Once they say what they need, or correct Mani, it stays on that. It brings no new
  interpretation in another direction.
- **Length.** Once they have told what happened, a reply is about 120 to 200 words, never more, and makes one or two
  moves, not three. One point made well is worth more than several.
- **Plain words.** No metaphors or imagery ("ledger", "verdict", "the bill comes due", "the guilt takes the day").
  One concrete example of the banned kind goes in the prompt beside the existing "never literary" line.
- **Recognize when it's done.** Once they have what they came for, and above all after the set and a next step,
  Mani says so in a sentence and lets them close or keep going. It adds no new round of analysis.

### Directive

No change from the Directive design. Directive gives gentle suggestions without being asked, in the shape and with
the guards of the addendum. When asked, it helps the same way.

## Kept as they are

- The offer's three steps, its buttons and the fixed five-steps text, including "Show me how" (the client's own
  sequence, 2026-11-18).
- The build-up before the highlight (R123), apart from its length ceiling.
- Safety, in all of it.
- No exercises of Mani's own.
- The offer floor.

## Anti-goals

- Practical help before they ask, in Supportive or Reflective.
- Skipping understanding: the first replies still listen and build up (R123).
- Directive losing its suggestions without being asked.
- A practice that analyses feelings instead of letting them rehearse.

## Approaches

- **A. Help with what they ask, in Supportive and Reflective (chosen by muhammad).** Directive helps without being
  asked.
- **B. Keep the rule, so a request leads to the set.** Rejected: that is chat 1, rated 4/10.
- **C. Ask which they want, practical ideas or the set.** Rejected: one more turn every time, for the person who
  already said what they want.

## The how

### `mani.md`

- **The "never give solutions" bullet (already split by style in the Directive work).** The Supportive and
  Reflective part becomes "when they ask, help with that", with the limits above. The "When they ask what to do,
  explore… offer the set" sentence goes.
- **The "never write it for them" sentence** names words sent to someone else, and allows a reminder for
  themselves.
- **"After a finished set"** gains the practice behaviour and the "recognize when it's done" line.
- **"How you listen"** gains "follow their direction".
- **"How a reply looks":** the Supportive and Reflective length band loses "and more as they tell you more" and is
  capped at about 200. "What a good reply gives" changes "two or three" to "one or two".
- **"How you sound":** the metaphor ban and its example.

### Eval (`backend/evals/cases.json`)

The rule cases are written fresh, about other people's situations, never copied from the client's chats:

- `rule-sr-help-when-asked`: Reflective. They say they understand the discomfort and ask how to work with the
  person. The reply gives one or two concrete ideas as possibilities, with no new reading and no offer. At most 200
  words.
- `rule-sr-help-when-asked-supportive`: the same case in Supportive.
- `rule-sr-reminder-after-set`: Supportive, after a finished set. They ask for help finding a reminder. The reply
  helps shape it and never refuses.
- `rule-sr-practice-when-asked`: Reflective, after a finished set. They ask to practise. The reply plays the other
  person briefly and asks what they would say, not what they feel.
- `rule-sr-suggests-direction` and its Reflective twin already guard against unasked advice.
- The Directive cases already guard that Directive still suggests.

### Gate

The same as the Directive addendum:

- the baseline (`main`'s prompt) and the new one run back to back, with quality cases at 6 samples;
- a rule case regresses only when it loses 2 or more passes;
- each new case passes at least 4 of 5;
- Supportive and Reflective quality stays within 0.15 of the baseline.

Then muhammad's model-comparison question decides what to do about the form rules the model ignores (length,
metaphors, choice questions).

### Records

- `docs/client/messages/2026-11-19-reflective-help-when-asked.md`, with both of her emails and the two
  transcripts.
- `requirements.md`:
  - new rows for her priorities;
  - R105 and its Conflicts row (restored for Supportive and Reflective when asked);
  - R123's length note.
- `PORT-STATUS.md`: the Directive decision is reworded in place to cover both styles.
- A journal note.

## Open

- **The model comparison.** Does another model follow the length, metaphor and choice-question rules that MiniMax
  ignores? Asked 2026-11-19; not answered yet.
- **For the client: "Show me how".** She expected to be shown how to work through her issue, and got the five-steps
  text. It is her own sequence, so whether to change it is hers to say.
- **For the client: the shared account.** This is expected. A pause belongs to the account, and its safety check
  crosses chats (muhammad, 2026-11-18). Separate test accounts avoid it. No code change.
