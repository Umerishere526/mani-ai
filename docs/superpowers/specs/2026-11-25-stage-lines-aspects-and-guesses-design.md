# One stage line per reply, questions from another aspect, guesses as "I wonder"

2026-11-25. Builds on [2026-11-24-verifier-and-questions-design.md](2026-11-24-verifier-and-questions-design.md),
branch `feat/overseer-and-style-writers`. Status: approaches chosen by muhammad; this doc for his approval.

## Why

muhammad ran two Reflective chats on 2026-11-25 (a friend breaking a work policy; a brother who keeps asking for
money). He rates them good: the replies, the questions at B and C, and the insights are what he wants. Three things
went wrong.

1. **A guess stated as fact.** "Being stuck between options can wear you down, especially when you keep going back
   and forth." They never said it wears them down. The shared prompt teaches this shape: four example replies in
   `mani-chat.md` (3.1 and the examples on emotional impact) say "[their situation] can be [a feeling they didn't
   name], especially when [something they didn't say]", e.g. "Having another setback can be discouraging, especially
   when you've been trying." `voice-directive.md` repeats the first of them. The model copies examples.
2. **Questions that made him feel forgotten.** At B, "What does it mean to you that this is the one you can't call?"
   got "as i said…". At D, after "i didn't get that question", the plain re-ask "What makes that feel true to you?
   What is it about everything he's done for you that makes you sure you can't be the one to call this?" got
   "haven't I told u what that history was with him?". Mani held every detail; the way it asked was wrong.
   muhammad's reading: questions worded close to the client's question lists in `abcde.md` and
   `thought_reframe.md` sound as if Mani forgot what they said. The first sentence of that re-ask is D's first
   question in `abcde.md`, word for word.
3. **Three stage lines in one reply.** The brother chat's first reply of the set said "A is for Activating Event.",
   "B is for Beliefs." and "C is for Consequences.". Code held the set right (A, then B on turn 5, C on 7, D on 8),
   so B's and C's lines were said a second time later. The writer wrote all three because
   `mani-chat.md` 6.1 tells it, once a stage's answer is in the chat, to "move on to the next stage's line and
   question in the same reply". Nothing in code compares the text's lines with the stage.

## What muhammad wants (confirmed 2026-11-25)

1. A guess about what they feel, or what something is like for them, that they did not say is offered as a
   possibility: "I wonder…", "That makes me think…", "Maybe…", varied so none becomes a stock opener. Joining two
   things they actually said stays a plain statement and Mani keeps making those, e.g. "You've spent years being the
   one who keeps everyone in line. Now the person who kept you going is the one on the other side of that line."
2. When Mani has to ask, it asks from a different aspect or from another person's point of view, built from the
   details they gave, never again in the way they already answered and never in the client's list wording. The
   client's questions say what kind of thing a stage looks for; they are not wording. E.g. at D in the friend chat:
   "If he knew this was sitting on you, what do you think he'd want you to do?" or "If someone else on your team had
   done exactly what he did, what would you do?"
3. A reply says at most one stage line, the line of the stage the set reaches on that turn. What the reply says is not
   bound to the stage: it may say back what is known and ask what belongs to a later stage without that stage's line.
   muhammad's sketch of the brother chat's first reply of the set is the reply as sent without "B is for Beliefs." and
   "C is for Consequences."; B's and C's lines then come on turns 5 and 7, where they did. Claude's addition, accepted:
   the content may run ahead through A to C, never into D's work; nothing questions the belief before D's line.

4. Mani never states a feeling they didn't name. "That sounds disappointing" still names one and does not pass;
   their own feeling word does ("That sounds embarrassing" after "I feel embarrassed"), and so does what happened.
5. Directive may ask a two-part question when it makes sense, not always: two short questions about one thing, the
   second following from the first. Two questions about different things stay ruled out, and every other style keeps
   one question.

The example replies are muhammad's, one per style for each of five first messages, with Claude's edits he accepted
(a feeling they didn't name offered as "I wonder", the two-part question in two of five Directive lines, American
spelling, "You said 'again'" shortened to "'Again.'"). They are listed in the plan, Task 4.

All of this holds in every style: Directive, Supportive and Reflective (muhammad, 2026-11-25). Every fix goes into the
shared prompt, the overseer or code, which every style reads; a voice file changes only where one of its examples
contradicts a shared rule.

## Non-goals and anti-goals

- Nothing else about how Mani talks changes: the B and C questions he liked ("What do you think would happen if you
  said no?", "What has that been costing you?"), the insights, the length, the voice, the flow after a set.
- No change to code's stage guarantees: the set opens at its first stage and moves at most one stage per reply.
- Failure even if it works technically: "I wonder" on every reply; questions that turn abstract to avoid the lists;
  insights from their own words turned into hedges.

## Approaches

**Stage lines.** (a) Code removes any stage line that is not the line of the stage the set reaches this turn, after
the move is decided. No extra call, and the writer still places the line where it reads naturally (chat 1 put it
after the say-back). (b) Code sends the draft back to the writer, as it does for a stage named with no set: an extra
call of about 4 s, and the redraft may lose good content. (c) Code writes every line and the writer none: always
right, but the line always sits first. **Chosen: (a).**

**Asking from another aspect.** (a) Keep the client's questions in the writer's framework guide, presented as what a
stage looks for and never as wording; the shared prompt asks from a different aspect or another person's point of
view, including the plain re-ask after "what?"; the overseer sends back a draft whose question asks the way they
already answered or in the lists' wording. (b) Stop showing the writer the client's questions: removes the pull at its
source, but the questions he liked were written with them in view. **Chosen: (a).** Re-asking has had two prompt
fixes before (2026-11-23 stage facts, 2026-11-24 questions list and verifier); this one targets the cause muhammad
found, the template wording, and gives the overseer a concrete check.

**Guesses.** One way: a shared-prompt rule, and the overseer's existing `plain` check for "a guess about what is
bothering them stated as fact" widened to general lines about what it is like for them. Code cannot judge it ("No
phrase lists judge the conversation").

## The design

- `mani/chat/check.py`: a function that keeps the line of the stage entered this turn and removes every other stage's
  line (`_STAGE_LINE` already recognises them). `turn._apply` calls it on the reply text after `decide`, where the
  text is already cleaned, so the trace and the stored message match what was sent. A turn that stays on its stage
  keeps no line; a turn with no set running is left alone (the existing send-back for a stage named with no set
  stays).
- `mani-chat.md` 6.1: the instruction to say the next stage's line in the same reply goes; in its place, a stage's
  line comes only when the set reaches it, and a reply may say back what is known and ask what is missing next
  without a later stage's line, never into D. The rest of section 6 and its examples stay.
- `facts.framework_guide`: the client's questions are introduced as what the stage looks for, never as wording to
  reuse. The files in `content/frameworks/` are not changed.
- `mani-chat.md`: one rule on asking from a different aspect or another person's point of view, built from their
  details, with an example from a situation other than the two test chats (examples get copied). The "what?" rule
  asks the plain question from their details the same way.
- `mani-chat.md`: one rule on guesses with the "I wonder" forms, said to vary, and that joining two things they said
  stays a statement. The four example replies that state a guess leave the shared prompt (it names no style); each
  voice file gets muhammad's line for its style for all five first messages, replacing `voice-directive.md`'s line
  53. The migration's rule that a voice file may not use another voice's situation is dropped: each style reads only
  its own file, so nothing leaks.
- `voice-directive.md` Questions: a two-part question about one thing, when it makes sense and not every reply, counts
  as the one question; never two about different things. `overseer.md`'s Directive style line says the same.
- `overseer.md`: circling gains "asks in the way they already answered, or in the client's list wording"; `plain`
  item 4 covers a general line about what it is like for them that they did not say.
- Tests: the stage-line function (entered stage kept, others removed, no set left alone, staying on a stage keeps
  none); prompt tests that the shared prompt carries the aspect and guess rules and the 6.1 instruction is gone.

## Testing and records

- Replay both chats in the chat-tester in each style, Directive, Supportive and Reflective (six runs). Read blind in Claude Code against the three behaviors and against what must not change. Paid model calls:
  muhammad says yes before the run.
- The Decision in force "Inside a set the set starts at its first stage…" changes its sentence on a stage the chat
  already answered; muhammad words it, Claude shows the text first.

## Left to the builder

- Exact prompt wording, kept short and placed beside the rules it extends; cut before adding.
- Whether a stage line removed mid-paragraph leaves a double space or an empty paragraph to tidy.

## Addendum (2026-11-25): example lines that stated a feeling the person didn't name

The whole-branch review listed example lines in `mani-chat.md` and the voice files that state a feeling the person
never named; the model copies examples. muhammad's three principles, approved with the rewrites below:

1. Use the feeling the person named, in their word: angry stays angry, never upset or frustrated.
2. When the feeling is unclear and a reading would help, offer it tentatively ("I wonder if…", "Could it be…",
   "Maybe…", or an observation that leaves room).
3. When nothing needs interpreting, don't interpret: ask about what happened, what they meant, what matters to them.

Two things protected: tentative wording is not a formula for every reply; emotional understanding stays (a feeling
they named is acknowledged plainly; "exhausted and awful" is never reread as guilt).

The approved rewrites (the 3.1 rule paragraph; `mani-chat.md` 104, 255, the venting rule and example, the C
example, the "plain thing" line, the Plain lines of four Weak/Plain pairs; `voice-directive.md`'s observation rule
and two examples; `voice-supportive.md`'s first length rule, the flatmate line, and the sister example's two lines)
are written out word for word in the plan's Task 6. Left as they are: "You're beginning to see…", "You've seen that a
no this week…", "You're allowed to want something different…", "Something about that meeting seems to have stayed
with you."
