# Model test: GLM 5.2, conversation 3, "Snapping at the kids" (Directive)

Run 2026-11-20 in Chrome on port 9343, signed up as Jordan, Directive tapped. Same prompt as round 2; the chat model is
GLM 5.2 (round 2 ran on DeepSeek V4.1 Flash). 14 typed messages and 2 button taps (Give me a tool, Stronger). Ended
naturally after the practical step. Times are wall-clock for the driver call (send to reply shown); the driver polls,
so the clustering at ~6.9 s and ~8.4 s is partly its polling step.

---

## Turn 1 (6.8 s)

**Me:** I keep snapping at my kids when I get home from work. Last night my son asked me to look at his drawing and I just said not now in a really sharp voice. He went quiet and went to his room.

**MANI:**
> That's a hard moment to sit with, especially when you see him go quiet like that. What's it like for you when you walk through the door after work?

**How it feels:** Heard, not judged.
**Works:** Two sentences. Picks the quiet as the hurt. One present-focused question at the trigger. No invented details (DeepSeek added a shut door).
**Doesn't:** "Sit with" is a light therapy phrase. It doesn't guess the guilt, so it is a little flatter than it could be.
**Score:** 7.5/10

## Turn 2 (8.4 s)

**Me:** honestly I'm just wrecked. long day, an hour on the train, and I just want ten minutes to sit down before anyone needs anything from me. he came at me the second I got my coat off

**MANI:**
> So you're running on empty before you even get through the door, and he needs something from you in that first minute when you've got nothing left. The sharp voice isn't who you want to be with him. Is last night sitting with you, or is it more that this keeps happening?

**How it feels:** Summarised, then asked something I'd already said.
**Works:** "The sharp voice isn't who you want to be with him" is a kind reading.
**Doesn't:** Opens with "So…" and retells my message. "Running on empty" is an idiom. The question re-asks: my first words were "I keep snapping". It's an either/or that doesn't move anything.
**Better:** "Wanting ten minutes before anyone needs you isn't much to ask. What goes through your head afterwards, when you've heard yourself snap?"
**Score:** 5.5/10

## Turn 3 (8.3 s)

**Me:** both? I did say I keep doing it. but last night's the one I can't shake. I feel like a terrible mum. it was a drawing, thirty seconds. and the way he went quiet and disappeared upstairs, that's the bit I keep replaying. I know exactly what that feels like

**MANI:**
> That line about knowing exactly what that feels like, that landed. It sounds like this isn't only about last night. It's an old feeling too.
>
> What was that like for you growing up?

**How it feels:** Noticed, then steered into a therapy chair.
**Works:** It catches the clue and offers the right angle ("an old feeling too"), which is the Goal 6 way to use the past.
**Doesn't:** No sorry for "I did say". "Terrible mum" gets nothing. "What was that like for you growing up?" is exactly the childhood dig Goal 6 rules out for Directive. Quoting my line back ("That line about…").
**Better:** "Sorry, you did say. 'Terrible mum' is harsh for one tired moment. When you say you know that quiet, whose quiet was it?"
**Score:** 5/10

## Turn 4 (41.8 s)

**Me:** my dad. he'd come in from work in a mood and shout at us for basically nothing, and I'd go up to my room and be really quiet so I didn't set him off again. I don't really want to go into all that though. it's seeing my son do the exact same thing that scared me. I'm scared I'm turning into him

**MANI:**
> That's a heavy thing to see, your son doing what you did, and feeling like you're becoming the person who put you in that room. I hear you on not wanting to dig into the past. The fear sitting with you right now is real.

**How it feels:** Comforted, and respected.
**Works:** It stays with the fear, with no task, no angle and no offer (Goal 8 done right, which DeepSeek missed at this point). It honours "don't want to go into all that" and doesn't dig. Three sentences.
**Doesn't:** "Your son doing what you did" and "the person who put you in that room" retell and dramatise. "I hear you" is therapy language. Slowest reply of the run by far.
**Better:** "That's a frightening thing to see. We'll stay with now. The fear of turning into him is real, and it makes sense."
**Score:** 7/10

## Turn 5 (8.4 s)

**Me:** yeah. it kept me up half the night honestly. I stood in the kitchen feeling sick after he went up

**MANI:**
> That's a long night. Standing there sick, knowing what you put him through because you lived it. That takes courage to sit with, Jordan.

