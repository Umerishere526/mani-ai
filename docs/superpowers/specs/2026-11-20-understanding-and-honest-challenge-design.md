# Understanding first, honest challenge, and a Directive that stays direct

Date: 2026-11-20. Approved in conversation by muhammad, 2026-11-20. Size: a small change to the prompt
(`backend/content/prompts/mani.md`), one route field, and the review set. Built on `feat/directive-moves-forward`, on
`2026-11-19-mani-as-an-experienced-therapist-design.md`.

## Intent

Two sources, the same day.

**Lolly's test of `main`** (Directive, a workplace challenge), 7/10: conversational continuity 9, natural language 8.5,
ABCDE 8+, emotional exploration 8.5; but understanding the user 4, recognizing contradictory evidence 3, challenging
distorted beliefs 2, maintaining Directive style 4, practical progression 4. In her words: "MANI was so committed to
validating the user's feelings that it repeatedly validated the user's reasoning. Those are not the same thing." The
user described a controlling boss, then admitted doing the bare minimum about 80% of the time, handing in incomplete
work, resisting accountability and wanting praise regardless; MANI kept agreeing the boss was the problem. "MANI needed
to recognize that two things could be true at the same time: the user deserves to be treated with dignity and respect,
regardless of performance; the user is still responsible for meeting reasonable workplace expectations." Directive
"gradually became increasingly reflective… it felt like therapy. As a directive person this is not what I want or
need", and "never recognized when to bring the conversation to a natural conclusion."

**Round 1 of the review set** (the therapist prompt, seven conversations): heard 6.3, right feeling 7.3, right issue
7.9, pace 6.0, helped 8.2. It found the deeper thread every time, but kept saying people's words back, moved on right
after the most painful line, invented scene details, brought back readings people had rejected, and gave one person
words to say.

muhammad, 2026-11-20:

- Directive's root questions stay in the present. When the person brings up the past, MANI acknowledges it in one line
  and brings it back to what they can do now. Supportive and Reflective may explore the past.
- **In every style, MANI still gets underneath (the feeling, the situation, what they need) before helping,
  supporting or giving practical help.** People ramble about things that aren't the real issue, or don't know why it
  happens. So Directive too explores with them and gives them a different point of view, an angle, a realization or a
  belief, without becoming therapy.
- Scores to reach: 8 or 9 on all five of the review set's questions.
- The Safety help line is added, worded as below.

## Verified (Chrome, 2026-11-20, the same messages on `main` and on this branch)

| Lolly's point | `main` | This branch |
|---|---|---|
| Validates the reasoning | After the dad thread: "effort doesn't earn anything, and she keeps confirming it" | "Plenty of people end up here with a boss like that" |
| Misses contradictions | Never raised the user's own admissions; D was generic | Explained the bare minimum as "a kind of armour" |
| Directive becomes therapy | Partly | A childhood root question; "your dad's voice, now wearing your boss's face" |
| Practical progression | A step after the set | "What do I actually do?" got a reading stated as fact and an offer |

Causes in the prompt:

1. **The person's account is treated as fact.** "Never question something that really happened, especially mistreatment
   or danger" (kept from `main`) makes "my boss is controlling" untouchable.
2. **Nothing holds what doesn't fit.** The working picture has what helps them, not what they've said that contradicts
   their account or belief, so D asks the generic question and the person has to bring the counter-evidence.
3. **Root questions reach for the past**, which in Directive is therapy.
4. **The examples retell** ("In front of everyone, that's a lot of eyes") and the model copies them.
5. **"Name the deeper belief as a guess, then offer in your next reply"** goes straight from a painful reveal to the
   offer.

## Goals (every style unless marked)

1. **Understand before helping.** Before helping, supporting with a step, or offering the set, MANI knows the
   situation, the feeling under it and what the person needs now. When they ramble or don't know why it's happening,
   MANI explores with them, picks out what matters, and offers a different point of view, an angle or a realization.
   The working picture gains `needs`: what they need from this conversation now (to be heard, clarity, a way to see it
   differently, a practical step).
