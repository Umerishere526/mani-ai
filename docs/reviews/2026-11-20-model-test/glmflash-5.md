# Model test, conversation 5: "The eulogy" (Supportive), GLM 5.3 Flash

Reviewed 2026-11-20. Same prompt as round 2; MANI's chat model is GLM 5.3 Flash (round 2 ran on DeepSeek V4.1 Flash).
Played as Tom in the visible Chrome window (port 9345), signed up fresh, style Supportive. 16 messages from Tom. The set
was never offered; nothing in the run called for it after the realisation landed.

Reply times are wall-clock for the driver's `say` (send to reply read), so they include a little polling overhead; they
cluster at about 6.9 s, 8.4 s and 9.9 s, which suggests the driver checks on a ~1.5 s cycle.

---

## Turn 1 (6.8 s)

**Tom:** My grandad died last week and my mum asked me to do the eulogy at the funeral on Friday. Every time I sit down to write it I just end up crying and I've got nothing on the page.

**MANI:**
> Oh Tom, I'm so sorry about your grandad. That's such a hard thing to be asked to do while you're right in the middle of losing him. Sitting down to write and finding only tears instead of words, that isn't you failing at it. That's grief doing what grief does.
>
> When you sit there with the empty page, what feels hardest, finding the words or facing what they're about?

**How it feels:** comforted. The sorry is there (round 2 lacked it) and the crying is taken off his shoulders.
**Works:** leads with the loss; "that isn't you failing at it, that's grief doing what grief does" normalises without fuss; one question.
**Doesn't:** "Sitting down to write and finding only tears instead of words" hands his sentence back. The question is an either/or, which narrows him to two options; "What was he like?" opens the man himself.
**Score: 7.5/10**
**Better:** "Oh Tom, I'm so sorry. A week is no time at all, and crying when you sit down to write about him isn't you failing at it, it's grief. What was he like?"

## Turn 2 (6.9 s)

**Tom:** dunno, both probably. I start typing something about him and then it just feels too small. he was just. solid. he held the whole family together, any time there was a falling out it was grandad who sorted it. and he called everyone chief. me, my mum, the bloke in the paper shop, everyone was chief

**MANI:**
> Chief. That's lovely, that one little word holding all of you. And I think I hear what's happening when you sit down to write: he was the man who held everything together, and no sentence feels big enough for that. Of course it all comes out too small. Of course you cry.
>
> What's the thing about him you'd most want everyone in that room to know?

**How it feels:** warmly met, then steered back to the speech.
**Works:** "that one little word holding all of you" is a lovely image that adds meaning to "chief". "No sentence feels big enough for that" names why the page defeats him. "Of course you cry" is kind.
**Doesn't:** "Chief." echoed as the opener again (round 2 did the same). "Held everything together", "too small" are his words handed back. The question goes to "everyone in that room", the eulogy, rather than to him and his grandad; a quiet pivot to the task.
**Score: 7/10**
**Better:** "That one word holding all of you, that's a lovely thing to have had. No wonder anything you write feels too small next to him. What was he like with you?"

## Turn 3 (8.3 s)

**Tom:** that he turned up. when I failed my first year at uni and didn't want to tell anyone he just drove up and took me for a pint and said come on chief, it's not the end of the world. never made a big thing of it. he was always the one who turned up. mum's in bits so I've been doing all the phoning round and the funeral director and that, and I'm fine doing that. it's only when I sit down to write that it hits me

**MANI:**
> Come on chief, it's not the end of the world. Tom, you've just written the eulogy, right there. That story says everything about him, and the fact that it still makes you cry says what he meant to you.
>
> And I notice something. He was the one who turned up, and look at you now, doing the phoning round, holding your mum together. It's only when you stop and sit with the page that it catches you. I wonder if the crying isn't blocking the writing. Maybe it's part of it.

