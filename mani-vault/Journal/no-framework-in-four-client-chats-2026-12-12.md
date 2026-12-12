---
type: journal
date: 2026-12-12
apps: [backend]
tags: [journal, framework, offer, client, signals, way-of-working]
summary: "Lolly ran four Directive chats on hosted and none offered ABCDE; the traces showed one signal (asks_for_help) setting the framework aside for good in three, twice before her fifth message, and framework_unfit set on conclusions about another person in two. An outright ask no longer sets anything aside, and unfit must name one of her reasons."
failed:
  - "Tried an outright ask in understand setting the framework aside for the rest of the conversation (2026-12-08); failed in three of Lolly's four chats of 2026-12-12 because one signal on one message ended the framework, twice before an offer was allowed and once on a rhetorical question ('so should I be lazy?')."
  - "Tried a reworded yes/no definition of framework_unfit (2026-12-03: 'a conclusion about themselves, about what others think of them or about what will happen'); failed on 2026-12-12 because all four of her topics were about another person's conduct and the model applied the definition as written. Her ABCDE document lists assumptions about another person as a pattern it fits."
  - "Tried reading the cause from the transcripts alone; got chat 2 wrong (said the framework was lost at her 15th message; the trace showed her 4th) and chat 1's point wrong (said her 9th; the trace showed her 11th). Read the hosted traces before naming the point."
  - "Tried telling muhammad that keeping the framework available after an ask might bring an offer in the boss-feedback chat; wrong once the code was read, because her order puts the framework before the options, so past understand an offer waits for their ask."
---

2026-12-12

**What Lolly reported.** Four chats on the deployment of PR #69, all Directive, none with a framework: "Is it gone
with new update?" Hosted runs the merged code and ABCDE is active there; the traces carry the `acknowledgement`
field. Threads `364d2cb7`, `f5c26071`, `f37867fc`, `78fbb8f0` on hosted.

**What the traces showed.** No offer was refused by code. The model never made one.

| Chat | Signal | Her words at that point |
|---|---|---|
| Colleague takes credit | `framework_unfit`, replies 11 to 14 | "The people would stick up for themselves, so I don't have to do it" |
| Father's business | `asks_for_help`, her 4th message | "My brother is lazy so should I be lazy?" |
| Lazy business partner | `framework_unfit` at 7, 8, 12; `asks_for_help` at her 10th | "I wanted you to help me understand" |
| Vague boss | `asks_for_help`, her 4th message | "What can I do to improve without his feedback?" |

Only the last reading was right, and her ABCDE document agrees with it ("the central need is a practical plan").

**A stuck state.** In the father's-business chat the advice did not help and the conversation stepped back to
understand. There code refused practical steps because no offer had been made, and would have refused an offer
because the framework was set aside. Her second outright ask got it out.

**What changed** (muhammad approved the wording, 2026-12-12).

- `phase.after_turn`: an outright ask in understand begins the practical options and sets nothing aside.
- `phase.offer_on_ask_only`: past understand with no offer made, an offer waits for their ask (the model gets the
  `ON_ASK` line it already had). Back in understand after a step back, the offer is Mani's to make.
- `reply.Signals.framework_unfit` is one of `practical_only`, `needs_hearing`, `declines_examining`, or empty. A
  conclusion about another person is one ABCDE can examine. The trace records it as `unfit_because`.
- Left out of the reasons on purpose: her "inactivity or withdrawal" and "something that cannot be controlled".
  Both point to frameworks that are not active, and her workplace threshold chat offers ABCDE to someone whose
  boss she cannot control.

**Not seen live.** Neither change has been run in the chat-tester. `declines_examining` may become the reason the
model reaches for; watch for it.

**Open, not looked into.**

- In the partner chat the early-advice check rewrote 10 of 19 replies while she was asking for an explanation. The
  trace keeps only the text after the check.
- In the father's-business chat MANI named real consulting firms and asked "What country is the business in?"
  See [[mani-is-us-only]] in memory: MANI is US only.
- Each chat had her telling MANI it had missed the point (three times in two of them).

Earlier notes on the same two signals: [[prompt-log-and-the-supportive-work-chat-2026-12-03]],
[[practical-requests-wait-for-the-practical-phase-2026-12-08]].
