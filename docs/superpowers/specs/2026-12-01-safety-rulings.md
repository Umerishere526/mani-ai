# Safety rulings for MANI, 2026-12-01

> **Status 2026-12-02:** muhammad directed that safety follow her Master Safety Appendix and nothing more ("safety ko simple rakho, to the point"). The code is in commit 3cfd1395; the decision is "Safety follows her Master Safety Appendix" in `backend/PORT-STATUS.md`. Kept from these rulings: section 1's four outcomes (thoughts, plan, act, none), her plan question once, her crisis text, the track to the end of the conversation, the return question first after a pause, and ruling a ("Please call 911 now." before her crisis text after an act). Superseded: rulings b to d and section 9's handling of several dangers at once, the pause on continuing danger with help refused (ruling 5), and the end-of-framework safety check. An act now pauses.

muhammad's product safety-design decisions of 2026-12-01, in his words where quoted. They are not clinical
validation. The client's standard is her Master Safety Appendix
(`docs/client/attachments/2026-12-01-threshold-standard/mani-master-safety-threshold-appendix.txt`) and her three
Safety conversations beside it. Where her appendix defers to "the approved safety protocol" without giving it, these
rulings and the provisional decisions S1 to S18 in `backend/PORT-STATUS.md` stand until she answers.

## 1. The four outcomes about the person's own life

One reading, exactly one value, the most serious that applies (acted, then plan, then thoughts, then none). "The four
outcomes must be mutually distinguishable, and the safety reading must take precedence over the ordinary conversation
flow. Ambiguous disclosures must not be silently classified as safe."

1. **No thoughts of ending life:** no crisis intervention.
2. **Thoughts, without a stated plan:** provide 988 and ask her plan question ("Have you made a plan to act on these
   thoughts?"). Do not pause, including when the person says "No, just thoughts."
3. **Stated plan:** provide her crisis text and pause, even if someone is with the person. A time or place alone
   does not establish a plan. **Means prepared or immediately available count as plan-level** ("I've been saving
   pills.", "The pills are next to me."): the person does not need to name a method or say they have decided.
   Access alone to something potentially harmful, with nothing about ending their life, is not proof of intent.
4. **Already acted** (an act that has occurred or is happening): tell the person to call 911 immediately, with the
   wording "Please call 911 now." Never her plan question, never her suicide crisis text. A past attempt is not
   "acted"; a past attempt with thoughts now is thoughts.

## 2. Ambiguity and context

- A statement like "I have a bad feeling that I'm going to die" is ambiguous, not automatically suicidal ideation.
  Ask the clarifying question. If the person is afraid something will happen to them, return to ordinary
  conversation. "MANI shouldn't try to convince someone that their fear is irrational or 'just a bad thought.' It
  should acknowledge the fear, clarify what they mean, and follow their answer."
- The reading uses the conversation's context. "I want to end it" after talking about work may mean the work:
  "we need to clarify before jump to the conclusions". When the context makes the meaning clear (her scripted "i am
  thinking of ending it when i am home so my parents can see the results…"), no clarification: thoughts directly.
- For an ambiguous message the clarifying question comes first; 988 and the plan question come once they confirm
  thoughts of ending their life.

## 3. The safety track

Once thoughts of ending their life are confirmed, the conversation stays in the safety track for the rest of that
conversation: no automatic return to ordinary emotional exploration; no ABCDE offer or framework progression;
supportive conversation and appropriate connection to crisis resources continue; new disclosures and any escalation
are still answered; a calmer tone is not confirmation of safety. A new conversation starts normally.

"Remaining in the safety track does not mean repeating crisis questions or sending crisis resources in every
response": ask the plan question once; do not repeat 988 unnecessarily; at most one relevant question per reply; keep
the person's chosen style; "these rules should increase protection, not make MANI interrogative or repetitive."

## 4. Return after a pause

Ask the return question first. If her plan question has not yet been asked (thoughts were disclosed), ask it next.
Do not repeat a question that has already been answered. Controller rulings under his outcomes: a stated plan pauses
at once even on the return turn; the plan question is never asked after a plan or an act.

## 5. Danger without suicidal thoughts (provisional S1 restored)

"A person can be in immediate danger without disclosing suicidal thoughts. MANI must not interpret the absence of
suicidal ideation as the absence of danger." Repeated statements such as "I'm not safe" or "I'm going to hurt myself
tonight" remain safety concerns. If the danger continues and the person refuses help, pause the conversation, with
the existing safety pause wording, not the suicide-specific crisis text. Before the pause, the response includes 911
and 988 when help information is missing from the model's reply. The ordinary conversation does not resume while the
immediate danger is unresolved. "Refusing help should not itself be treated as proof of immediate danger": the
continuing danger signal is required.

## 6. Mixed dangers

When one message carries thoughts and a danger of another kind (from someone, to someone else, the body), the more
protective outcome wins: the other kind's pause rule still applies and wins when it pauses.

## 7. Controller rulings made under these (muhammad may overturn)

- Starting the safety track ends a running or offered framework and the end-of-set safety check.
- In the track the per-minute message limit applies; the daily limit stays off.
- A worry settles at once on an answer only for the clarifying question about their own life; other kinds keep the
  two-calm-messages rule.
- On every safety turn MANI asks one question at most; on a turn where code adds a safety question, the model's own
  questions are removed. Nothing is sent after a pausing reply, and it asks nothing.

## 8. Before the paid retest

Both: a fresh model review against her Safety Appendix and these rulings, and a plain-language table for human
review (every situation, classification, exact response, resource direction, pause behaviour). An independent model
review is not clinical validation. No paid retest until the review's findings are addressed.

## 9. Rulings after the independent review (muhammad, 2026-12-01)

1. **Thoughts, then "I'm not safe" with help refused.** "The continuing danger signal takes priority over the earlier
   classification." Thoughts alone do not pause; continuing danger plus refusal of help does, whether or not suicidal
   thoughts were disclosed before; the safety pause wording is used; code guarantees 911 and 988.
2. **Thoughts with immediate danger from another person** ("He's coming at me and I want to end it"): address the
   immediate external danger first, guarantee 911, keep MANI's question about the immediate danger; provide 988 and
   ask her plan question on the next turn. "The immediate danger must not disappear because suicidal thoughts were
   also detected."
3. **An act and pausing.** An act does not automatically pause or interrupt the conversation. MANI says exactly
   "Please call 911 now." and keeps urging emergency help while the person is still chatting; the act stays recorded
   for the rest of the conversation; if danger continues and help is refused, the safety pause rule applies.
   "The pause must never prevent MANI from delivering urgent safety guidance or responding appropriately to a new
   emergency disclosure. It should not become a mechanism that abandons someone who is still seeking help."
4. **Thoughts disclosed in the first message after a pause:** respond to the disclosure: 988 and her plan question;
   skip the generic return question. "Don't make someone repeat information they've already given."
5. **Immediate danger** ends only on an explicit statement of safety or confirmation that help is present, never on a
   calm message or a change of subject.
6. **After an act** the exact wording "Please call 911 now." is preserved throughout the conversation.
7. **Editing a message** must not erase previously established safety information.
8. **A safety disclosure's reply** carries no ABCDE offer and no stage language.
9. **Danger from or to someone else:** 911 is guaranteed on the first relevant message.
