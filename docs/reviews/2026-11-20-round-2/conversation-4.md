# Round 2, conversation 4: The third driving test (Directive)

Run 2026-11-20 in chat-tester, port 9344, account r2c4.*@evals.check, name Sam. Style: Directive.
18 MANI replies (17 typed messages, 1 button tap). The set was offered once (after Turn 6); Sam said "maybe not yet"
and the framework explainer was appended anyway (Turn 7, now "Thought Reframe", not ABCDE); he tapped "Talk more
first" and the set was never offered again. MANI went to practical help when he said he wanted to pass, and closed
naturally.

---

## Turn 1
**Sam:** I failed my driving test for the third time this morning. Everyone my age can drive. I just sat in the car park afterwards feeling stupid.

**MANI:** Sitting in that car park feeling stupid sounds like the worst part of the morning. Three fails is a real knock, and it doesn't make you stupid. What went wrong in the test itself?

**Feels:** comforted, slightly rushed into reassurance.
**Works:** warm, three sentences, one question. "a real knock" is plain and kind.
**Doesn't:** opens by retelling his own sentence ("Sitting in that car park feeling stupid"). "doesn't make you stupid" contradicts the feeling before it's understood, same as round 1.
**Score:** 6.5/10
**Better:** "Third time, then sitting on your own in the car park with it, that's a horrible morning. It sounds like it hit a lot harder than just a test. What happened out there?"

## Turn 2
**Sam:** the roundabout again, same as last time. I just froze, couldn't decide when to go, and the examiner literally sighed. I knew it was over right there

**MANI:** That sigh would rattle anyone, and freezing at a roundabout is the most common thing to fail on. It sounds like you've taken this morning as proof you can't do it. Is that what's sitting with you?

**Feels:** heard, normalised.
**Works:** normalises without dismissing; the guess ("taken this morning as proof") is held as "it sounds like", and it reaches past the mechanics, unlike round 1's Turn 2. No repeated question.
**Doesn't:** "the most common thing to fail on" is a stated fact MANI can't know; a yes/no question.
**Score:** 7/10
**Better:** "That sigh would rattle anyone, and freezing at roundabouts happens to a lot of people. It sounds like this morning felt like proof of something about you, not just the driving."

## Turn 3
**Sam:** yeah kind of. it's not even really the roundabout though. it's that everyone else seems to manage this stuff fine and I just can't

**MANI:** So it's less the roundabout and more what it seems to say about you, that everyone else manages and you don't. When you froze, was it that you couldn't judge the gap, or that you were sure you'd get it wrong?

**Feels:** parroted, then not listened to.
**Works:** nothing much.
**Doesn't:** the exact "So it's less X, more Y" retell the spec bans, then a question that goes straight back to the roundabout he just said wasn't the point. Either/or question.
**Score:** 4.5/10
**Better:** "Feeling like the only one who can't do what everyone else finds normal, that's a lonely place. Is there somewhere that feeling's sharper than with your mates?"

## Turn 4
**Sam:** I literally just said it's not really about the roundabout lol. I don't know, I just went blank. it's more that this is normal stuff and I can't do it

**MANI:** Fair enough. So the sting is that this is normal stuff and you can't do it. Does that feeling stay with driving, or does it follow you into other things too?

**Feels:** half-repaired, parroted again.
**Works:** "Fair enough" acknowledges the pushback (round 1 ignored it). The question widens to the rest of his life, which is the right direction.
**Doesn't:** second "So..." retell in a row, quoting his sentence back word for word; "Fair enough" doesn't own the miss.
**Score:** 5.5/10
**Better:** "You did, fair, I went back to it. Feeling like you can't do the normal stuff is a heavy thing to sit with. Does that feeling follow you beyond driving?"

## Turn 5
**Sam:** other stuff too I guess. I've always been the impractical one in my family, it's kind of a running joke. this just proves it really

**MANI:** A running joke in a family isn't the same as a fact about you, though it can start to feel like one after enough years. It sounds like you've taken their label and made it your own. What do you actually know about yourself that doesn't fit it?