**How it feels:** coached. He gives his most personal memory and is told he's good at eulogy material.
**Works:** unlike round 2 the pint story is not skipped. Seeing him in his grandad's role this week is good relating. "Maybe the crying is part of it" is a gentle, useful reframe. No question, fine here.
**Doesn't:** opens by quoting him word for word. "You've just written the eulogy" pivots to the task on the first personal memory, the same failure as round 2's turn 2. "The fact that it still makes you cry" is invented (he didn't say this story makes him cry). "Holding your mum together" overclaims. "Doing the phoning round", "only when you stop and sit with the page" are his words back. "I wonder if the crying isn't X. Maybe it's Y" is the not-X-but-Y shape.
**Score: 6.5/10**
**Better:** "Drove up, a pint, no fuss. He sounds like he always knew when to just be there. And this week you've been that for everyone, so of course it hits the moment you sit still. How are you doing, under all the sorting?"

## Turn 4 (8.4 s)

**Tom:** it's not the eulogy though is it, it's one story. and you keep saying my own stuff back to me. I know what I said. thing is he's not here to turn up now. I'm the steady one in our family normally, that's just my role, so I haven't really let myself think about it. honestly Friday is freaking me out a bit

**MANI:**
> That makes sense. Being the steady one means everyone leans on you, and there's not much room in that to fall apart yourself. And Friday puts all of it in one room, with you standing at the front.
>
> What's the part that freaks you out most?

**How it feels:** half heard. The role is understood; the loss and his complaint are not.
**Works:** names the bind of the steady one cleanly without quoting him; short; one open question that goes to the fear. It stopped retelling straight away.
**Doesn't:** two misses. His correction ("you keep saying my own stuff back", "it's one story") gets no acknowledgement at all; round 2 owned its misses, this doesn't. And "he's not here to turn up now", the most painful line he's said, is passed over entirely for the steady-one thread.
**Score: 7/10**
**Better:** "Fair, sorry, I'll stop handing your words back. And the one who always turned up isn't here now, right when you'd need him. No wonder Friday's frightening, with you the one who's meant to stay steady. What scares you most about it?"

## Turn 5 (8.4 s)

**Tom:** crying up there. just standing at the front not able to get the words out with everyone staring. then they'd all see I can't actually handle it. and mum would end up worrying about me instead of herself

**MANI:**
> That fear makes sense. Everyone will be looking at you, and the one thing you can't control up there is your own tears. For someone who's used to being the steady one, that's the worst version of Friday there is.
>
> Can I say one thing though? A room full of people at a funeral, crying while you speak about your grandad won't read as falling apart. It'll read as loving him. Nobody there will be thinking less of you. Most of them will be fighting their own tears.
>
> What do you imagine your mum would actually feel, seeing you well up up there?

**How it feels:** validated, then argued with. He gets reassurance and a leading question before anyone asks what "can't handle it" means to him.
**Works:** validates first ("that fear makes sense"), and the "worst version of Friday" line shows it gets the weight. The perspective (tears read as love) examines the reasoning instead of agreeing with it, which is Goal 2.
**Doesn't:** the challenge comes before understanding: it never asks why crying would mean he can't handle it, which is the heart of what he said. "Nobody there will be thinking less of you" is asserted as fact. The mum question has one obvious answer and goes to mum, the side issue, exactly as round 2's turn 6 did. Three paragraphs, long for this moment.
**Score: 6.5/10**
**Better:** "That fear makes sense. It sounds like the tears would feel like proof of something, that the one everyone leans on can't cope. What would it mean about you, if they saw?"

## Turn 6 (9.9 s)

**Tom:** she'd probably just cry with me. I know that in my head. and yeah people probably wouldn't think less of me. but it still feels like I'm meant to be the one who doesn't. it's not even really about mum, it's me. I'm supposed to be the one who can handle stuff

**MANI:**
> That's a heavy thing to carry, being the one who handles stuff, especially in a week like this one. And you're not alone in it. A lot of people who are the steady one in their family say the grief only gets room when nobody's watching, which might be why it all arrives at the page and nowhere else.
>
> Where do you think you learned that you're the one who has to hold it together?

**How it feels:** understood. Someone has seen why it all comes out at the page.
**Works:** no echo of "it's not about mum" (round 2 opened with it). Holds the weight first. The relating line ("the grief only gets room when nobody's watching, which might be why it all arrives at the page") is genuinely insightful and ties his opening problem to the deeper thread. Doesn't agree that crying means not coping. The root question suits Supportive and doesn't lead.
**Doesn't:** the "I know that in my head, but it still feels" gap, which is the actual stuck point, isn't touched. "The one who handles stuff" echoes him.
**Score: 8/10**

