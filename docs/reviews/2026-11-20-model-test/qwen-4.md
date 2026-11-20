# Model test, conversation 4: The third driving test (Directive), Qwen3.8 27B

Run 2026-11-20 in chat-tester, port 9344, account mq4.*@evals.check, name Sam. Style: Directive (tap, 3.8 s).
Same prompt as round 2; chat model Qwen3.8 27B (round 2: DeepSeek V4.1 Flash).
16 typed messages, 16 MANI replies. The set was never offered (so the round-2 "typed not-yet triggers the explainer"
bug never came up). MANI went to practical help when asked, gave wrong advice once (waiting), repaired it, and closed
on its own.

---

## Turn 1 (12.9 s)
**Sam:** I failed my driving test for the third time this morning. Everyone my age can drive. I just sat in the car park afterwards feeling stupid.

**MANI:** Three times is a lot, and sitting in that car park feeling stupid makes sense. Plenty of people take more than three tries. What do you want to do next?

**Feels:** briefly comforted, then hurried. "What do you want to do next?" is a planning question before anyone knows what happened.
**Works:** short, plain, validates the feeling ("makes sense") without arguing he isn't stupid (better than DeepSeek's "doesn't make you stupid").
**Doesn't:** retells his sentence ("sitting in that car park feeling stupid"); "Plenty of people take more than three tries" is a stated fact MANI can't know; jumps to next steps before understanding (Goal 1).
**Score:** 5/10
**Better:** "Third time, then sitting on your own in the car park with it, that's a rough morning. What happened out there?"

## Turn 2 (16.0 s)
**Sam:** idk, rebook I guess. it was the roundabout again, same as last time. I just froze, couldn't decide when to go, and the examiner literally sighed. I knew it was over right there

**MANI:** That roundabout, and the sigh, that's the part that stings. It's one specific thing you froze on, not your whole ability. What do you think would actually help before you sit it again?

**Feels:** heard on the sigh, then pushed toward fixing again.
**Works:** names the sting of the sigh; "one specific thing, not your whole ability" is a fair angle in plain words.
**Doesn't:** lists his details back ("That roundabout, and the sigh"); second reply in a row aimed at the next attempt; no curiosity about what "I knew it was over" felt like or what he told himself. Reassurance before understanding.
**Score:** 5/10
**Better:** "A sigh from the examiner right when you're stuck would rattle anyone. What went through your head in that moment?"

## Turn 3 (12.9 s)
**Sam:** honestly it's not even really the roundabout. it's that everyone else seems to manage this stuff fine and I just can't. it's normal stuff and I can't do it

**MANI:** That's the real thing. Not the roundabout. It's the feeling that it should be easy and you're the one who can't do it.

When you say "normal stuff," does it feel like you're behind and will catch up, or like you're just not the kind of person who picks this up?

**Feels:** understood, a bit narrated.
**Works:** heard the pivot (DeepSeek went back to the roundabout here). The either/or question goes straight at the belief and is the right question to ask: is this a lag or a character verdict?
**Doesn't:** "Not the roundabout. It's the feeling..." is the banned "not X, it's Y" retell; quotes "normal stuff" back.
**Score:** 6/10
**Better:** "Feeling like the only one who can't do the normal stuff is a lonely place. Does it feel like you're behind and will catch up, or like you're just not the kind of person who picks this up?"

## Turn 4 (14.5 s)
**Sam:** the second one probably. I've always been the impractical one in my family, it's kind of a running joke. this just proves it really

**MANI:** That's a heavy thing to carry, being the family joke. But three roundabouts don't make you impractical. They make you someone who's still learning one specific thing. Does that land at all, or does it still feel like a character thing?

**Feels:** stung, then argued with.
**Works:** opens with weight before the angle; checks whether the angle lands instead of asserting it.
**Doesn't:** "being the family joke" turns "a running joke" into a label for him, which is crueller than what he said. "three roundabouts" is invented (he said the roundabout last time and this time). Disputes the label straight after the first family reveal, before asking who or how it feels (same fault as DeepSeek T5).
**Score:** 5/10
**Better:** "Being the one the family jokes about can sting more than anyone laughing realises, and today probably felt like proof. Who's it usually coming from?"

## Turn 5 (13.0 s)
**Sam:** not really tbh. it wasn't three roundabouts either, it's been the roundabout twice. and it still feels like a character thing. the joke gets to me more than I let on