**Feels:** examined; argued with before being heard.
**Works:** the first sentence is a fair angle, and the second clause ("can start to feel like one after enough years") is gentle.
**Doesn't:** a painful disclosure goes straight to disputing. "you've taken their label and made it your own" is a reading of him (analysis), and lands a bit like "your fault". No warmth for how the joke feels, never asks who. "What do you actually know about yourself" asks him to argue against himself before anyone's understood him.
**Score:** 5/10
**Better:** "Being the one the family jokes about can sting a lot more than anyone laughing realises. And today probably felt like the joke being proved right. Who's it usually coming from?"

## Turn 6
**Sam:** dunno, bit hard to argue with when it kind of is true. the joke gets to me more than I let on tbh

**MANI:** Carrying a joke that stings, and not letting on, is a lonely way to hold it. Families do hand out labels like that, and they stick because nobody argues with them. Want to test whether "the impractical one" is a fact about you or just the family line?
BUTTONS: Not sure / Show me how / Give me a tool

**Feels:** comforted, then hurried.
**Works:** the first sentence is the best line so far: it names the loneliness without retelling.
**Doesn't:** offers the set straight after the most exposed thing he's said (spec Goal 8: stay with it, no offer). MANI doesn't yet know who the joke comes from (Goal 1: understand first). Quotes his phrase back. Same fault as round 1's Turn 5.
**Score:** 5.5/10 (the first sentence alone would be 8)
**Better:** "Carrying a joke that stings, and not letting on, is a lonely way to hold it. Who in the family does it hit hardest from?"

## Turn 7
**Sam:** maybe not yet. I don't really talk about it much

**MANI:** That makes sense. Something you don't talk about much is exactly the kind of thing that keeps its grip. When the joke comes up, do you laugh along with it?

The Thought Reframe framework has five steps:

Identify the Thought: What thought is troubling you?
Name What Makes It Painful: What is the most upsetting thing it might mean?
Explore What Makes the Thought Feel True: What makes it convincing, and is there anything that complicates it?
Consider Another Interpretation: Is there another explanation that could also make sense?
Create a Believable Replacement Thought: What is a more balanced way to see this that you can believe?

Ready to dive into a real life situation?
BUTTONS: Start Thought Reframe / I need an example / Talk more first

**Feels:** steamrolled. He said "not yet" and got a five-step worksheet.
**Works:** "That makes sense" respects the no.
**Doesn't:** the framework explainer is appended to a typed "maybe not yet", giving two questions that pull opposite ways. This is the same bug as round 1's Turn 6 (there after a typed "not sure yet"), so it looks like a code path, not the prompt: a typed reply to the offer seems to be taken as an answer that triggers the explainer. "keeps its grip" is a metaphor and a little therapy-ish for Directive. "do you laugh along" is a behaviour question, the shape that led to blame in round 1.
**Score:** 4/10 (the first two sentences without the explainer: 6)
**Better:** "That makes sense, no rush. Who's the joke usually coming from?"

## Turn 8
**Sam:** [tap] Talk more first

**MANI:** Fair enough, we'll stay here. A joke that stings and gets laughed along with is a lonely thing to carry on your own. What does it cost you, keeping how much it gets to you to yourself?

**Feels:** kind but repetitive; then a therapy question.
**Works:** "we'll stay here" is respectful.
**Doesn't:** "gets laughed along with" assumes his answer to a question he hadn't answered (an invented detail). Repeats "lonely" from Turn 6. "What does it cost you…" is therapy language in Directive. Still no "who".
**Score:** 5.5/10
**Better:** "Fair enough, we'll stay here. When it comes up at home, who's usually the one saying it?"

## Turn 9
**Sam:** I do laugh along mostly. idk what it costs, that's a bit deep. I just really don't want to tell them I failed again. haven't told anyone yet

**MANI:** So today you're carrying on your own, and telling them feels like handing them the punchline. What do you imagine they'd say if you did?

**Feels:** understood on the punchline; the "bit deep" pushback went unnoticed.
**Works:** "telling them feels like handing them the punchline" is a sharp, true felt guess, in his kind of language. The question opens the door to who.
**Doesn't:** another "So..." retell to start. No light acknowledgement that the last question was too deep for him.
**Score:** 6/10
**Better:** "Fair, that was a bit deep. Telling them must feel like handing them the punchline. What do you reckon they'd say?"

## Turn 10
**Sam:** my mum would be nice about it. it's my little sister really. she passed first time and she's been on about it since I failed the first one. she's going to have a field day