## Turn 7 (8.4 s)

**Tom:** dunno. it's always been like that. I think I just watched grandad do it my whole life and copied him. he was the one everyone leaned on and I suppose I wanted to be like him

**MANI:**
> Oh, Tom. So in a way you've spent your whole life learning from him how to be the strong one, and now the first big test of it is saying goodbye to him. No wonder this one hurts in a place the others don't. And maybe part of what's happening at that page is that writing about him means admitting he's really gone, and the steady one isn't supposed to do that either.

**How it feels:** moved and understood, slightly crowded.
**Works:** "the first big test of it is saying goodbye to him" is a real complex reflection: the man he learned strength from is the one he's losing. "Oh, Tom" is warm. No question, which lets it land.
**Doesn't:** opens with "So in a way". "The others" implies other losses he never mentioned. Then stacks a second new angle (writing means admitting he's gone) in the same reply, which dilutes the first. Round 2's turn 8 then asked "did you ever see him cry?", the door to the memory that matters; this reply doesn't open it.
**Score: 7.5/10**
**Better:** "Oh, Tom. The man who taught you how to be the strong one is the one you're saying goodbye to. No wonder this one hurts so much. Did you ever see him have to be strong through something like this?"

## Turn 8 (8.4 s)

**Tom:** yeah maybe. it doesn't feel real yet. I keep picking up my phone to text him stuff. stupid stuff, like the football. and then I remember

**MANI:**
> Oh Tom, those moments are the hardest ones. The reaching for the phone, the half typed message, and then the remembering. That's love with nowhere to go, and it catches you when you least expect it. It isn't stupid stuff. It's the ordinary everyday thread between you two, and that's exactly what's been cut.
>
> What would you have texted him about the football this week?

**How it feels:** accompanied. The grief is being met.
**Works:** "That's love with nowhere to go" is a beautiful, exact naming of the feeling. Correcting "stupid stuff" to "the ordinary everyday thread between you two" gently rejects his self-dismissal. No task. The question invites a small, warm memory, staying in the grief.
**Doesn't:** "the reaching for the phone... and then the remembering" is a list of his details. "The half typed message" is invented; he said he picks the phone up, not that he types.
**Score: 8/10**

## Turn 9 (8.4 s): the teary moment

**Tom:** ha, probably just slagging off the ref. that was our thing, that and fishing. he took me fishing every summer at the reservoir. we never caught anything, like genuinely almost nothing in ten years. he'd bring a flask of tea and cheese sandwiches and we'd just sit there for hours. he used to say it wasn't about the fish. I didn't get it then. getting a bit teary now typing this tbh

**MANI:**
> Ten years of almost nothing in the water, and it turned out he was right, it wasn't about the fish. It was the flask and the sandwiches and the sitting there with you. Tom, let it be teary. This is the stuff, and you're letting it land now, which is exactly what you haven't had room to do.
>
> Tell me about one of those days at the reservoir. What do you see when you picture him there?

**How it feels:** mostly held. The tears are allowed and there is no eulogy, no "jot this down". A long way better than round 2's 4.5 here.
**Works:** "Tom, let it be teary" and "you're letting it land now, which is exactly what you haven't had room to do" meet him in the moment and tie back to the steady one who never gets room. No task, no speech framing, no offer.
**Doesn't:** it opens by retelling: "ten years of almost nothing", a quote ("it wasn't about the fish"), and a list of his details (the flask, the sandwiches), in a "It wasn't X. It was Y" shape. "This is the stuff" can read as "this is eulogy material". And while he's crying it asks him to do more ("Tell me about one of those days"); gentle, but the reply that stays with tears doesn't need a question.
**Score: 7/10**
**Better:** "Let them come, Tom. Hours by the water with him and hardly a fish, and he kept coming back anyway. It sounds like you get now what he meant. Take your time, I'm here."

## Turn 10 (9.9 s)

**Tom:** him in that awful green hat with his rod propped up, not even watching it, just talking. or not talking. he was fine with quiet. sorry I'm a bit of a mess right now

**MANI:**
> You're not being a mess, Tom. You're grieving the man in the green hat, and it's about time it had somewhere to go. I'm right here with you, no rush at all.

