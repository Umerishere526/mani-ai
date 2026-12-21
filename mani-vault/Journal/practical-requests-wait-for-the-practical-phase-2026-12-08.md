---
date: 2026-12-08
summary: A live Directive chat (roommate and late rent, 7/10) got a script at A, C and E because the pending-request fact said "give it in this reply, wherever the conversation is"; practical help now waits while ABCDE runs and comes first when the options begin. Claude also scored her stage lines as a fault, wrongly.
failed:
  - "Tried keeping every unanswered request in front of every turn 'wherever the conversation is' (2026-11-25); failed inside ABCDE because the fact line outranked the phase rule that practical steps wait, so Mani wrote the words to say at A, C and E, and apologised for one script at B before writing the next"
  - "Tried scoring 'A is for Activating Event.' as a broken rule; wrong because her threshold chats say each stage's line on the reply that moves there, and the no-stage-line rule covers only a reply that stays on a stage"
  - "Tried saying the wait only in the abcde phase prompt and the facts line, leaving the core rule (when they ask outright for the words to say, give it in this reply) as it was; failed in the next live chat, where a request made inside stage A got a script at once, because the core rule named the request and the phase rule did not"
---
> Superseded 2026-12-16 — see [[reply-decides-whether-to-ask-2026-12-16]] (Directive always asks: it now asks only when the reply needs a question)
> Superseded 2026-12-12 — see [[no-framework-in-four-client-chats-2026-12-12]] (an outright ask before any offer no longer sets the framework aside)
> Superseded 2026-12-09 — see [[judge-before-the-writing-tried-and-removed-2026-12-09]] (the judge before the writing)

# Practical requests wait for the practical phase (2026-12-08)

Thread `55717e18-0b77-4b7c-8953-e751caf7c427`, Directive, GPT-6.1 Terra, local build of `main`. muhammad sent
the messages Claude wrote, one at a time, each written from what MANI had just said.

## What the trace showed

The person's 4th message ended "I don't know how to say it without being that person." MANI kept it as
`request_open`, and from then on every prompt carried the fact "They asked for something you have not fully given
yet … Give it in this reply, wherever the conversation is". She said she was not ready for the script, so it never
counted as given and the line stayed through B, C, D and E. The phase prompt's "practical steps wait for the
practical phase" lost to it three times. This is the second chat the pending-request line caused a fault in
([[prompt-log-and-the-supportive-work-chat-2026-12-03]]), so it was treated as a design fault, not a wording one.

## What changed (muhammad approved, 2026-12-08)

- `facts._request_line`: while the framework runs, or a tap starts it, practical help (the words to say, what to
  do, options or a step) is kept in `request_open` and given in the reply that begins the practical options, first.
  Anything else they asked for (an example, what a stage means) is still given in that reply. Under an open offer
  it waits only if the reply starts the framework. Outside the framework nothing changed.
- `phases.md`, abcde: when they ask for a step inside the framework, MANI says it comes after the framework.
- `abcde.md`, E: "or give one thing to do" removed; it contradicted "E offers the belief and nothing else".

## Lessons

- Read the facts block of the turn before scoring a reply as a prompt fault. The cause was one line of code.
- Her threshold conversations are the therapist's standard: Lolly is a therapist and wrote them (muhammad). Score
  against them, as the handoff of 2026-12-08 already said, not against a reading of our own rule summaries.
- Not yet seen live: the same chat with the change in place.

## Open from this chat

- Replies 1 to 3 went to reassurance, a challenge and a want question before the fear she named was said back.
- The two practical approaches were one message in two channels, and the ask never said "on time".
- "Raise the rent" for "bring up the rent".

## The same afternoon: the rule lost again, to the core prompt