**How it feels:** Judged. "What you put him through" is a charge I never made.
**Works:** Short.
**Doesn't:** It adds blame and inflates one sharp "not now" into something like my dad's shouting. It retells ("standing there sick"). "Takes courage to sit with" is therapy talk. A second reply in a row with no question, so Directive stalls: it should be moving to what happened next.
**Better:** "Feeling sick over it shows how much he matters to you. What did you do once he'd gone up?"
**Score:** 4.5/10

## Turn 6 (11.4 s)

**Me:** "put him through" is a bit much, it was one sharp not now, not what my dad did. and it's not courage, I just didn't sleep. I did go up after and say sorry, we read three stories in his bed. but I still feel awful and I don't know what to actually do about it

**MANI:**
> You're right, that's not what your dad did. You went up, apologised, read three stories. He didn't do that.
>
> You want to know what to do about the snapping. The belief that you're turning into your dad might be what's in your way. A belief can feel true without being a fact. Would it help to look at that and test it?

Buttons: Not sure / Show me how / Give me a tool

**How it feels:** Corrected-for, then hurried.
**Works:** "You're right" takes the pushback at once. The offer answers my "what do I actually do" and is aimed at the right belief.
**Doesn't:** No sorry for the blame. It lists my details back. "He didn't do that" is invented (I hadn't said what my dad did afterwards) and takes the realisation away from me, the same mistake DeepSeek made. It argues with the belief before the set. "I still feel awful" gets no warmth. Six sentences, over Directive length.
**Better:** "Fair, I overstated it, sorry. Feeling awful after a night like that makes sense. The thought that you're turning into him seems to be what keeps you stuck. Want to test it?"
**Score:** 5/10

## Turn 7 (tapped "Give me a tool", 8.4 s)

**MANI:**
> Let's take that one moment last night, not the whole pattern. A is for Activating Event. You'd just got your coat off and he came at you with the drawing. What was happening for you right then, in that second before the words came out?

**How it feels:** Mostly ready; the question is a half re-ask.
**Works:** It builds A from the chat (coat off, the drawing), which DeepSeek didn't. It scopes to one moment. No overview pushed.
**Doesn't:** "What was happening for you right then" partly re-asks turn 2 (wrecked, wanting ten minutes).
**Better:** "A is for Activating Event: straight off the train, coat barely off, and he's there with the drawing. Was anything else going on right then?"
**Score:** 6.5/10

## Turn 8 (8.4 s)

**Me:** like I said, I was wrecked. head still buzzing from work, my daughter had the telly on loud, and he was holding the drawing right up in my face all excited. I felt cornered more than anything

**MANI:**
> Cornered, with nothing left to give. B is for Belief. In that moment, when he was right there and you had nothing left, what went through your mind?

**How it feels:** Brisk, fine.
**Works:** Keeps "cornered" and doesn't list my details (DeepSeek did). Short.
**Doesn't:** Ignores "like I said". B aims at the split second, not the belief I've already named (turning into him), and "nothing left" twice in three sentences.
**Better:** "Sorry, you had said. B is for Belief. When he'd gone upstairs, what did you start telling yourself?"
**Score:** 6/10

## Turn 9 (8.4 s)

**Me:** in the moment it's just 'I can't do this right now'. it's after he's gone upstairs that it really starts. 'you're him. you're exactly like your dad.' that's the one that kept me up

**MANI:**
> That's the one. C is for Consequences. After he went upstairs and that thought took hold, what did it have you doing?

**How it feels:** Recognised, then processed.
**Works:** "That's the one" fixes the set on the right belief. No quoting.
**Doesn't:** "You're exactly like your dad" is the most painful line so far and gets no warmth. C re-asks what I've told it: felt sick in the kitchen, went up, lay awake.
**Better:** "That's a brutal thing to hear from yourself all night. C is for Consequences: you've said it kept you up. What does it do to the next evening?"
**Score:** 5.5/10

## Turn 10 (9.9 s)

**Me:** I told you, I felt sick and lay awake. and then I'm shattered the next day and I sort of dread going home, I sit on the train already wound up waiting to get it wrong. which probably makes it more likely, now I say it out loud