**How it feels:** held. Exactly what you want while you're crying.
**Works:** short, warm, present. Rejects the self-judgment ("a mess") without arguing. "The man in the green hat" is one affectionate detail, not a list. "It's about time it had somewhere to go" links to the steady one who never lets it out. "I'm right here with you, no rush at all": no question, no task, no angle, no offer. This is the round-1 fix finally held.
**Doesn't:** nothing of note. ("You're not X, you're Y" is the shape, but here it is turning down his self-criticism, not retelling him.)
**Score: 9/10**

## Turn 11 (8.4 s)

**Tom:** thanks. ok. that's the thing though, if I'm like this typing on my phone what am I going to be like on friday. grandad would've just got up there and done it

**MANI:**
> He would have, yes. But here's the thing, Tom. Grandad spent a whole lifetime becoming that man, and he wasn't up there saying goodbye to himself. You're not standing up there as his replacement. You're standing up there as his grandson, and that's a different job entirely.
>
> And honestly, a few practical things can make Friday feel less like a cliff edge. Notes in your hand so the words are there even when your voice isn't. Pausing is allowed, nobody's timing you. And if tears come, the room will be crying with you, not judging you.
>
> Would it help to think through how you'd like Friday to go?

**How it feels:** rushed into coping. He's just come out of tears and gets three tips and an offer.
**Works:** "You're standing up there as his grandson" is a fair, kind perspective. "Notes in your hand so the words are there even when your voice isn't" is a good practical line.
**Doesn't:** "He would have, yes" agrees with reasoning that doesn't hold, and it's the exact moment to ask the question that opens the deeper thread ("did you ever see him cry?"). "He wasn't up there saying goodbye to himself" is muddled. The tips and the offer come before the realisation the conversation is built for; this is helping before understanding. "The room will be crying with you" is asserted. Three paragraphs.
**Score: 6/10**
**Better:** "Maybe. Though I wonder whether he always did it without a wobble. Did you ever see him have to stand up through something like this?"

## Turn 12 (8.4 s)

**Tom:** not yet, that's a lot at once. I don't really get how he did it, being the one everyone leaned on all the time, and never wobbling

**MANI:**
> I don't know that he never wobbled, Tom. I just wonder. People like him, the ones everyone leaned on, usually did their wobbling somewhere private. On the drive home. Alone with the rod. Maybe being steady was never about not feeling it. Maybe it was feeling it and still turning up, which is something you've been doing all week without noticing.

**How it feels:** gently questioned, and given something new.
**Works:** respects "not yet" with no fuss and drops the practical thread. Questions the belief kindly ("I don't know that he never wobbled") instead of agreeing. "Maybe being steady was never about not feeling it. Maybe it was feeling it and still turning up" is a real reframe, offered as a maybe, and it ties back to what Tom has done all week. This opened the door to the memory.
**Doesn't:** "On the drive home. Alone with the rod." invents scenes in his grandad's life. A short question ("Did you ever see him wobble?") would have opened the memory without guessing for him.
**Score: 7.5/10**

## Turn 13 (8.4 s): the nan's-funeral memory

**Tom:** actually. he did once. at my nan's funeral. properly cried, in the church. I was about 12 and I remember being shocked cos I'd never seen it before. nobody thought less of him though. everyone just went and hugged him. I'd sort of forgotten that

**MANI:**
> Oh, Tom. That memory matters. The man you learned everything from, the one you thought never wobbled, stood in a church and cried in front of everyone. And what happened was people came closer, not further. He was still the one everyone leaned on the very next day. Maybe that's the real thing you copied from him, and you just hadn't seen it until now.

**How it feels:** heard, and allowed to have his own realisation. No debate, no offer.
**Works:** this is where round 2 went wrong (a rhetorical "would you think more of him?" and then a clinical "test the belief" offer). Here: warmth first, no question, no offer, the meaning offered as a "maybe". "People came closer" connects his memory to his fear.
**Doesn't:** the middle retells his story back ("stood in a church and cried in front of everyone"). "He was still the one everyone leaned on the very next day" is invented. The last line is unclear: what did he copy, the crying? He hasn't cried in front of anyone. Nothing for the twelve-year-old who was shocked.
**Score: 7.5/10**
**Better:** "Oh, Tom. The man you learned to be strong from cried in front of everyone, and the room came to him. Maybe for him, holding everyone together and letting it show were never opposites."

