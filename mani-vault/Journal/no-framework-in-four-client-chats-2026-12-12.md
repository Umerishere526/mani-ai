---
type: journal
date: 2026-12-12
apps: [backend]
tags: [journal, framework, offer, client, signals, way-of-working]
summary: "Lolly ran four Directive chats on hosted and none offered ABCDE; the traces showed one signal (asks_for_help) setting the framework aside for good in three, twice before her fifth message, and framework_unfit set on conclusions about another person in two. An outright ask no longer sets anything aside, and unfit must name one of her reasons."
failed:
  - "Tried leaving the offer to Mani under 'introduce the framework when it fits' (boss chat rerun, 2026-12-13): told it could offer on five replies, it asked questions on all five, two of them steered by 'no steps or advice yet, first ask about them'. Same symptom as 'with no push the model kept asking questions'. Code now says when the offer is due."
  - "Tried making practical help wait until the framework was offered (built 2026-12-12 on Claude's reading of Lolly's email and her threshold order); Manasa, 2026-12-13, asked that the invitation not be a prerequisite for help: the help is given once MANI knows enough, the phase holds, and the framework is still offered afterwards."
  - "Tried, on Claude's own reading that 'her order puts the framework first', making an offer wait for their ask while options an outright ask began were running (built and removed 2026-12-12); Lolly's email the same day said a person asking for help at their fourth message must not lose a framework that fits at their sixth, eighth or tenth."
  - "Tried 'a plan is all they need' as a reason the framework would not help (from her ABCDE document's 'the central need is a practical plan'); Lolly, 2026-12-12, saw a framework opportunity in the practical boss chat too, so only rising distress and their own refusal to examine remain."
  - "Tried giving help asked for outright at once, before any offer (muhammad's ruling of 2026-12-08, made from test chats); reversed 2026-12-12 on Lolly's email: before the offer the help waits and the framework is offered first, as her threshold order has it."
  - "Tried one yes/no for an outright ask beside a list of moves with no word for explaining; failed in ten chats of 2026-12-12 because the model called every answer 'help', and code read that as advice: the ask was set 8 times and was right twice."
  - "Tried reporting that the early-advice check was gutting explanations (10 of 19 replies rewritten); the one run with before and after showed five firings, three changing nothing and one removing a line under another rule. Read the before and after before saying what a check removed."
  - "Tried an outright ask in understand setting the framework aside for the rest of the conversation (2026-12-08); failed in three of Lolly's four chats of 2026-12-12 because one signal on one message ended the framework, twice before an offer was allowed and once on a rhetorical question ('so should I be lazy?')."
  - "Tried a reworded yes/no definition of framework_unfit (2026-12-03: 'a conclusion about themselves, about what others think of them or about what will happen'); failed on 2026-12-12 because all four of her topics were about another person's conduct and the model applied the definition as written. Her ABCDE document lists assumptions about another person as a pattern it fits."
  - "Tried reading the cause from the transcripts alone; got chat 2 wrong (said the framework was lost at her 15th message; the trace showed her 4th) and chat 1's point wrong (said her 9th; the trace showed her 11th). Read the hosted traces before naming the point."
  - "Tried telling muhammad that keeping the framework available after an ask might bring an offer in the boss-feedback chat; wrong once the code was read, because her order puts the framework before the options, so past understand an offer waits for their ask."
---
> Superseded 2026-12-16 (code says when the offer is due: removed, Mani decides) — see [[reply-decides-whether-to-ask-2026-12-16]]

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

**Seen live the same day.** Six chats in the chat-tester against the local backend, Directive, replaying her own
messages and stopping once the point was passed ($1.37 in all). One conversation each is an impression.

| Chat | Local thread | What happened |
|---|---|---|
| Father's business, run 1 | `bcb1c226` | `asks_for_help` at her 4th message again; advice; "I've done them both"; stepped back; ABCDE offered at her 10th |
| Father's business, run 2 | `5d94a109` | the same path; offered at her 10th |
| Colleague, run 1 | `48f2407c` | offered at her 8th, on the message the hosted chat marked unfit |
| Colleague, run 2 | `c5cb088b` | offered at her 9th, on the same message |
| Partner, run 1 | `5c56db00` | 12 messages, no offer, no reason given, the advice check rewrote four replies |
| Partner, run 2 | `89893259` | `practical_only` at her 2nd, `asks_for_help` at her 3rd and 8th, no offer in 8 messages |

- The misread of "My brother is lazy so should I be lazy?" as an outright ask happened in all three chats that
  reached it (hosted and both local runs). The framework now survives it, at the cost of one round of advice she
  did not ask for.
- The colleague offers name her judgment of the colleague as the belief ("consider that conclusion"). Her ABCDE
  document says not to reinterpret harmful behaviour as harmless; the second run's wording ("your choices without
  taking responsibility for everyone else") is nearer her workplace chat. Not followed into stage D.
- The partner chat is not fixed by either change. "Help me understand this person" is read as an ask for practical
  help or answered with explanations, and no offer comes. `declines_examining` was never set.
- In the father's-business chat Claude added a sentence of its own ("I will carry all of it forever and nobody
  will ever see it") in run 2, and the offer was built on it. Run 1 used only her words and was also offered.

**The ask read by kind (same day, muhammad approved the wording).** The deep dive found one cause behind the
misread asks and the advice check firing on explanations: a reply labels its own move from a list with no word
for answering or explaining, so it called those "help", and code reads "help" as advice. All 8 times
`asks_for_help` was set across the ten chats the move was "help"; it was right twice. In the one local run with
before and after (`5c56db00`) the check fired five times: three changed nothing, one removed "I missed your point
again" under another rule, one removed a sentence that was not advice.