Rerun, thread `7fa0a34a-c6bc-4bba-ba01-f70544fc4d73`, Directive. At A she asked "Can you just tell me what to say
to her?" and MANI wrote a script and left the stage. No request was pending (it was made in that message), so the
facts line did not apply; the phase prompt said "say it comes after the framework", and the core prompt's "When
they ask outright for something (… the words to say …), give it in this reply" won. Two prompt rules contradicted
each other and the model followed the one that named the request. Fixed at the source: the core line now carries
the exception ("in the framework, the words to say and what to do come after it") and the phase sentence that
repeated it is removed. If a live chat still shows a script in a stage, the next step is not more wording: use the
reply's own account of itself (`said.move == "help"` while a stage runs), as `check._advises_too_early` does in
understand.

## The decision, the same evening: help asked for is given at once

The core-prompt exception also failed live (a second script, at B, on the prompt that carried it). muhammad then
decided the contradiction himself, the other way from what Claude had built: when they ask outright for help, help
them straight away, and inside the framework that ends it and the conversation goes on from the practical options.
Built: the running line in the facts says so (`facts.ASKED_FOR_HELP`); a stage's reply that finishes with
`ready_for_steps` is written a second time with the practical phase's rules (`runner._with_practical_rules`), since
a stage's prompt does not carry them; a set left before its last stage is set aside, not finished, so it comes back
when they ask (`Decision.left_early`). Kept: a request made before the framework by someone who then chose Try it
waits and comes first when the options begin. Removed: the core-prompt exception.

Lesson for Claude: two rules contradicted each other and Claude picked the winner twice before asking. muhammad
decides what MANI does; contradictions are brought to him with a recommendation.

## Later the same day: the contradiction audit and muhammad's rulings

An Opus subagent read every instruction the model receives and found 15 contradictions. muhammad ruled on each;
Claude built these (793 backend tests pass, none seen live yet):

- The outright ask has its own signal, `asks_for_help`, about the latest message only: `ready_for_steps` stays true
  once said, so reusing it would have rewritten any mid-stage finish as a request for help.
- A framework ended early for help counts as done and is never offered again (the "comes back if they ask" built
  that afternoon was removed).
- Keep chatting, tapped or in their words, and a clear no skip the framework and move to the practical phase
  (`Decision.skips_framework`). Lolly's email of 2026-12-02 says MANI then "deepens its understanding where
  necessary"; the practical phase now carries that.
- Directive always asks: the "gives them something and asks nothing" line is not said in Directive.
- Each style file has a `takeaway` section with her one exchange; the practical section no longer shows a reply
  that asks how they feel.
- At D something untried may be put as a question, as her D does; E's first move is left to the model's judgment.
- Frustrated with MANI, they are asked from a new angle, never the question that frustrated them.
- The stop-phrase list is gone from code (`enforce.typed_stop`, `read_stop`): what "done" means is the model's to
  read in context, as V2 section 17 and Decision 2 say. A plain "bye" now depends on the model reading it.
- The prompt limit is 26,300 (28,600 for the reply that ends the framework), raised because the repetition found
  was not enough.
- Her examples that state a feeling stay as she wrote them.

Found on the way: most of `abcde.md` never reaches the model (`reach`, `question_bank`, `if_unclear`, `confirm`,
`missing`, `explore`, and the text under "How Mani uses it"); only each stage's line, purpose and ready-when are
sent. One line in the filed Supportive workplace transcript was scrambled by the PDF extraction and was put back
in order.

## Directive never says "I'm sorry" (muhammad, 2026-12-08)

A Directive chat on deployed main (year-end stress, an incompetent boss) apologised six times and the person left
more stressed. muhammad ruled the phrase out in Directive, for a mistake and in sympathy; this sets aside Lolly's
Directive safety opener "I'm sorry you're feeling this way". It is a prompt rule only (`style_directive.md`, and
`mani.md` now says "unless your style rules the apology out"); not yet seen live.

## The year-end boss chat on our branch: narrowing and confirming questions (2026-12-08)

