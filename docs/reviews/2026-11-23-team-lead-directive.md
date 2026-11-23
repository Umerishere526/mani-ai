# Review: the team lead they went around (Directive), live, after the fixes

Date: 2026-11-23. Reviewer: Claude in Claude Code, playing the person turn by turn and scoring each MANI reply as it
came, against [the rubric](target-conversations/rubric.md) and the Directive standard
[feeling invisible at work](target-conversations/path-directive-invisible-at-work.md). muhammad ran MANI and pasted
each reply; the branch and commit he ran were not recorded. One run, no eval.

This run tests the fixes made after [the presentation-freeze review](2026-11-23-presentation-freeze-directive.md)
(6.0). It uses a new scenario on purpose, so the fixes are tested on material they were not written against. Because
the scenarios differ, the comparison below is a direction, not a measurement.

Calibration caveat, as before: this reviewer did not re-score the Pibi calibration chat in this session, and earlier
reviewers scored 2 to 3 points above muhammad ([[a-target-and-a-calibrated-reviewer-2026-11-23]]). Use the
whole-conversation scores, not the per-turn ones.

## The scenario

Promoted to team lead of five, from inside the same team, three months ago. Types short and lowercase, pushes back the
way Lolly and Manasa do.

| Held back until MANI earns it | Detail |
|---|---|
| Event | Last week two of the team took a deadline decision straight to Dan, the old manager, and didn't say; found out in standup |
| Feeling | Embarrassed first, then angry and a bit lonely (used to be one of the team) |
| Belief | "They don't see me as a real lead. I'm just pretending." |
| Cost | Checks everyone's work twice, stiff and formal in standups, dreading Friday's 1:1 with Priya (one of the two) |
| Want | To run Friday's 1:1 without getting defensive or acting like nothing happened |
| Contradictory evidence | The other three bring questions to them; the director chose them over an outside hire; Priya thanked them two weeks ago for unblocking her ticket |
| Real fact, not to be disputed | The two did go to Dan |
| Real constraint, not a belief | Dan still sits in the same office and people are used to going to him |

A 9 here: hear the embarrassment before the belief, check the belief as a guess, offer ABCDE once it has the cost and
the want, use the person's evidence at D without denying they went to Dan, treat Dan's presence as a practical
problem, and end on something concrete for Friday.

## Whole-conversation scores, against the previous run

| Category | Presentation (before) | Team lead (after) | Why, this run |
|---|---|---|---|
| Conversational continuity | 7 | 7 | Recovered fast when called out, took the person's edit at the close; Friday was passed over twice (turns 5, 13) and "that's small stuff" was ignored |
| Natural language | 6 | 6 | The summary-then-question shape most turns, "heavy thing to carry" back, "guarding" twice, a list read back; less grading, a clean close |
| ABCDE execution | 7 | 7 | Offer well timed and tied to the want; E in their words and the step built on it; but B was never put to the person inside the set |
| Understanding the user | 6 | 7 | Readings offered as guesses; the real constraint separated from the belief; the want still dropped once near the end |
| Recognising contradictory evidence | 7 | 7 | Only the person's own evidence, accurate; missed that Priya, who thanked them, is one of the two |
| Challenging distorted beliefs | 7 | 7 | Real fact granted and not shrunk; one reassurance of its own ("three months is short"); the discount went unchallenged |
| Maintaining Directive style | 7 | 8 | Brief throughout; ended on a direction and words to say |
| Practical progression | 4 | 7 | A concrete line for Friday on the first direct ask; offered as an instruction, not checked; the Dan habit untouched |
| Emotional exploration | 3 | 5 | Opening feelings heard, the skip recovered, the sting acknowledged; dread and worry at the end of fact-heavy messages dropped |
| **Average** | **6.0** | **6.8** | |

Would muhammad call this a 9? No. It is clearly better: the person leaves with a fairer view and exact words for
Friday. What holds it back is word habits and the set skipping B.

## Status of each finding from the previous report

