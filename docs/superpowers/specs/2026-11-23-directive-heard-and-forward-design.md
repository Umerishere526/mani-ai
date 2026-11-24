# Design: Directive that makes the person feel heard and still moves forward

Date: 2026-11-23. Approach A approved by muhammad ("Go for A first, we will test it like we just did and if it's
lacking then we will do B"). On `feat/framework-as-chat`. Directive's file only; Supportive and Reflective are not touched.

## Why

The scored Directive chat of 2026-11-23 (20 replies; the trace is in thread `ffdf2046-921d-41c8-8036-01ec86fc4330` of the
local database) scored lowest on emotional exploration (5.3 of 10), challenging distorted beliefs (5.8) and recognizing
contradictory evidence (6.3). muhammad's words: in Directive we still give practical support and steps, but the
improvement is to understand the user, make them feel heard and let them know what we hear and that we are with them, stay
present and engaging, offer help to move the cadence forward, explore the emotions by staying with them and exploring each
emotion, and challenge their distorted beliefs. The client's own words (2026-11-19): Directive wants to feel "heard,
understood, and helped", without repeated summaries.

## What the trace and the files show (root causes)

- Emotions: in 20 replies Mani named a feeling in its own words once ("stings") and asked about one once. The file only asks
  for "a few words" on the first reply, its "something real" list has no "name the feeling", and "what it means to them"
  pulls to the belief at reply 2. "Pushing back on self-judgment" taught "isn't being stupid" and "it isn't weird".
- Told conclusions: Directive's file carries `main`'s long example reply ("Being a good sister doesn't mean saying yes every
  time. You can care about her and still have limits. Her needing help is one thing…"), three told conclusions in a row; the
  test that bans such lines covers only Supportive and Reflective.
- Beliefs and evidence: the dispute stage is never answered "while they say they're not convinced"; Mani moved to E after
  "not completely, but it still feels true". D asks for evidence once, then asks for the verdict ("does it still hold").
- Buttons: the `options` rule allows possible answers to any question, so "what does it say about you?" produced three
  self-criticisms never said.
- Style: stage openings are marks ("That's a clear activating event.") against the rule never to mark what they say, and a
  close of three orders.

## What changes (mani-directive.md only)

1. **Heard first.** Every feeling they name or show gets a plain word from Mani, specific to their situation, before anything
   else. One feeling per reply is asked about, openly; several are taken one at a time, strongest first. A feeling is never
   argued with or called wrong.
2. **The shape of a reply: a feeling heard, one thing that moves forward, one question,** three or four short sentences at
   most (the Decision "Directive replies are brief" stands). The forward thing is a maybe or an offer, never a conclusion
   about them. What something says about them is never asked.
3. **Examples.** The stacked long example goes; four short Directive examples show a feeling heard, a feeling stayed with, and
   a way in.
4. **Dispute.** Ask, never tell. More than one piece of evidence before moving on; a dismissed piece stays in view as a
   question; D is not answered while they say "not completely", "not convinced" or "it still feels true". At E a hedged new
   belief is taken as true and carried into the step.
5. **Buttons.** Only on concrete questions (what happened, who, when, what they would say or do next), in their words, with
   "I don't know yet" allowed; never on questions about feelings, beliefs or what something says about them.
6. **Stage openings and the close.** A stage opens with one sentence of what Mani heard, never a mark; a step is a maybe, never a
   run of orders; when it is settled Mani answers in one warm sentence that it is with them.

## Not changed

The length decision, the flow (next step, then feelings, then the close), the safety section, the frameworks' files, the other
two styles, the model and its settings.

## Approaches

- **A (picked):** rewrite what the sentences do inside the same length. Cheapest; checked by replay and a live chat.
- **B (next, if A is thin):** A plus one more sentence for emotional moments (four, five for an offer). Changes the length
  decision; risk of drifting toward Supportive.
- **C (dropped):** code checks for told conclusions or stage moves. Phrase checks have not held up in this project.

## Testing

Prompt tests for each rule; a blind replay of the scenario's early messages, old against new; then muhammad's live Directive
chat, scored on the same categories as before.
