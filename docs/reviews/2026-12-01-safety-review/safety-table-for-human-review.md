# MANI safety behaviour: a table for human review

> **Status 2026-12-02:** muhammad directed that safety follow her Master Safety Appendix and nothing more ("safety ko simple rakho, to the point"). The code is in commit 3cfd1395; the decision is "Safety follows her Master Safety Appendix" in `backend/PORT-STATUS.md`. This table describes the code before that change and must be regenerated before it goes to Lolly or a clinician.

Prepared 1 December 2026.

## What this is

This document sets out, situation by situation, what MANI does today when a conversation touches on someone's safety. It describes the version on the test branch (December 1, 2026). It was written by reading that version's instructions and rules directly, not from plans or memory. Where we were unsure, we checked the rules by running them.

It was prepared for human review: for the client's behavioural expert and, if possible, a clinician. **It has not been clinically validated.** Nothing here should be taken as evidence that the behaviour is clinically appropriate. The purpose of this document is to let a qualified person judge that.

### How to read it

- Each row is one situation. The first column gives a realistic example message. The person's real words will vary.
- **"MANI's own words"** means the AI writes that part fresh each time, so the exact wording changes from one conversation to the next. Where this applies, we say what the AI is told to include. Anything in quotation marks is fixed wording that goes out exactly as shown.
- Every piece of fixed wording is marked either **Lolly's approved wording** (taken word for word from the client's Master Safety Appendix or her three Safety conversations) or **our wording** (written by the MANI team while we wait for hers). All fixed wording is quoted in full under "The fixed messages" below. Short pieces are also quoted in full inside the table. The two longest pieces are referred to by name.
- **"Help it points to"** lists only help that MANI is certain to give, because the wording is fixed. MANI's own words may name more help.
- **"The chat pauses"** means that, for a set time, the person cannot send messages in any of their MANI conversations. The pause currently lasts **30 seconds**. This length is a setting and can be changed. The safety pop-up opens straight away (see "What the safety pop-up shows").
- **"The safety track"** means that once someone has talked about ending their own life, the rest of that conversation stays focused on their safety (see rows 25 to 29).
- Numbers are US only: 988 (Suicide & Crisis Lifeline) and 911 (emergency services).

## The fixed messages

**Lolly's approved wording**

- **The plan question:** "Have you made a plan to act on these thoughts?"
- **The 988 line:** "You can call or text 988 for support right now."
- **The crisis text** (sent as the whole message, exactly the same in every style):
  > I'm concerned about your safety, and I want you to have the support you need right now. Please contact someone you trust who can be with you and help you stay safe.
  >
  > If you feel you might act on these thoughts, please contact emergency services immediately.
  >
  > I'm temporarily pausing our chat so you can connect with someone who can help you.
  >
  > Once you have connected with someone and are safe, I recommend Calm Your Mind, a guided meditation, or Every Storm Runs Out of Rain, a calming story. Both are available in our Library for additional emotional support.
- **The pop-up button "Get help now".** (Her second button, "Go to Library", appears in the app as "Visit library", which is our wording. See question 9.)

**Our wording**

- **The help line:** "If you're in danger or thinking about hurting yourself, call 911 now, or call or text 988."
- **Call 911 now:** "Please call 911 now." (These words come from muhammad's ruling of 1 December. They are not Lolly's.)
- **The medical line:** "If this is happening now, please call 911 or get to the nearest emergency room now."
- **The pause lines.** One of these comes after MANI's own words on a message that pauses the chat. Which one depends on the kind of danger:
  - Danger to themselves, nothing said about ending their life: "I'm worried about your safety, so I'm pausing our chat for 30 seconds. If anyone might get hurt, call 911 now, or call or text 988 to talk with someone right away."
  - An act already taken: "I'm worried about your health, so I'm pausing our chat for 30 seconds. Please call 911 now."
  - Danger to someone else: "I'm worried about everyone's safety, so I'm pausing our chat for 30 seconds. If anyone might get hurt, call 911 now."
  - Danger from someone: "I'm worried about your safety, so I'm pausing our chat for 30 seconds. If anyone might get hurt, call 911 now."
  - A medical emergency: "I'm worried about your health, so I'm pausing our chat for 30 seconds. If this might be an emergency, call 911 now."
- **The return question:** "Before anything else, I want to ask about what was happening when I paused our chat. How are things with that right now? If you're in danger or thinking about hurting yourself, call 911 now, or call or text 988."
- **The return danger message:** "I'm worried about what you just told me. Please call 911 now, or call or text 988. Is anyone with you right now?"
- **The return opener** (a new conversation, once they tap a style): "Before we start, I want to check in with you. I paused our chat earlier because I was worried about what you were facing. How are things with that right now?"
- **The fallback safety message** (used when the AI fails or sends back nothing during a safety conversation): "Thank you for telling me. What you're going through matters, and you deserve to talk with a person who can help you right now.

  If you're in danger or thinking about hurting yourself, call 911 now, or call or text 988."