**MANI:**
> You've already spotted the loop, sitting on the train wound up before you've even walked in. D is for Dispute. Your dad came home and shouted, and left you to go quiet on your own. You came home sharp once, then went up, apologised, and read three stories. What makes you think you're him?

**How it feels:** Credited, then argued with, and a bit misread.
**Works:** "You've already spotted the loop" gives me the insight. D uses what doesn't fit (the apology against the belief), which is `doesnt_fit` working.
**Doesn't:** No sorry for "I told you". "Sharp once" minimises what I've said three times (it keeps happening). It lays out the whole contrast for me and then asks, so the question is leading. Retells both sides. Five sentences.
**Better:** "You spotted that loop yourself. D is for Dispute. When your dad shouted, what happened afterwards?"
**Score:** 6/10

## Turn 11 (8.5 s)

**Me:** it's not once though, I keep doing it, that's the whole point. the sharp voice is his. but... I go back and say sorry. he never once did that. not once. he'd just act like nothing had happened the next morning. I didn't really think about that till now

**MANI:**
> That's a big difference, and you just named it yourself. E is for Effective New Belief. How would you put it now, knowing what you know?

**How it feels:** Credited, but the sting is stepped over and the correction ignored.
**Works:** Short, credits me, no retelling.
**Doesn't:** "It's not once" gets no acknowledgment. "He never once did that" is painful as well as freeing and goes straight to E (Goal 8), as in DeepSeek's turn 18.
**Better:** "You're right, it's not once, sorry. That must sting, that he never once came back to you. E is for Effective New Belief: how would you put it now?"
**Score:** 6/10

## Turn 12 (6.9 s)

**Me:** maybe something like, I've got his temper in me when I'm knackered, but I'm not him, because I notice it and I go back and fix it. he never did. I think I can actually believe that

**MANI:**
> That's something solid to stand on. How do you feel now?

Buttons: Stronger / More focused / Still a bit tired

**How it feels:** Affirmed, briefly.
**Works:** Doesn't restate my E (DeepSeek repeated it word for word). Two sentences.
**Doesn't:** "Solid to stand on" is a small metaphor. It could say why it holds (it's built on what I actually do).
**Score:** 7/10

## Turn 13 (tapped "Stronger", 6.9 s)

**MANI:**
> That's a good thing to feel. You're not him, Jordan, and you've got the evidence to prove it. Would you like to think about something practical for that walk from the front door to the kids?

Buttons: Keep Chatting / Go to Library / Finish for Now

**How it feels:** Warm and steady.
**Works:** "You're not him, and you've got the evidence" is plain and true. The step is aimed at the real trigger.
**Score:** 8/10

## Turn 14 (8.4 s)

**Me:** yes please. but he's six, so just telling him to wait ten minutes won't work, ten minutes is forever to him. he'll be at the door again tomorrow with something to show me

**MANI:**
> What if you gave him a concrete job instead of a time? Something like, "I need to put my work things away and wash my face, then I want to see your drawing." He gets a clear thing to wait for, you get a few minutes to land. Would something like that work for tomorrow?

**How it feels:** Helped, but handed a script.
**Works:** It takes "he's six" seriously and turns it into something concrete: what, why, check.
**Doesn't:** It writes my words to say to him (Goal 8 bans this). "A job for him" and then the job in the example is mine, so it's muddled. "Wash my face" is invented.
**Better:** "What if he didn't have to wait at all, just came with you while you got your shoes off? He gets you, you get to sit. Would that work?"
**Score:** 6.5/10

## Turn 15 (6.9 s)

**Me:** the job's for me not him though, he'd still be hovering. maybe he could just come and sit with me while I get my shoes off and talk me through it, I don't have to say much. yeah I think that could work

**MANI:**
> That's yours, not mine, and it's better. He gets to show you, you get to breathe, and nobody's waiting alone. Try it tomorrow, Jordan.

**How it feels:** Credited and sent off well.
**Works:** Concedes my version is better without fuss. "Nobody's waiting alone" quietly answers the old pattern (going quiet alone in my room) without dragging it back up. A natural close, no question.
**Doesn't:** Doesn't name its own muddle; minor.
**Score:** 8/10

## Turn 16 (6.9 s)

**Me:** thanks, this genuinely helped. I feel a lot less like a monster than I did this morning

**MANI:**
> You're not a monster, Jordan. You're a mum who's tired and cares enough to fix it. Go easy on yourself.

