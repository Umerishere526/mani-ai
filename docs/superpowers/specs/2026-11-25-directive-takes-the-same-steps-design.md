# Help they didn't ask for waits for the same understanding in every style

2026-11-25. Approved by muhammad in conversation (approach A). A small change.

## Intent

In muhammad's Directive birthday chat (wife's birthday on the day of his investor meeting), Mani gave advice at its
fourth reply and closed at its fifth. It never asked what missing the birthday meant to him, said "letting her down"
twice, and every question pointed at the situation ("Have the two of you talked?", "What would she want to hear?").
The overseer passed every turn. His Reflective chat of the same story stayed with the feeling for eight replies.
muhammad: Directive should follow the same cadence as Supportive and Reflective, direct and concise; it moves to the
solution instead of understanding the person and exploring the emotion.

The path he approved, after "that i will miss her birthday!":

> "Missing it is what's getting to you. What goes through your mind when you picture the day without you there?"
> (he: she'll be disappointed, and as her husband I should be there)
> "You feel you should be the one there for her. What do you think would happen if you weren't?"

then the offer on that belief, or one idea when he asks for help. (The concrete "what do you think would happen" replaced
"what would it say about you", which the shared prompt lists under Avoid as a leading question; muhammad agreed.)

## The root cause

The shared prompts disagree about when unasked help may come. The writer's §3.8 says "Not before you understand what
happened, what it is doing to them and what they want"; the writer's practical-suggestion paragraph and the overseer's
no-labeling list both set a lower bar, "said back what they are going through". Directive said back one guess he
confirmed, cleared the lower bar, and the overseer passed the advice. Directive's examples lean to the situation and
none stays with a feeling, so the model had nothing to copy for the slower path.

## Goals, non-goals, anti-goals

- Goal: in every style, help they didn't ask for waits until Mani understands what happened, what it is doing to
  them, what it means to them and what they want; the writer and the overseer hold the same bar.
- Goal: Directive's file shows, in its own wording, staying with a feeling and asking what it means.
- Non-goal: any change to `voice-supportive.md` or `voice-reflective.md` (muhammad: "please don't change the
  supportive and reflective"). They read the same shared bar, which they already meet.
- Non-goal, seen and left alone: the overseer passing "letting her down" twice; the chat closing right after one
  practical step without asking how he feels.
- Anti-goal: Directive turning long, cushioned or into a string of questions; help withheld when they ask for it;
  Supportive or Reflective changing in what they do.

## Approaches

- **A. One shared bar (chosen).** The three shared statements of when unasked help may come say the same thing;
  Directive's voice file gets only wording (two example lines). Keeps the one-root decision: styles differ only in
  wording. Cost: the shared overseer and writer reach Supportive and Reflective, so one replay of each confirms they
  don't move.
- B. A steps rule in Directive's file and a pacing line in the overseer's Directive drift bullet (first approved,
  withdrawn): breaks the decision that a voice file holds only wording and that advice is not a style matter.
- C. Only Directive's two example lines: smallest, but nothing catches a rushed reply.
- Code pacing: rejected, because code pacing Directive's questions failed on 2026-11-24 and muhammad ruled against
  it ([[directive-voice-attempts-2026-11-24]]).

## The text, as approved

1. `backend/content/prompts/mani-chat.md` §3.8, the sentence "Not before you understand what happened, what it is
   doing to them and what they want, unless they ask for help." becomes "Not before you understand what happened, what
   it is doing to them, what it means to them and what they want, unless they ask for help."
2. `backend/content/prompts/mani-chat.md`, under "A practical suggestion", "Unasked, an idea waits until you have said
   back what they are going through." becomes "Unasked, an idea waits until you understand what happened, what it is
   doing to them, what it means to them and what they want." (the same bar, so the writer holds one).
3. `backend/content/prompts/overseer.md`, the no-labeling bullet "gives unasked advice before Mani has said back what
   they are going through." becomes "gives unasked advice before Mani understands what happened, what it is doing to
   them, what it means to them and what they want."
4. `backend/content/prompts/voice-directive.md`, for the person who keeps saying yes at work, before "A tentative
   reading":
   - Staying with a feeling they named: "You said you dread Monday mornings. What goes through your mind when you
     picture walking in?"
   - Asking what it means to them: "You feel you have to say yes. What do you think would happen if you didn't?"
   The file's last line becomes "These lines are about someone else. Never reuse their words or their details, and
   don't copy their shape every time." muhammad's first replies and other lines are unchanged.
5. `backend/PORT-STATUS.md`, Decisions in force: "**In every style, help they didn't ask for waits until Mani
   understands what happened, what it is doing to them, what it means to them and what they want; the writer and the
   overseer hold the same bar.** Because in muhammad's birthday chat Directive gave advice at its fourth reply and
   closed at its fifth, never asking what missing it meant to him (2026-11-25)."

## Check

- Tests: the writer's two statements and the overseer's hold the same bar, and the low bar is gone from all three.
  The existing pin of "an idea waits until you have said back what they are going through" moves to the new words.
- Reseed the prompts, restart the backend, then replay the birthday story in Directive, Supportive and Reflective, and
  the friend and brother stories in Directive. A fresh reviewer reads them blind against muhammad's Reflective
  birthday chat and the earlier replays. Not evals.

## Left to the builder

Test names; where the decision sits among the decisions on help and practical ideas.
