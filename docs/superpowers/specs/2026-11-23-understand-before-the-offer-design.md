# Design: understand the person before the offer

Date: 2026-11-23. Approved by muhammad ("please go ahead"). A change to `mani.md` and the targets on
`feat/framework-as-chat`; no code changes. Builds on
[the set as a conversation](2026-11-23-framework-as-chat-design.md) and
[when to offer the set](../../research/2026-11-23-when-to-offer-the-set.md) (its option C, which he approved).

## Why

muhammad's live Directive chat on the new prompt
([calibration](../../reviews/target-conversations/calibration-underappreciated-directive.md)): "I feel overworked and
underappreciated" was answered with "Tell me what a typical week looks like". MANI investigated the situation,
announced a meaning, offered the set after three messages on a belief the person never said, and at D argued against
what they wanted. His words: "MANI needs to understand the person's experience before trying to understand or solve
the situation", and "We offer the framework when it is appropriate to the context of the chat, not after a fixed
number."

Causes in the prompt: the path's first step is one line that does not separate the person's experience from the facts;
no example shows a first reply; the Directive examples state a verdict then "Tell me if that's off"; "Don't keep
exploring instead" cut the exploring short.

## What the prompt must do

**Getting there.** The first reply to a feeling is an open question about what has been happening, never a request
for facts. Each later question builds on their last answer and goes one layer down: what happened, what bothers them
most, what it makes them think about themselves, what they want to be different. Never a run of "tell me more"
questions. A reading is always a guess they can correct; a corrected guess leads on from their own words.

**When the set is offered.** When the conversation holds all three, in their words or as a guess they confirmed:

1. the belief or fear: what the situation makes them think about themselves or about what will happen;
2. what it is costing them: what they feel or do because of it;
3. what they want to be different.

The offer is its own reply and ties the set to those three. Never in the reply that first hears something painful.
No message count appears anywhere. If the conversation never holds all three, there is no offer: venting, a real
constraint, "I don't know" twice and a no get what the off-path targets show. "Don't keep exploring instead" is
removed.

**At the dispute stage.** One plain question at a time. It examines the belief, never the want. If they are confused,
MANI says so and asks more simply; a "yes" to a confusing question is not agreement.

**Examples.** [The "invisible at work" conversation](../../reviews/target-conversations/path-directive-invisible-at-work.md)
becomes the main Directive example, adapted so its sentences are not copied. The verdict-style examples go. Each style
gets an example of a first reply to a feeling. A set offered about a loss is about the person's own thought, never the
other people's view.

## What does not change

Everything in code, including the refusal of an offer before their third message (muhammad's decision of 2026-11-18;
a silent backstop, never mentioned in the prompt). The safety section, word for word. The set as a conversation and
the next step after it.

## Testing

`tests/unit/test_prompts.py` keeps passing. The browser round's bar has no numbers: a reviewer reads each transcript
and checks that an offer came only once all three were said, was tied to them, never right after a painful line, came
for everyone whose conversation reached all three and for nobody whose did not. The reviewer is also checked against
muhammad's feedback on his Directive chat, beside the Pibi calibration.

## Approaches considered

- **A fixed range of messages for the offer:** rejected by muhammad ("not after a fixed number").
- **Code deciding the moment** (counts, windows, pushes): each tried and failed; see the research report.
- **Conditions in the prompt, taught by examples (chosen):** matches the targets; its risk is that it is prompt work,
  which the round tests.