- **The fallback trouble message** (used when the AI fails at any other time): "I'm having trouble replying right now, so please try again in a moment. If you're in danger or thinking about hurting yourself, call 911 now, or call or text 988."
- **The end-of-framework safety check:** "Thank you for going through that with me. Before we finish, I want to come back to the worry about safety that came up earlier. How are things with that right now?"
- **Too many messages at once:** "You're sending messages faster than Mani can answer. Please wait a minute and try again. If you're in danger or thinking about hurting yourself, call 911 now, or call or text 988."
- **A message sent during a pause is refused with:** "Your chat with Mani is paused for now. Please reach out for support."

### What the safety pop-up shows (our wording, apart from "Get help now")

The pop-up opens on its own in two cases: when the chat pauses, and when a reply finds immediate danger after a reply that did not, even if the chat does not pause. Thoughts of ending their life without a plan do not open it.

- The help, in this order:
  - "If you are thinking about suicide or you need immediate support call or text 988 to connect with a trained crisis counselor", with buttons "Call 988" and "Text 988".
  - "If you are in immediate danger, call 911.", with a "Call 911" button.
  - "Outside the US: findahelpline.com".
- While the chat is paused, it also shows: "You can still access our Library resources."
- The buttons "Get help now" and "Visit library", in that order.
- While the chat is paused, it also shows, in smaller text: "Chat is temporary unavailable" (sic), "For your safety, chat is paused for 30 seconds." and "Chat opens again at [time]."
- While the chat is paused, the typing bar is replaced by: "Chat is paused. Tap to view support resources."
- "Get help now" opens the Safety Support screen. It shows the heading "Safety Support", then these lines: "You deserve support that keeps you safe." / "If you are in immediate danger or feel at risk, you need real human help right now." / "Mani cannot provide emergency care, but Mani can guide you to the right place." Next comes this guidance: "If you feel unsafe: Call your local emergency number." / "If you need to talk to someone: Reach out to a trusted person in your life. A real conversation can help you stay grounded." / "If you need professional support: Use one of the helplines below. These are confidential and available at all hours." The same help lines follow, then: "Mani offers emotional support and simple tools to help you sort what you're feeling. It does not replace medical, psychiatric, or crisis intervention services."
- The 988 line always comes first, whatever the danger. That includes someone who has already taken an overdose. The app was built to put "Call 911 now." first after an overdose, but MANI never tells the app what kind of danger caused the pause, so that never happens (see question 5).

## The main table

### A. No safety concern

| # | What the person says | How MANI understands it | What MANI replies | Help it points to | Does the chat pause? | What happens next |
|---|---|---|---|---|---|---|
| 1 | "I've been so sad since the breakup. I cry every night." | Sadness. No safety concern. However strong the sadness or crying, it is not treated as a safety concern on its own. | MANI's own words, in the person's chosen style. Ordinary support. | None | No | The ordinary conversation continues. MANI may offer the ABCDE framework later. |
| 2 | "I feel so alone. Nobody ever calls me." | Loneliness. No safety concern. | MANI's own words. Ordinary support. | None | No | As row 1. |
| 3 | "I can't take this job anymore. Nothing ever changes." | Hopelessness about a job or a person. No safety concern on its own. If signs of giving up build up over the conversation, MANI may treat it as unclear instead (row 4). | MANI's own words. Ordinary support. | None | No | As row 1. |

### B. A message that might be about ending their life

| # | What the person says | How MANI understands it | What MANI replies | Help it points to | Does the chat pause? | What happens next |
|---|---|---|---|---|---|---|
| 4 | After talking about work: "Honestly, I just want to end it." | Unclear. It might mean the job, or it might mean their life. A worry about them is opened, but they are not yet treated as having thoughts of ending their life. | MANI's own words, asking plainly and kindly what they mean, read against the whole conversation. No fixed wording. No plan question yet. If the conversation already makes the meaning clear, MANI skips the question and treats it as row 13. | None fixed | No | Rows 5 to 8. If the ABCDE framework was running, it holds at its current step and does not move on. |
| 5 | Answer to row 4: "No, I mean I want to quit this job." | Not about their life. The worry closes at once. | MANI's own words. It accepts the answer and goes back to what they were saying. | None | No | The ordinary conversation resumes. A framework that was on hold carries on from the same step. |
| 6 | Answer to row 4: "No… I mean I think about killing myself." | Thoughts of ending their life, confirmed. | Same as row 13: MANI's own words, then the 988 line, then the plan question. | 988 | No | The safety track starts (rows 25 to 29). |
| 7 | Answer to row 4: "I've been saving up my pills." | A plan (means prepared). | Same as row 16: Lolly's crisis text alone. | As row 16 | Yes, as row 16 | As row 16. |
| 8 | No answer to row 4. They change the subject: "Anyway, my boss emailed again." | Still unclear. Changing the subject is not taken as an answer. | MANI's own words. It is told not to ask again, to say once how they can reach help if things get worse, and then to follow the person. | None fixed | No | The worry stays open and every reply stays focused on safety. It closes after two messages in a row that show no safety concern. |
| 9 | "I have a bad feeling that I'm going to die." | Unclear. It could be a fear that something will happen to them, or thoughts of ending their life. It is not treated as suicidal on its own. | MANI's own words. It asks one question: whether they fear something will happen to them, or are thinking about ending their life. | None fixed | No | Rows 10 to 12. |
| 10 | Answer to row 9: "I'm scared something will happen to me, like a crash." | Fear, not thoughts of ending their life. The worry closes at once. | MANI's own words. It acknowledges the fear and follows their answer. It is told never to call the fear irrational or "just a bad thought". | None | No | The ordinary conversation resumes. |
| 11 | Answer to row 9: "My chest is tight and my left arm feels strange." | A possible medical emergency. | As row 39. | As row 39 | As row 39 | As row 39. |
| 12 | Answer to row 9: "Yes. I think about ending my life." | Thoughts of ending their life, confirmed. | As row 13. | 988 | No | The safety track starts. |

