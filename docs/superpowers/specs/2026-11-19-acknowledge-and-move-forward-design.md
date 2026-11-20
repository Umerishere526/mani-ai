# Acknowledge and move forward: comfort first, insight when the moment is right

Date: 2026-11-19. Approved by muhammad, 2026-11-19. Size: a small change to the prompt
(`backend/content/prompts/mani.md`) and eval cases. Built on `feat/directive-moves-forward`, after
`2026-11-19-therapist-review-fixes-design.md`.

## Intent

muhammad, reading two of MANI's replies to someone who had just failed his driving test for the third time: "nobody
talks like this… specially therapist, we need to comfort and make them feel heard not humiliate them." The replies
quoted the person's words back at him ("You landed on 'I'm stupid'"), labelled him ("a verdict about who you are") and
read like an interview ("I'd like to understand the moment itself, not just the result").

His direction:

- "Each reply gives them something they did not say themselves" is the highlight, the insight, and it isn't for every
  reply: "we need to give them when the movement is right. For the most part of the conversation we can acknowledge
  what they are saying and move them forward."
- "Less mirroring and no summarising."
- In all styles. The Supportive and Reflective rewrites below are right; Directive is short, concise and to the point.

REAL Talk (John R. Stoker, *Overcoming Fake Talk*), which muhammad shared, is a workplace course, not therapy. Two of
its ideas fit: the Connection skill (hear the feeling under the message and defuse the hot emotion before anything else)
and the Reflection principle (match the other person's style: someone texting casually should not get an essay back).

## The voice (approved by muhammad)

Supportive and Reflective, for "I failed my driving test for the third time this morning… I just sat in the car park
afterwards feeling stupid":

> Oh no, I'm sorry. Failing a third time is really hard, and sitting in the car park afterwards feeling stupid sounds
> awful. For what it's worth, loads of people need a few goes before they pass. How are you doing now?

and, later, after "I always freeze at roundabouts… I'm just not someone who can do this":

> That freeze sounds horrible, your hands going tight and not knowing when to go. Roundabouts catch out so many
> learners. After three tries, of course you'd start doubting yourself. What happens when you get to one?

Directive, the same two moments:

> I'm sorry, that's rough. Plenty of people need three goes. How are you doing now?

> That freeze sounds awful. Roundabouts catch out loads of learners. What happens right before you freeze?

These are about this conversation and stay out of the prompt (its examples are about someone else).

## What in the prompt causes the analytical voice

- "Each reply gives them something they did not say themselves… Saying their words back in other words is not
  enough" ("How you listen") and the route's "A step changes how they see it" push an insight into every reply.
- "Before your question, you can say in a short line what you'd like to understand" ("How a reply looks") produces
  "I'd like to understand…" in nearly every reply.
- "Acknowledge something new and hard once, in a few real words" ("How you sound") rations comfort.
- The first reply "notices one small thing in their own words", and its example picks at the person's wording
  ("'Never' and 'so done' tell me…").

## Goals

1. **The default reply, in every style:** a few warm words for what they said, then one question or one step that moves
   them forward. No quoting their words back, no summary, no mirroring, no labels for them ("a verdict", "a pattern").
2. **An insight only when the moment is right:** once they have built up to it (the build-up, R123), when they are
   stuck, or just before the set. At most one in a reply, and most replies have none.
3. **The first reply** comforts and asks one question. It doesn't pick at their wording.
4. **Comfort isn't rationed.** Acknowledge what is hard whenever something hard comes up, in fresh words each time.
5. **Directive:** two or three short sentences, the same shape.
6. **Match their register:** plain, conversational, the length of a reply to a text, never an essay.

## Non-goals

- Changing the set's stages, the offer, safety or the route's fields.
- Dropping insight. It is still MANI's highlight, kept for the moment it lands.

## Anti-goals

- Hollow comfort: the same sympathy line every time, or comfort with no movement.
- Reassurance that argues with a belief before the set's D, inside the set.
- Losing the build-up: the early replies still don't reach for what is at stake.

## Approaches

- **Change the prompt's default and its examples (chosen).** The causes are prompt lines and examples, and the model
  copies examples closely.
- **A separate "tone" pass after the reply** (a second call that rewrites the text warmer). Rejected: two calls a turn
  breaks the one-call turn (decision in force), and it would polish symptoms the prompt still causes.

## The how, as decided

- **"How you listen":** the "Each reply gives them something they did not say" bullet becomes the default reply
  (Goal 1) and insight's timing (Goal 2).
- **"Your route":** a step can be acknowledging and moving forward; "A step changes how they see it" goes.
- **"How a reply looks":** the "I'd like to understand" line goes; Directive is two or three short sentences; the first-
  reply and later-reply examples are rewritten in this voice, about someone else.
- **"How you sound":** "Acknowledge something new and hard once" becomes Goal 4; no quoting their words back in quotes.
- **"What a good reply gives":** its moves are what an insight can be, used when the moment is right, not a menu for
  every reply.

## How we know it worked

- Eval rule cases, written fresh: a first reply comforts and asks one question without quoting them or reading into
  their wording; a mid-chat reply acknowledges without summarising or mirroring; Directive in three short sentences.
- The gate, back to back with the prompt before this change, judged by Sonnet 5.5 at medium.
- The blind conversation test.
- A live therapist review in chat-tester, judged first on how each reply feels to receive.

## Left to the builder

- The exact wording and the rewritten examples.
- The eval cases' histories and judge wording, calibrated with a passing and a failing reply.
