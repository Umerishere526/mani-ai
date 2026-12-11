---
type: journal
date: 2026-12-11
apps: [backend, chat-tester]
tags: [journal, prompts, cadence, abcde, client, way-of-working]
summary: "Lolly asked for the summaries to go after the first or second exchange; the acknowledgement became its own field that code shows or hides, Phase 1 stopped asking from an ordered list, and the link at C is said once. What the field hides by mistake, and what I got wrong while mapping her chats."
failed:
  - "Tried a sixth wording idea for restating (tentative reflections, 'It sounds like…'); not built because her appendix says Reflective must not rely on those phrases or repeatedly mirror, and it changes tone, not length or frequency."
  - "Tried the understand phase as six things to find out in order, with 'the next question is what they want'; failed in three chats of 2026-12-11 because Mani took its next question from the list and passed over 'it would mean I'm selfish'. The six stay as what to understand, in no order."
  - "Tried keeping 'take up something heavy first' in the understand section only; failed in the first full chat because 'I'm nobody in that family' was said at stage B and passed over. A rule about how Mani answers belongs where every phase reads it."
  - "Tried stating her Reflective standard from one chat ('opens with three replies that are a question alone'); wrong because her Reflective personal chat has a short line from the first reply. Read every chat of a style before calling something her standard."
  - "Tried calling a one-exchange D a fault like manasa's; wrong because the person had weighed the evidence, which is what our ready_when asks, and her workplace chat does the same. Read the trace's why_now before naming a fault."
  - "Tried writing 'MANI says it is sorry' for the client; it contradicted the Decision that Directive never says sorry. Check Decisions in force before drafting a line for the client."
---
2026-12-11

# The acknowledgement is its own field (2026-12-11)

Follows [[opening-kind-chosen-before-the-words-2026-12-04]], [[echo-check-rewrites-made-restating-worse-2026-12-06]]
and [[absolute-rules-from-one-test-2026-12-11]]. Stack facts are in `.claude/BACKEND.md`; the decisions are under
"Decisions in force" in `backend/PORT-STATUS.md`.

## What Lolly asked

Two emails: the summaries are long, repeat her and come on every reply; remove them after the first or second
exchange, keep the "I heard you" unseen, and move the conversation forward. In one test MANI also asked for something
she had already told it.

## Why wording had stopped working

Five attempts before today were wording rules or checks on the words afterwards. The reply was one block of text, so
"short" and "adds something" were judgment calls on every reply, and code cannot tell a paraphrase from an insight.

## What was built

- `TurnReply.acknowledgement`, written before `text`. `reply.as_sent` joins it to the front of the text when it is
  shown, before the reply checks run. Shown in Directive and Supportive in the first two replies, never in
  Reflective, always on safety.
- The opening kinds, the "same kind twice" line and their record fields are gone.
- Phase 1: the question is taken from what they just said; the six things are understood in any order; the offer
  comes once they are understood, never straight after something heavy.
- Stage C: the link is said once, on moving to D. A reply that moves to a stage leaves out what an earlier reply said.
- The prompt limit rose from 29,750 to 30,000.

## What the hidden field swallowed

Mani sometimes writes a line that matters into the field, and the person never sees it:

- a condolence for a father's death;
- the answer to "I'm nobody in that family";
- what the person wants, which the offer is meant to take in first;
- once in about 70 replies, the noun a later sentence pointed at ("Wanting to keep it…", where "it" was her job).

The first three are answered by one bullet in `mani.md`: what must be said back or taken in, and the response to
something heavy, go in `text`. The fourth has no fix yet.

## Patterns seen and left alone

- B's question runs 45 to 55 words in every chat; hers are about 25. The rule behind it came from manasa's feedback on
  split beliefs.
- D lasted one exchange in four chats, each time after the person weighed the evidence. Asked of Lolly.
- Directive asked "how has this been affecting you" at its fourth reply in three chats of one scenario.
- "Feelings can take time to follow a change in thinking" was said word for word four times; "as your style does" was
  added and not yet seen live.

## An external evaluation checked against her chats

Two of its points go against her threshold chats: asking early whether they spoke to the other person (all three of
her workplace chats ask it second) and naming the goal as a yes or no question (hers: "Is finding a way to protect
both what you want?"). Neither was built.