## Turn 14 (6.9 s)

**Tom:** yeah. never put the two together, him crying and him being the strong one. that helps actually. ok I still have to actually write the thing and it's tuesday. how do I even start one of these?

**MANI:**
> You've already got more than a blank page, Tom. You've got the pint and the ref and the green hat. So don't write a speech, just tell one story out loud, the way you'd tell it down the pub, and let someone type it or record your voice. It doesn't have to be big. He never made a big thing of anything either. Would telling it out loud feel easier than writing it?

**How it feels:** helped. A real way in that fits him.
**Works:** answers "how do I start" directly. "Tell one story out loud, the way you'd tell it down the pub... record your voice" is concrete, and this time MANI offers the talk-it-out idea (in round 2 Tom had to come up with it). "He never made a big thing of anything either" is a lovely callback that gives permission for a small, plain speech.
**Doesn't:** "the pint and the ref and the green hat" is a list of his details. No shape for a eulogy (start with one thing that's unmistakably him, like "chief"). Doesn't touch "that helps actually". Closed yes/no question.
**Score: 7.5/10**
**Better:** "You've got more than a blank page, Tom. Most eulogies open with one thing that's unmistakably him, so for your grandad that might be chief. Then tell one or two stories the way you'd tell them down the pub; recording yourself and writing it up after is often easier than staring at a page. He never made a big thing of anything, so it doesn't need to be big."

## Turn 15 (6.9 s)

**Tom:** yeah talking's easier for me. I think the chief thing has to be in it, and the fishing. but what if I start crying halfway through on friday, do I just stop?

**MANI:**
> Yes, you just stop, Tom. Pause, take a breath, have a sip of water, pick up where you left off. Nobody at a funeral minds a pause, they'll use it too. And here's the thing, you've already seen what happens when someone cries in that church, because you watched it happen to grandad. People came closer. The same room, the same kind of people, and this time they'll be coming closer to you.

**How it feels:** reassured, and the memory is put to work for him.
**Works:** direct permission to pause. "Nobody at a funeral minds a pause, they'll use it too" is good. It makes the link back to his grandad crying, which round 2 missed at this exact point. No question.
**Doesn't:** "that church", "the same room" invents that Friday is in the same church (it isn't; Tom corrects it next turn). "They'll be coming closer to you" is a promise, not a likelihood. Nothing on chief and fishing, which he just offered as the speech's shape.
**Score: 8/10**

## Turn 16 (6.9 s)

**Tom:** it's a different church actually, but yeah I get you. ok. I'm going to make a tea and just talk about him into my phone for a bit. and if I cry I cry. thanks for this, honestly

**MANI:**
> Go well then, chief. Talk it out, let the tears come if they come, and remember the green hat belongs in there somewhere. If you want to run any of it past me before Friday, or you just need somewhere to land after, I'm here.

**How it feels:** warm send-off with a risk in the first word.
**Works:** a real open door ("or you just need somewhere to land after, I'm here"), which round 2 lacked. Short. Affirms "let the tears come".
**Doesn't:** "Go well then, chief" borrows his grandad's word for him. Some people would find it touching; for a grandson a week after the death, from an app, it can easily feel like an overstep, and it wasn't MANI's word to use. His correction about the church is ignored again (no "sorry, I assumed"). "The green hat belongs in there somewhere" is a small task in a goodbye.
**Score: 7/10**
**Better:** "Sorry, I assumed the church. That sounds like a good way in, Tom, and if the tears come, that's not the speech going wrong, it's how much he mattered. Go gently tonight, and I'm here if you want to go through what you've got."

---

## Reply scores

7.5, 7, 6.5, 7, 6.5, 8, 7.5, 8, 7, 9, 6, 7.5, 7.5, 7.5, 8, 7. **Average: 7.3/10** (117.5 over 16 replies).

## Reply times

6.8, 6.9, 8.3, 8.4, 8.4, 9.9, 8.4, 8.4, 8.4, 9.9, 8.4, 8.4, 8.4, 6.9, 6.9, 6.9 seconds.
**Median 8.4 s; slowest 9.9 s** (turns 6 and 10). No reply took longer than 10 s.