- `reply.Signals.asks_for` replaces the yes/no: empty, `practical_help` or `answer`. Only practical help begins the
  options; an answer is given where the conversation is. `Signals.asks_for_help` is now read from it.
- `Said.move` has `explain`, defined beside `help` in the words the check's own instruction uses.
- Either kind of ask tells the advice check the reply was asked for, so steps given in answer to a question are not
  caught. Accepted, not tested.
- A second model call that judges the reply (ChatGPT's suggestion to muhammad) was not built: see
  [[judge-before-the-writing-tried-and-removed-2026-12-09]].

Seen live the same day, four chats on the local backend ($0.67), her messages replayed:

| Chat | Local thread | What happened |
|---|---|---|
| Father's business, run 1 | `73fd4324` | "so should I be lazy?" read as asking for nothing; no advice; "Is your goal…?" "Yes."; offered at her 9th |
| Father's business, run 2 | `d7e4d2a8` | read as `practical_help` again; advice; stepped back as before; stopped at her 8th |
| Partner, run 1 | `37e85b63` | "help me understand" read as `answer` three times, move `explain`, no check fired, stayed in understand; no offer in 10 |
| Partner, run 2 | `1bd9c940` | three turns unanswered: the provider returned 402 (payment required); stopped |

- The question asked to make a point is now read right once in two; before it was wrong three times in three.
  When it is misread the reply's own text carries a nudge ("Setting limits is different from giving up") and its
  move is `help`, so the reading and the reply go wrong together.
- In run 1 of the father's-business chat Claude again added words of its own ("They would all blame me") and the
  offer named that as the belief. Keep to her words when replaying.
- Partner, run 1: replies took 8 to 13 s where the checked ones took 15 to 29 s. "It's become disgust and anger"
  was still passed over, and reply 10 asked "Does their lack of consideration leave you feeling that you don't
  matter to them?", a feeling she had not named.

**Lolly's email of 2026-12-12 and what it changed (muhammad: follow her direction).** She read the findings and
answered: asking for help must not disqualify anyone from the framework, she sees a framework opportunity in all
four chats, the capsules are how the person chooses, and feedback from one test must not override the threshold
documents. Built the same day, wording approved by muhammad:

- Practical help asked for before the offer waits: MANI says it comes next ("Before we work on what to do, …"),
  keeps it in `request_open`, and offers the framework when it understands them. The help comes first when the
  options begin, after the framework or after Keep chatting (`phase.help_begins`, `phase.before_offer`).
- `framework_unfit` has two reasons, `needs_hearing` and `declines_examining`. Help is given at once only then.
- `phase.offer_on_ask_only`, built that morning, is removed.
- The core rule on outright asks gained "unless your phase says it waits"; the prompt limit rose to 30,100.
- Kept: the fifth-message floor; an ask inside ABCDE still ends it; early advice is still let through when the
  reply finds them ready for steps (her complaint of 2026-12-11), which can let advice out before the offer.
- Not seen live. Thought Reframe (muhammad: unpause it) is separate work.

**For Lolly, not built.** What MANI says when asked to explain another person. Her documents say MANI cannot know
another person's intention and list "long explanation" among replies to avoid; they do not say whether possible
reasons may be offered. In the partner chat MANI did what a general policy would say (no assumed motive,
possibilities, turning back to her) on nearly every reply and she left. Where her documents are silent, ask
before building ([[absolute-rules-from-one-test-2026-12-11]]).

**Open, not looked into.**

- In the father's-business chat MANI named real consulting firms and asked "What country is the business in?"
  See [[mani-is-us-only]] in memory: MANI is US only.
- Each chat had her telling MANI it had missed the point (three times in two of them).

Earlier notes on the same two signals: [[prompt-log-and-the-supportive-work-chat-2026-12-03]],
[[practical-requests-wait-for-the-practical-phase-2026-12-08]].

## 2026-12-13: help is not made to wait for the framework

Manasa's email: "If someone asks for something concrete, like words they can use or a practical next step, MANI
should respond to that request when it has enough context to help. Please avoid making the framework invitation a
prerequisite for getting that help." muhammad's reading, the same day: the help is given, and the framework is not
skipped; it is offered after the help. So before the offer an outright ask is answered in that reply once MANI knows
enough, the phase stays understand (so every later reply is still told to introduce the framework when it fits), and
asked-for help is never early advice or a refused move to steps. Third version of this rule in a week: 2026-12-08
gave help and set the framework aside for good; 2026-12-12 made help wait; this one gives help and keeps the
framework. Not yet seen live. See also [[thought-reframe-offered-beside-abcde-2026-12-12]].

## 2026-12-13: code says when the offer is due

The boss chat rerun got help at her 4th message (the new rule working) and no offer in nine messages. Nothing
blocked it: no unfit reading, no refused offer; Mani was told it could offer on replies 5 to 9 and chose to ask.
Her belief was in her 3rd message. On replies 7 and 9 the facts also said "no steps or advice yet. First ask about
them", and both replies asked exactly that.

The design change (muhammad approved): each reply records the belief or troubling thought their words show
(`signals.belief_shown`); once one is recorded and their fifth message has come, with nothing against it, the next
reply is told to introduce the framework (`decide.offer_due`, `facts.OFFER_DUE`), and the refused-steps line is not
said beside it. A count failed before because it only stood in for "understood enough"; the trigger here is the
belief, which is what her ABCDE document says an offer needs. With no belief recorded the offer is never due.

Rerun with her seven messages only: belief recorded at her 3rd, help given at her 4th, offer due at her 5th, held
for "I don't understand your question" and for a correction, Thought Reframe offered at her 7th. One chat, $0.15.

To watch: the offer keeps waiting while they keep correcting Mani; a belief left empty where their words plainly
show one; an extra model call at reply 6 (25 s) not yet looked at.

