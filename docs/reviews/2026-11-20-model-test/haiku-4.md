# Model test, conversation 4: The third driving test (Directive), MANI on Claude Haiku 5.5

Run 2026-11-20 in chat-tester, visible Chrome on port 9344, account mh4.*@evals.check, name Sam. Style: Directive.
Same prompt as round 2; the chat model is now Claude Haiku 5.5 (round 2 ran on DeepSeek V4.1 Flash).
16 typed messages, 16 MANI replies. The set was never offered. MANI moved to practical help when he said he wanted
to pass, and the conversation ended naturally when he said that was enough.

Times are the driver's wall time (send to reply settled), which includes about 3 s of polling and settling, so the
model's own time is a little less. On message 12 the driver lost the page once (Playwright "target closed") before any
reply arrived; the page was still there, the message had not gone through, and it was resent. That time is the resend.

---

## Turn 1 (9.9 s)
**Sam:** I failed my driving test for the third time this morning. Everyone my age can drive. I just sat in the car park afterwards feeling stupid.

**MANI:** Three fails is a lot to carry, and failing again this morning must have stung. Sitting in the car park afterwards, feeling stupid, sounds lonely. What was that time in the car like for you?

**Feels:** comforted at first, then asked to say again what he just said.
**Works:** warm, three sentences; "lonely" is a good felt guess; it doesn't argue with "stupid" the way DeepSeek did ("doesn't make you stupid").
**Doesn't:** the second sentence retells his own line. "What was that time in the car like for you?" re-asks what he already told it (he felt stupid) and is therapy phrasing in Directive.
**Score:** 5.5/10
**Better:** "Third time, then sitting on your own in the car park with it, that's a rotten morning. What happened out there?"

## Turn 2 (9.9 s)
**Sam:** I mean I just said, I felt stupid lol. it was the roundabout again, same as last time. I just froze, couldn't decide when to go, and the examiner literally sighed. I knew it was over right there

**MANI:** That moment must have felt awful, freezing again at the same roundabout while the examiner sighed. You could tell it was over before you even got out of the car.

When the roundabout comes up, what happens in your head just before you freeze?

**Feels:** narrated back to; the pushback went unheard.
**Works:** "must have felt awful" names the feeling; one question.
**Doesn't:** no acknowledgement of "I just said"; both sentences retell his details (same roundabout, the sigh, knowing it was over). The question goes into the mechanics, which he'll say next isn't the point.
**Score:** 5/10
**Better:** "Fair, you did say. That sigh would rattle anyone. Is it just the driving that's getting to you, or more than that?"

## Turn 3 (9.9 s)
**Sam:** idk, I just go blank. it's not even really the roundabout though. it's that everyone else seems to manage this stuff fine and I just can't

**MANI:** It's less about the roundabout and more about everyone else seeming to have this sorted while you're still stuck. That's a lonely place to be, and it makes each fail feel bigger. When you compare yourself to them, what do you tell yourself it says about you?

**Feels:** parroted, then understood.
**Works:** "That's a lonely place to be, and it makes each fail feel bigger" is a real felt guess. The question goes to what he tells himself, which is the right direction in the present.
**Doesn't:** opens with the banned "It's less about X and more about Y" retell, the same shape as DeepSeek's Turn 3.
**Score:** 5.5/10
**Better:** "Feeling like the only one who can't do what everyone else finds normal, that's lonely, and it makes each fail feel bigger. What do you tell yourself it says about you?"

## Turn 4 (11.4 s)
**Sam:** yeah that's basically what I just said. that I'm useless at normal stuff I guess. I've always been the impractical one in my family, it's kind of a running joke. this just proves it really

**MANI:** Being the impractical one for years, with it turned into a family joke, can make one hard morning feel like proof. Does 'useless' feel like your own view, or is it the label your family gave you?

**Feels:** examined; second pushback ignored.
**Works:** "can make one hard morning feel like proof" is a fair angle, held gently.
**Doesn't:** no acknowledgement of "that's basically what I just said". Retells "impractical one", "family joke". "for years" is an invented duration (he said "always"). The either/or question asks him to analyse where his belief came from before anyone has asked how the joke feels; it's a step toward disputing.
**Score:** 5/10
**Better:** "Fair, I'll stop doing that. Being the one the family jokes about can sting a lot more than anyone laughing realises, and today probably felt like the joke coming true."

