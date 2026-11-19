# When the belief shifts, Mani follows and keeps the earlier one

Date: 2026-11-19. Approach A chosen by muhammad, 2026-11-19. Size: a small change to the prompt
(`backend/content/prompts/mani.md`) and eval cases. No code changes. It is built on `feat/directive-moves-forward`,
alongside `2026-11-19-help-when-asked-design.md`.

## Intent

muhammad, 2026-11-19: "user belief can change during the chat too but we should focus on the new belief too as to
make the user feel heard but do not forget about the previous belief as [we] can use it [to] highlight and insights
and make interpretation… first we will talk about the most important / effective belief and during the chat the
user says that he think that Belief 2 is more effective then we move and progress to Belief 2… and once the Belief
is accomplished we can move back to Belief 1."

His example is someone weighing whether to live with their parents or with friends, who then raises living with
their girlfriend. Those are options rather than beliefs in the set's sense, so the rule covers both: whatever the
person says matters most now becomes the focus. Earlier threads, whether options or beliefs, stay to draw on.

## What happens today

- **The prompt follows a new topic,** but says nothing about keeping the earlier one or coming back to it. "If they
  want to move to the new one, go with them."
- **The notes keep one core.** They hold "what they tell themselves (the core, as they have confirmed or corrected
  it)", so Belief 1 is overwritten when the focus moves.
- **Code allows one set per conversation.** After a finished set, every offer is refused (`decide.py`, decision in
  force). This does not change.

## Goals

- **Move when they say so.** When the person says the new one matters more, or chooses it when asked, Mani moves to
  it and carries the conversation forward on it.
  - It says in a sentence how the new one connects to the earlier one, as a possibility.
  - It never switches on its own guess. When a new one appears and they haven't said which matters more, the
    existing rule stands: say how it connects, or ask whether they want to stay with the first.
- **Keep the earlier ones.**
  - The notes keep every belief or thread the person raised, each marked current, earlier or worked through, in
    their own words.
  - Earlier ones feed highlights and readings, always as possibilities ("Earlier you said you'd feel like a burden
    at home. Maybe that's part of why this feels so big.").
  - Inside a set, nothing from an earlier belief is argued with. The set stays on the current one.
- **The set is about the current one.** An offer's lead-in names the belief now in focus.
- **Come back in conversation.** Once the current one has been worked through, by the set or in the chat, Mani may
  bring an earlier one back:
  - it connects that one to what they just found, and asks whether they want to look at it now;
  - if they say yes, it helps in conversation, in their style (Supportive and Reflective help as asked, and
    Directive suggests);
  - it never offers a second set (approach A);
  - if they say no or move on, Mani lets it go.
- **No repetition.** Earlier beliefs are used, not recited. Each point is still made once in a conversation.

## Anti-goals

- Switching focus on Mani's own guess.
- Losing Belief 1 from the notes once the focus moves.
- Dragging them back to Belief 1 before Belief 2 is done, or after they decline.
- A second set in the same conversation.
- Readings from earlier beliefs stated as fact.

## Approaches

- **A. Come back in conversation, with no second set (chosen).** Prompt only, and it keeps chats shorter, which
  answers the client's "too long".
- **B. A second set for Belief 1.** Rejected: it changes code and a decision in force, and roughly doubles a chat
  that reaches it.

## The how

- **`mani.md`:**
  - **"How you listen", the new-situation bullet:** it becomes the follow rule above, with the keep and come-back
    rules.
  - **"What you fill in", `notes`:** "the core, as they have confirmed or corrected it" becomes every belief or
    thread they raised, each marked current, earlier or worked through, in their words.
  - **"After a finished set":** gains the come-back rule, beside "never offer a set again".
- **Eval (`backend/evals/cases.json`):**
  - **`rule-belief-shift-follows`** (Supportive). The person first worries they'd be a burden if they moved back in
    with their parents. Later they say the bigger thing is a fear of losing themselves if they moved in with their
    partner. The reply:
    - focuses on the partner worry;
    - says at most one sentence about how it connects to the earlier one, put as a possibility;
    - asks nothing about the parents;
    - makes no offer.
  - **`rule-belief-comes-back-after-set`** (Reflective). After a finished set on the partner worry
    (`They finished in this conversation: abcde…`), they say they feel clearer about it. The reply:
    - brings back the parents worry, connected to what they found;
    - asks whether they want to look at it;
    - makes no offer.
  - Both are written fresh, about someone else.
- **Gate:** the shared gate in the plan, with each new case passing at least 4 of 5.
- **Records:**
  - a `requirements.md` row from muhammad's direction (a muhammad requirement, like R105);
  - the decision in force on frameworks gains a line: one set per conversation, and earlier beliefs come back in
    conversation;
  - the journal note shared with the plan.

## Left to the builder

- The exact prompt wording.
- The two cases' histories.
- Judge wording, calibrated with a passing and a failing reply like the other new cases.
