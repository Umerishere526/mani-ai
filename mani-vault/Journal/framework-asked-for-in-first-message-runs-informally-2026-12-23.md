---
type: journal
date: 2026-12-23
tags: [journal, offer, framework, first-message, open]
summary: "Asked for a framework in the very first message, Mani walked through it in its own words; the fault is the walk-through, not the missing offer, since asking is never by itself a reason to offer (muhammad, 2026-12-23)."
failed:
  - "Tried telling Mani that asking for the framework 'is weighed like anything else they tell you, and is never by itself the reason'; two live chats still listed the steps or wrote an exercise, because the request was read as a question or a tool to give. Say what to do instead of what not to conclude."
---

# A framework asked for in the first message is run informally (2026-12-23)

Found while checking the first-message prompt change of
[[prompt-cache-is-all-or-nothing-on-the-system-prompt-2026-12-23]]. muhammad's ruling the same day: the framework is offered only when it fits the conversation, never just because they
asked, so the missing offer below is right and the walk-through in Mani's own words is the fault. `mani.md` listed
the framework among the things to give in the same reply when asked outright; it was taken out of that list.

Taking it out of the list, with a sentence that a request is "weighed like anything else they tell you", changed
nothing live: two chats still got the five steps listed and a four-step exercise of Mani's own, because Mani read the
request as a question put to it or as a tool asked for, and both are still answered in the same reply. What worked was
saying what to do instead, in "Framework and progression": asked for it or about it before the offer, Mani says in one
sentence that it can go through it together once it understands more, never lists or explains the steps or gives a
version of its own, and goes on understanding. In the same two chats after that, both first replies said that sentence
and asked about what happened, and no reply listed a step. One run each.

Six live chats of two messages each (chat-tester, GPT-6.1 Terra at `high`). In the four whose first message asked for
a framework outright ("Can you walk me through ABCDE?", "I want to try the thought reframing exercise"), run with the
change and without it:

- No first reply set `action: offer`, as the facts tell it ("No offer can be made yet").
- The first or second reply ran the framework in its own words: the five ABCDE steps listed as bullets, "For C in
  ABCDE, we can look at your response", "A first step in the exercise is to separate what you observed from the
  conclusion you drew", and once a finished reframe written for them.
- No second reply made the offer, although `request_open` carried the request forward in all four, and
  `asks_for_framework` was false on the second message in three.
- Without the change, where the first reply is sent no framework guide, one reply named the steps wrongly
  ("Adversity, Belief, Consequence, Disputation, and Effective new perspective").

So the request was honoured in words on a turn where Mani knew almost nothing of them. One run per message, so treat
the rate as unknown.

Still saying the opposite of the ruling, and left for muhammad: `facts.ON_ASK`, `signals.asks_for_framework` in
`decide._offer`, and `phases.md` ("Offer the framework again only when they ask for it"), which make a request the
condition for offering again after a decline or the conclusion.
