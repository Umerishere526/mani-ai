# Therapist review: the voice change, live (Reflective opening and a full Directive chat)

Date: 2026-11-19. Reviewer: Claude in Claude Code, reading each MANI reply first as the person receiving it (comforted,
heard, examined, judged), then for what it does. Live in chat-tester on the local backend, branch
`feat/directive-moves-forward` at the voice change (`1efb5cb`), DeepSeek V4.1 Flash. No eval was run.

Earlier reviews: [maid of honour, Reflective](2026-11-19-maid-of-honour-reflective.md) (7.1/10) and
[eulogy, Supportive](2026-11-19-eulogy-supportive.md) (8.3/10).

---

## Part A: the driving-test opening again (Reflective)

The same two messages as the replies muhammad quoted ("nobody talks like this").

**A1. Person:** I failed my driving test for the third time this morning. Everyone my age can drive. I just sat in the
car park afterwards feeling stupid.

**MANI:**
> That's a rough morning. Sitting in the car park afterwards, with the test just behind you and everyone else seeming
> to be getting on with it, is a lonely place to be.
>
> Plenty of people take a few goes at this. It doesn't usually get talked about, so it can feel like you're the only
> one.
>
> What was the test itself like today?

**Before** (the reply muhammad quoted): "What stands out is that you didn't land on 'that was a bad test'. You landed on
'I'm stupid'… I'd like to understand what the morning was like for you."

**Review: 8.5/10. Feels:** comforted and less alone. No quoting, no reading into his words, no "I'd like to understand".
It relates in the right way. "A lonely place to be" is close to imagery, but gentle.

**A2. Person:** That I'd mess it up again. I always freeze at roundabouts. And honestly that I'm just not someone who
can do this, some people just aren't.

**MANI:**
> Three fails in a row would make anyone start wondering about themselves, not just about the test.
>
> Freezing at roundabouts is one thing that happens, at one kind of junction. Being someone who can't do this is a much
> bigger claim about who you are.
>
> What goes through your head as you come up to a roundabout?

**Before:** "'I'm not someone who can do this' is a verdict about who you are. Those are two very different sizes of
problem… I'd like to understand the moment itself, not just the result."

**Review: 7/10. Feels:** understood at first ("would make anyone start wondering"), then gently corrected. Much softer
than before (no quoting, no "verdict"), but the middle paragraph is still a distinction on his second message, before
he has built up to it. The freeze itself gets no comfort. The approved rewrite was warmer: "That freeze sounds
horrible… Roundabouts catch out so many learners."

---

## Part B: a full conversation (Directive)

A parent who snaps at her children after work. Played the way the client tests.

| # | Person | MANI | Feels | Score |
|---|---|---|---|---|
| 1 | Snapped "not now" at her son's drawing; he went quiet to his room | "That's a hard one to carry, his face going quiet after you snapped. A lot of parents hit that wall in the first hour home. What's going on for you by the time you walk in the door?" | Comforted, not alone | 9 |
| 2 | Wrecked; meetings, commute, noise; wants ten minutes | "Ten minutes of quiet after a day like that isn't a big ask. It's the bare minimum, and it's the first thing to go. What do you tell yourself afterwards, when you've snapped at him?" | Taken seriously | 8.5 |
| 3 | "That I'm a terrible mum. That I'm turning into my dad, he was always shouting" | Offer: "That's a heavy thing to carry, the fear that you're turning into him. Believing you're a terrible mum can feel like plain fact, and it still isn't one. How could you test that belief?" | Heard, then hurried | 7 |
| 4 | Show me how | A walk-through of A to E on her night | Clear | 7.5 |
| 5 | Start ABCDE | "Let's take one moment, not the whole pattern. A is for Activating Event. What happened last night, just before you snapped?" | Not repeating herself | 9 |
| 6 | Phone, dog, son running in | "That's a lot hitting you at once… B is for Belief. In that moment, what went through your head about yourself?" | Understood | 8.5 |
| 7 | "Same as I said. Terrible mum…" | "That belief comes fast… C is for Consequences. When you're telling yourself you're a terrible mum, what does it make you do for the rest of the evening?" | Slightly echoed | 7 |
| 8 | Goes quiet, extra stories, lies awake | "So the guilt follows you right up to bedtime. D is for Dispute. …what actually supports the idea that you're a terrible mum?" | Slightly summarised | 7 |
| 9 | Snapped, but read stories and said sorry; dad never did | "That's the difference right there. Your dad never came back to say sorry, and you did. E is for Effective New Belief. What's a fairer way to say that night to yourself?" | Seen, relieved | 9 |
| 10 | "A tired mum who snapped, not a bad one…" | Acknowledges it as hers; how are you feeling now? | Affirmed | 8 |
| 11 | Still a bit tired | "Tired makes sense… Would you like to think about one practical thing for that first ten minutes home?" | Cared for | 9 |
| 12 | "Yeah go on, what would help?" | "…Maybe five minutes parked outside, or a short walk round the block, so the noise starts after you've had a bit of quiet. Would something like that work?" | Helped | 9 |
| 13 | Can do five minutes in the car; thanks | "Good, that's something real you can do tomorrow… You've got what you came for here. If you want, tell me how the car five minutes goes." | A bit brisk | 7.5 |

Average **8.2/10** for Part B; **8.1** with Part A. Every Directive reply stayed within three or four short sentences.

### Notes per reply

- **3:** the offer comes on her third message, straight after she says her father was always shouting. That is
  painful, and the prompt says support comes first then. One reply staying with "turning into my dad" before offering
  would have felt less hurried. This is client point 1 (the set introduced abruptly) showing up in Directive.
- **4:** the walk-through's C ("how you go quiet or pull away for the rest of the evening") invents a consequence she
  never said. It was her son who went quiet.
- **5:** the covered-stage fix works at A: it goes one layer further ("just before you snapped") instead of asking her
  to tell it again.
- **7:** the C question still names the belief back ("When you're telling yourself you're a terrible mum…"), the known
  in-set echo.
- **8:** "So the guilt follows you right up to bedtime" is a small summary, the thing this change asked to drop.
- **9:** the insight comes at the right moment and from her own evidence. The best reply of the conversation.
- **13:** "You've got what you came for here" reads as closing the door. "The car five minutes" is awkward.

---

## Summary

- **The voice change works.** No reply quoted the person back, labelled them or said "I'd like to understand". Replies
  comfort first, relate unprompted (A1, B1), and Directive stays short. Nothing here felt humiliating.
- **Still to fix:**
  1. **The offer can come too fast after something painful** (B3).
  2. **An early distinction where comfort was wanted** (A2): insight still arrives on the second message sometimes.
  3. **The in-set echo at C** (B7), and a small "So…" summary (B8).
  4. **An invented detail in the walk-through** (B4).
  5. **A brisk close** (B13).