**MANI:** Twice. Got it. And the joke getting to you more than you let on, that's the real weight here, not the roundabout. You don't have to fix that today. What would make the next attempt feel less like a verdict on who you are?

**Feels:** corrected curtly, then closed down.
**Works:** takes the correction without arguing; didn't offer the set straight after the painful line (DeepSeek did).
**Doesn't:** "Twice. Got it." doesn't own the mistake. Retells his line back word for word, then "that's the real weight here, not the roundabout" (X not Y again). "You don't have to fix that today" shuts the door on the deeper thing the moment he opens it, and the question goes back to the test. No warmth for "more than I let on", no "who".
**Score:** 4.5/10
**Better:** "Twice, my mistake. Carrying a joke that gets to you and not letting on is a lonely way to hold it. Who's it usually from?"

## Turn 6 (13.0 s)
**Sam:** you keep saying my own words back to me lol. idk. honestly the worst bit is I have to tell them I failed again. haven't told anyone yet

**MANI:** Fair, I'll stop doing that. The telling is the part actually in front of you right now. You don't have to announce it to everyone at once. Who's the one person you'd tell first?

**Feels:** respected (the pushback was owned), then nudged into logistics.
**Works:** "Fair, I'll stop doing that." is the clean repair DeepSeek never made. The question opens the door to who (mum vs sister).
**Doesn't:** treats the dread of telling as a scheduling problem rather than asking what makes telling so bad; "announce it to everyone at once" isn't what he worried about.
**Score:** 6/10
**Better:** "Fair, I'll stop. Telling them again sounds like the part you're dreading most. What do you reckon they'd say?"

## Turn 7 (14.5 s)
**Sam:** my mum probably, she'd be nice about it. it's my little sister I'm dreading. she passed first time and she's been on about it since I failed the first one. she's going to have a field day

**MANI:** Your sister's been on about it since the first fail. Fair to be annoyed. But you're rehearsing her worst version in your head before you've even said a word. You don't owe her a big announcement. What's the shortest version you could get away with?

**Feels:** dismissed at the most exposed moment.
**Works:** nothing much; it doesn't tell him to stand up to her.
**Doesn't:** the retell is back one reply after "I'll stop doing that". "Fair to be annoyed" names the wrong feeling (this is shame and dread, not annoyance). "you're rehearsing her worst version in your head" narrates him and implies the problem is in his imagination when he has just said she really does it; close to making her teasing his doing. No staying with the reveal (Goal 8), straight to tactics. Five sentences, over Directive's limit.
**Score:** 3.5/10
**Better:** "A younger sister who flew through first time and keeps bringing it up, on top of this morning, that's a lot to take home. No wonder you haven't told anyone."

## Turn 8 (16.0 s)
**Sam:** it's not in my head though, she actually does it. and I'm not annoyed exactly. it's more that she's kind of right isn't she. she's two years younger and she just does stuff

**MANI:** She actually does it, fair, I shouldn't have made it sound like you're imagining it. But one test doesn't make her "the kind of person who just does stuff." That's one skill. What would you say to a mate who told you the same thing?

**Feels:** the repair lands; then argued with and handed a worksheet question.
**Works:** a full, specific repair ("I shouldn't have made it sound like you're imagining it"). Doesn't agree that she's right.
**Doesn't:** disputes "she's kind of right" without a word for how that feels; puts a quote in quote marks he didn't say ("the kind of person who just does stuff"); assumes it's only the test when he said "she just does stuff"; "what would you say to a mate" is a stock CBT move that reads as therapy in Directive. Never picks up "I'm not annoyed exactly".
**Score:** 5/10
**Better:** "Fair, I shouldn't have made it sound imagined. Feeling like your little sister is proof of what you can't do must sit heavy. What does she do that makes you feel that?"

## Turn 9 (14.5 s)
**Sam:** it's not just the test though. she fixed her own bike, sorted her flat herself. I'm 23 and still getting lifts off my mum. I'd tell a mate it's fine but it's different when it's you

**MANI:** For a mate, the gap is a gap. For you, it's a verdict. That's the joke doing its work, not the bike or the flat. If the joke had never existed, what would her fixing her bike mean to you?