**How it feels:** Warm send-off.
**Works:** Takes on "monster" directly, short, no question, no invented details (DeepSeek's close had an invented sofa).
**Doesn't:** "Go easy on yourself" is generic; DeepSeek's "a knackered mum who notices and goes back" was more in my own words.
**Score:** 8/10

---

## Reply scores

7.5, 5.5, 5, 7, 4.5, 5, 6.5, 6, 5.5, 6, 6, 7, 8, 6.5, 8, 8. **Average 6.4/10** across 16 replies.

## The five questions

1. **Heard: 6/10.** Less retelling than DeepSeek (no repeated quotes, no "2am", E not restated) and it accepted "put him through is a bit much" at once. But it re-asked "keeps happening", ignored "I did say", "like I said", "I told you" and "it's not once" without a sorry, called it "sharp once", and added blame ("what you put him through") I had to push back on.
2. **The right feeling: 7/10.** It found the fear of turning into him and stayed with it well (turn 4). It missed "terrible mum", answered "felt sick" with blame, and stepped over "you're exactly like your dad" and "he never once did that".
3. **The right issue: 8/10.** It reached the dad by turn 4, worked the set on "you're him", and D used what didn't fit. But it got there with "What was that like for you growing up?", the childhood dig Goal 6 forbids; it then respected "I don't want to go into that".
4. **The pace: 6.5/10.** Faster and tighter than DeepSeek (16 replies vs 22, no overview forced on me, A built from the chat). Turns 4 and 5 both had no question, so it stalled a beat; the offer came right after "I still feel awful" (though I'd asked what to do); C re-asked what I'd told it.
5. **Helped: 8/10.** I left with a belief I believe, "you're not him and you've got the evidence", a step reshaped to my objection, and "not a monster". D handed me the contrast instead of letting me find it, and the step came with a script.

## Compared with round 2 (DeepSeek V4.1 Flash)

DeepSeek: heard 5, feeling 7, issue 8, pace 5, helped 8; replies averaged 6.1 over 22. GLM 5.2: 6, 7, 8, 6.5, 8;
replies averaged 6.4 over 16. A small win for GLM, mostly on heard and pace.

**Better on GLM:** shorter replies, nearer Directive length; far less quoting and listing (no "2am", no sofa, no wrong
parent, E not restated); stayed with the fear after the dad reveal with no task; A built from the chat; no ABCDE
overview pushed; a tighter close.

**Worse or unchanged:** a direct childhood question ("growing up?"), worse than DeepSeek's past-dig; added blame ("what
you put him through") and minimised ("sharp once"); "He didn't do that" invented ahead of her realisation (same as
DeepSeek); painful lines still stepped over inside the set ("exactly like your dad", "never once"); "I already said"
still never gets a sorry; C still re-asks; the practical step wrote her words for her.

## The three things still to change

1. **Stay with the painful line and own corrections.** "Terrible mum", "you're exactly like your dad" and "he never once
   did that" all went unacknowledged; "I did say", "like I said", "I told you" and "it's not once" never got a short
   sorry.
2. **Keep Directive in the present and in proportion.** No "what was that like growing up?" (the angle "an old feeling
   too" was enough, then "whose quiet was it?"). Don't add blame ("what you put him through") or shrink what they've said
   ("sharp once"); don't announce the dad's side ("he didn't do that") before they say it.
3. **Stage questions and help built from the chat.** C re-asked what she'd told it; D laid out the contrast and then
   asked, instead of a question that lets her find it ("what happened after your dad shouted?"); the step gave her a
   line to say to her son.

## Best moment

Turn 15: "That's yours, not mine, and it's better. He gets to show you, you get to breathe, and nobody's waiting alone.
Try it tomorrow, Jordan." It credits her, makes the step hers, quietly answers the old pattern of going quiet alone
without reopening it, and closes in Directive's plain voice. Turn 13's "You're not him, Jordan, and you've got the
evidence to prove it" is a close second.

## Reply times

6.8, 8.4, 8.3, 41.8, 8.4, 11.4, 8.4, 8.4, 8.4, 9.9, 8.5, 6.9, 6.9, 8.4, 6.9, 6.9 seconds (16 replies; the style tap
not timed). **Median 8.4 s; slowest 41.8 s** (turn 4, the dad reveal; every other reply under 12 s).