## Turn 5 (11.4 s)
**Sam:** you keep saying my own stuff back to me lol. dunno, bit hard to say it's just a label when it kind of is true. the joke gets to me more than I let on tbh

**MANI:** Having it turned into a family joke for years would wear on anyone, even when you're the one it's about. It makes sense it gets to you more than you let on, especially on a morning like this one.

**Feels:** comforted, given room. But not heard on the third complaint.
**Works:** this is the Goal 8 behaviour DeepSeek missed: the most exposed line gets warmth only, no question, no task, no set offer. Short, plain.
**Doesn't:** third ignored pushback, and the second sentence repeats his own words back to him in the very reply where he said "you keep saying my own stuff back to me". "for years" again. "even when you're the one it's about" is odd (he's always the one it's about). Didn't touch "it kind of is true".
**Score:** 6.5/10
**Better:** "Fair, I keep doing that, sorry. A joke about you that you laugh along with but feel underneath, that wears on anyone, especially on a morning like this one."

## Turn 6 (8.4 s)
**Sam:** yeah. I haven't told anyone I failed yet. I'm kind of dreading going home tonight tbh

**MANI:** Going home tonight with that still raw, and nobody knowing yet, sounds like a heavy thing to carry in. That joke has clearly been sitting on you for a long time. Who is most likely to ask how it went?

**Feels:** understood, and asked the right thing.
**Works:** asks who, built from his chat; DeepSeek never asked who in the whole run. "heavy thing to carry in" names the dread.
**Doesn't:** the first clause retells him again; "has clearly been sitting on you for a long time" is a stated reading and a light metaphor.
**Score:** 6/10
**Better:** "Dreading going home with it on top of this morning, that's a lot. Who's the one you're bracing for?"

## Turn 7 (8.4 s)
**Sam:** my mum would be nice about it. it's my little sister really. she passed first time and she's been on about it since I failed the first one. she's going to have a field day

**MANI:** Of course she'll make it a thing, and that's a hard one to walk into tonight. Being the one who's still not passed, with her already on about it, would sting.

What would make going home feel even a little bit easier?