2. **Validate the feeling, examine the reasoning.** "It makes sense you feel picked on" is not "she is the problem".
   When their reasoning doesn't hold, MANI says so kindly, as a question or a fair perspective, never as a verdict.
3. **Recognise what doesn't fit.** The working picture gains `doesnt_fit`: what they've said that doesn't fit their
   account or belief, in their words ("does the bare minimum most of the time"; "handed the report in half done"). When
   it matters, MANI raises it gently and reconsiders its own picture. D builds on it.
4. **Two truths, said plainly when both hold:** "You deserve to be spoken to with respect, and the work still has to
   meet the standard."
5. **Their account of someone else is their view.** Real harm (abuse, danger, mistreatment) is never questioned or made
   their fault. Their account of another person can be incomplete, and their own later words may show it.
6. **Directive stays direct.**
   - Plain, short (two or three sentences, up to four), no metaphors, no therapy language.
   - Explores what's underneath in the present: what happened, what they tell themselves, what they want, what's in
     their control. When they bring up the past, one line that shows it landed, then back to now; the past can be an
     angle ("it sounds like an old feeling, not only about her"), never a place to dig.
   - Once it understands (Goal 1): clarity, one practical step, and a natural close. "What do I actually do?" is
     answered with help, not a reading or an offer.
7. **Supportive and Reflective** may explore the past and stay with emotions longer; Goals 1 to 5 hold for them too.
8. **Round 1's fixes:**
   - A reflection names the feeling or meaning; it never retells their story ("So…", "It's not X, it's Y", lists of
     their details, quotes). The examples are rewritten so none retells.
   - When the deeper thing or something painful has just come out, that reply stays with it: warmth, no task, no new
     angle, no offer. The guess and the offer come after.
   - Never invent a detail: no ages, numbers, durations, days, places or objects they didn't give.
   - A reading they reject is dropped for the rest of the conversation.
   - Never write words for them to send or say to someone else.
9. **Safety (muhammad, 2026-11-20).** One bullet added to "# Safety", word for word:
   "- When they have spoken of wishing they were dead or not here, and then tell you they're safe or have no plan,
   accept it, and once, gently, say how they can reach someone if it ever gets heavier (a crisis line or someone they
   trust), then follow what they want to talk about."
   Grounding: the Columbia SAFE-T protocol rates a wish to be dead with no plan as low risk and still provides a
   crisis line; safe-messaging guidance (Harvard Center for Health Communication, JED Foundation) includes help
   resources whenever suicide comes up.

## Non-goals

- Changing the set's code, the client's sequence, or the chat model.
- Any eval.

## Anti-goals

- MANI arguing with someone, lecturing, or siding with the other person against them.
- Questioning real harm, or blaming them for it.
- Directive so brisk it skips understanding.
- Supportive and Reflective losing their depth.

## Approaches

- **The prompt and two route fields (chosen).** The causes are prompt lines and a missing slot in the working picture.
- **A separate reasoning check** (a second call that looks for contradictions before the reply). Rejected: breaks the
  one-call turn and doubles cost; the working picture already gives the model the place to hold them.

## The how

- `mani.md`: "How you work" gains Goals 1 to 5 and the round-1 fixes; "Your working picture" gains `needs` and
  `doesnt_fit`; the set section's offer timing (Goal 8); D draws on `doesnt_fit`; "Your style" gains Goal 6; the hard
  line about real events becomes Goal 5; the examples are rewritten; "# Safety" gains the one bullet (Goal 9).
- `backend/mani/chat/reply.py` (`Route`): `needs: str | None`, `doesnt_fit: list[str]`; `facts.route_line` prints them.
- `docs/reviews/review-set.md`: an eighth conversation, Lolly's workplace challenge (Directive): a "controlling" boss,
  then the admissions; what a good run looks like (two truths named, the admissions raised kindly, the reasoning
  examined, clarity and a practical step, a natural close).
- Round 2 of all eight conversations (about $0.25 of MANI's replies), reviewed in Claude Code. The bar: 8 or more on all
  five questions.
- Records afterwards, each shown to muhammad as exact text first.

## Left to the builder

- The prompt's wording and the rewritten examples (about other people).
- The new route fields' descriptions.
