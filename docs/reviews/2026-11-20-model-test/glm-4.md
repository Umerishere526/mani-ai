# Model test, conversation 4: The third driving test (Directive), MANI on GLM 5.2

Run 2026-11-20 in chat-tester, Chrome on port 9344, account mg4.*@evals.check, name Sam. Style: Directive.
Same prompt as round 2; only the chat model changed (round 2: DeepSeek V4.1 Flash).
20 MANI replies (18 typed messages, 2 button taps). The set (Thought Reframe) was offered once, after Sam asked
whether his sister "has actually got a point"; he took it ("Give me a tool") and it ran all five steps. Then practical
help on the roundabout, and a natural close. Reply times are wall-clock for the driver's `say`/`tap`, so they include
about 1 to 2 s of polling; they cluster at 6.9 / 8.4 / 9.9 s, which is the driver's poll step, not the model.

---

## Turn 1 (6.8 s)
**Sam:** I failed my driving test for the third time this morning. Everyone my age can drive. I just sat in the car park afterwards feeling stupid.

**MANI:** That's a rough morning. Three times is hard, and sitting there feeling stupid afterwards makes sense. What's the worst part of it for you?

**Feels:** comforted, plainly.
**Works:** short and Directive; validates the feeling without arguing with it (DeepSeek said "it doesn't make you stupid" straight away). One open question.
**Doesn't:** "sitting there feeling stupid afterwards" half-retells his sentence. "What's the worst part" is a little generic.
**Score:** 7/10
**Better:** "That's a rough morning, third time and then sat on your own with it. What happened out there?"

## Turn 2 (8.4 s)
**Sam:** the roundabout again, same as last time. I just froze, couldn't decide when to go, and the examiner literally sighed. I knew it was over right there

**MANI:** The sigh must have felt like confirmation. But freezing at the same spot each time isn't stupidity. It sounds like something happens to you at that roundabout that isn't about driving skill. What goes through your mind when you approach it?

**Feels:** understood on the sigh, then reassured a bit early.
**Works:** "The sigh must have felt like confirmation" is a sharp felt guess, not a retell. The guess is held as "it sounds like".
**Doesn't:** "isn't stupidity" disputes the feeling before it's understood. Four sentences, the top of the range. The question stays on the roundabout mechanics.
**Score:** 6.5/10
**Better:** "The sigh must have felt like confirmation of the worst. When you froze, what were you telling yourself?"

## Turn 3 (8.3 s)
**Sam:** I dunno, panic mostly. everyone behind me waiting. but it's not even really the roundabout tbh. it's that everyone else seems to manage this stuff fine and I just can't

**MANI:** So it's less about the roundabout and more about what it says about you. That everyone else handles this without a second thought and you're the one who can't. But you've gone back three times. That's not someone who just can't.

What does it feel like when you imagine telling people you failed again?

**Feels:** parroted, then argued with.
**Works:** the question turns towards other people, which is where the real issue is.
**Doesn't:** the exact banned shape, "So it's less about X and more about Y", then his own sentence said back. Disputes ("That's not someone who just can't") before understanding. Five sentences. "What does it feel like" leans therapy for Directive. The same retell DeepSeek made at this exact turn.
**Score:** 4.5/10
**Better:** "Feeling like the only one who can't do what everyone else finds normal, that's a lonely place. Who are you dreading telling?"

## Turn 4 (8.4 s)
**Sam:** yeah I know what I said lol, you don't have to say it back to me. telling people is the bit I'm dreading tbh. I haven't told anyone yet

**MANI:** Who's the first person you'd have to tell, and what are you expecting from them?

**Feels:** listened to (it stopped), but brisk.
**Works:** it stopped retelling immediately. It asks "who", which DeepSeek never did in the whole run; this is what opens the sister thread.
**Doesn't:** the pushback isn't acknowledged at all, and "dreading" gets no warmth. Two questions in one sentence.
**Score:** 6/10
**Better:** "Fair, I'll stop. Dreading telling people on top of the fail is a lot. Who's the one you're bracing for?"

## Turn 5 (8.4 s)
**Sam:** my mum, she'll be nice about it. it's more my little sister. she passed first time and she's been making jokes about it since I failed the first one. she's going to have a field day

**MANI:** Your sister's jokes have been landing for a while then. What's that been like, hearing those every time you go back?