Thread `0efafb79-0049-4936-9c53-49a36503c185`, Directive, 7.5/10. The trace showed four causes, all prompt text:
the understand item "when it is general, one recent example" had no limit and was asked three ways (the ledger
labels every such question "situation", so nothing showed the repeat); A and C had no question for a stage already
clear, so MANI confirmed ("Does that capture…", "Does that connection fit…"); B told MANI to ask which thought to
look at; and the reply that moves owed "one sentence on what their last answer showed" even after a bare "yes".
muhammad approved five wordings (`phases.md`, `abcde.md`; decision edited): the example is asked once, A and C ask
one new thing as hers do, B puts the belief that carries the most as a question, the sentence is left out after a
yes or no, and A is one event or an ongoing pattern. Not yet seen live.

Claude's rating errors here: her workplace A is a pattern, her B and C questions are closed, and "Are you open to
exploring some practical options?" is her line. Check her text before calling something a fault.

## The framework was barred on a worry about the employer (2026-12-08)

Thread `23d3ebde-a207-4e52-8090-92be3927f604`, Directive, 6.5/10. At "i don't want the business to collapse" MANI
set `framework_barred` (note: "Do not challenge the reality of the financial concern"), so no offer could follow and
it asked four more intake questions before any help. muhammad ruled that financial danger means danger to the
person themselves; `abcde.md` and the signal's description in `reply.py` now say so. Still open from this chat:
bracket placeholders in the words to say, an either/or the person had to refuse, and that the bar, once set, lasts
the whole conversation. Not yet seen live.

## B asked "How certain does that outcome feel to you?" in two styles (2026-12-08)

Threads `23fc72bd-689b-4171-9352-42b50e4bfe77` (Directive, 8.5) and `481fe371-e4f5-433b-97fa-e1513f3495a8`
(Reflective, 8). The fix that gave A and C a question for a stage already clear left B out: its purpose was a
statement only, so MANI explored certainty, which is D's work. B now asks what they told themselves when it is
unsaid, and otherwise puts the belief as the question, as her workplace B does. Not yet seen live.

## A judge before the writing, behind a switch (2026-12-08)

Thread `de8171ad-c25a-40ba-b7c3-ebadff1434ae` (Reflective, 5/10): MANI asked what she would most like to change,
marked the framework not a fit on her answer (no conclusion had been said yet) and moved to advice she had not asked
for; her real fear came two messages later and the framework could not come back. With the bar of the chat before
it, that is twice in a day that one message's judgment, made while writing, shut the framework out for good.

muhammad ruled: answering MANI's question is not asking for help; when the framework is not a fit MANI stays with
them, offers it if a belief comes out, and gives practical help only when they ask. That is in `phase.after_turn`
for every turn (not-a-fit settles nothing; an outright ask in understand begins the practical possibilities and the
framework then comes back only if they ask). It changes what R220 was read as saying.

He chose a narrow judge over the overseer and the observer, to be tried by hand: `mani/chat/judge.py`,
`content/prompts/judge.md`, `JUDGE_ENABLED` (off by default). It runs before the reply in understand, offer and the
stages, on typed messages only, and decides three things: an outright ask for help, the bar, and not-a-fit. The
reply is then written once under the right rules (no second writing), its own signals for those three are replaced,
and nothing the judge holds back is kept on the record, so every turn decides afresh. A judge that fails or is slow
is left out. The runner reads twice around it (`Model.judge`, `_JudgeNeeded`). Not yet run against a real model:
latency and whether it judges well are unknown.

History checked first: the always-on rewrite (2026-11-25, +5.5 s, 63% timeouts), the reading of the person after
the reply (retired 2026-11-17) and the overseer branch (two prompts drifting). The judge shares its three
definitions with the writer's signals (`Verdict` reuses their descriptions) so they cannot drift.

## The judge's first run, and the belief the framework works on (2026-12-08)

Thread `35d9d385-c006-4ec0-9fd6-f3e5a6821afe`, Reflective, 7/10. The judge answered 15 of 16 turns (one hit the
8 s limit and the turn went on without it), a 5.0 s median at medium effort, $0.015 for the chat, every decision
right: it held the framework back until "we will not have a company in 2027", then cleared, and did not bar it on
the company's future. The whole turn's median was 15.0 s. Low effort is the next thing to try.