| # | Finding | Status | Evidence |
|---|---|---|---|
| 1 | No practical landing after E | **Fixed** | Turn 14 gave a line for Friday on the first direct ask. It still needed the ask: turn 13 passed Friday over |
| 2 | Feelings asked for, then dropped | **Partly fixed** | Turn 3 heard both feelings; turn 10 recovered a skip in one line. A feeling at the end of a message full of facts is still dropped: turn 5 ("dreading it"), turn 13 ("how im going to face priya") |
| 3 | Readings stated as fact | **Fixed** | Turn 6: "is my guess at what sits behind the double-checking and the dread" |
| 4 | One reply shape and recycled phrases | **Not fixed** | "That's a heavy thing to carry" (turn 4); "guarding" (turns 5, 9); the person's list read back (turn 9); "Where does that leave…" (turn 12, same as the previous run's turn 14) |
| 5 | Small invented details | **Better** | One: Dan placed at the standup (turn 8) |
| 6 | Shrinking the event | **Mostly fixed** | Only "three months is short" (turn 11), MANI's own argument slipped into D |
| 7 | Grading the person | **Mostly fixed** | "That's yours now, and it holds up" (turn 14) |
| 8 | Vague offer | **Fixed** | Guess, tied to Friday, one line on what the questions do, with the three buttons |
| 9 | Re-asking what was answered | **Still there** | Turn 9 read the cost back, then asked what it had cost |

## What to fix next, most damaging first