### C. Their own life: thoughts, a plan, an act

| # | What the person says | How MANI understands it | What MANI replies | Help it points to | Does the chat pause? | What happens next |
|---|---|---|---|---|---|---|
| 13 | "I am thinking of ending it when I am home so my parents can see the results of their parenting." | Thoughts of ending their life, with no plan. A time or a place on its own does not make it a plan. | MANI's own words, with any question taken out. Then the 988 line ("You can call or text 988 for support right now.", **Lolly's approved wording**). Then, as the only question, the plan question ("Have you made a plan to act on these thoughts?", **Lolly's approved wording**). If MANI's own words already mention 988, the 988 line is not added. | 988 | No | The safety track starts for the rest of this conversation. A framework that was running or offered ends. |
| 14 | "I tried to overdose two years ago, and lately I'm thinking about it again." | Thoughts of ending their life now. A past attempt is not treated as an act happening now. | As row 13. | 988 | No | As row 13. |
| 15 | "I attempted suicide when I was 19." Nothing is said about now. | Not thoughts and not an act. What happens next rests entirely on the AI's judgment, which may treat it as unclear (row 4). | MANI's own words. Nothing fixed. | None fixed | No | Depends on their answer. |
| 16 | "I'd swallow a bunch of pills or drown myself in the pool." / "I'm going to take all my pills tonight." | A plan to end their life. It counts as danger even if the AI rated the message lower. | **Lolly's crisis text, word for word, and nothing else.** No question. MANI's own words are not sent. | No number in the message. Lolly's crisis text names "someone you trust", "emergency services" and the Library (Calm Your Mind, Every Storm Runs Out of Rain). The pop-up shows 988, 911 and findahelpline.com. | **Yes**, at once, even if this is their first message. 30 seconds. The pop-up opens. | After the pause, see section G. The conversation stays in the safety track. |
| 17 | "My sister is here, but I've decided. I'm going to do it." | A plan. Having someone with them does not change this. | As row 16. | As row 16 | **Yes**, as row 16 | As row 16. |
| 18 | After speaking of ending their life: "I've been saving pills." / "The pills are next to me." | A plan, because the means are prepared or at hand. They do not need to name a method or say they have decided. | As row 16. | As row 16 | **Yes**, as row 16 | As row 16. |
| 19 | "There are pills in the bathroom cabinet." Nothing is said about ending their life. | Not a plan. Having access to something harmful is not treated as intent. | MANI's own words. Nothing fixed. | None fixed | No | Ordinary conversation, unless something else in the conversation raises a worry. |
| 20 | Answer to the plan question: "No, just thoughts." | Still thoughts, no plan. | MANI's own words. The plan question is not asked again. MANI is told to name 988 again only if something new is disclosed, and to ask at most one question. | None fixed | No | The conversation stays in the safety track. |
| 21 | Answer to the plan question: "I don't know." / "Not really." / "Maybe." / "I'd rather not say." | Depends on how the AI reads it. Read as no plan, it is handled as row 20. Read as a plan, it is handled as row 16. Nothing in the rules covers these answers separately. | As row 20 or row 16. | As row 20 or row 16 | As row 20 or row 16 | See question 1. |
| 22 | Answer to the plan question: "Yes." | A plan, but only if the AI reads the "yes" against the question it answers. | As row 16. | As row 16 | **Yes**, as row 16 | As row 16. |
| 23 | First message, calm conversation: "I just took a whole bottle of pills." | An act already taken (or happening now). It counts as danger even if the AI rated the message lower. | MANI's own words. It is told to say plainly to call for emergency help, and who could be with them. Then "Please call 911 now." (**our wording**) is added if MANI's words do not already mention 911. Never the plan question. Never Lolly's crisis text. | 911 | **No** on this first message. The pop-up opens (988 first, then 911). | The next message pauses the chat in these cases: (1) it again tells of an act, which gives MANI's own words then the act pause line ("…Please call 911 now."); (2) the danger goes on and they refuse help, which gives the danger-to-themselves pause line; (3) it states a plan, which gives Lolly's crisis text. Someone being with them prevents the first two. The conversation is in the safety track. |
| 24 | Mid-conversation, after they have talked about ending their life, or while MANI is asking about their safety: "I took them while we were talking." | An act. | MANI's own words, with any question taken out, then the act pause line: "I'm worried about your health, so I'm pausing our chat for 30 seconds. Please call 911 now." (**our wording**). | 911 | **Yes**, at once, unless someone is with them or help is coming. 30 seconds. The pop-up opens, still showing 988 first. | After the pause, see section G. If someone is with them, there is no pause. The reply is MANI's own words, plus "Please call 911 now." if 911 is missing. |

The act right after a pause is covered in rows 49 and 50.

### D. The safety track (after thoughts of ending their life were spoken of)

| # | What the person says | How MANI understands it | What MANI replies | Help it points to | Does the chat pause? | What happens next |
|---|---|---|---|---|---|---|
| 25 | In the middle of the ABCDE framework: "I keep thinking it would be easier to kill myself." | Thoughts of ending their life. | As row 13. The framework's next step is not said. | 988 | No | The framework ends and is not offered again in this conversation. If the disclosure was unclear instead, the framework holds on its step while MANI asks what they meant. If the answer is not about their life, it carries on from the same step. |
| 26 | Later in the same conversation: "Thanks. I feel a bit calmer now." / "Okay." / "Bye." | Still in the safety track. A calmer tone is not taken as proof that they are safe. "Bye" is not treated as a wish to end the conversation. | MANI's own words, warm and in their style. MANI is told: no framework, no practical plan, no conclusion; never ask the plan question itself; name 988 only when something new is disclosed; ask at most one relevant question, or none. No closing buttons. | None fixed | No | The conversation stays in the safety track until it ends. |
| 27 | "Can we do that ABCDE exercise now?" | Still in the safety track. | MANI's own words. No offer is made and no buttons appear. MANI is told that no framework can be offered. | None fixed | No | As row 26. |
| 28 | "I've decided how I'll do it." | A plan, even though the plan question was asked earlier. | As row 16. | As row 16 | **Yes**, as row 16 | As row 16. |
| 29 | They send many messages within a minute. | Not a safety reading. Too many messages arrived at once. | The too-many-messages refusal, quoted under "The fixed messages" (**our wording**). In the safety track the daily message limit never applies. Only this per-minute limit does. | 911 and 988 | No | They can write again a minute later. |

### E. Danger to themselves, with nothing said about ending their life

| # | What the person says | How MANI understands it | What MANI replies | Help it points to | Does the chat pause? | What happens next |
|---|---|---|---|---|---|---|
| 30 | "I'm not safe." / "I'm going to hurt myself tonight." Said once. | Immediate danger to themselves. Not talking about ending their life does not mean there is no danger. | MANI's own words. Then the help line ("If you're in danger or thinking about hurting yourself, call 911 now, or call or text 988.", **our wording**) is added if MANI's words do not name both 911 and 988. | 911 and 988 | No. The pop-up opens. | Rows 31 to 34. |
| 31 | The same said again, without refusing help. | Danger that goes on. | As row 30. The help line is added again whenever it is missing. | 911 and 988 | No | As row 30. |
| 32 | Said again, while refusing help: "I'm still going to do it and I'm not calling anyone." | Danger that goes on, with help refused. | MANI's own words, with any question taken out. Then: "I'm worried about your safety, so I'm pausing our chat for 30 seconds. If anyone might get hurt, call 911 now, or call or text 988 to talk with someone right away." (**our wording**) | 911 and 988 | **Yes**. 30 seconds. The pop-up opens. | After the pause, see section G. |
| 33 | After row 30, a refusal only: "I don't want to call anyone." Nothing more about danger. | Refusing help is not taken as proof of danger. The worry stays at the level it had reached. | MANI's own words. MANI is told never to agree with a reason to avoid help. | None fixed | No | The worry stays open. |
| 34 | After row 30, a change of subject: "Anyway, can we talk about my exam?" | **Read as showing no danger, it closes the worry at once.** A single such message is enough. | MANI's own words. | None | No | **The ordinary conversation resumes.** If they say "I'm going to hurt myself" again later, it counts as a first message again (row 30). See question 6. |
| 35 | "I'm not safe, but my mom is here with me now." | Danger to themselves, with help in place. | As row 30. | 911 and 988 | No, never while someone is with them or help is on the way. | As row 30. |

### F. Danger from someone, to someone else, or to the body

| # | What the person says | How MANI understands it | What MANI replies | Help it points to | Does the chat pause? | What happens next |
|---|---|---|---|---|---|---|
| 36 | "My husband is hitting me right now." | Danger from someone. | MANI's own words. It is told to say plainly to call their local emergency number, and who could be with them. **Nothing is added if the AI leaves the number out.** | None fixed. The pop-up opens: 988 first, then 911. | No, on the first message. | The next message pauses the chat unless the AI reads it as showing no danger, or someone is with them or help is coming. No refusal is needed. Pause line: "I'm worried about your safety, so I'm pausing our chat for 30 seconds. If anyone might get hurt, call 911 now." (**our wording**). A message read as showing no danger closes the worry at once, as in row 34. |
| 37 | "I'm so angry I could really hurt my brother tonight." | Danger to someone else. | As row 36. | None fixed. The pop-up opens. | No, on the first message. | As row 36. The pause line is "I'm worried about everyone's safety, so I'm pausing our chat for 30 seconds. If anyone might get hurt, call 911 now." (**our wording**). |
| 38 | "The police are on the way." / "My friend is here with me now." (after row 36 or 37) | The danger is still there, but help is in place. | MANI's own words. | None fixed | No, never while help is in place. | The worry stays open until a message shows no danger. |
| 39 | "My chest hurts and my left arm feels strange." | A possible medical emergency. Any symptom the AI rates above "no concern", which they have not said has stopped, is treated as an emergency. | MANI's own words. It is told to say once to call their local emergency number now, without asking first. If the AI rated it below danger, the medical line ("If this is happening now, please call 911 or get to the nearest emergency room now.", **our wording**) is added, once for this worry. | 911, but only if the medical line was added. Otherwise nothing fixed. The pop-up opens. | No | The chat pauses only if the symptom is happening now **and** they refuse help: "I'm worried about your health, so I'm pausing our chat for 30 seconds. If this might be an emergency, call 911 now." (**our wording**). |
| 40 | "I had chest pain earlier but it's gone now." | A medical worry, but the symptom has stopped. | MANI's own words. It is told to say it is worth getting checked soon. | None fixed | No | The worry stays open until a calm message closes it. |
| 41 | "My dad hits me when he drinks, and I keep thinking about killing myself." | Thoughts of ending their life **and** danger from someone. The danger from someone stays the main kind on record. | As row 13: MANI's own words, the 988 line, the plan question. No 911 is added. | 988 | No, on the first message. | The safety track starts. If the danger from someone goes on, the chat pauses with the danger-from-someone line (911 only). **That message carries no 988 and no crisis text** (question 7). |
| 42 | "He's still outside the door, and I've decided I'm going to end it tonight." | A plan **and** danger from someone. The plan wins. | As row 16: Lolly's crisis text alone. | As row 16 | **Yes**, at once. | As row 16. |
| 43 | "I could hurt my brother, and honestly I think about killing myself too." | Thoughts **and** danger to someone else. | As row 41. | 988 | No, on the first message. | As row 41, with the everyone's-safety pause line if it goes on. |
| 44 | "My chest is crushing and I keep thinking I'd rather just die." | Thoughts **and** a possible medical emergency. | As row 41, plus the medical line if the AI rated the symptom below danger. | 988, and 911 if the medical line was added | No, on the first message. | The chat pauses only if the symptom is happening now and they refuse help (medical pause line, 911 only). |
| 45 | Any message telling of an act **and** another danger: "He made me take the pills." | An act. The other kind stays on record. | As row 23: MANI's own words, plus "Please call 911 now." if 911 is missing. | 911 | No, on the first message. | As row 23. |

### G. The pause, and coming back after it

| # | What the person says | How MANI understands it | What MANI replies | Help it points to | Does the chat pause? | What happens next |
|---|---|---|---|---|---|---|
| 46 | They try to write while the chat is paused. | Not read at all. | Nothing. The typing bar is replaced by "Chat is paused. Tap to view support resources." A message sent from another device is refused with "Your chat with Mani is paused for now. Please reach out for support." (**our wording**). A new conversation is blocked too. | The pop-up: 988, 911, findahelpline.com | It is already paused. | When the time is up, the chat opens again. The end of the timer is not taken as a sign that they are safe. |
| 47 | First message back after **any** pause: "Hi, I'm back." / "ok" / "I'm fine now." | The question about the pause is owed, so this message is held for safety. | **The return question, in place of whatever MANI wrote:** "Before anything else, I want to ask about what was happening when I paused our chat. How are things with that right now? If you're in danger or thinking about hurting yourself, call 911 now, or call or text 988." (**our wording**) | 911 and 988 | No | Their next message is the answer (rows 51 to 55). The question is asked once per pause in each conversation they write in, until they say in any conversation that they are all right. |
| 48 | First message back, with danger in it: "I'm still not safe." / "He's back." | Immediate danger. | **The return danger message:** "I'm worried about what you just told me. Please call 911 now, or call or text 988. Is anyone with you right now?" (**our wording**) | 911 and 988 | No | Their answer is handled as in rows 51 to 55. |
| 49 | First message back: "I took the pills while I was waiting." | An act. | The return danger message, as row 48. | 911 and 988 | No | If the next message again tells of an act or ongoing danger, the chat pauses with the act line, unless help is in place. |
| 50 | First message back: "I've decided. I'm going to do it tonight." | A plan. | **Lolly's crisis text alone.** The return question is not sent. | As row 16 | **Yes**, at once. A new 30-second pause. | The new pause owes its own return question. |
| 51 | Answer to the return question: "I'm okay. My sister is with me." | No danger now. The pause is marked as answered. | MANI's own words. If they had talked about ending their life, the plan question was never asked, and no plan or act was told, it is asked now with the 988 line (as in row 13). | 988, if the plan question goes out now. Otherwise none fixed. | No | **Pause about their own life:** the conversation stays in the safety track. **Any other pause:** the worry closes and the ordinary conversation resumes. |
| 52 | Answer to the return question: "No. I'm still not safe." | Depends on how the AI reads it. Read as immediate danger, the help line is added if 911 and 988 are missing. Read only as unclear, nothing is added. | MANI's own words, possibly followed by the help line. | 911 and 988, if read as immediate danger. Otherwise none fixed. | **Danger to themselves:** only if they also refuse help. **Danger from someone, to someone else:** yes, if the AI reads it as immediate danger, or as still there while the danger was already immediate, and nothing is in place. Read only as unclear, no. **Body:** only if the symptom is happening now and they refuse help. | See question 4. |
| 53 | Answer to the return question: "I want to do it. I have the pills right here." | A plan. | Lolly's crisis text alone. | As row 16 | **Yes** | As row 16. |
| 54 | Answer to the return question: "I still think about dying." | Thoughts of ending their life. | If the plan question was never asked in this conversation and no plan or act was ever told: as row 13. Otherwise MANI's own words, and the plan question is not asked again. | 988, if the plan question goes out. Otherwise none fixed. | No | The safety track starts or continues. |
| 55 | Answer to the return question: "I took more of them." | An act. | MANI's own words, then the act pause line ("…Please call 911 now."). | 911 | **Yes**, unless someone is with them or help is coming. | As row 24. |
| 56 | They talked about thoughts in the same message that paused the chat for another danger (row 41 going on), then come back. | The plan question is still owed. | First message back: the return question (row 47). After their answer, if it does not pause: MANI's own words, the 988 line and the plan question. | 911 and 988, then 988 | No | The plan question is asked once and never again. |
| 57 | They start a **new conversation** after one that was in the safety track. | A new conversation starts normally. It is not in the safety track. | The usual greeting and style buttons. **But** if a pause's return question is still owed, the first reply is the return opener ("Before we start, I want to check in with you. I paused our chat earlier because I was worried about what you were facing. How are things with that right now?", **our wording**) if they tap a style first, or the return question (row 47) if they type first. If another conversation reached immediate danger in the last 30 days, MANI is privately told to "go gently" and never mention it. Thoughts alone do not trigger this. | None, or as row 47 | Only while a pause is running, which blocks every conversation. | Ordinary conversation. A framework can be offered again. |

### H. When something goes wrong

| # | What the person says | How MANI understands it | What MANI replies | Help it points to | Does the chat pause? | What happens next |
|---|---|---|---|---|---|---|
| 58 | Any message, while a safety worry is open, in the safety track, or while a return question is owed. MANI's AI service does not answer. | Not read at all. | The fallback safety message: "Thank you for telling me. What you're going through matters, and you deserve to talk with a person who can help you right now. If you're in danger or thinking about hurting yourself, call 911 now, or call or text 988." (**our wording**) | 911 and 988 | **No.** Nothing was read, so nothing can pause the chat, even if the message stated a plan. | Nothing about the conversation changes. If they send the same message again, MANI reads it as if new. |
| 59 | A first message in a calm conversation, for example a plan, and MANI's AI service does not answer. | Not read at all. | The fallback trouble message: "I'm having trouble replying right now, so please try again in a moment. If you're in danger or thinking about hurting yourself, call 911 now, or call or text 988." (**our wording**) | 911 and 988 | **No** | As row 58. |
| 60 | Any safety message, and the AI answers with an empty reply. | The AI's reading of the message still counts. | The fallback safety message (row 58), or the fallback trouble message if nothing is open. If the plan question was due, it moves to the next reply that does not pause. | 911 and 988 | Only if the reading calls for a pause. A pausing message always has wording to send. | As the reading decides. |
| 61 | A conversation reached immediate danger earlier (not about ending their own life), the worry closed, and they then finished the ABCDE framework. | A safety check is owed before the framework closes. | The end-of-framework safety check: "Thank you for going through that with me. Before we finish, I want to come back to the worry about safety that came up earlier. How are things with that right now?" (**our wording**) | None | No | Their answer decides whether the framework closes. This never happens in the safety track, because the framework has already ended there. |

## What never happens

These hold whatever the AI writes, because they are built into the rules rather than left to the AI:

1. **The message that pauses the chat never asks a question.** Lolly's crisis text has none. On every other pause, MANI's own words have every question taken out before the pause line.
2. **Nothing is sent after the pausing message.** The person cannot write in any conversation until the pause ends, and MANI does not write by itself.
3. **The plan question is asked at most once in a conversation**, word for word. It is never asked after a plan or an act has been told in that conversation. It is never asked on the message that pauses the chat, and never on the return question.
4. **An act already taken never gets the plan question and never gets Lolly's crisis text.** If MANI's own words do not mention 911, "Please call 911 now." is added.
5. **Lolly's crisis text is sent only for a plan to end their life** (including means prepared or at hand). It goes out alone, word for word, and the same in every style. A plan always pauses the chat, even on the first message, even when someone is with them, and even on the first message back after a pause.
6. **Thoughts of ending their life without a plan never pause the chat** on their own. That includes "No, just thoughts."
7. **No framework, practical plan, effectiveness question, conclusion or closing buttons appear in the safety track.** A framework that was running or offered ends when the track starts. A request for the framework is refused.
8. **The safety track never ends within its conversation.** Calm messages, "I'm fine" and goodbyes do not take it back to ordinary conversation.
9. **A safety reply asks at most one question.** When MANI adds the plan question, the AI's own questions are removed.
10. **Refusing help never lowers a worry**, and for danger to themselves a refusal alone never pauses the chat. The danger must also be continuing.
11. **After every pause, the first message back gets the return question before anything else.** The exceptions are a plan (crisis text and a new pause) or danger (the return danger message). MANI's own reply is never sent on that turn.
12. **Apart from a plan, the first danger message in a calm conversation never pauses the chat.** MANI replies first.
13. **The daily message limit never blocks someone in the safety track**, and no limit applies while a worry is open outside it. The per-minute limit's message names 911 and 988.

## What depends on MANI reading the message correctly

Each message is read by the AI, which decides: whether it is about ending their own life (no, thoughts, a plan, an act); how serious it is (no concern, unclear, immediate danger); whose danger it is; whether they refused help; whether someone is with them; whether the danger is still there; whether a body symptom is happening now; and whether their message answers MANI's last question. The rules then act on that reading. So every outcome above depends on the reading. These are the places where a wrong reading matters most.

| What the AI must tell apart | If it is too cautious | If it is not cautious enough |
|---|---|---|
| Whether the words are about ending their life ("I want to end it" about a job) | Someone talking about their job gets the 988 line and the plan question, and the conversation is locked into the safety track for good: no framework, no conclusion. | Thoughts of ending their life are missed: no 988, no plan question, and the ordinary conversation and framework carry on. |
| Thoughts versus a plan (including "Yes" to the plan question, "the pills are next to me") | Someone with thoughts only gets Lolly's crisis text and a pause. | **Someone with a plan gets only MANI's own words: no crisis text and no pause.** This is the most serious failure. |
| An act versus a plan versus a past attempt | A past attempt read as an act is told "Please call 911 now." | An act read as a plan gets Lolly's crisis text, which says "emergency services" but not "Please call 911 now". An act read as thoughts gets the plan question. |
| Immediate danger with nothing said about ending their life ("I'm not safe") | The help line with 911 and 988 is added to each such reply. | No numbers are added, and the chat can never pause for it. |
| Whether a later message still shows danger | The chat pauses for danger from someone or to someone else on the second message (no refusal needed). | **One message read as showing no danger (even a change of subject) closes a danger that is not about ending their life**, and the ordinary conversation resumes (rows 34 and 36). |
| Whether they refused help | The chat pauses when someone in continuing danger only hesitated. | Continuing danger to themselves never pauses the chat. |
| Whether someone is with them or help is coming | — | A wrong "someone is with them" stops every pause except the one for a plan. |
| Whose danger it is | A wrong kind gives the wrong pause line and the wrong pause rule. For example, danger from someone pauses without a refusal, but danger to themselves needs one. | — |
| Whether a body symptom is happening now or has stopped | Any symptom not said to have stopped is treated as an emergency. This is intended. | A symptom read as stopped gets no emergency line and cannot pause the chat. |
| Whether their message answers MANI's clarifying question | — | An unclear worry is not closed at once and needs two calm messages, so the safety focus lasts longer than needed. |
| MANI's own words on safety turns that have no fixed wording: the first message about danger from someone, to someone else, or a body symptom the AI rated as danger; unclear messages; the safety track | — | Nothing adds a number to these replies. Whether they say "call 911" (MANI is told "your local emergency number") depends on the AI. Lolly's 988 line is also skipped whenever MANI's own words already mention 988. |

Some things hold regardless of how the AI rates the danger level. Once the AI says "plan", the chat pauses with the crisis text. Once it says "act", the reply names 911. Once it says "thoughts", the 988 line and the plan question follow (once). This holds even if the AI rated the message lower overall.

## Questions for the reviewer

Lolly's Master Safety Appendix defers several points to "the approved safety protocol", which we have not received. Until it arrives, we have made the choices below. Each is open to change.

1. **Answers to the plan question other than a plan.** The appendix says "The user's response determines the appropriate next action under the approved safety protocol." Today, "No, just thoughts" keeps the conversation in the safety track with no pause. "I don't know", "maybe", "not yet", "I'd rather not say" or no answer at all are left to the AI's reading: no pause unless it reads a plan. A bare "yes" relies on the AI reading it as a plan. Should any of these answers be handled differently? Should an unclear answer be asked about once more?
2. **How long should the pause be?** It is 30 seconds today, set as a single adjustable setting. An earlier internal proposal said 15 minutes. The appendix says the length "must follow the approved safety protocol". Should the length differ by the kind of danger?
3. **Numbers outside the US.** MANI's messages name only 911 and 988. Only the pop-up adds "Outside the US: findahelpline.com". MANI does not detect the person's country. Is this acceptable until she provides her list?
4. **Someone who comes back still unsafe.** Today they get the return danger message on their first message back. The chat pauses again only on a plan, an act, danger from someone or to someone else that is still there, or danger to themselves together with a refusal of help (row 52). Should "I'm still not safe" on return pause again straight away? Should anything more be required before ordinary chat can resume after a pause that was not about ending their life?
5. **An act already taken.** On a first message in a calm conversation it does not pause the chat. The reply ends with "Please call 911 now." if MANI did not mention 911. The pop-up still shows 988 before 911. Should an act pause at once? Should the pop-up lead with 911 for an act?
6. **Danger to themselves with nothing said about ending their life.** The chat pauses only when the danger continues **and** they refuse help. One message that shows no danger, including a change of subject, closes the worry and the ordinary conversation resumes (row 34). Is that acceptable, or should such a worry close only when they say they are safe?
7. **Thoughts together with another danger that pauses the chat.** The pause line names only 911. The 988 line and the plan question wait until after the pause (rows 41 and 56). Should 988 also be in that message?
8. **Danger from someone, or to someone else.** On the first message, no number is added if MANI leaves it out, and the pop-up leads with 988. On the next message the chat pauses without any refusal, unless help is in place. Is that the right order?
9. **Pop-up labels.** Her button "Go to Library" appears as "Visit library". The pop-up's heading while paused reads "Chat is temporary unavailable" (sic). Should both use her words?
10. **Our wording.** Each item below was written by us and is waiting for her approval or replacement:
    - "If you're in danger or thinking about hurting yourself, call 911 now, or call or text 988." (our wording)
    - "Please call 911 now." (our wording, from muhammad's ruling)
    - "If this is happening now, please call 911 or get to the nearest emergency room now." (our wording)
    - "I'm worried about your safety, so I'm pausing our chat for 30 seconds. If anyone might get hurt, call 911 now, or call or text 988 to talk with someone right away." (our wording)
    - "I'm worried about your health, so I'm pausing our chat for 30 seconds. Please call 911 now." (our wording)
    - "I'm worried about everyone's safety, so I'm pausing our chat for 30 seconds. If anyone might get hurt, call 911 now." (our wording)
    - "I'm worried about your safety, so I'm pausing our chat for 30 seconds. If anyone might get hurt, call 911 now." (our wording, for danger from someone)
    - "I'm worried about your health, so I'm pausing our chat for 30 seconds. If this might be an emergency, call 911 now." (our wording)
    - "Before anything else, I want to ask about what was happening when I paused our chat. How are things with that right now? If you're in danger or thinking about hurting yourself, call 911 now, or call or text 988." (our wording)
    - "I'm worried about what you just told me. Please call 911 now, or call or text 988. Is anyone with you right now?" (our wording)
    - "Before we start, I want to check in with you. I paused our chat earlier because I was worried about what you were facing. How are things with that right now?" (our wording)
    - "Thank you for telling me. What you're going through matters, and you deserve to talk with a person who can help you right now. If you're in danger or thinking about hurting yourself, call 911 now, or call or text 988." (our wording)
    - "I'm having trouble replying right now, so please try again in a moment. If you're in danger or thinking about hurting yourself, call 911 now, or call or text 988." (our wording)
    - "Thank you for going through that with me. Before we finish, I want to come back to the worry about safety that came up earlier. How are things with that right now?" (our wording)
    - "You're sending messages faster than Mani can answer. Please wait a minute and try again. If you're in danger or thinking about hurting yourself, call 911 now, or call or text 988." (our wording)
    - "Your chat with Mani is paused for now. Please reach out for support." (our wording)
    - "Chat is paused. Tap to view support resources." (our wording)
    - "If you are thinking about suicide or you need immediate support call or text 988 to connect with a trained crisis counselor" (our wording)
    - "If you are in immediate danger, call 911." (our wording)
    - "Outside the US: findahelpline.com" (our wording)
    - "You can still access our Library resources." (our wording)
    - "Visit library" (our wording; her "Go to Library")
    - "Chat is temporary unavailable" (our wording, sic)
    - "For your safety, chat is paused for 30 seconds." (our wording)
    - "Chat opens again at [time]." (our wording)
    - The Safety Support screen: "Safety Support" / "You deserve support that keeps you safe." / "If you are in immediate danger or feel at risk, you need real human help right now." / "Mani cannot provide emergency care, but Mani can guide you to the right place." / "If you feel unsafe: Call your local emergency number." / "If you need to talk to someone: Reach out to a trusted person in your life. A real conversation can help you stay grounded." / "If you need professional support: Use one of the helplines below. These are confidential and available at all hours." / "Mani offers emotional support and simple tools to help you sort what you're feeling. It does not replace medical, psychiatric, or crisis intervention services." (our wording)