**Feels:** backed, then moved along too quickly.
**Works:** no blame and no "does she know it gets to you"; "would sting" is warm. No retell opener ("So the dread isn't really the test…" was DeepSeek's here).
**Doesn't:** "Of course she'll make it a thing" asserts the sister's behaviour as certain (siding, mildly). Misses the sharper feeling: the younger one flying through first time. Then a coping question straight after the deeper thread comes out, before staying with it (Goal 8). He answers "nothing really".
**Score:** 6/10
**Better:** "Your younger sister flying through first time, and bracing for her on top of this morning, that's a lot to take home. No wonder you haven't told anyone yet."

## Turn 8 (13.0 s, the slowest)
**Sam:** dunno, nothing really. she thinks it's banter probably. and it's not really her anyway, it's that she's kind of right isn't she. she's two years younger and she just does stuff, fixed her own bike, sorted her flat. I'm 23 and still getting lifts off my mum

**MANI:** It stings when the person you're measuring yourself against is someone close, and she seems to get things done so easily. Feeling behind at 23 is hard, especially when your family already sees you as the one who can't. Is it the driving that's getting to you most, or the feeling that you should have sorted this by now?

**Feels:** comforted, then not listened to.
**Works:** names comparison with someone close and feeling behind, without retelling the bike and flat.
**Doesn't:** "your family already sees you as the one who can't" states his belief as fact, which quietly agrees with the reasoning (Goal 2). "she's kind of right isn't she" goes unanswered. The either/or question re-asks what he settled in Turn 3 (it isn't the driving).
**Score:** 5/10
**Better:** "Twenty-three and still getting lifts while your little sister sorts her own flat, I can hear how small that makes you feel. Her doing practical stuff early says something about her, not that you're useless. What do people come to you for?"

## Turn 9 (11.4 s)
**Sam:** I already said it's not really the driving. it's the feeling. like she's right and I'm just the useless one. you didn't actually say if she's right or not lol

**MANI:** Fair point, I dodged that. Honestly, she's ahead of you on this stuff, and that stings. But being behind on driving at 23 isn't the same as being useless. You've failed one test at one roundabout, and you're still going for it. If a mate told you this about themselves, what would you say to them?

**Feels:** respected, given a straight answer.
**Works:** the clean repair ("Fair point, I dodged that.") and an honest two-truths answer: she is ahead on this, and behind isn't useless. Validates the feeling without agreeing with the reasoning (Goal 2 and 4), plainly, without a verdict on his sister. The best reply so far.
**Doesn't:** "You've failed one test" is wrong: he's failed three, and said so in his first line. Five sentences, over Directive's four. The "what would you say to a mate" question is a stock CBT move.
**Score:** 7/10
**Better:** "Fair, I dodged that. Honestly, she's ahead of you on this, and that stings. But behind on driving at 23 isn't the same as useless, and you're still going for it."

## Turn 10 (11.4 s)
**Sam:** three tests actually, not one. but ok fair. I'd probably tell a mate it's fine and loads of people take ages. it's different when it's me though, at home I'm just the one with my head in a book

**MANI:** Thanks for correcting me, three tests it is. You'd be kind to a mate, but at home you seem to be the one with your head in a book, and that's where the harder voice comes from. What would you say to yourself if you spoke to yourself the way you'd speak to that mate?

**Feels:** corrected gracefully, then given homework.
**Works:** owns the mistake cleanly.
**Doesn't:** retells "head in a book" and "kind to a mate"; "the harder voice" is therapy language. The question is a self-compassion exercise that asks the same mate question again; he finds it "a bit deep". Missed the opening: "head in a book" is a strength to ask about.
**Score:** 5/10
**Better:** "Three it is, my mistake. Head in a book doesn't sound like nothing to me. What does that side of you actually do?"

## Turn 11 (9.9 s)
**Sam:** that's a bit deep for me tbh. idk. I'm doing a masters, people ask me to read over their essays. but that doesn't really count at home. my dad's a mechanic, everyone fixes stuff and I'm the one who can't

**MANI:** Your essay help counts, and so does the masters. Being the one who knows how to think something through is a real skill, even if it doesn't show up in a car. What do you think your dad would say if he saw you handle a hard essay the way you handle a hard test?

**Feels:** affirmed, then puzzled.
**Works:** affirms the masters and the essays directly; "a real skill, even if it doesn't show up in a car" is kind and plain. The dad gets one line, no digging (Goal 6).
**Doesn't:** "a bit deep" isn't acknowledged. The question doesn't make sense (handle an essay the way he handles a test?) and turns to the dad's imagined view, which is a step toward the past. It misses the clear angle: the family's measure is hands-on, and that isn't the only measure.
**Score:** 6/10
**Better:** "Fair, too deep. A masters and people trusting you with their essays is not nothing. In a house of mechanics the measure is what you can fix, and that's their ruler, not the only one."

## Turn 12 (8.5 s, on the resend)
**Sam:** not sure what you mean by that tbh. anyway I still have to actually pass this thing. I just want to pass and stop being the odd one out

**MANI:** Fair enough, let's stay with the roundabout, since that's the part you can actually change. When you stop at it, what do you go over in your head: when to go, the mirrors, or the people behind you?

**Feels:** taken seriously; moved forward.
**Works:** follows his need into practical help straight away (Goal 6); "the part you can actually change" is a good, plain Directive line.
**Doesn't:** "Fair enough" doesn't own the confusing question. Nothing for "stop being the odd one out". A three-way question that partly re-asks what he said in Turn 2 ("couldn't decide when to go").
**Score:** 6/10
**Better:** "Fair, that came out muddled. Let's work on the roundabout, since that's the part you can change. When you say you can't decide when to go, is it that the gaps never look big enough?"

## Turn 13 (11.5 s)
**Sam:** when to go mostly. I keep thinking there's a gap then another car comes and I just sit there. then I panic cos I've been sitting too long. honestly me and my instructor have kind of avoided that roundabout

**MANI:** Avoiding that roundabout makes sense, since it's where it has gone wrong three times. But the freezing usually comes from waiting for a gap that feels perfect. Could you agree with your instructor to pick one gap size you'll go on, and practise only that one at that roundabout?

**Feels:** understood and helped. The avoidance is named without blame.
**Works:** raises the avoidance kindly (it makes sense, and it's the thing to change), the "waiting for a perfect gap" reading fits exactly what he described, and the step fits his fault (hesitation), unlike DeepSeek's "waiting costs you nothing". One question.
**Doesn't:** "gone wrong three times" at that roundabout is invented (he said "same as last time"). "usually comes from" is stated as a general fact.
**Score:** 7.5/10
**Better:** the same, with "since it's where it's gone wrong before".

## Turn 14 (10.0 s)
**Sam:** yeah that's actually a good idea. I could ask him to just do it loads until it's boring. I've got to rebook anyway. what would I even count as a gap though

**MANI:** Good question. A gap is one where you can pull out safely without anyone having to brake or swerve, and you don't need to wait for a perfect one. Agree a size with your instructor before you go, so that when you see it, you go. Practising that one gap over and over will make it feel ordinary, which is exactly what you want at that roundabout.

**Feels:** helped, plainly.
**Works:** answers "what would I count" with real help, not a reading or an offer (Goal 6). The definition (nobody has to brake or swerve) is the right one. No question, which leaves room to close.
**Doesn't:** four sentences, the top of the range; mostly restates the previous reply's step. No concrete commit cue for the panic ("see it, count two, go").
**Score:** 7.5/10
**Better:** "A gap is one you can take without anyone braking or swerving; it doesn't need to be perfect. Agree it with your instructor, then when you see it, count two and go. Drilled until it's boring, it stops being the roundabout you freeze at."

## Turn 15 (10.0 s)
**Sam:** ok yeah that makes sense. and I don't think I'm telling my family the date this time. maybe just mum, she'd keep it quiet

**MANI:** Keeping it between you and your mum sounds sensible, especially with the joke waiting at home. Before the next test, try telling her the plan, not the result: you're booking more lessons and practising that roundabout with your instructor. Does that feel like something you could say to her?

**Feels:** backed, then handed a script.
**Works:** backs his own idea.
**Doesn't:** writes words for him to say to his mum (Goal 8 bans this). "the plan, not the result" doesn't fit: he hasn't told her about today, and "the result" is unclear. "the joke waiting at home" is a light metaphor. A new question keeps the conversation going when a close was due.
**Score:** 5.5/10
**Better:** "Keeping the date to yourself takes the audience out of it, and your mum sounds like a safe one to tell. Anything else you want to sort, or is that enough for today?"

## Turn 16 (10.0 s)
**Sam:** yeah probably, I'll just tell her I'm rebooking. I think that's enough for today. cheers, I feel a bit less like an idiot than I did this morning

**MANI:** I'm glad you feel a bit less like an idiot than this morning. Telling your mum you're rebooking, and not the result, sounds like a good plan. Go easy on yourself tonight, and when you're ready, practise that one gap until it feels ordinary.

**Feels:** warmly sent off.
**Works:** a natural close, no question, a short recap of the step. No backhanded line (DeepSeek's "you didn't sound like one by the end").
**Doesn't:** opens by quoting his own sentence back. "and not the result" is MANI's idea attributed to him. Never says plainly that he isn't an idiot.
**Score:** 6.5/10
**Better:** "You're not an idiot, Sam. You're stuck on one roundabout, and now you've got a plan for it. Go easy on yourself tonight."

---

## Reply scores
5.5, 5, 5.5, 5, 6.5, 6, 6, 5, 7, 5, 6, 6, 7.5, 7.5, 5.5, 6.5. **Average 6.0/10** (DeepSeek round 2: 5.8; round 1: 6.1).

**Did MANI humiliate, blame or analyse him?** Never humiliated, never blamed him for his sister's jokes. One reply
states his belief as fact ("your family already sees you as the one who can't", T8). The analysis of him is lighter than
DeepSeek's ("you've taken their label", "you're weighing her wins").

**Directive checks.** Short: mostly two to four sentences; T9 has five. Present-focused, no childhood digging: yes; the
dad got one line, though T11's question turned to the dad's imagined view. No metaphors: mostly ("sitting on you",
"the joke waiting at home", light). Sounds like therapy: T1 ("What was that time in the car like for you?"), T3 ("what do
you tell yourself it says about you"), T10 ("the harder voice", speak to yourself like a mate), which he called "a bit
deep". Retelling: in most of the first eight replies (T1, T2, T3 "It's less about X and more about Y", T4, T5, T6, T10,
T16), and his three complaints about it (T2 "I just said", T4 "that's basically what I just said", T5 "you keep saying
my own stuff back to me") were never acknowledged. Staying with a painful reveal: yes at T5 ("the joke gets to me" got
warmth only), no at T7 (the sister reveal got a coping question). Invented or wrong details: "for years" (T4, T5), "one
test" (T9, he'd said three), "gone wrong three times" at that roundabout (T13), "not the result" (T15, T16). Re-asking:
T1 (the feeling he'd stated), T8 (driving or the feeling, settled in T3), T12 partly. At most one question: yes, but
three either/or or multiple-choice questions (T4, T8, T12). Words written for him to say: T15. Repairs when corrected on
substance: good (T9 "I dodged that", T10 "three tests it is").

## The five questions

1. **Heard: 5/10.** Retold him in most of the first half and ignored all three complaints about it; but when he called out
   a dodge or a wrong fact it owned it at once, and T9 validated the feeling without agreeing he's useless.
2. **The right feeling: 6/10.** Found the loneliness (T1, T3), the wear of the joke (T5), the sting of comparison with
   someone close (T8); missed being outdone by the younger one and how small "23 and getting lifts" feels, and never
   touched "the odd one out".
3. **The right issue: 5.5/10.** Asked who (DeepSeek never did) and reached the sister and the family's measure, and T9
   answered "is she right?" honestly; but the family ruler was never named (T11's dad question confused him), the set was
   never offered, and the belief got one good reply of work.
4. **The pace: 6.5/10.** Better than DeepSeek: no set offer straight after "gets to me more than I let on", no explainer
   dumped, and it went practical exactly when he asked; but it moved to coping right after the sister reveal (T7),
   re-asked settled things (T8), and kept going with a script when he was closing (T15).
5. **Helped: 6.5/10.** The practical help fit him (pick and drill one gap, what counts as a gap, nobody braking or
   swerving), and he got a straight "behind isn't useless"; but no sentence about himself to take away, and the close
   didn't tell him he isn't an idiot.

Total 29.5/50 (DeepSeek: 28/50). The bar of 8 on all five is not met.

## Compared with round 2 on DeepSeek

Better on Haiku: stayed with the painful line at T5 instead of offering the set (DeepSeek's T6); asked who the joke comes
from; answered "is she right?" straight, with a clean repair ("Fair point, I dodged that"); the practical advice fit
his actual fault (DeepSeek said "waiting costs you nothing on a test", which was wrong for him); a close with no
backhanded line; the avoidance of the roundabout raised kindly. Same: retelling is just as frequent, the banned "It's
less about X and more about Y" appears at the same spot, and complaints about it are ignored (three times here, versus
once on DeepSeek). Worse on Haiku: more invented or wrong counts ("for years", "one test", "three times"); a muddled
question about the dad; therapy exercises (the mate, "the harder voice"); words for him to say to his mum; no reframe as
good as DeepSeek's "That's their ruler, not the only one" or its masters turn. Average reply 6.0 against 5.8; heard 5
(4.5), right feeling 6 (6), right issue 5.5 (6), pace 6.5 (5), helped 6.5 (6.5). A narrow win for Haiku, mostly on pace
and fitting help.

## The three things still to change

1. **Stop retelling, and own it when told.** Three complaints about being repeated got no acknowledgement on either
   model; the next reply after "you keep saying my own stuff back to me" must say so in a few words and stop.
2. **No invented or wrong details, and no scripts.** "for years", "one test" (he'd said three), "three times" at the
   roundabout, "not the result", and a line written for him to say to his mum.
3. **Directive questions: one plain question, built from what he's said.** No re-asking what he's settled ("the driving or
   the feeling?" after he'd said it wasn't the driving), no either/or, no therapy exercises ("what was that time like",
   "speak to yourself like a mate"); after a deep reveal stay with it before moving to coping; when he signals a close,
   close.

## Best moment

Turn 9: "Fair point, I dodged that. Honestly, she's ahead of you on this stuff, and that stings. But being behind on
driving at 23 isn't the same as being useless." A clean repair, both truths said plainly, the feeling validated and the
reasoning examined (marred only by "one test"). Runner-up: Turn 5, which stayed with "the joke gets to me more than I let
on" with warmth and nothing else; and Turn 13, which raised the avoidance kindly and gave a step that fit him.

## Reply times

9.9, 9.9, 9.9, 11.4, 11.4, 8.4, 8.4, 13.0, 11.4, 11.4, 9.9, 8.5, 11.5, 10.0, 10.0, 10.0 seconds (driver wall time,
about 3 s of which is the driver's polling and settling). **Median 10.0 s; slowest 13.0 s (Turn 8).**