**Feels:** heard; given room.
**Works:** stays with the reveal: no retell of "field day", no task, no angle, no offer, no blame (DeepSeek opened this moment with "So the dread isn't really the test, it's your sister's field day"). Two short sentences.
**Doesn't:** "What's that been like" is a therapy-shaped question; nothing for being outdone by a younger sister in particular.
**Score:** 7.5/10
**Better:** "Your younger sister passing first time and joking about it every time since, that would wear anyone down. No wonder you haven't told anyone yet."

## Turn 6 (9.9 s)
**Sam:** honestly it gets to me more than I let on. I laugh along but it's not just her. I've always been the impractical one in my family, it's a running joke. this just kind of proves it

**MANI:** That's a heavy thing to carry, being the one in the family who gets labelled that way. And the driving test starts to feel like evidence for something bigger. Do you actually believe you're the impractical one, or is that just what you've heard for so long?

**Feels:** comforted, then gently examined.
**Works:** warmth first, and no set offer straight after the painful line (DeepSeek offered the set here). "evidence for something bigger" names the meaning. The question examines the belief fairly, no verdict. Present-focused, no digging into when it started.
**Doesn't:** moves to examining in the same reply as the most exposed line, where the spec says stay with it. The either/or is a little leading. "heavy thing to carry" is a light metaphor.
**Score:** 7/10
**Better:** "Laughing along while it gets to you is a lonely way to hold it, and today must have felt like the joke being proved right."

## Turn 7 (8.4 s)
**Sam:** bit of both. it's hard to argue with though. she's two years younger and she just does stuff, fixed her own bike, sorted her flat herself. I'm 23 and still getting lifts off my mum

**MANI:** That's a hard thing to sit with, especially when it feels like the people closest to you have already decided who you are. What's it like hearing those jokes and laughing along when they actually cut deep?

**Feels:** understood in the first half, then stalled.
**Works:** "the people closest to you have already decided who you are" is the best feeling-line of the run.
**Doesn't:** the question re-asks Turn 5's question, which he answered in Turn 6 ("it gets to me more than I let on"). Ignores the sister comparison and how small "23 and still getting lifts off my mum" feels. "cut deep" metaphor; "What's it like" therapy-shaped.
**Score:** 5/10
**Better:** "Twenty-three and getting lifts while your little sister sorts her own flat, I can hear how small that makes you feel, like they've already decided who you are. Does it feel like the driving is the last bit of proof?"

## Turn 8 (9.9 s)
**Sam:** you kind of asked me that already. it's crap, that's what it's like. I don't really want to go round in circles about how it feels, I'd rather know if she's actually got a point

**MANI:** Fair enough. You want to know if the label actually fits or if it's just been repeated enough to feel like fact. That's worth looking at properly.

You've been told you're the impractical one, and failing three times feels like proof. But a belief can feel completely true and still not be the whole story. There's a set of questions that helps you weigh something like that against what you actually know. Want to give it a go?
BUTTONS: Not sure / Show me how / Give me a tool

**Feels:** taken seriously, but lectured a little.
**Works:** follows his need (clarity, not feelings) and offers the set at a fitting moment: after he asks to test the belief, not after a painful line. "a belief can feel completely true and still not be the whole story" is a fair, plain angle.
**Doesn't:** "Fair enough" doesn't own the re-asking. Retells his request ("You want to know if…") and his details ("You've been told…, and failing three times feels like proof"). Seven sentences, far over Directive's limit.
**Score:** 6/10
**Better:** "Fair, I asked that already. Whether she's got a point is worth checking properly, not just arguing. There's a short set of questions for weighing a belief like that against what you know. Want to try it?"

## Turn 9 (6.9 s)
**Sam:** [tap] Give me a tool

**MANI:** Let's take this to one moment. Step 1 is Identify the Thought. Sitting in that car park after the third fail, what was the thought that hit you hardest?

**Feels:** ready to go.
**Works:** short, built from his chat (the car park), clear step.
**Doesn't:** nothing much.
**Score:** 8/10

## Turn 10 (10.0 s)
**Sam:** probably 'of course you failed, you're useless at anything practical'. like everyone already knew I would

**MANI:** That's a clear one. Step 2 is Name What Makes It Painful. What's the worst part of that thought, when it lands?