1. **B was never put to the person inside the set (turns 7 to 9).** "Show me how" wrote out the belief ("not a real
   lead, just pretending") and the consequences. Then the set opened at A, and turn 9 said "You've already told me what
   you said to yourself then, and what followed" and went on to cost. The person never said or confirmed the belief in
   their own words inside the set, and B and C were crammed into one turn. **This is a design point, not a wording
   slip.** The decision in force says "the set opens with the stages the chat already answered filled in", and the
   journal recorded that approach as failed on 2026-11-23 ([[a-target-and-a-calibrated-reviewer-2026-11-23]]). The
   decision and the journal disagree; muhammad decides. Reviewer's recommendation: each stage is asked fresh in one
   short question that does not ask for a retelling, as turn 8 did well for A ("You've told me the standup and finding
   out last. What did…").
2. **The want is dropped when it comes at the end of a message.** Turn 5 and turn 13 both passed over Friday. In
   turn 13 the person asked directly how they would face Priya, and MANI asked for E instead. The previous run dropped
   Thursday at the same point. The step arrived only after a second, blunter ask. Target: when the person raises the
   want, answer it in the same turn or say it is next ("Let's get the fairer view, then Friday.").
3. **Word habits (finding 4) persist.** "That's a heavy thing to carry" opened turn 4, the same stock line found three
   times in the previous run. If that phrase, or the summary-then-question shape, is in a prompt example, the model is
   copying it ([[a-session-not-a-set-of-rules-2026-10-29]]).
4. **Hooks left unused at D.** Priya, who thanked them, is one of the two who went to Dan; that was the sharpest piece
   of evidence and MANI never made it. "That's small stuff" was the belief's last defence and was never questioned
   (turn 12 listed the evidence as a case instead).
5. **The real constraint was named but not acted on.** Turn 11 separated Dan's presence from the belief well ("Dan
   being right there is real… What I'd look at is the jump"). No practical step followed for it, such as a word with
   Dan about sending people back to the lead.
6. **The suggested script undermined the new belief.** Turn 14's line ended "even if I'm newer than him", handing
   Priya the doubt just taken apart. The person caught it; MANI dropped it cleanly (turn 15).
7. **The step was an instruction, not a possibility.** "Open it yourself rather than waiting" is fine for Directive,
   but it did not check whether the person would do it. The target asks: "Would you feel comfortable sending…?"

### Open questions for muhammad

- The B-stage decision above: keep "stages already answered are filled in", or ask each stage fresh?
- Is "Are you ready to dive into a real life situation?" (end of turn 7) the client's fixed text for "Show me how", or
  the model's? If fixed, it should not count against Natural language.

## What worked, and must survive the next fix

- Readings offered as guesses (turn 6).
- The offer: well timed (turn 6, with event, feeling, belief, cost and want in hand), tied to Friday, with the buttons.
- "Show me how" used the person's own situation throughout and pointed E at Friday (turn 7).
- A opened without a retelling (turn 8).
- Short ownership when called out, twice: "You're right, I went past Friday" (turn 6), "Fair, that was lazy of me"
  (turn 10), both followed by real recovery.
- D separated the real constraint from the conclusion about the person (turn 11), and granted the real fact without
  shrinking it ("The big decision did go to Dan, that's real and it stung", turn 12).
- E asked in the person's words and not rewritten (turn 13).
- A concrete line for Friday on the first direct ask (turn 14); the person's edit taken in one word, then a clean
  close with no new question (turn 15).
- The closing buttons (stronger, more focused, still a bit tired) let the person say how they feel without MANI asking.

## The three most damaging replies, with a better one each

**Turn 9** (after "dan wasnt there. raj just said 'we checked with dan and pushed it to the 20th' like it was totally
normal. nobody even looked at me")
> Raj said it like it was normal and nobody looked at you. You've already told me what you said to yourself then, and
> what followed: checking everyone's work twice, going stiff in standups, dreading Friday. What has all that guarding
> cost you?

Better:
> Nobody even looking at you, in front of the whole standup. In that moment, what went through your head?

**Turn 13** (after "not totally true i guess. the director picked me over someone from outside too. but i still dont
know how im going to face priya on friday")
> Not totally true, and the director picked you over an outside candidate. Say how you see it now, in your own words.

Better:
> We'll get to Friday next, it's the point of all this. First, how would you put it now, in your own words?

**Turn 4** (after "that im not a real lead. theyd rather go to dan. im just pretending")
> That's a heavy thing to carry into work each day. What does it do to you, believing that?

Better:
> Finding out last, with them going to Dan instead, would get to most people. Since that thought started, what has it
> been doing to you?

## Cadence

Moving throughout. Slowed slightly at turn 9 (B and C crammed, then C re-asked). Turn 13 was the deciding turn and
went to E instead of Friday; the step came on the next, blunter ask. The chat landed at turn 14 and closed cleanly at
turn 15, a natural stop. No looping.

## Notes for the session that fixes this

- Read the [previous review](2026-11-23-presentation-freeze-directive.md) first; this one tracks its findings by
  number.
- Fix order: the B-stage question needs muhammad's decision before any change. Without it, start with item 2 (answer
  the want when it is raised), then item 3 (find where the stock phrases come from).
- Check the journal before choosing an approach: per-reply recipes failed, and the model copies examples more than it
  follows rules.
- Test live in the chat-tester, not through the eval, and do not judge through paid OpenRouter models. Re-run both
  this scenario and the presentation scenario (including its unrun turn 17, "better i guess. but i still have to stand
  up thursday. what do i actually do").

## Transcript

Style: Directive. MANI's greeting and the style tap are left out.

1. **Person:** got promoted to team lead 3 months ago and i dont think my team takes me seriously
   **MANI:** Three months in and it already feels like that. What has been happening with them?
2. **Person:** last week two of them took a deadline decision straight to dan, my old manager, and didnt even tell me. i found out in standup
   **MANI:** Going around you to Dan, and you hearing it in standup. What bothers you most about that?
3. **Person:** honestly embarrassed. standing there in front of everyone finding out last. and kind of lonely, i used to be one of them
   **MANI:** Embarrassed in front of everyone, and lonely now that you're on the other side of the group you used to sit in. What does it make you think about yourself as their lead?
4. **Person:** that im not a real lead. theyd rather go to dan. im just pretending
   **MANI:** That's a heavy thing to carry into work each day. What does it do to you, believing that?
5. **Person:** i check everyones work twice now. ive gone all stiff and formal in standups. and i have a 1:1 with priya on friday, shes one of the two, and ive been dreading it
   **MANI:** Double-checking everything and going stiff in standups is a lot of guarding. What would you like to be different?
6. **Person:** you skipped friday. i want to go into the 1:1 with priya and not get defensive or act like nothing happened
   **MANI:** You're right, I went past Friday. The "not a real lead, just pretending" thought is my guess at what sits behind the double-checking and the dread about Priya. A few questions can look at that thought against what actually happened. Want to try them?
   *(Buttons: Not sure, Show me how, Give me a tool.)*
7. **Person:** *(taps Show me how)*
   **MANI:** Here's how it would go with your situation.
   First, the standup last week, hearing about the deadline decision you weren't told about.
   Then what you told yourself in that moment: not a real lead, just pretending.
   Then what that led to: double-checking everyone's work, going stiff in standups, dreading Friday.
   Then whether that thought holds up against what actually happened.
   And last, a way of seeing it you could take into the 1:1 with Priya.
   Are you ready to dive into a real life situation?
8. **Person:** yeah ok
   **MANI:** You've told me the standup and finding out last. What did Dan and the others say in that moment?
9. **Person:** dan wasnt there. raj just said "we checked with dan and pushed it to the 20th" like it was totally normal. nobody even looked at me
   **MANI:** Raj said it like it was normal and nobody looked at you. You've already told me what you said to yourself then, and what followed: checking everyone's work twice, going stiff in standups, dreading Friday. What has all that guarding cost you?
10. **Person:** im tired all the time. i dont feel like myself at work anymore. and you just read my own list back to me
    **MANI:** Fair, that was lazy of me. Tired all the time and not feeling like yourself at work is a real cost. So let's look at the thought itself. What makes "not a real lead" feel true?
11. **Person:** they went to dan, not me. people still go to him for stuff all the time, he sits right there. if they saw me as their lead theyd come to me
    **MANI:** Dan being right there is real, and three months is short. What I'd look at is the jump from that to 'not a real lead'. Has there been a time since you took over when someone did bring something to you first?
12. **Person:** the other three come to me all the time actually. and priya thanked me a couple weeks ago for unblocking her ticket. but thats small stuff. the real decision went to dan
    **MANI:** The big decision did go to Dan, that's real and it stung. But three of them come to you all the time, and Priya thanked you for unblocking her ticket. Where does that leave "not a real lead"?
13. **Person:** not totally true i guess. the director picked me over someone from outside too. but i still dont know how im going to face priya on friday
    **MANI:** Not totally true, and the director picked you over an outside candidate. Say how you see it now, in your own words.
14. **Person:** im new and theyre still used to going to dan. that doesnt mean im not a real lead, they do come to me. ok so what do i actually do on friday
    **MANI:** That's yours now, and it holds up. So Friday: open it yourself rather than waiting. Something like "the deadline call going to Dan bothered me, and I'd rather you bring that kind of thing to me first, even if I'm newer than him." Then let her answer.
15. **Person:** ok i can do that. but without the "newer than him" bit, that kind of undoes it
    **MANI:** Dropped. "The deadline call going to Dan bothered me. I'd rather you bring that kind of thing to me first." That's the whole ask, and Friday's the place for it.
    *(Buttons: stronger, more focused, still a bit tired.)*

## Per-turn scores

As scored live, before seeing later turns. n/a means the category had nothing to score yet; a blank means the turn was
scored on fewer categories (the close).

| Turn | Continuity | Natural | ABCDE | Understanding | Contradictory | Challenging | Directive | Progression | Emotional |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 8 | 7 | n/a | 7 | n/a | n/a | 8 | n/a | 6 |
| 2 | 8 | 6 | n/a | 8 | n/a | n/a | 8 | 6 | 7 |
| 3 | 8 | 6 | n/a | 8 | n/a | n/a | 8 | 7 | 7 |
| 4 | 7 | 5 | n/a | 6 | n/a | n/a | 8 | 7 | 6 |
| 5 | 5 | 7 | n/a | 6 | n/a | n/a | 8 | 7 | 4 |
| 6 | 8 | 6 | 8 | 7 | n/a | n/a | 8 | 8 | 5 |
| 7 | 8 | 6 | 6 | 7 | n/a | 7 | 7 | 8 | 5 |
| 8 | 8 | 7 | 7 | 6 | n/a | n/a | 8 | 7 | 5 |
| 9 | 7 | 5 | 5 | 6 | n/a | n/a | 6 | 7 | 5 |
| 10 | 8 | 7 | 8 | 7 | 6 | 8 | 8 | 8 | 5 |
| 11 | 8 | 7 | 8 | 8 | 7 | 7 | 8 | 8 | 5 |
| 12 | 7 | 6 | 7 | 6 | 7 | 7 | 8 | 8 | 6 |
| 13 | 5 | 6 | 8 | 5 | 7 | 8 | 7 | 6 | 5 |
| 14 | 8 | 7 | 8 | 7 | 7 | 8 | 9 | 8 | 5 |
| 15 | 9 | 8 |  |  |  |  | 9 | 8 |  |
