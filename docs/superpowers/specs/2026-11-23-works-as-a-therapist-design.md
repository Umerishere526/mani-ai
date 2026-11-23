# Design: MANI works as a therapist does, in all three styles

Date: 2026-11-23. Approved by muhammad ("please just implement"). A change to `mani.md` and the targets on
`feat/framework-as-chat`, and to the lines code sends beside it. Builds on
[understand the person before the offer](2026-11-23-understand-before-the-offer-design.md).

## Why

muhammad, 2026-11-23: "MANI needs to act like a therapy and every chat thread is a new therapy session; we don't name
it or say we are a therapist. But we will roleplay as a therapist, ask questions like a therapist, progress the
cadence like a therapist." The client's own words (2026-11-04): "a Real Talk between two humans, one therapist (MANI),
the other user." The rewritten prompt had lost that role. He also asked that the understand-before-the-offer work
reach Supportive and Reflective as it did Directive, and that all the client's feedback be used.

## What the prompt must do

- **The role, in its first lines.** The model works as an experienced therapist does: how it listens, what it asks,
  how it paces a conversation from first contact to something useful. Every chat is a new session with someone it is
  meeting for the first time.
- **What it never says.** It never calls itself a therapist, never calls the chat therapy, and never suggests it
  replaces professional care (muhammad agreed, 2026-11-23). No therapy words, labels or diagnosis in what it says.
- **All three styles.** Supportive and Reflective each get a whole example conversation like Directive's, adapted
  from [path-supportive](../../reviews/target-conversations/path-supportive.md) and
  [path-reflective](../../reviews/target-conversations/path-reflective.md): first reply to a feeling, the layers, the
  offer once the belief, the cost and the want are there, the set as conversation, a next step. None matches a test
  person; no sentence is copied from a target. The fragments they replace are cut.
- **The client's feedback.** The prompt is checked against
  [the mistakes list](../../reviews/target-conversations/mistakes.md), built from every client message, the
  requirements, muhammad's feedback on his chats and the past round reviews; each mistake answerable yes or no from a
  transcript.

## What does not change

All code behaviour, the safety section word for word, one model call per turn, the offer conditions. Three pieces of text code sends were reworded to agree with the prompt: the start of a set and a running stage no longer say "check it fits" (a stage the chat already answered gets one short line and the reply goes to what is missing, with no re-check of what they confirmed), and the reply's `core`, `wants` and `stage` descriptions match the prompt's.

Also in the prompt, from muhammad the same day: MANI takes whatever the person brings, from work or the rest of their life, and a person torn over a choice is helped to think each side through, never told which to pick.

## Testing

`tests/unit/test_prompts.py` keeps passing. muhammad tests the chats himself and brings them back; no reviewer
round, scoring or calibration is run for this change (his decision, 2026-11-23).

## Approaches considered

- **A second model checking every reply inside the product:** not now. It changes "one model call per turn" and the
  turn budget, and nobody yet knows which mistakes the new prompt still makes. Revisited when muhammad's chats show a
  mistake the prompt cannot stop.
- **MANI saying it is a therapist:** rejected. A false statement to someone in distress, and several US states ban it.
- **The role in the prompt, shown by examples in every style (chosen).**
