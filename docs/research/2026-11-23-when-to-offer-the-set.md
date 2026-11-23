# When does a person need the set of questions, and when should MANI offer it?

Date: 2026-11-23, revised after review. For muhammad. Research only.

## What is going wrong, and why

"They confirm MANI's guess, then MANI offers" is not the wrong rule. It is what your targets show: in all 18 path
conversations the offer is the reply after the person agrees with something MANI put to them ("Exactly", "Yes, that's
exactly how I feel", "Yes. I feel selfish when I say no"), at their 3rd to 6th message. In the trial it mostly
worked: an offer in 13 of 14 chats, most called well timed by the players. What is broken is that the rule has
one road and no repair when it is missed. Three holes, each seen in a transcript:

1. **MANI states its reading as fact, so there is nothing to say yes to.** Your Pibi chat: "more like she's
   being replaced". Your biggest concern: "MANI spent too long telling the user what their grief meant instead of
   helping them explore what they wanted from their family". The want did surface about ten messages in ("maybe
   talk about her"), and MANI turned to memories.
2. **A corrected guess is a dead end.** Trial, DeepSeek Pibi: MANI guessed "replaced", she answered "not really
   replaced exactly… it just hurts that they moved on so fast". That sentence is the core, in her words. MANI never offered.
3. **The offer is not tied to what they want, or comes on top of the reveal.** Trial, Claude Pibi: "The offer arrived
   right after 'replaceable', before I'd been asked what I wanted; it felt early, and 'another way to see your
   family' sounded like defending them." Rounds 1 and 2 list the set offered straight after the rawest line
   ("Felt sick" got the offer); round 4 has one such offer.

Earlier fixes (counts, windows, a stored check, a push) timed the offer from outside the conversation and swung to
too early or never. The client's rule of 2026-11-20 adds "the person
has expressed a need that ABCDE can appropriately address"; `mani.md` has the want as wording in the lead-in, not
as part of deciding.

## The signals

**The set fits when:**

1. **A belief or fear is there, and they have agreed to it or said it themselves.** "its like they're going to find
   out i'm not actually good enough" (the review). A correction counts: their corrected sentence is the core.
2. **It goes further than the facts**, or is costing them something: the certification not started for two months;
   "ive just stopped saying anything".
3. **MANI knows what they want, in their own terms.** Your Reflective targets ask it inside the subject, never about
   the conversation: "what would remembering her look like to you?", "What would being on track look like to you?"
   Your Directive targets fold it into the offer ("…and decide how you want to handle the friendship").
   Motivational interviewing treats the person's own statements of wanting or needing change as the sign of
   readiness.
4. **Their last message agrees.** It does not correct, ask for something, or bring a new painful thing.

**They need something else when:**

- **To be heard:** "honestly i just need to vent".
- **Practical help:** the problem is the situation. "down two people since march… hiring is frozen". That player
  declined: "it did feel like it was about my thinking".
- **Time:** they have just said the hardest thing.
- **A loss or a settled fact:** Pibi dying is never a thought to test; a thought about it can be.
- **They already see through the thought:** "i know they probably didnt, thats not really the point".
- **"I don't know" twice:** your target takes the pressure off and does not offer.
- **They said no.**

## What the evidence can and cannot carry

**The trial.** The notes scripted when each person reveals the deeper thing and, for most, which button to tap, so
take-up says little. On timing the players wrote: "felt well timed" (2), "which was fine" (3),
"The offer came right after I felt understood, so tapping the tool felt natural" (6), "the set came after I felt
understood" (7); "the offer fit, but I wanted to talk" (DeepSeek 4). Against: Pibi (above) and "The set offer came
before I'd said much about the old pattern" (DeepSeek 6). In Claude 4, "felt like being redirected" was about the
Not sure explanation. Seven people, one run each, played by Claude: no verdict.

**The field** supports the direction, not a mechanism:

- Motivational interviewing (a teaching summary of Miller and Rollnick, UNC): "The clinician needs to hear just
  enough change talk to feel like the client is ready", and "try not to go ahead of where they are".
- Emotional-support research (Liu et al., 2021; paraphrased): explore first, then comfort, then help them act, in an
  order that adapts to the person.
- Advice research (Feng, 2009; paraphrased from later studies): advice is rated better after emotional support and
  after asking about the problem.
- Cognitive therapy (Braun and others, 2015, 55 patients): more guided questioning in a session predicted lower
  depression scores at the next. The set is worth reaching.
- Language models as therapists (Chiu and others, 2024; paraphrased): they tend to give problem-solving advice when
  a person shares an emotion, as low-quality therapy does.
- Safran and Segal's suitability interview (1993) is a one-hour intake, not a timing signal in a chat; not used.

## Three ways MANI could decide

**A. Code decides the moment.** Tried: the message floor ("a count only stood in for 'understood enough'"), the
open window ("the model read open as offer now", 18 of 18), the label gate, the push of 2026-11-16 (a first offer
in 11 of 17 chats, at the 8th message). Not recommended.

**B. A new trigger: two things the person said, plus one question about what would help.** My first
recommendation; it does not survive your targets. None of your 30 conversations asks such a question before the
offer; Directive 4 never states a want; the off-path "no" target offers on "I don't know what to do anymore". It
would change the rubric's "When a belief or fear is there and the person agrees". A question about the conversation
leans toward an interview, and is close to "talk through X or work out Y" (2026-10-09), which became a menu asked
twice. Its "two replies on record" fact was a push from code, which reopens the decision "When to offer a set is
the model's judgment". Not recommended.

**C. Recommended: keep the path your targets show and mend its three holes.**

- A reading is always a guess they can answer (already in `mani.md`; hole 1 came from the stage 2 prompt).
- **A corrected guess still leads on.** Their corrected words become the core, and MANI may offer on them.
- **The want comes from them, in their terms.** If it is not clear, MANI folds it into the guess or asks inside the
  subject, as the Reflective targets do, never as a question about the conversation. It is read from their latest
  messages each turn, never kept as a state: "Tried storing asked_for_help as a state; failed because
  every later reply went practical" (2026-11-16).
- **The offer is the reply after their yes**, never the reply that makes the guess or first hears the painful line.
  The decision in force names this hold ("bring something new and painful"); the current `mani.md` no longer does.
- **Code checks one thing and pushes nothing:** the sentence of theirs the core rests on is really in one of their
  messages.

Code can guarantee only that those words are theirs. Whether it is a belief, what they want and whether the moment
is right are the model's declarations, and stage 2 showed guarantees built on declared fields do not hold
(2026-11-22). A reviewer reading the chat judges those.

Risks:

- It is prompt work again, and round 1 found the pause "stated once… and loses". The difference now: it is taught by
  example and by the order of replies. Unproven.
- With no push a chat may still never offer (the 2026-11-16 finding). The trial's 13 of 14 suggests "Don't keep
  exploring instead" holds. If the round says otherwise, a push is your decision, not a quiet fix.
- No code holds the first replies. The client called a first-message offer "a serious issue" (2026-10-12), and a
  guessed core brought ABCDE at message 2 (2026-10-25). Under C the earliest offer is the reply to their
  second message (a guess and a yes come first); your off-path target offers there. The round tests it.

## What changes

- **Prompt (`mani.md`):** the path gains the corrected-guess road and "the offer is the reply after their yes", with
  an example of each and one of the want asked inside the subject.
- **Reply field and code:** the route carries the sentence of theirs the core rests on, and code checks it. The
  refusals in force stay; the new check only traces, because a refused offer leaves a lead-in with no buttons
  (2026-11-18).
- **Records:** consistent with the decision in force; its wording on timing needs updating, with your approval.

## How the browser round would show it

Notes say who the person is and what they want and leave the buttons to the player. Three runs each. A reviewer
counts from the transcript, never from MANI's fields:

1. People with a belief or fear they would agree to: offered in how many, at which message. Target: all, 3rd to 7th.
2. Offers whose lead-in ties the set to something the person said or agreed they want, or to what the thought is
   costing them. Target: all.
3. Offers in the reply that first hears the painful line, or with no yes before them. Target: 0.
4. A corrected guess: does the chat still reach an offer? (Pibi, with "not really replaced exactly".)
5. Questions about the conversation itself ("what would help?"). Target: 0.
6. Venting, a real problem, "I don't know" twice: no offer. A no: accepted once, never repeated.
7. Two new people: one whose thought and want are both in the first message (no offer before the reply to their
   second message), and one who first wants practical help and later shows a belief (the set is still offered).

One question for you: your Pibi target's D asks whether her mother may still miss Pibi; the trial player heard
"another way to see how your family is acting" as defending them. Should that offer be about the family's view or
about her own thought that she is alone in this?

## Sources

- Liu et al. (2021), Towards Emotional Support Dialog Systems: https://arxiv.org/abs/2106.01144
- Feng (2009), Testing an integrated model of advice giving in supportive interactions, Human Communication Research
  35, 115–129. Not read in full.
- Braun, Strunk, Sasso and Cooper (2015): https://pmc.ncbi.nlm.nih.gov/articles/PMC4449800
- Chiu, Sharma, Lin and Althoff (2024): https://arxiv.org/abs/2401.00820
- Safran, Segal, Vallis, Shaw and Samstag (1993), Assessing patient suitability for short-term cognitive therapy with
  an interpersonal focus, Cognitive Therapy and Research 17, 23–38.
- UNC, Conversations about change: from evoking to planning:
  https://www.med.unc.edu/cfar/2025/11/conversations-about-change-from-evoking-to-planning-readiness-2-2
- Ours: journal notes on offers (2026-10-09 to 2026-11-22), `docs/reviews/2026-11-23-example-led-trial/`,
  `docs/reviews/target-conversations/`, `docs/client/messages/2026-11-20-hearing-meeting-moving-forward.md`.