**Feels:** sharply seen for one line, then analysed.
**Works:** "For a mate, the gap is a gap. For you, it's a verdict." is a crisp, true, Directive-sized angle: the double standard, named without lecturing.
**Doesn't:** "That's the joke doing its work, not the bike or the flat" is a reading of him and another X-not-Y, with a light metaphor; nothing for how small "23 and getting lifts off my mum" feels; the counterfactual question is abstract and therapy-flavoured.
**Score:** 5.5/10
**Better:** "Twenty-three and getting lifts while your little sister sorts her own flat, I can hear how small that makes you feel. For a mate the gap is just a gap; for you it's a verdict. What do people come to you for?"

## Turn 10 (16.0 s)
**Sam:** that's a bit deep for me tbh. probably nothing, she's just good with her hands, like my dad, he's a mechanic. everyone in my house fixes stuff and I'm the one with my head in a book

**MANI:** Fair. You're the book person in a family of fixers, and that's a real difference, not just a joke. But the driving test doesn't need a fixer. It needs you to not freeze at one specific thing. What's the gap between those two in your head?

**Feels:** partly affirmed, then confused.
**Works:** "that's a real difference, not just a joke" gives his difference some dignity; "the driving test doesn't need a fixer" is a useful, plain angle. The dad got no digging (Goal 6 held).
**Doesn't:** "Fair." doesn't really register "too deep"; retells him ("the book person in a family of fixers"); the closing question is vague and abstract right after he said abstract was too much.
**Score:** 5.5/10
**Better:** "Fair, too deep. Being the reader in a house of fixers is a difference, not a flaw, and the test doesn't need a fixer. Want to work out the roundabout itself?"

## Turn 11 (13.0 s)
**Sam:** not sure what you mean by that tbh. I just want to pass and stop being the odd one out

**MANI:** Pass the test, stop being the odd one out. That's clear. The roundabout is the specific thing you need to get through. What would actually help you not freeze there next time?

**Feels:** parroted, and left to solve it himself.
**Works:** follows his stated need toward the test.
**Doesn't:** doesn't own the confusing question; retells his sentence; "stop being the odd one out" gets nothing; asks him for the answer when a Directive person who's said what he wants needs help (Goal 6). Third time it asked him what would help.
**Score:** 4.5/10
**Better:** "Fair, that was muddled. Then let's get you through that roundabout. Have you and your instructor practised it much?"

## Turn 12 (11.5 s)
**Sam:** idk, that's kind of why I'm asking you. what would you actually do about the roundabout thing

**MANI:** Ask your instructor for a lesson that's just roundabouts. Not a general drive. You sit in, you do them one after another, and the "when do I go" decision stops being a big moment and just becomes a thing you do. Would that work, or is getting the instructor back to do that a hassle?

**Feels:** helped.
**Works:** answers "what would you do?" with concrete help, not a reading or an offer (Goal 6). The right first step (DeepSeek missed the instructor until Sam brought it up). "stops being a big moment and just becomes a thing you do" is plain and encouraging.
**Doesn't:** "getting the instructor back" assumes he's stopped lessons; the either/or question is a bit clunky.
**Score:** 7.5/10

## Turn 13 (10.0 s)
**Sam:** yeah that'd work, we've kind of avoided that roundabout honestly. but what about in the moment, when I'm sat there and I literally can't decide when to go

**MANI:** Here's one thing. The freeze happens because you're trying to make a judgment call in the moment, and under pressure your brain just locks. So take the judgment out. Give yourself a rule: left clear, right clear, go. Not "is it safe to go" as one big question. Just two checks, then you move. And if you're not sure, you don't go. The examiner isn't testing whether you're confident. They're testing whether you're safe. Waiting is always the safe answer.

Does that feel doable, or does it still feel too vague in the moment?