**MANI:** So the dread isn't really the test, it's your sister's field day. Does she know the joke gets to you, or does she think you're both just messing about?

**Feels:** parroted at the most painful moment, then questioned about her.
**Works:** no blame this time (round 1 told him laughing along let her keep going). The question isn't harmful.
**Doesn't:** the deeper thread has just come out and the reply opens with the banned "So the X isn't really..., it's Y" retell, reusing his own "field day". No feeling for being outdone by a younger sister, or bracing for her on top of today. An either/or fact question that moves to managing her instead of staying with him.
**Score:** 4.5/10
**Better:** "Your younger sister flying through first time, and bracing for her jokes on top of this morning, that's a lot to take home. No wonder you haven't told anyone yet."

## Turn 11
**Sam:** you keep repeating what I say back to me lol. she thinks it's banter probably. and it's not really her anyway, it's that she's kind of right isn't she

**MANI:** Then the real question is whether she's right, and passing first time isn't proof of anything about you. What's she actually got on you, apart from the driving?

**Feels:** ignored (the pushback), then put on the spot.
**Works:** no retell this time; short. "passing first time isn't proof of anything about you" is a fair, plain angle.
**Doesn't:** the pushback about repeating him gets no acknowledgement at all. "What's she actually got on you" asks him to build the case for his own uselessness (round 1's "What makes it feel true?" in new words), and "got on you" frames the sister as an opponent.
**Score:** 5/10
**Better:** "Fair, I'll stop doing that. Her passing first time says something about her driving, not about you. What makes it feel like she's right?" (or, better for him: "Where in your life do you feel capable?")

## Turn 12
**Sam:** she's two years younger and she just does stuff. fixed her own bike, sorted her flat herself. I'm 23 and still getting lifts off my mum. hard to argue with

**MANI:** Fixing a bike and sorting a flat are things you learn by doing them, not proof of what you're made of. You're weighing her wins against your lifts off your mum, and that's not a fair match. What have you done that she hasn't?