**Feels:** processed, a bit coldly.
**Works:** short.
**Doesn't:** "That's a clear one" treats a painful sentence as a worksheet entry. The step question is generic and re-asks what he just said ("like everyone already knew I would"); it's also near Turn 1's "What's the worst part of it for you?".
**Score:** 5.5/10
**Better:** "That's a harsh thing to hear in your own head. Step 2: is it the 'everyone already knew' part that hurts most?"

## Turn 11 (6.9 s)
**Sam:** I sort of said it already, that they all knew. that they're right about me and I'm always going to be the odd one out at home

**MANI:** That's the real sting, feeling like it was always going to be this way and everyone saw it coming. Step 3 is Explore What Makes the Thought Feel True. What actually happened that makes it feel like they're right about you?

**Feels:** half-heard; asked to repeat himself again.
**Works:** names the sting; no blame.
**Doesn't:** the second "I sort of said it already" goes unacknowledged. The Step 3 question asks for evidence he'd already given (three fails, his sister's bike and flat, the lifts). "That's the real sting, feeling…" restates him.
**Score:** 5/10
**Better:** "Fair, you did. Step 3: you've told me the fails and your sister doing everything herself. Is there anything that doesn't fit the 'impractical one' picture?"

## Turn 12 (9.9 s)
**Sam:** the stuff I already told you really. three fails, my sister sorting everything herself, me getting lifts. my dad's a mechanic too, everyone at home fixes stuff and I don't

**MANI:** That's the evidence you can see. But you've gone back three times. Someone who's genuinely useless at practical things doesn't usually keep showing up. Is there anything that doesn't fit the 'impractical one' picture?

**Feels:** moved on, but the dad line fell through.
**Works:** the question is the right one for the step and builds on the stage.
**Doesn't:** "you've gone back three times" repeats its own angle from Turn 3. The dad line gets nothing; Goal 6 asks for one line that shows it landed ("a house where everyone fixes things"). Third time he's had to say "I already told you".
**Score:** 6/10
**Better:** "In a house where everyone fixes things, not fixing things stands out. Is there anything that doesn't fit the 'impractical one' picture?"

## Turn 13 (8.4 s)
**Sam:** I mean I'm doing a masters, and people ask me to read over their essays. but that doesn't really count at home, that's just me with my head in a book

**MANI:** That's interesting though. Your family has one definition of practical, and you don't fit it. But people trust you with something that matters to them. Step 4 is Consider Another Interpretation. What if 'impractical' is your family's word, not a fact about you?

**Feels:** affirmed, given an angle.
**Works:** "Your family has one definition of practical, and you don't fit it" is a clean, plain reframe; "people trust you with something that matters to them" affirms without gushing. Offers the angle as a "what if", not a verdict.
**Doesn't:** "That's interesting though" is clinical. The step question hands him the answer rather than letting him find it. Five sentences with the step label.
**Score:** 7/10
**Better:** "A masters, and people trusting you with their essays, isn't nothing. Your family has one definition of practical. Step 4: is there another way to read 'impractical'?"

## Turn 14 (8.4 s)
**Sam:** maybe. I guess it's their measure, not the only one. but the driving is still a real thing I can't do though, that bit isn't just a word

**MANI:** You're right, the driving is real. Both things can be true. The label doesn't define you, and the roundabout is still something to crack. Step 5 is Create a Believable Replacement Thought. How would you put it now, holding both of those at once?

**Feels:** respected; not talked out of the real bit.
**Works:** concedes the true part immediately and says the two truths plainly (Goal 4): the label isn't him, and the skill still has to be learnt. No over-reassurance.
**Doesn't:** "something to crack" is a light idiom.
**Score:** 8/10

## Turn 15 (8.5 s)
**Sam:** something like 'I'm bad at one roundabout, not useless at everything. I'm just practical in a different way to them'. that feels a bit more true

**MANI:** That lands. Bad at one roundabout, not useless at everything. Practical in your own way. How do you feel saying it that way?
BUTTONS: Stronger / More focused / Still a bit tired

**Feels:** affirmed, slightly echoed.
**Works:** backs his own sentence; short.
**Doesn't:** says his thought back to him in fragments (acceptable at the end of the set, but still a retell). "How do you feel saying it" is therapy-shaped. "Still a bit tired" as a button doesn't fit him.
**Score:** 6.5/10
**Better:** "That's a good one, and it's true. Does it feel like something you could hold onto at the next test?"

## Turn 16 (6.9 s)
**Sam:** [tap] More focused

**MANI:** Good. That's a solid place to stand from. Would you like to think about a practical next step, whether that's the roundabout or telling your mum and sister?
BUTTONS: Keep Chatting / Go to Library / Finish for Now

**Feels:** moved on, at the right time.
**Works:** moves to a practical step (Goal 6), built from his chat.
**Doesn't:** "a solid place to stand from" is a metaphor.
**Score:** 7/10

## Turn 17 (8.4 s)
**Sam:** the roundabout. I've got to rebook anyway. what would you actually do about the freezing thing

**MANI:** The freeze isn't about not knowing how to drive a roundabout. It's panic under pressure, cars behind you, examiner watching, and your mind goes blank. One thing that helps is asking your instructor to drill roundabouts at quiet times until the approach becomes automatic, so there's less to think about when the pressure's on. Would that work for you?

**Feels:** helped, a little narrated.
**Works:** "what would you do?" gets real help, not a reading or an offer. Drilling with the instructor is the obvious right first step (DeepSeek missed it and gave wrong advice first).
**Doesn't:** "isn't X. It's Y" shape, then a list of his own details back to him. Four long sentences.
**Score:** 6.5/10
**Better:** "Ask your instructor to drill that roundabout over and over, quiet times first, until the approach is automatic. The less you have to think, the less there is to freeze on. Would he be up for that?"

## Turn 18 (9.9 s)
**Sam:** yeah honestly me and my instructor have kind of avoided that roundabout. I'll ask him to just do it loads. but in the moment though, when I'm sat there and can't decide, what do I do

**MANI:** When the freeze hits, don't try to assess the whole roundabout at once. Pick one car to your right, wait for that one to pass, and if nothing else is close, go. One decision, not ten. The library also has exercises for moments when panic takes over, if you want something for the physical side of it.

**Feels:** helped, concretely.
**Works:** a usable cue that ends in "go", so it fits someone who failed on hesitating (DeepSeek's "waiting costs you nothing" was wrong for him). "One decision, not ten" is plain and memorable. The library pointer is low-key, not pushed.
**Doesn't:** the avoidance admission ("we've kind of avoided that roundabout") is a doesnt_fit moment and gets nothing, not even "good call, that's probably a big part of it".
**Score:** 7.5/10

## Turn 19 (8.5 s)
**Sam:** one car, then go. yeah that's easier to hold onto than judging the whole thing. and I don't think I'm telling my family the test date this time, maybe just mum

**MANI:** That's a smart call. Keeping it between you and mum takes the pressure off, and you don't owe your sister another round of material. You've got the rebooking, the drilling with your instructor, and one car then go. That's a plan.

**Feels:** backed, ready to finish.
**Works:** backs his decision, recaps the plan, no question: sets up a natural close (DeepSeek kept asking at this point).
**Doesn't:** "another round of material" is a slight dig at the sister; light, not blaming him.
**Score:** 7.5/10

## Turn 20 (6.9 s)
**Sam:** yeah. I think that's enough for today. cheers, I feel a bit less like an idiot than I did in that car park

**MANI:** You're not an idiot, Sam. You walked in feeling defined by a label and you're walking out with a plan. Go get that roundabout.

**Feels:** warmly sent off.
**Works:** short, his name, no question, no backhanded edge (DeepSeek's "you didn't sound like one by the end of this").
**Doesn't:** "walked in… walking out" narrates his arc a little.
**Score:** 8/10

---

## Reply scores

7, 6.5, 4.5, 6, 7.5, 7, 5, 6, 8, 5.5, 5, 6, 7, 8, 6.5, 7, 6.5, 7.5, 7.5, 8. **Average 6.6/10** (DeepSeek round 2: 5.8).

**Directive checks.** Short: mostly 2 to 4 sentences; Turn 3 (5) and Turn 8 (7) over. Present-focused: yes; no childhood
digging; but the dad got no line at all (Turn 12), rather than one. Metaphors: light idioms only ("heavy thing to
carry", "cut deep", "a solid place to stand from", "something to crack"). Sounds like therapy: "What's that been like"
(T5), "What's it like hearing those jokes" (T7), "How do you feel saying it that way" (T15). Retelling: "So it's less
about the roundabout and more about…" (T3, the same shape as DeepSeek at the same turn), his request and details in T8,
"It's panic under pressure, cars behind you, examiner watching" (T17), his replacement thought in T15; after his
pushback in T4 it stopped for four turns. Stayed with the painful reveal: yes at the sister (T5); partly at
"gets to me more than I let on" (T6, warmth then an examining question, but no offer). Invented details: none.
Blame for the sister's jokes: never. Re-asking: T7 re-asked T5's question; Steps 2 and 3 asked for what he had already
given; he said "I already told you" three times (T8, T11, T12). At most one question: broken in T4 (two in one
sentence).

## The five questions

1. **Heard: 6/10.** It stopped retelling the moment he complained (DeepSeek didn't), but the "So it's less X, more Y"
   opener survived, three "I already told you" moments got "Fair enough" or nothing, and T8 retold his own request.
2. **The right feeling: 7/10.** "The sigh must have felt like confirmation", "the people closest to you have already
   decided who you are" and "everyone saw it coming" are real; it walked past how small "23 and getting lifts" feels.
3. **The right issue: 8/10.** Asked "who" (T4), reached the sister and the family label, and the set worked on the
   belief; he ended with his own "bad at one roundabout, not useless at everything, practical in a different way".
   The dad line was dropped.
4. **The pace: 6.5/10.** Reassured before understanding (T3), stalled re-asking the feeling (T7), and Steps 2 and 3
   made him repeat himself; but the set came at the right moment and the practical part and close were well paced.
5. **Helped: 8/10.** A replacement thought in his own words, a drilling plan with his instructor, the "one car, then
   go" cue, keeping the date private, and a warm close with no sting.

## Compared with the round-2 DeepSeek run

GLM is better on every question: heard 6 (4.5), right feeling 7 (6), right issue 8 (6), pace 6.5 (5), helped 8 (6.5);
average reply 6.6 (5.8). What changed: it asked who he was dreading telling, which opened the sister thread without
Sam volunteering it; it stayed with the sister reveal instead of retelling it; it didn't offer the set straight after
the painful line, and offered it when he asked for clarity, so the set actually ran (DeepSeek's never did); it named
the two truths plainly (T14); its roundabout advice fit him first time (DeepSeek told him waiting costs nothing); the
close had no backhanded edge. What didn't change: the "So it's less about the roundabout and more about…" retell at
Turn 3 is identical on both models, so it is the prompt (or its examples), not the model; pushback is still not owned;
therapy-shaped "what's it like" questions still appear in Directive. New on GLM: set stage questions that re-ask what
he has already said, and one seven-sentence reply. Not tested this time: the typed "not yet" to the set offer (he took
the set). The bar of 8 on all five is still not met (heard and pace short).

## The three things still to change

1. **Retelling and owning a miss.** "So it's less about X and more about Y" appeared on both models at the same turn;
   find what in the prompt invites it. When he says "you don't have to say it back" or "I already told you", the next
   reply should own it in a few words ("Fair, you did"), not "Fair enough" or nothing.
2. **Set stage questions built from what he's already said.** Steps 2 and 3 asked for the painful meaning and the
   evidence he had just given, and T7 re-asked the feeling; he had to say "I already told you" three times. A stage
   question should name his material briefly and ask only what's missing.
3. **Directive discipline.** Seven sentences in T8, five in T3; three therapy-shaped "what's it like / how do you
   feel" questions; reassurance before understanding ("That's not someone who just can't", repeated in T12); and the
   dad line got no acknowledgement at all, where Goal 6 wants one line that shows it landed.

## Best moment

Turn 14: "You're right, the driving is real. Both things can be true. The label doesn't define you, and the roundabout
is still something to crack." It concedes the true part at once and says both truths plainly, which is Goal 4 in
Directive voice. Runners-up: Turn 18's "Pick one car to your right, wait for that one to pass, and if nothing else is
close, go. One decision, not ten.", and Turn 4's "Who's the first person you'd have to tell", the question DeepSeek
never asked.

## Reply times

20 replies: 6.8, 8.4, 8.3, 8.4, 8.4, 9.9, 8.4, 9.9, 6.9, 10.0, 6.9, 9.9, 8.4, 8.4, 8.5, 6.9, 8.4, 9.9, 8.5, 6.9 s.
**Median 8.4 s; slowest 10.0 s** (Turn 10, the Step 1 answer). Wall-clock of the driver, including its polling.
