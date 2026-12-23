---
type: journal
date: 2026-12-23
tags: [journal, offer, framework, first-message, open]
summary: "Asked for a framework in the very first message, Mani walks through it in its own words and the real offer with buttons never comes; seen with and without the first-message prompt change."
---

# A framework asked for in the first message is run informally (2026-12-23)

Found while checking the first-message prompt change of
[[prompt-cache-is-all-or-nothing-on-the-system-prompt-2026-12-23]]. Not fixed: it is outside that task.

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

So the request is honoured in words on the turn where code refuses the offer, and the conversation then never
reaches the client's offer, steps and Start. The rule that no offer comes in the reply to their first message is
Lolly's (2026-10-12, R1); what Mani should do when the first message asks for the framework by name is not something I
found an answer to in her messages. One run per message, so treat the rate as unknown.
