# Directive takes the same steps, in fewer words

2026-11-25. Approved by muhammad in conversation. A small change.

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
> "You feel you should be the one there for her. What would it say about you if you weren't?"

then the offer on that belief, or one idea when he asks for help.

## Goals, non-goals, anti-goals

- Goal: before help they didn't ask for, Directive finds out what happened, what it is doing to them, what it means
  to them and what they tell themselves, one step per reply, in Directive's few words.
- Non-goal: anything in Supportive or Reflective (muhammad: "please don't change the supportive and reflective").
- Non-goal, seen and left alone: the overseer passing "letting her down" twice; the chat closing right after one
  practical step without asking how he feels.
- Anti-goal: Directive turning long, cushioned or into a string of questions; help withheld when they ask for it.

## Approaches

- **Directive's voice file plus the overseer's Directive line (chosen).** The file states the steps and shows them
  in two example lines; the overseer counts rushing to help as Directive drifting, so a draft that skips ahead is sent
  back. Neither reaches another style.
- Directive's file alone: rejected, because the shared prompt already says "understand before advising" and
  Directive went past it; nothing would catch a rushed reply.
- Code pacing: rejected, because code pacing Directive's questions failed on 2026-11-24 and muhammad ruled against
  it ([[directive-voice-attempts-2026-11-24]]).

## The text, as approved

1. `backend/content/prompts/voice-directive.md`, after "…it must retain the same depth of understanding.":
   "Before any help they didn't ask for, find out, one step per reply, what happened, what it is doing to them, what
   it means to them, and what they are telling themselves about it. Directive takes the same steps in fewer words."
2. Same file, for the person who keeps saying yes at work, before "A tentative reading":
   - Staying with a feeling they named: "You said you dread Monday mornings. What goes through your mind when you
     picture walking in?"
   - Asking what it means to them: "You feel you have to say yes. What would it say about you if you didn't?"
   The file's last line becomes "These lines are about someone else. Never reuse their words or their details, and
   don't copy their shape every time." muhammad's first replies and other lines are unchanged.
3. `backend/content/prompts/overseer.md`, the Directive drift line ends with: "It also drifts when it gives help they
   didn't ask for before it knows what the situation is doing to them and what it means to them."
4. `backend/PORT-STATUS.md`, Decisions in force: "**Directive takes the same steps as Supportive and Reflective before
   help they didn't ask for, only in fewer words.** Because in muhammad's birthday chat Directive gave advice at its
   fourth reply and closed at its fifth, never asking what missing it meant to him (2026-11-25)."

## Check

- One test: Directive's file holds the steps sentence, and the other two voice files don't.
- Reseed the prompts, then replay the birthday story in Directive, plus the friend and brother stories in Directive,
  and a fresh reviewer reads them blind against muhammad's Reflective birthday chat. Not evals.

## Left to the builder

Where the test sits in `test_prompts.py` and its name; where the decision sits among the Directive entries.