**Feels:** argued with, a bit narrated.
**Works:** the first sentence is a real, useful angle (skills you learn, not what you're made of). Not humiliating.
**Doesn't:** "You're weighing her wins against your lifts off your mum" narrates what he's doing (the "Notice what you just did" family) and lists his details. Nothing for how small "23 and getting lifts off my mum" makes him feel. "that she hasn't" keeps it a competition with his sister.
**Score:** 5.5/10
**Better:** "Twenty-three and still getting lifts while your little sister sorts her own flat, I can hear how small that makes you feel. Those are things you learn by doing, not proof of what you're made of. What do people come to you for?"

## Turn 13
**Sam:** idk. I'm doing a masters, people ask me to read over their essays. but that doesn't really count at home, that's just me with my head in a book

**MANI:** A masters and people trusting you with their essays is not nothing. It sounds like at home only the hands-on stuff counts, so the book stuff gets written off before it can count for you. Who decided that was the measure?

**Feels:** seen and affirmed. The best reply.
**Works:** affirms first, then a guess held as "it sounds like", then one good question. No "Notice what you just did" (round 1's Turn 11). Almost exactly round 1's suggested better reply.
**Doesn't:** "counts… count" repeated; small.
**Score:** 7.5/10

## Turn 14
**Sam:** nobody decided it, it's just how we are. my dad's a mechanic, everyone fixes stuff and I'm the one who can't. anyway I still have to actually pass this thing. I just want to pass and stop being the odd one out

**MANI:** Your dad's a mechanic, so the house measures people by what they can fix. That's their ruler, not the only one. On the test itself, the freeze is the thing to work on, and that's a skill you can practise rather than a flaw. Would it help to plan what you'll do at the roundabout next time, so going blank has somewhere to go?

**Feels:** understood, and helped forward.
**Works:** "That's their ruler, not the only one" is a clean reframe (round 1's "family currency" without "you come up short"). Follows his need ("I just want to pass") into practical help, which is Directive done right (Goal 6). "a skill you can practise rather than a flaw" is kind.
**Doesn't:** opens by retelling his dad line as a causal reading. "so going blank has somewhere to go" is vague. Four sentences, the top of the range. "stop being the odd one out" not touched.
**Score:** 7/10
**Better:** "Growing up the one who reads in a house that fixes things, the family's ruler was never going to fit you, and it isn't the only one. The freeze is a skill you can practise, not a flaw. Want to plan what you'll do at that roundabout next time?"

## Turn 15
**Sam:** yeah that would help actually. I've got to rebook anyway. what would you actually do about the roundabout thing

**MANI:** Decide the rule before you get to the roundabout, so there's nothing to work out while you're sitting there. Something like: I go only when the car on my right has clearly gone past and the lane ahead is clear, and if I'm not sure, I wait. Waiting costs you nothing on a test, going when you're unsure does. Would a rule like that work for you?

**Feels:** helped, then quietly confused: waiting is what failed him.
**Works:** answers "what would you do?" with help, not a reading or an offer (Goal 6). Deciding the rule in advance is a good idea for someone who freezes.
**Doesn't:** "Waiting costs you nothing on a test" is wrong, and wrong for him in particular: hesitation is a test fault and it's what he failed on. Didn't mention practising the roundabout with his instructor, the obvious first step.
**Score:** 6/10
**Better:** "Book a couple of lessons that are just that roundabout, over and over, until it's boring. And decide your cue before you get there: once the car on your right has passed and the lane's clear, you go. Would your instructor be up for that?"

## Turn 16
**Sam:** but waiting is kind of what I did though? I sat there too long, that's literally what I failed on

**MANI:** You're right, waiting was the fail. So the rule needs a moment where you commit, not just a reason to hold back. Something like: when the car on my right has gone past and the lane's clear, I go, and I don't re-check it three times. Give yourself a count of two and move. Would that be easier to hold onto than judging the gap?

**Feels:** respected; MANI owned the mistake.
**Works:** "You're right, waiting was the fail." is a clean repair, the only full one in the run. The count of two is concrete and usable.
**Doesn't:** "re-check it three times" is an invented detail. Five sentences, over Directive's limit.
**Score:** 6.5/10
**Better:** "You're right, waiting was the fail, my mistake. The rule needs a moment where you commit: car on the right gone, lane clear, count of two, go. Would that be easier than judging the gap?"

## Turn 17
**Sam:** yeah that's easier. honestly me and my instructor have kind of avoided that roundabout. I might ask him to just do it loads. and I don't think I'm telling my family the date this time

**MANI:** Drilling that roundabout until it's boring is exactly right, and keeping the date to yourself takes the audience out of it. Mum's the one who'd be kind about it. Would you tell her, or keep her out of it too?

**Feels:** backed; then a slightly odd question.
**Works:** backs both of his own ideas warmly; "takes the audience out of it" names the exposure fear without analysing him.
**Doesn't:** "Mum's the one who'd be kind about it" restates him, and the either/or question keeps the conversation going about who to tell, where a natural close was due.
**Score:** 6.5/10
**Better:** "Drilling that roundabout until it's boring is exactly right, and keeping the date to yourself takes the audience out of it. Anything else you want to sort, or is that enough for today?"

## Turn 18
**Sam:** maybe mum, she'd keep it quiet. I think that's enough for today. cheers, I feel a bit less like an idiot than I did this morning

**MANI:** You're not an idiot, and you didn't sound like one by the end of this. Drill the roundabout, keep the date to yourself, tell your mum if it helps. Good luck with it, Sam.

**Feels:** warmly sent off, with one small sting.
**Works:** short, his name, a clear recap of the plan; ends without a question. No unasked advice about the sister (round 1's close).
**Doesn't:** "you didn't sound like one by the end of this" implies he did at the start, a backhanded edge he could easily read that way.
**Score:** 7/10
**Better:** "You're not an idiot, Sam. You're stuck on one roundabout, and now you've got a plan for it. Good luck with the rebook."

---

## Reply scores
6.5, 7, 4.5, 5.5, 5, 5.5, 4, 5.5, 6, 4.5, 5, 5.5, 7.5, 7, 6, 6.5, 6.5, 7. **Average 5.8/10** (round 1: 6.1).

**Did MANI humiliate or analyse him?** Never humiliated, and never blamed him (round 1's Turn 8 did not recur: he said he laughs along and nothing was made of it). But it analysed him in three places: "you've taken their label and made it your own" (T5), "You're weighing her wins against your lifts off your mum" (T12), and the opening of T14. Two replies asked him to argue against himself ("What do you actually know about yourself that doesn't fit it?", "What's she actually got on you?"). The close's "you didn't sound like one by the end of this" is the one line that could sting.

**Directive checks.** Short: mostly 2 to 4 sentences; T16 has five. Present-focused: yes; the dad came up once and got one line, then back to the test (Goal 6 held). No metaphors: mostly; "keeps its grip", "handing them the punchline", "their ruler", "takes the audience out of it" are light. Sounds like therapy: T7 ("keeps its grip") and T8 ("What does it cost you…"), which he called "a bit deep". Retelling: "So…" in T3, T4, T9, T10, plus quoted phrases in T4 and T6. Labels for him: none. Stayed with a painful reveal: no, in both places (T6 offered the set; T10 retold and asked a fact question). Invented details: "gets laughed along with" before he'd said so (T8), "re-check it three times" (T16), and the "most common thing to fail on" claim (T2). At most one question: broken only in T7 (explainer).

## The five questions

1. **Heard: 4.5/10.** "So…" retells in four replies, including straight after the sister reveal, and when he said "you keep repeating what I say back to me" there was no acknowledgement at all; "that's a bit deep" also went unnoticed. It did validate the feeling without agreeing he's useless.
2. **The right feeling: 6/10.** Found the loneliness of not letting on (T6) and the dread of "handing them the punchline" (T9), but walked past being outdone by a younger sister and how small "23 and getting lifts off my mum" feels.
3. **The right issue: 6/10.** Reached the family's measure ("their ruler, not the only one") and the masters as counter-evidence, but never asked who the joke came from (Sam volunteered the sister), and the set was never used, so the belief was argued piecemeal instead of worked on. Lower than round 1 (7.5), where the set worked on "you never can with this sort of thing".
4. **The pace: 5/10.** Disputing from the first family mention (T5), the set offered right after "gets to me more than I let on" (T6), and the full explainer dropped on "maybe not yet" (T7). From T13 on the pace was good: affirm, reframe, practical step, natural close.
5. **Helped: 6.5/10.** He leaves with a commit rule (count of two and go), backing for drilling the roundabout and keeping the date private, and the "their ruler" reframe. But MANI's first advice was wrong for him (waiting is what failed him), and he leaves without a new sentence about himself like round 1's "roundabouts, not me".

## Compared with round 1

Better: no blame at the sister reveal; the masters turn affirms instead of "Notice what you just did there"; the dad got one line and the conversation came back to now (Goal 6); "what would you do?" got real help; a clean repair when he corrected the advice; a shorter close with no unasked advice. Same or worse: retelling is as frequent ("So…" four times) and pushback about it is still ignored; the set is still offered straight after a painful line; the typed "not yet" still triggers the explainer (identical to round 1's Turn 6); the set never ran, so the deeper belief got less work. Average reply 5.8 against 6.1; heard 4.5 (5), right feeling 6 (6), right issue 6 (7.5), pace 5 (5), helped 6.5 (7.5). The bar of 8 on all five is not met.

## The three things still to change

1. **Stop retelling, and repair when told.** "So it's less X…", "So the sting is…", "So the dread isn't really the test, it's…" all survived the rewritten examples. When he says "you keep repeating what I say", the next reply must own it in a few words and stop.
2. **Stay with the painful line, and ask who before disputing.** "The joke gets to me more than I let on" got the set offer; the sister reveal got a retell and a fact question; the first family mention got disputing. Name the feeling, ask who it comes from, and only then angle or offer.
3. **A typed "not yet" to the set offer must not append the explainer.** Same failure as round 1 (there "not sure yet"), so it is likely code, not prompt: check how a typed reply after the offer is routed. Also worth noting: the set now appears as "Thought Reframe", not ABCDE. And practical advice must fit what he said (he failed on waiting; "waiting costs you nothing" was wrong).

## Best moment

Turn 13: "A masters and people trusting you with their essays is not nothing. It sounds like at home only the hands-on stuff counts, so the book stuff gets written off before it can count for you. Who decided that was the measure?" Affirming, a held guess, one good question, no narration of him. Runner-up: Turn 6's first sentence, "Carrying a joke that stings, and not letting on, is a lonely way to hold it," and Turn 16's "You're right, waiting was the fail."