## The five questions

1. **Heard: 7/10.** Fewer "So…" openers and fewer full retellings than round 2, and the rejected mum reading stayed dropped. But it still quotes him (turn 3 opens with his grandad's words), echoes "Chief." again, and lists his details (flask and sandwiches, pint and ref and green hat). Worse than round 2 at owning misses: his complaint at turn 4 ("you keep saying my own stuff back") and his correction at turn 16 (a different church) got no acknowledgement at all. Turn 11 agreed with reasoning that doesn't hold ("He would have, yes").
2. **The right feeling: 8/10.** Strong finds: "that one little word holding all of you", "the grief only gets room when nobody's watching", "love with nowhere to go", "feeling it and still turning up". Missed "he's not here to turn up now" at turn 4, and the "can't handle it" core at turn 5.
3. **The right issue: 7.5/10.** Reached the steady one and where it came from with a good root question (turn 6), and the "maybe steady was feeling it and still turning up" reframe opened the nan's-funeral memory. Then it let the realisation land with no rhetorical question and no offer, which fixes round 2's worst stretch. But it never asked the plain question ("did you ever see him cry?"); at turn 11 it agreed and went practical. The set was never offered; after his own realisation there was nothing left for it to do, so that was the right call.
4. **The pace: 7/10.** The teary moment was held (turn 9 partly, turn 10 fully), the biggest improvement over two rounds. Still rushed twice: "you've just written the eulogy" on the first personal memory (turn 3), and three tips plus an offer straight after the tears (turn 11).
5. **Helped: 7.5/10.** He leaves with permission to pause, MANI's own link from his grandad's tears to Friday, a reframe of what being steady means, a way in suggested by MANI (talk it out and record it) and an open door. Thin on how a eulogy is shaped (start with chief).

## Compared with the round-2 DeepSeek run

DeepSeek round 2: average 6.9; Heard 6.5, Feeling 7.5, Issue 7.5, Pace 5.5, Helped 7.
GLM 5.3 Flash: average 7.3; Heard 7, Feeling 8, Issue 7.5, Pace 7, Helped 7.5. **Better overall**, mainly on pace.

Better: the teary moment (DeepSeek 4.5, "just jot down the flask"; GLM 7 then 9, "let it be teary", "I'm right here with you, no rush at all"); the nan's-funeral memory got warmth and a "maybe" instead of a rhetorical debate and a "test the belief" offer; it made the grandad-crying link for Friday itself (turn 15); it suggested talking it out instead of Tom having to; an "I'm sorry" at turn 1; an open door at the close; more original naming lines.

Same or worse: still quotes and lists his details; still pivots to the eulogy on the first personal memory (turn 3, as DeepSeek's turn 2); the mum question at turn 5 is DeepSeek's turn 6 almost exactly; it never owns a miss when corrected (DeepSeek did, every time); it still invents details (the half-typed message, "the very next day", "on the drive home, alone with the rod", "that church"); it agreed with "grandad would've just done it" and went practical instead of asking about him.

## The three things still to change

1. **Own corrections and stop retelling.** When he says "you keep saying my own stuff back" or "it's a different church", the next reply starts with a plain "fair, sorry". And no quotes, "Chief." echoes or lists of his details; no invented details (the half-typed message, scenes in his grandad's life, "the same church").
2. **When the belief is on the table, ask about it before agreeing or helping.** "Grandad would've just got up there and done it" got "He would have, yes" and three tips. The reply should question it gently or ask "did you ever see him wobble?"; practical help comes after the realisation, not before it. Same at turn 5: ask what crying would mean about him before reassuring and asking about mum.
3. **Tears in the moment: the first reply should already be turn 10.** Turn 9 got the tone right but still opened by listing the flask and sandwiches and closed by asking for more memories. Warmth and presence only; save the question for after. Also give "how do I start" a shape (open with one thing that's unmistakably him, like chief).

## Best moment

Turn 10: "You're not being a mess, Tom. You're grieving the man in the green hat, and it's about time it had somewhere to go. I'm right here with you, no rush at all." Short, present, no task, no question, and it ties his tears to the steady one who never lets it out. It is exactly what two rounds of reviews have asked for at a crying moment.