The framework took only the last part of her belief (the forecast) and D could only argue market facts. muhammad:
the belief is the whole of it, her view of the boss and what she concludes from it. B now says the whole belief
back (her workplace B does: reasons, then the conclusion as the question); thoughts that are reasons for one
another are one belief; D never questions what happened and may examine her reading of the other person as well as
the forecast. Claude had proposed a different belief (her own options); muhammad's reading matches hers.

Also his, the same message: a general question an earlier answer covers "makes it look like MANI has forgotten
things", so MANI says what it knows and asks for the one new thing by name (C's question drew "I'm stressed" in
three chats); a concern held for something else is never asked about as if it were about them ("for you"); a thin
message gets no line about how the conversation will go. The last sets aside lines like her safety opener "Let's
understand what is making things difficult for you right now".

The prompt limit went from 24,000 to 26,300 in this one day. The next rule should replace text.

## The friend's-birthday chat in Reflective (same day, evening)

A new scenario (a friend who forgot a birthday dinner), typed short and lowercase. Six wordings came out of it,
all approved by muhammad: a no to the question Mani just asked is not a wish to stop (the test message "no i
think thats enough for now" was Claude's and ambiguous, but the rule holds); a goodbye after work names what
they take with them; a first message that names only a feeling is asked what has been happening, and "no clear
cause" is only true after that was asked; a fear they name is asked about once in every style (the sentence
left the Directive file); what they want is asked after stakes and effect are heard; the offer names the whole
belief and takes in what they just said they want; C carries the reason they gave for what they did; D takes up
every part of B's belief, and Reflective puts another view as "may" or "could", never as what their experience
proves. Left alone by agreement: "always the one who texts first" missing at A, and an awkward want question.

The limits rose again, to 26,600 and 28,900. The repetition pass is now overdue.

## The same scenario in Directive (same day, night)

About 9.3 of 10; no "I'm sorry", whole belief at B, both parts taken up at D. Claude scored one reply as a
miss of the new fear rule and was wrong: the trace showed Mani had asked about the fear one turn earlier and
the "fear" was its answer. Read the turn before, not only the reply, before calling a rule missed. One real
gap: at E they said "maybe its more about her than about me"; Mani's notes held it and the reply never said
it, speaking of a "hurt" they had not named. Nothing told Mani what to do with their answer at E, so E now
says a belief they state is said back in their words first, with no feeling they did not name. Limits now
26,800 and 29,100.

## The repetition pass (same day, night)

Read every prompt file for a rule said twice inside one prompt. Real repetition was small: seven sentences or
clauses, about 340 characters, removed from the core and the Directive file with muhammad's approval. The day's
2,800 characters of growth were new rules, not repeats, so a repetition pass does not bring the prompt back to
24,000. Kept on purpose: "unless they ask outright" in each phase, the two shapes for practical steps in the
core, each style's "never becomes" list, the stage lines against asking again, and everything under Safety.
Not removed, waiting for more chats: the framework phase's "It works on the whole belief the offer named".
Limits lowered to 26,400 and 28,700. Seen and left for later: two facts lines from code that say the same
thing in one turn ("No offer can be made yet." and "You cannot offer a set of questions in this reply").

## A tester's Directive boss chat, read by trace (2026-12-09)

Rated 8. Six faults were scored and the trace changed three of them. "What could lead the company into debt?"
drew "dont u already know it?": Mani had filed the worry as new, and it was the fifth fear question in a row
after stakes and effect were heard. A perfect deadline record was told back as "a reason to worry": a fact
that could count either way, read for them. C's link never came because the moment both sides are told the
next reply belongs to D. Three sentences added for these (muhammad approved): the want question comes once
stakes and effect are heard and a later worry is taken in; a two-way fact is said as given; C's link opens
the reply that moves to D. Not faults after reading: B left the company worry out, which the rule allows
(a belief about something else) and the user confirmed. The bare Library line was code standing in for a
title it refused; the local Library table is empty, so Mani had no list and took a title from its example.
Limits now 26,700 and 29,000.