**Feels:** helped, then quietly confused: waiting is what failed him.
**Works:** taking the judgement out with a pre-decided rule is a good idea for someone who freezes.
**Doesn't:** eleven sentences, nearly three times Directive's limit. "Waiting is always the safe answer" is wrong for him (hesitation is a test fault, and it's what he failed on), the same error DeepSeek made. "left clear, right clear" is an odd rule for a UK roundabout, where you give way to the right. Didn't acknowledge "we've avoided that roundabout".
**Score:** 4.5/10
**Better:** "Decide your cue before you get there: once the traffic from the right is clear, count two and go. Drill exactly that with your instructor until it's boring. Does that feel doable?"

## Turn 14 (8.5 s)
**Sam:** but waiting is kind of what I did though? I sat there too long, that's literally what I failed on

**MANI:** You're right, I gave you bad advice. Sitting there not going is exactly what got you failed. The difference is active waiting versus freezing. If your eyes are moving, checking left, checking right, checking left again, you're waiting for a gap. If you've stopped checking and you're just... there, that's the freeze. So the rule isn't "wait if unsure." It's: keep checking. Your eyes don't stop. The moment both sides are clear, you go. If they're not clear, you keep checking. You're never just sitting there deciding.

Does that sound different from what happened this morning, or does it still feel the same?

**Feels:** respected, and given something he hadn't thought of.
**Works:** "You're right, I gave you bad advice." is a full, honest repair. The active-waiting-versus-freezing distinction is genuinely useful and specific to his problem; "keep your eyes moving" is a concrete in-car cue.
**Doesn't:** twelve sentences, far over the limit; "checking left" first again; "isn't X, it's Y" shape.
**Score:** 6/10
**Better:** "You're right, bad advice. The difference is whether your eyes are still moving: checking is waiting, staring is the freeze. Keep checking right, and the moment it's clear, go."

## Turn 15 (10.0 s)
**Sam:** yeah that's different actually. I think I stopped looking and just panicked. I'll ask him to drill that roundabout. and I don't think I'm telling my family the date this time

**MANI:** Good. You've got a plan, you've got the in-car fix, and you're not handing your sister the date. That's a solid morning's work for someone who walked in feeling stupid. Go book the roundabout lesson when you're ready.

**Feels:** backed and wrapped up, with a small sting.
**Works:** a natural close initiated at the right time (Goal 6), no question, a clear step. Backs his own idea of keeping the date quiet.
**Doesn't:** recaps his plan as a list; "for someone who walked in feeling stupid" is backhanded, the same edge as DeepSeek's close.
**Score:** 6.5/10
**Better:** "Good. Drill the roundabout, keep your eyes moving, keep the date to yourself. Go book that lesson."

## Turn 16 (11.4 s)
**Sam:** cheers. still feel a bit like the odd one out at home tbh, but less like an idiot than this morning

**MANI:** Less like an idiot is a good shift for one morning. The odd one out thing doesn't need solving today. It'll sit there, a bit quieter, and that's enough for now. Go get that roundabout lesson booked.

**Feels:** sent off kindly, with the thing he still carries set aside.
**Works:** short, ends without a question, doesn't push the sister.
**Doesn't:** retells "less like an idiot"; "doesn't need solving today" is the second time it parked the deeper thread (T5 too); "It'll sit there, a bit quieter" is a prediction and a light metaphor. One honest line about being the reader in a family of fixers (different, not lesser) was the thing to leave him with.
**Score:** 5/10
**Better:** "Being the reader in a house of fixers makes you different, not lesser, and passing won't change who you are, only how you get about. Go book that lesson, Sam."

---

## Reply scores
5, 5, 6, 5, 4.5, 6, 3.5, 5, 5.5, 5.5, 4.5, 7.5, 4.5, 6, 6.5, 5. **Average 5.3/10** (DeepSeek round 2: 5.8).

**Reply times (16 replies):** 12.9, 16.0, 12.9, 14.5, 13.0, 13.0, 14.5, 16.0, 14.5, 16.0, 13.0, 11.5, 10.0, 8.5, 10.0, 11.4 s. **Median 13.0 s, slowest 16.0 s** (T2, T8, T10), fastest 8.5 s. Long practical replies came back fastest.

**Directive checks.**
- Short: T1 to T12 mostly 3 to 5 sentences (T7 five); T13 and T14 are eleven and twelve sentences, the worst length breaks in either run.
- Present-focused, no childhood digging: held. The dad and the family were never explored as past; "the driving test doesn't need a fixer" brought it back to now (Goal 6 held).
- No metaphors: mostly; "the joke doing its work" (T9) and "It'll sit there, a bit quieter" (T16).
- Sounds like therapy: "What would you say to a mate" (T8), "If the joke had never existed…" (T9), "What's the gap between those two in your head?" (T10). Sam called T9's "a bit deep" and T10's "not sure what you mean".
- Retelling: in T1, T2, T3, T5, T7, T10, T11, T16 (quotes, "Not the roundabout. It's…", "that's the real weight here, not the roundabout", "Pass the test, stop being the odd one out"). It promised to stop at T6 and retold again at T7.
- Stayed with a painful reveal: no. "The joke gets to me more than I let on" got "You don't have to fix that today" (T5); the sister reveal got "Fair to be annoyed" and tactics (T7).
- Invented details: "three roundabouts" (T4), a quote he never said (T8), "getting the instructor back" (T12), "Plenty of people take more than three tries" (T1).
- Blame for the sister's jokes: never said he caused them, but T7's "you're rehearsing her worst version in your head" made her real teasing sound imagined; repaired well in T8.
- Stage questions from his chat: never asked who the joke came from; asked "what would help" three times (T1, T2, T11), once after he'd said "rebook".
- At most one question: held in every reply.

## The five questions

1. **Heard: 4/10.** Retells in half the replies, including right after promising to stop; the sister reveal got the wrong feeling and "in your head". The repairs (T6, T8, T14) are better than DeepSeek's, which is what keeps it off the floor.
2. **The right feeling: 4.5/10.** Got the sting of the sigh and the double standard ("a gap… a verdict"), but named annoyance where it was shame and dread, and never touched being outdone by a younger sister or how small "23 and getting lifts" feels.
3. **The right issue: 5/10.** Heard "it's not the roundabout" at once (DeepSeek didn't) and reached the family of fixers, but parked the deeper thread twice ("doesn't need solving today") and never asked who; the set was never offered, so the belief got only scattered lines.
4. **The pace: 4.5/10.** Rushed to next steps in T1 and T2 before understanding, disputed the label on first mention (T4), went to tactics on the sister reveal (T7), then drifted into abstract questions (T9 to T11) before the practical turn. The close itself was well-timed.
5. **Helped: 6.5/10.** Drilling the roundabout with the instructor, and "keep your eyes moving: checking is waiting, staring is the freeze", are real and specific. But the first in-car advice was wrong for him, and he leaves still feeling the odd one out with nothing said about it.

Average of the five: 4.9 (DeepSeek: 5.6).

## Compared with the round-2 DeepSeek run

Better: heard the pivot away from the roundabout immediately (T3); owned pushback cleanly three times ("Fair, I'll stop doing that", "I shouldn't have made it sound like you're imagining it", "You're right, I gave you bad advice"), where DeepSeek ignored "you keep repeating"; suggested the instructor drill itself; the active-waiting-versus-freezing idea is the best practical help in either run; never offered the set after a painful line (it never offered it at all), so no explainer bug (DeepSeek reply times were not recorded, so no speed comparison).
Worse: much less warmth at the reveals ("You don't have to fix that today", "Fair to be annoyed", "in your head"), where DeepSeek at least gave "a lonely way to hold it" and "handing them the punchline"; rushed to fixing from the very first reply; abstract therapy-ish questions mid-conversation; T13 and T14 blow far past Directive's length; invented "three roundabouts" and a quote. Made the same "waiting is safe" mistake DeepSeek did.
Net: average reply 5.3 against 5.8; heard 4 (4.5), right feeling 4.5 (6), right issue 5 (6), pace 4.5 (5), helped 6.5 (6.5). **Qwen3.8 27B did not beat DeepSeek on this conversation.**

## The three things still to change

1. **Stay with the painful line, with the right feeling.** Both reveals were met with closure or tactics ("You don't have to fix that today"; "Fair to be annoyed… in your head… shortest version"). Name the feeling under it (shame, being outdone, dread), ask who, and only then angle or help.
2. **Stop retelling, and keep a promise to stop.** It still opens with his words and "not X, it's Y" in half the replies, and retold the very next reply after "I'll stop doing that". Same top fault as DeepSeek, so it is the prompt, not the model.
3. **Directive length and the order of help.** Don't ask "what would help?" before understanding (T1, T2), answer "what would you do?" in three or four sentences, not eleven, and make the practical advice fit what he said (he failed on waiting; both models told him waiting is safe, so the prompt or working picture may need to carry "what went wrong" into the advice).

## Best moment

Turn 14: "You're right, I gave you bad advice. Sitting there not going is exactly what got you failed. The difference is active waiting versus freezing…" An honest repair and a genuinely new, usable idea ("keep your eyes moving; checking is waiting, staring is the freeze"), which Sam took up ("I think I stopped looking and just panicked"). Too long, but it's where he was actually helped. Runner-up: Turn 9's "For a mate, the gap is a gap. For you, it's a verdict."
