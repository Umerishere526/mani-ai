# The 30 October call: the three-part model, somatic, the ABCDE confirmations, style distinctness

- **From:** Lolly, manasa and muhammad (about 90 minutes), text taken from the transcript PDF. Text taken from the source the client sent; filed 2026-11-28.
- **Requirements drawn from it:** R155, R160, R161, R162 in [requirements.md](../requirements.md).
- **Attachments:** [MANI x Muhammad 10 30 Call Transcript.pdf](../attachments/2026-10-30-call-transcript.pdf)

## Text

> 0:24 - Unidentified Speaker
> Hey guys.
>
> 0:25 - Unidentified Speaker
> Hi, good morning. Sorry, Muhammad, so early.
>
> 0:29 - Muhammad Umer
> No worries. No worries. I'm on half a cup of coffee. So if I glitch, please apologize for I didn't
> hear what you said.
>
> 0:38 - Unidentified Speaker
> I'm sorry.
>
> 0:39 - Muhammad Umer
> No worries. I'm just saying I'm still half a cup of coffee down. So if I glitch or my mind glitches,
> apologies in advance.
>
> 0:46 - Unidentified Speaker
> Okay.
>
> 0:48 - lolly
> So tell us since we last spoke, what's been going on?
>
> 0:53 - Muhammad Umer
> So primarily three major implementation changes. So from whatever Vanessa sent over
> yesterday in terms of what we want the scale to look like, So we've tried to kind of prepare some
> notes for that as well. So primarily the biggest problem I saw was the LM started to override a
> few points on my end. Now I've added guardrails there so that that never happens again. And
> what's happening primarily is two things.
>
>  Whatever the chat is like, right? So, whatever context has been developing, that obviously goes
> to the LLM so that LM can respond to it. But with that, also the stack of emotions that we talked
> about in our previous calls, that is also going to the LLM so that both of those could be
> combined a response comes back. So, from what in that regard, from what I have tested on my
> end, I have seen the inside moments much.
>
>  More structured than it was before. But then again, once we go through one chat as a live test,
> I feel like that will, you know, either say yes to that, believe or no. Secondly, the point that you
> talked about in the last call: notes never being shown to the user, that is already implemented.
> So the insights, I'm calling that as notes as well. So that is not at all something that the user
> sees, but that is definitely something that stays with money in the back end for every possible
> response.
>  So think of it like this, right? So the user told Manny situation A, and the user told Mani situation
> C, for example. And with a clear connection that Manny can, you know, primarily interpret. So
> close to what you did with manasa on our last role click call. Once that happens, then Manny
> comes out and tells the user that this is your insightful moment/slash or aha moment. And then
> connects A and C and makes B out of that towards the user.
>
>  So that's point number two that I tried to implement. Point number three being the opening of
> the funnel part that we discussed.
>
> 2:54 - manasa reddy
> Did he cut out for you too? Yeah, it's cut for me.
>
> 3:00 - Unidentified Speaker
> He's gone.
>
> 3:04 - manasa reddy
> If he doesn't. Just auto join back in a second, I'm about to message him.
>
> 3:17 - Unidentified Speaker
> Hello.
>
> 3:18 - manasa reddy
> Hey, Muhammad, you cut out and your camera is frozen, so we're stuck on the edge of you. Oh,
> I think you're back now, but we did not hear the rest of what you said.
>
> 3:30 - Muhammad Umer
> No worries. What was the last point that you heard?
>
> 3:32 - Muhammad Umer
> I think A plus B equals C. You said Monty brings insight. She takes what she learned from A,
> she learned from B, and she gives us C. That was it. And then you froze.
>
> 3:45 - Muhammad Umer
> Got it. So there's just actually one more point left in that regards in terms of implementation,
> which is the opening the final thing. So that's, then again, the part of our new constants, which I
> also mentioned in our email. So, for that thing, the first situation that's happening is: number
> one, whatever external dependencies the user has talked about, money goes in and explores all
> of those in order of most relevant to least relevant.
>
>  So, think of it like a hierarchical graph, and what the most relevant external dependency is, gets
> targeted first, it gets explored first, moves further down. And if the user has already said no to it,
> we move to the next one. But, in all of that, before we get into the testing, I just have one small
> question as more of a direction in terms of how you would work if we were talking in terms of like
> a real page client in front of you.
>  So, for example, you're in a conversation and you're during the chat part, now before the
> framework has been triggered or before all the fields have been filled out for the framework to
> be triggered, the responses from the user or slash the client in front of you. You, they get in a
> way that they can find if they're in attractive mode of communication, they find the
> solution-oriented thing and they know what to do, right?
>
>  Or in supportive or reflective, they already feel better before the frameworks kicked in. What do
> I do at that point in time? I mean, following cadence, obviously. So, what I thought was we still
> go through the framework. But we go through it like, for example, yes, yes, things like that. And
> where there's a challenge, we obviously address that challenge and we go through that with the
> normal cadence that we had before.
>
>  But just as something I want you guys to, you know, kind of help me out with, is how do you see
> that happening? Just to repeat, the user already feels better before the framework was
> triggered. What do we do following that point?
>
> 5:47 - lolly
> So it's interesting that you're bringing that up. And so let's not assume that Monty has done a
> complete job just because you feel better. The framework, the framework yes, yes, yes. The
> thing is, the framework is about almost. Almost like, did I get it right? Is this what we want? Or is
> it something else? It's still going deeper. It's still thinking, if we got it right, great. Let's take it and
> turn it into something.
>
>  If we got it wrong, let's talk about it a little bit more upfront and then still have a new action.
> Feeling better is not the completion. It is, it's also another math equation. It is feeling calmer
> about your situation, knowing how to think about the situation in a new way, and also feeling
> inside your body a new way. Equal, wow, this was a great experience. So think of it that way
> instead of Monty's chat is the end-all and be all.
>
>  Think of it as fluid. Going through something, and only after somatic mind, body, right? It's all
> the aspects of who we are calms down. Does that is that is that? But to ask you a question that
> is important. And you've done great work, by the way, in a very short period of time. I'm very,
> very excited to test the chat. But I have a question for you. You. Is there a distinct difference
> between directive, reflective, and supportive now?
>
> Because it wasn't there. Yes, there is.
>
> 7:40 - Muhammad Umer
> Yes.
>
> 7:41 - Unidentified Speaker
> Okay.
> 7:43 - lolly
> So I'd love to see your magic. I'm not looking for a complete framework so everything works. I
> do want to see these wonderful updates of what you talked about. I want to see the interplay,
> and I really appreciate the hard work. I do want to be able to play with it. I don't have a computer
> where I am. I can't use a computer. And so, remember, Muhammad, I was like, to be wanted.
> I'm wanted. Okay, now, right?
>
>  A little too much, but I'm going to allocate towards money, you know, my Saturday. I've already
> told him I'm not going to be available. So, I do want whatever we talk about today. If you can
> spend the rest of the day tweaking what we uncover. So that I could play quite a lot with it over
> the weekend and give you feedback. Okay. Perfect.
>
> 8:37 - Muhammad Umer
> Sorry, if you can please. So the second math equation is that so feeling calmer plus a new body
> feeling and a new way to think about the feeling, right? That was the decision.
>
> 8:50 - lolly
> It's the opposite. The chat is to calm you down. Down. I have a place to go and I have a place to
> be heard. That's chat. The framework, depending on what framework, the framework gets you a
> new thought or a new way of thinking. It's the T part. You know, the MI, you know, the Jung part
> where you do the Myers-Briggs, each, how do you think about it? Somatic is how you feel
> body-wise, right? So, we're trying to get the internal, the external, like, right?
>
>  Calm down the body. How do you think about it? And then, how do you feel about it? Most
> directive people will not like the somatic part because they're thinkers. But I think reflective and
> supportive will like it better because it really anchors them. I would have less patience for the
> last part, but it's nice to know because if I'm upset, if I came upset and let's say my head was
> spinning, if I do the somatic and I say head and you could help me with my head.
>
>  I know a complete experience. So let's see how it works. But please remember: it's calm
> thinking and feeling, settling down, all right? It's settling down, being heard and being seen,
> thinking and feeling. Does that make sense? Could you repeat it to me how you what you heard
> me say, please? It would be very important to me. Me.
>
> 10:29 - Unidentified Speaker
> Perfect.
>
> 10:30 - Muhammad Umer
> So what I hear is primarily three different parts of the equation, which is our chat part is primarily
> responsible for getting the user to feeling more calmer, which is primarily also the hard part of
> our chat. The framework part is the part of the chat where we give the user a new way to think
> about what they were initially talking about. And our somatic or our body check-in is where we
> kind of go ahead and we see if they find the new body feeling within you know their own system.
> 11:00 - lolly
> Beautiful, perfect. That's it. Yeah, and then they go to the library, then they could do a
> meditation, they could do a visualization, or they just feel complete, you know. So that's good.
> Okay, fantastic.
>
> 11:14 - Unidentified Speaker
> Victor, oh, let me just go that out.
>
> 11:25 - lolly
> Do you want us to experience a new one or do you want to show us something that you've
> done?
>
> 11:30 - Muhammad Umer
> I think we can go with a new chat, be very honest, I feel like, because I'm out of topics to test.
>
> 11:38 - lolly
> So you and Manasa said do this so I can watch it and take notes. Perfect.
>
> 11:44 - Muhammad Umer
> Just let me know when you guys can see the screen on your.
>
> 11:52 - lolly
> You can see the screen, but the question is: could it go a little bit bigger, just a little bit? Are you
> using, when you're testing this, are you using the shared one or are you using your own?
>
> 12:06 - Muhammad Umer
> No, I'm using Muhammad right now, so my own. I can use a shared one if.
>
> 12:10 - lolly
> Could you use the shared one? Because I'd like to study it this weekend.
>
> 12:15 - Muhammad Umer
> Sure, thank you.
>
> 12:40 - Unidentified Speaker
> Muhammad?
>
> 12:41 - manasa reddy
> I think he froze again.
>
> 12:44 - Unidentified Speaker
> So tell him.
> 12:50 - manasa reddy
> Oh, there we go.
>
> 12:53 - Muhammad Umer
> All right. Why am I getting that again?
>
> 12:58 - Unidentified Speaker
> Can we do supportive? Is that fine?
>
> 13:01 - Unidentified Speaker
> Sure.
>
> 13:02 - Unidentified Speaker
> Okay.
>
> 13:04 - manasa reddy
> I'm just gonna put these in the Zoom chat so you can copy and paste.
>
> 13:15 - lolly
> You could be on at the same time, Muhammad. Could she be on the same time and type?
>
> 13:20 - manasa reddy
> Yeah, could I? Oh, no.
>
> 13:21 - lolly
> Okay.
>
> 13:22 - Unidentified Speaker
> Not right now. Okay. Okay. I'll tell you, I mean, anyway.
>
> 13:48 - lolly
> That was a good one. Ein Sweidre fief in Zexeben Ach nansein. That was pretty long.
>
> 13:59 - Unidentified Speaker
> Yeah.
>
> 14:03 - Muhammad Umer
> How many minutes did she say? How many seconds did she say?
>
> 14:07 - Muhammad Umer
> The seconds part is not yet configured on the ledger, but I think it took nine. I think it took nine.
> Yeah, okay.
> 14:35 - Unidentified Speaker
> Yeah, let's see.
>
> 14:37 - Muhammad Umer
> What do you want to say to it?
>
> 14:40 - Unidentified Speaker
> Just to team.
>
> 15:13 - manasa reddy
> There's an M dash.
>
> 15:14 - manasa reddy
> Yeah.
>
> 15:16 - lolly
> Yeah, just noted that.
>
> 15:27 - lolly
> Lands, the word lands.
>
> 15:31 - Unidentified Speaker
> Where the worry lands, yeah.
>
> 15:34 - manasa reddy
> She's poetic. Vague language.
>
> 15:40 - manasa reddy
> I guess I would say oh, copied Monnie's response. That's my response. Find their scenarios and
> checking those words. Definitely not so worry. Um okay. Let's see what I see.
>
> 16:57 - lolly
> Hello she has her insight wrong.
>
> 17:22 - manasa reddy
> I sent you the response in chat, Muhammad. Yeah.
>
> 17:41 - lolly
> Let's look at insights afterwards. Let's just finish this chat. If she calls me again, that's calling me
> from the hospital, so I might have to step away for a second.
>
> 18:03 - Muhammad Umer
> Doesn't sound irrational to me. Do we want to stop here and insights, or should I respond?
> 18:26 - lolly
> It's up to you. Here's a question: Do you feel enjoyable? Do you feel you want to continue?
> What are you feeling as a user?
>
> 18:37 - manasa reddy
> So if I go back to the beginning, I think Monty's. First response to like after what I said was like
> okay for an opening response. The second response it got a little bit worser and then could you
> elaborate why it got worser? Yeah, I thought that like she recognized my anxiety. And then
> shifted between the concerns I brought up and asked a relevant next question about how I
> respond. But it did feel like she's still mainly summarizing information I already gave her.
>
>  Like the acknowledgement of that sounds exhausting. I don't know if it's repetitive because we
> already used a similar acknowledgement in the first response, if it's just a language thing, but I
> guess I would want to see Monty starting to explore the pattern beneath my anxiety rather than
> like continuing to restate my experience. And then the third response, I think it was after. I think
> it's when she said going through the scenarios and checking gives you a little relief.
>
> That one there. I thought that improved because I felt like she identified in a way like what's
> going on with my worry and she offered an insight. I know you just mentioned the insight is
> wrong, but I just thought it was better than the last response.
>
> 20:35 - lolly
> But I wasn't talking about this one.
>
> 20:40 - manasa reddy
> Oh.
>
> 20:41 - lolly
> I was talking about on top where she was going. I think she went sideways from the top. Like, let
> me ask you an open-ended question. Let's say you're having anxiety. And the whole issue was:
> could we go to the first thing that you wrote, please? How can I support you? I'm feeling anxious
> lately, but I can't figure out exactly why. Nothing particular is bad happening in my life right now,
> but I am constantly feeling like something is about to go wrong.
>
> Even when I'm trying to relax, my mind finds things to worry about. What would calm you down
> here? Don't look at your chat. What do you need from someone to tell you?
>
> 21:28 - manasa reddy
> I'm sorry you're feeling that way.
>
> 21:30 - lolly
> To start off with, yes. So here she goes. It sounds like it's draining, even when things seem okay.
> Did that feel like seen and heard?
> 21:41 - manasa reddy
> Not fully.
>
> 21:43 - lolly
> Yeah, because if a person uses anxiety, anxiousness, You remember you talked about feelings
> with explanation marks? Anxiety is one of those. Anxiety happens because worry, loss of
> control, perfectionism, please people pleasing. There's a whole bunch of gamuts that come with
> why someone is anxious. Anything I'm saying now, do you think someone who wrote that first
> part would relate, manasa, what I just said?
>
>
>
>
> 22:19 - manasa reddy
> Yeah, I think I think, yeah.
>
> 22:25 - lolly
> Okay, so instead of that sounds like it's draining even when things seem okay, your mind won't
> settle as though you're staying alert might keep you from being caught off guard. I would have
> been a little bit more human and say, I understand you feel anxious lately. And I can imagine
> having to constantly. Feel like something is going to go wrong can really feel, I don't know,
> exhausting, draining, something.
>
>  It's staying with that anxiousness that we're missing. And then I would say, even after, and then,
> how did she? What was the question that you liked? When the worry starts looking for
> something to latch on to, what does it tend to focus on first? Who cares? I wanted to yell at the
> screen. Who the fuck cares? It's not about what it latches on to, but it's more about how do we
> calm down the anxiety.
>
> I think she went into fixer mode very quickly and looking how to fix her instead of staying with
> her, of calming her down. So here I would stay more with Monty, acknowledge it. And say, What
> would be a good follow-up? It would be: You're feeling anxious, you want to do all this stuff.
> You're worried something will go wrong. My mind keeps finding things to worry about. I would
> ask something about the worry and the anxiety.
>
> I would say something like, When you find yourself in this position, What makes it worse? Or
> what makes it, you know, something just to stay with that feeling. Would that have felt like you're
> being seen or being heard?
>
> 24:24 - manasa reddy
> Yeah, I think maybe. I think some of the Monty questions, it did feel like maybe after the first
> one, we're like questioning the anxiety instead of like, working through it or supported through it,
> but it's not that I didn't feel like Monty didn't fully understand my anxiety, but I don't feel like she
> was able to help or support me move through it in the turns we had.
> 24:58 - lolly
> Let's go to the insight that Monty has right after the first. Sentence. Do you mind? That's where I
> felt. Okay, insight. Fear, feeling responsible for catching. Wait, the first one? Where would be the
> first? Let's go on top. Let's just start from the top, please. Okay, so yeah. So now she says:
> window, fear responsible for catching anything that could go wrong. Feeling responsible for
> catching anything that could go wrong.
>
>  See, that's where insight given, maybe check. She went very quick. This is why I said insight is
> wrong. She went very quickly to checking instead of anxiety and calming her down for the
> feeling. You know, you're feeling anxious? Let me acknowledge that you're anxious. Let me not
> go into. A checking. I need something more, not repetitiveness, but some form of language that
> talks to the angst here.
>
> 26:07 - Muhammad Umer
> Just as it just says, double check on my end. So the maybe E check is an attempt to feel certain
> that nothing is wrong, but because, so this is more of what I think, if I'm not wrong. Of what uh
> Marass's message said somewhere, right?
>
> 26:25 - lolly
> But it should go later on. It's not the wrong, it's not the wrong insight, it's it's too fast. I that's what
> I remember. I said I called out. I knew this chat was gonna go a certain way because the first
> insight I read it because you moved the thing. I didn't think it acknowledged in order to jump into
> the yapping. That's what I'm saying. I think it needs to slow down a little bit. Does that make
> sense?
>
> Like, how else can we say that? Do you feel also the same thing, or you're thinking where it
> went right away is fine? I'm just wondering how you think about it. You, yeah. What do you
> usually do, supportive or reflective?
>
> 27:18 - Muhammad Umer
> I've been testing reflective as well as supportive for the last few days, but normally I'm going
> supportive.
>
> 27:24 - lolly
> Okay, do me a favor. Let's bring this into directive and let's see if she switches it up and stays,
> just announces you're anxious, you're checking, get your act together, and let's see what she
> says. Directive. Okay, let's just see. But I just think she went too fast. Okay, just plug in all those
> things. You have all of it.
>
> 27:46 - Unidentified Speaker
> Yep.
>
> 27:54 - Muhammad Umer
> Would a directive person tell too much?
> 27:57 - lolly
> A directive person can say what she wrote. It's fine. Let's do what she wrote. I just hope it
> doesn't. Okay. A directive person might say that What does that even mean? When it starts
> searching for trouble, what does it usually settle on first? What does that mean? I know what it
> means, but like, how would you say that more directly? When you start to worry, where does
> your mind go first?
>
> 28:50 - Unidentified Speaker
> The language isn't natural anymore.
>
> 28:55 - lolly
> But it's doing the same insight as supportive. But here's the thing. But she's shorter, she's more
> direct. What does she say the insight is? Does anybody know what she said as a response? Is it
> the same language?
>
> 29:14 - manasa reddy
> Oh, I can pull it up. Hold on.
>
> 29:17 - lolly
> Muhammad, you stay indirect.
>
> 29:23 - manasa reddy
> The last response was: that sounds draining. Even when things seem okay, your mind won't let
> you settle. As though staying alert might keep you from being caught off guard. When the worry
> starts looking for something to latch on to what does it tend to focus on first? So the question is
> kind of the same.
>
> 29:40 - lolly
> The question is the same. And remember, I said she rushed it. Okay, so the question is the
> same. Do me a favor, just for shits and giggles, could we go to a reflective?
>
> 29:59 - Muhammad Umer
> Till now, in this one, there's no insight field that was filled out. So in directive right now, it did
> have insight to move forward.
>
> 30:09 - lolly
> It said no. It said no. It didn't have, I saw it said no.
>
> 30:13 - Unidentified Speaker
> Yeah.
>
> 30:14 - lolly
> Which is interesting for you and I, because in what did what did we do? Supportive or reflect,
> what was the first one we did?
>
> 30:25 - Unidentified Speaker
> Supportive. Supportive.
>
> 30:29 - lolly
> It acted like it did have an insight, right? It said yes, an insight. Directive, it didn't.
>
> 30:39 - Muhammad Umer
> For supportive, the first problem that once we sent that in, once money gave out the response,
> after that, it got filled out. I mean, I haven't had time stamps on it, but I think that's definitely
> going to help us in testing for future phases. But that got filled out once we had our second
> response.
>
> 30:57 - lolly
> Let's stay in this longer. Let's stay in this longer. For me, directive doesn't work. So let's stay in
> this longer and fill it out more. And let's see when it has insight.
>
> 31:07 - Unidentified Speaker
> Perfect.
>
> 31:14 - Muhammad Umer
> I selected the right prompt, right? Yeah.
>
> 31:16 - lolly
> One, two, and three. Four, five, six, seven, eight, nine, ten, eleven, twelve, thirteen. Okay, I've
> been practicing how to talk like a frog for two days. Okay, so Manasa, so what's another M
> dash?
>
> 31:39 - manasa reddy
> Elon, thanks.
>
> 31:40 - lolly
> Sounds like your mind stays on Lord. Next thing to do. So that's. That can make relaxing feel
> less like a break. This is nicer language. This is really nice language for a moment to search for
> worries. This is the beginning is really nice.
>
> 31:55 - manasa reddy
> Even the question is said a lot better, like where does feeling start?
>
> 32:01 - lolly
> Where does your mind go? Didn't I say that as a question? Where does your mind usually go? I
> think reflective is really nice.
> 32:09 - Muhammad Umer
> It's very natural. Like, if I was talking, like, and you were talking, Wally, I could see you saying
> something like this, maybe to me.
>
> 32:19 - lolly
> Yeah. Immediately, I was like, mic drop. This is good. This is good.
>
> 32:27 - Unidentified Speaker
> Okay, let's keep going.
>
> 32:28 - lolly
> What is she? This is reflective.
>
> 32:30 - manasa reddy
> Wow.
>
> 32:31 - lolly
> Okay, let's keep going. Do you have all the you have everything to put in?
>
> 32:35 - manasa reddy
> I can resend and detail too.
>
> 32:40 - Muhammad Umer
> So the next prompt I have is usually it's work responsibilities or things I haven't finished. Do we
> send in the same thing?
>
> 32:46 - lolly
> Yeah, because look what it says: something out. Yeah. But we have to get rid of M dash.
> M-dash. Who's using M dash? This can't be chat. Chat got rid of M dash.
>
> 32:59 - manasa reddy
> No, I actually noticed I have like a hard role in my chat. No M dashes ever. And yesterday, I got
> like two M dashes back in something I asked for from chat. So it could be that they're making a
> return.
>
> 33:15 - lolly
> It's such a shame because, as a writer, the M dash was like my secret sauce in all my books.
> And now I can't use it. I love the M dash. Okay, usually work. Could you bring it up a little bit so I
> could see what it says? Work and unfinished responsibilities gives anxiety something concrete
> to latch on to. Okay, it's too small. Could somebody read it out loud? What does she say?
>
> 33:45 - manasa reddy
> Yeah, but sometimes it shifts to someone you care about even when there's cut off. Muhammad,
> can you scroll?
>
> 33:55 - Muhammad Umer
> There's no reason to think about anything is wrong. I wonder if the worry isn't always being
> triggered by a particular problem so much as your mind staying on alert and finding a target for
> it. When it turns to someone you care about, how do you find yourself checking or mentally
> going through possibilities to feel sure they're okay or does the fearship more there? Mostly
> there, sorry.
>
> 34:22 - lolly
> Now we're in trouble. Because I know what she's doing here. It's what we discussed. Let's go
> out of what the user says and find out if it's a person, place, or thing, maybe, right? But Manasa
> was very particular about what it was, and it didn't stay there. It's now talking about a person.
> And I can imagine Manasa saying, what the fuck?
>
> 34:48 - manasa reddy
> Well, so I did just say, like, I'll suddenly start worrying about something bad happening to
> someone I care about, even when there's no reason to think anything's wrong.
>
> 34:57 - lolly
> So that's why you think it switched to the person now?
>
> 35:01 - manasa reddy
> That's why she asked, when it turns to someone you care about, do you find yourself checking
> or mentally going through blah, blah, blah. But I think that's a rabbit's hole.
>
> 35:09 - lolly
> Okay, so let's continue and see where she goes. She was so good. I give up. I don't know.
> Maybe because I'm tired and haven't slept. I'm feeling defeated. You work so hard. Doesn't she
> understand what we want?
>
> 35:32 - Muhammad Umer
> She does sometimes. We saw that. Yeah, she had a really good, she's really good.
>
> 35:37 - lolly
> And then. Okay, so let's see what she was. So you put in Monty, Manasa's thing.
>
> 35:47 - Muhammad Umer
> Oops, I sent in the wrong palm. Sorry. I had to send in. I usually start going through and I send
> the worries aren't all. Were you trying to tell me what you do when the word of Maraski?
>
> 36:04 - lolly
> Marisa, do you mind copying out that ta the chat so you could so send it to Muhammad? He's
> multitasking and doing fifty things.
>
> 36:22 - Unidentified Speaker
> I record corrected.
>
> 36:25 - Muhammad Umer
> I just sent it to you in the chat, Muhammad.
>
> 36:28 - lolly
> But isn't it there already? Usually it's work. Is that the same one?
>
> 36:31 - manasa reddy
> No. My answer is: I usually start going through every possible scenario.
>
> 36:36 - manasa reddy
> Okay.
>
> 36:40 - Muhammad Umer
> Yeah. So that is what I wrote. Yeah. You guys see that?
>
> 36:47 - manasa reddy
> No. No. Your screen is stuck. The last thing you sent was work and unfinished responsibilities
> give the anxiety something concrete to latch on to.
>
> 36:57 - lolly
> You didn't put in what Monaster said.
>
> 37:01 - lolly
> Let me reshare my screen then. Just a second. I think it's.
>
> 37:14 - Unidentified Speaker
> All right.
>
> 37:14 - Muhammad Umer
> Now you guys can view it.
>
> 37:16 - Unidentified Speaker
> No.
>
> 37:17 - Unidentified Speaker
> I can't see your screen at all.
>
> 37:20 - lolly
> You have to steal from memo but it's black Nothing still.
>
> 38:01 - Unidentified Speaker
> Ah, still nothing.
>
> 38:15 - Muhammad Umer
> So I can put steel song. Do you guys see my video right now?
>
> 38:34 - Unidentified Speaker
> I see you.
>
> 38:37 - Muhammad Umer
> Why is the screen chat? Okay, that's the fun part. Anything now?
>
> 38:47 - Unidentified Speaker
> No.
>
> 38:47 - Unidentified Speaker
> Black.
>
> 39:07 - Unidentified Speaker
> I think now you're frozen too, Muhammad.
>
> 39:30 - lolly
> You know what drug they give to a three-year-old, Oxy. And then they give to a three-year-old a
> pill. So when he gets off oxy get to addicted not to to Oxy, told his mother not to give it to him. At
> three?
>
> 39:44 - manasa reddy
> At three years old, they gave him Oxy yesterday.
>
> 39:47 - lolly
> I said, I yelled at the nurse to get the fuck out of the room.
>
> 39:52 - manasa reddy
> Don't they say like you don't take it when you're pregnant so that you don't create like, what is it,
> fetal withdrawal symptom?
>
> 40:01 - lolly
> But she shot him up, she shot him up with morphine instead.
>
> 40:05 - manasa reddy
> like that's any better. Like that's ridiculous.
> 40:10 - lolly
> But Oxy, that's, I was like, shocked.
>
> 40:13 - manasa reddy
> Wow.
>
> 40:14 - manasa reddy
> Muhammad, we can see your screen now. That's insane. I think I would be so infuriated if I
> heard that in the hospital.
>
> 40:22 - lolly
> You should have heard me screaming.
>
> 40:25 - manasa reddy
> Rightfully so. That's such a shocking thing. I would have been so stunned, I think, speechless
> for like at least five minutes.
>
> 40:32 - lolly
> I said, What are you giving him? She goes, Oxy. She goes, Oxy. I go, Are you insane? She
> goes, Then I'm going to shoot him up with morphine. Which one?
>
> 40:46 - lolly
> Making the choice between this.
>
> 40:49 - lolly
> I took the morphine. It was in severe pain. I took the morphine because you can only give
> morphine and then you can't give it anymore, right?
>
> 40:57 - manasa reddy
> So you can't like continue taking it.
>
> 41:00 - lolly
> Anyway, just thought you'd find that interesting. Oxy at three years old.
>
> 41:05 - manasa reddy
> That's so scary.
>
> 41:05 - lolly
> This is our healthcare system. A very reputable hospital. Is Muhammad okay? Is Muhammad
> coming back?
>
> 41:15 - manasa reddy
> We still can't see your screen. No, he's still here, but can't see your video or hear you.
> 41:22 - Muhammad Umer
> All right. Can you guys hear me now? Yes. Yes.
>
> 41:26 - Unidentified Speaker
> All right.
>
> 41:27 - Muhammad Umer
> And you guys still cannot see the screen share?
>
> 41:30 - lolly
> No. I thought you would find that outrageous, like I did.
>
> 41:40 - manasa reddy
> I think it's crazy that they offer Percocet still for like people getting their wisdom kids, getting
> their wisdom teeth out, like age 13 to 18. But three, that's a new low. I've never heard of that.
>
> 41:55 - lolly
> An opioid for a three-year-old. And she comes in, give this to him in a couple of days if he gets
> addicted to it. I'm like, are you insane?
>
> 42:08 - manasa reddy
> If he, you mean when? It's three.
>
> 42:13 - manasa reddy
> We're setting him up for failure in life to become a talk about addiction.
>
> 42:19 - manasa reddy
> The fact that there's a pill to reverse the addiction, so you guys know it's addictive.
>
> 42:25 - lolly
> Yes, to be brought into the room at the same time. Infuriating.
>
> 42:37 - Muhammad Umer
> All right, guys, apologies. I have tried to steal the Wi-Fi as well, but I don't know why it's not
> allowing me to. Looks like Emma has gotten more smarter at keeping the Wi-Fi to herself. But I'll
> try one last time.
>
> 42:56 - Unidentified Speaker
> You don't have that box that you can have in the second bit.
>
> 42:59 - manasa reddy
> Oh, you see it? There, it's there. Yes.
>
> 43:08 - Muhammad Umer
> Oh, could be it. I mean, till the time she notices. All right, so I that was what telling you guys. I
> sent in the wrong prompt, apologies.
>
> 43:20 - manasa reddy
> We see.
>
> 43:23 - Muhammad Umer
> So I will just try to course correct it so that we can see.
>
> 43:35 - lolly
> We could also start a new reflective. We only had two things she said to us, but whatever you
> want to do.
>
> 43:44 - Muhammad Umer
> It will just be another use case test that what does happen when I forgot what I said in the last
> prompt comes up to money. I haven't tested this part yet. So let's see if it helps. All right.
>
> 44:18 - Unidentified Speaker
> Did you send the response, Muhammad?
>
> 44:22 - Muhammad Umer
> Yeah.
>
> 44:23 - manasa reddy
> Okay, so I think there's a problem with the screen share still. It's stuck with the message and
> you highlighted it in the bubble, but it never showed us that you sent or money loading or
> anything.
>
> 44:38 - Muhammad Umer
> Just a second.
>
> 44:46 - lolly
> Should we send you a Christmas present where it's a little box? You know how if you have to,
> you know, my son has it all of his house. He lives on a couple of floors and he has these little
> boxes everywhere. Not that they work well all the time.
>
> 45:05 - Muhammad Umer
> Now, do you guys see it? Yes. No.
>
> 45:07 - Unidentified Speaker
> Well, no, I see your screen. It's sharing us, though.
>
> 45:12 - manasa reddy
> And now it's sharing money. No.
> 45:14 - manasa reddy
> No, it's frozen. When you get on screen share, it's freezing.
>
> 45:18 - lolly
> Now, yay.
>
> 45:20 - lolly
> Okay. But it's not really time. Okay. So she answered: you can go through possibilities or check,
> and it eases things for a few minutes. What? Then you mind focus on another one. Maybe that
> short-lived relief and starting to make you feel as though you can't trust yourself.
>
> 45:46 - Muhammad Umer
> So it helps me for a few minutes. A part where it says another. I mean, this part.
>
> 45:54 - lolly
> I think she did a great. Here it goes. Is the hardest part the anxiety itself, or is it that you get
> pulled back? I like that. I like that juxtaposition, but I didn't understand one word of what she
> said beforehand. So the accomplishment.
>
> 46:10 - Muhammad Umer
> So, all right. In terms of you go through the possibilities or check and it eases things for a few
> minutes, so it's primarily just more of a mirroring and acknowledgement mixed at this point of
> time till the question comes in. But I understand your point that it's a little too dazzled up, almost
> dazzled up, too jumbled up. Sorry, wrong word, jumbled up.
>
> 46:36 - Unidentified Speaker
> Jibber jabber.
>
> 46:38 - lolly
> It's not yapping, it's jibber-jabber. But I like when the worry returns, is the hardest part the
> anxiety itself or feeling. I like that it gives the user something to ruminate. I really like that. I
> actually like that. So I think A plus on the question. Do you feel it's a good question for you,
> manasa?
>
> 47:02 - manasa reddy
> Yeah, I do like the question at the end.
>
> 47:06 - lolly
> Does she have that same question in the other chats?
>
> 47:10 - manasa reddy
> No, the last question in support of was what feels hardest about not checking when the worry
> shows up?
> 47:17 - manasa reddy
> What the hell does that mean?
>
> 47:19 - manasa reddy
> Okay, I sent you the next answer to send back, Muhammad.
>
> 47:24 - lolly
> I think I'm scared, but that one. Yes. Bye. And just let me know if the screen gets stuck again.
>
> 47:41 - Muhammad Umer
> It is. It is stuck.
>
> 47:46 - Muhammad Umer
> She knows how to steal it back now. That's a problem for me.
>
> 47:54 - Unidentified Speaker
> But it's early. Is she working now?
>
> 47:58 - lolly
> Yep. For the last 15 minutes, she started working.
>
> 48:02 - lolly
> Oh, so the last few, yeah, but somebody lost it.
>
> 48:06 - Muhammad Umer
> You want to try. All right, so it said you want to trust that things are okay, but there's a frightening
> weight in that thought that if you don't check and some things go wrong, it will be your fault.
>
> 48:21 - Unidentified Speaker
> Can you paste it on that?
>
> 48:22 - Unidentified Speaker
> The response.
>
> 48:23 - Muhammad Umer
> Oh, yeah. Yeah, because I don't see any. To analyze it.
>
> 48:29 - Muhammad Umer
> Let me just stop sharing for a second. Whoa.
>
> 48:34 - manasa reddy
> So, that was the end of our conversation, like my responses that we did in the supportive.
> 48:41 - Muhammad Umer
> So, this is the response that you want to things are okay.
>
> 48:48 - lolly
> Wait, manasa, what did you say? It says, I think I'm scared that if I don't check, I'll miss
> something important and I'll be in fault if something goes wrong. I know that sounds irrational,
> but checking feels like the only way I can relax. Even is just for a little while. You know, the
> problem, if I was diagnosed, the issue is this person has OCD on top of anxiety.
>
> 49:12 - manasa reddy
> Well, it's true, I do. So, thanks.
>
> 49:15 - lolly
> No, I'm just saying, look what she says. This is this is OCD language. I'm just, I wasn't calling
> you out, I'm talking about language either way. I think I'm okay, so this I missed something
> important. Language, and it'll be my fault. Language, if something goes wrong, OCD language. I
> know that sounds irrational. Language. Checking feels like the only way I can relax. Language.
> Even when it's just for a while, I wish I could just trust that things.
>
>  I'm not calling you OCD. I'm just saying there's a lot of tells in the chat that Monty should pick
> up on it. But she doesn't have that knowledge. Let me ask you a stupid question, Muhammad.
> This is going to sound so stupid. We're trying to duplicate a real therapy session, right? A
> therapist that has 40 years of experience, has seen lots of clients, talks to clients all the time.
> Can you tell your chat, our LLM, the role you play is a therapist, but don't use therapy language?
>
>  Pick up on what this is, this client is, or this user is telling you. Do you think? I don't know. I'm
> just because it's not, I understand you put in all this hard work and I understand you're looking
> for the insights, but I just feel like the Polish, you know, my grandmother's doing that. There's
> something, it's not getting it. And I'm not saying you didn't work hard on all the coding. I'm not
> saying any of that.
>
> I'm saying, I'm not sure what I'm not giving you that it needs to be what it needs to be.
>
> 51:07 - lolly
> Because look what she does.
>
> 51:09 - lolly
> Look what she answers. Look what she answers. Do you think, read to yourself, read what
> Manasa said. I think I'm scared. And then read what you wrote and tell me how you feel. I'm
> going to be quiet, but tell me how you feel.
>
> 51:24 - Muhammad Umer
> Okay, that if I don't check on something or then fault if something goes wrong. I know that
> sounds irrational, but checking feels like the only way I can relax. Trust that things are okay
> without needing to constantly prove it to myself. You want to trust that things are okay, but there
> is a frightening weight in the thought that you don't check, and sometimes. And some things go
> wrong, it'll be your fault.
>
> Checking gives you this little leaf, though it can settle the fear for long. It should have
> empathized with the feeling of I'm scared first things first.
>
> 52:07 - lolly
> It doesn't progress. It doesn't progress. She does a lot of mirroring, but she doesn't progress.
> Like, she's like the first here. You want to trust that things are okay, but there's a frightening
> weight that the thought that if you don't check and something goes wrong is a you're repeating
> what Manasa says, right? It will be your fault. Repeating what Manasa says, checking gives you
> a little relief, repeating what Manasa says, though it can't settle that fair for long.
>
>  Okay, that Mani brings in something. Does that capture the heart of it? Why does she? This is
> summary.
>
> 52:42 - Muhammad Umer
> This is the, all right, just. Give me a second. I just want to check one thing. Yeah, all right. So,
> primali, does it capture the heart of it or? A prompt where, sorry, a response from money where
> everything is coming back in terms of a summary. I mean, in terms of implementation-wise, I've
> changed the word to affirmation, and that's one overall before we triggered the framework. So it
> gives us the idea of we're, it gives user the idea that, we're going to get into something of the
> next stage of our chat, and this is primarily what we're targeting at.
>
>
>
>
> 53:34 - lolly
> and so if I can uh it does on the I don't think it's I don't think it needs to do that because we're be
> doing it in the framework I don't think we need this this part here you know I want to constantly
> prove myself money could say you know we have this wonderful framework because maybe it
> can let go of this vision you know this way that you think about things whatever But the fact that
> you're summarizing here of information, it's going to be repetitive once I start asking you
> questions.
>
> No, I mean, right.
>
> 54:15 - Muhammad Umer
> I think we'll just bear with me for a second. So, the reason why I kind of went through with this
> part of the approach was just as it double-checked on two things. Number one, the user knows.
> Exactly what part of the next part of the chat is going to target. And secondly, our framework
> gets a pre-filled user acknowledged yes slash no on what parts they want to talk about in the
> framework. So you remember already knows, partially filled, ask does not know.
>  All those questions are primarily filled out from this one prompt. So that's why the information is
> still there. The other parts of the summary that I have removed. But so you remember a lot of
> places it said, did I get that right? Is that something? Does that capture it? Is that right? So all
> those parts that have been removed, but this one has been kept for the basis of the two reasons
> that just get said.
>
>
>
>
> 55:18 - lolly
> So how do you see after it does this? And Manasa will say yes, you captured it, what is Monty
> going to talk about? Then she's go, Yes, yes, yes, no, no, in a framework. That's so Manasa.
> Well, sorry, go ahead, go ahead. I asked you a question. Yeah.
>
> 55:39 - Muhammad Umer
> So the next, after saying yes, well, where did my com go? Yeah, all right. So after saying yes, it
> offers ABCDE. And I've sent it in our chat what it says, and then you know it goes for try it, tell
> me more, keep chatting the basics. But once we go ahead and we go for try it, the fields that we
> have filled already, I'll just check from the ledger and let you know that.
>
> 56:10 - lolly
> What's the email for the sign-in for the shared one? What does it begin with?
>
> 56:17 - Muhammad Umer
> It's shared money at dirty.com. Okay, thank you. And the same password, ABCD.
>
> 56:37 - lolly
> What's the password? ABCD?
>
> 56:41 - Muhammad Umer
> At the rate 1234.
>
> 56:44 - Muhammad Umer
> Is it an E there or only it's NZ D?
>
> 56:47 - Unidentified Speaker
> D.
>
> 56:48 - lolly
> NZ. 1234.
>
> 56:51 - lolly
> So ABCD at 1234?
>
> 56:55 - Muhammad Umer
> Yep.
>
> 56:59 - lolly
> And you are.
>
> 57:01 - lolly
> So sometimes the way we, okay, so then she, you then you say, you want to, okay. I'm scared.
> So there's this checking in. So Monty says, yes, sometimes the way we interpret what might
> happen can make anxiety and urge to feel even stronger. There's a word ABCDE. So Manasa,
> you came with this issue. What do you feel about what just happened?
>
> 57:27 - manasa reddy
> I feel. Like I don't feel completely unheard or completely unsupported. I think Reflective did the
> best job in terms of natural language. But I think across the three styles, um, it kind of felt like a
> questionnaire about my anxiety rather than I feel supported to work through it in any way.
>
> 57:55 - lolly
> So I'm going to ask clarifying questions, okay, to what you just said. So you brought a problem
> to Monty. You're feeling anxious. You do a lot of checking. You do a lot of worrying. Do you feel
> A, heard in that instant in this conversation?
>
> 58:13 - manasa reddy
> In reflective, yeah.
>
> 58:15 - lolly
> Okay.
>
> 58:15 - lolly
> B, do you feel the framework? Do you feel that you had enough time to yap?
>
> 58:21 - manasa reddy
> Yeah.
>
> 58:23 - lolly
> Do you feel that where she summarizes you were okay at that point? Does it capture it? Do I get
> to the heart of it? Do you feel that came in at a right time, that question?
>
> 58:36 - manasa reddy
> Only in reflective.
>
> 58:39 - lolly
> We're talking about reflective. Do you feel in this chat that she came in at the right time too fast
> or perfect?
> 58:51 - manasa reddy
> I think it was okay.
>
> 58:53 - lolly
> Okay, so then she says yes. So you say yes. Okay. And then it says sometimes the way you
> interpret what might happen can make the anxiety and urge to check feel even harder. There is
> a framework that would you like you say yes. So then read A and tell me if you feel it's
> redundant. It's taking you back to what you just said in the last. If it's repetitive in the last three
> things, or you feel like, no, this is good.
>
> I'm gonna answer this. What about A
>
> 59:28 - Muhammad Umer
> Just as like back in terms, um, so in ABCDE, A is only something that money knows and wants
> to confirm.
>
> 59:38 - Unidentified Speaker
> But she didn't do that. She went somewhere else.
>
> 59:41 - Muhammad Umer
> No, here it seems like she is doing that. I would be okay with this, eh?
>
> 59:46 - lolly
> What would you say?
>
> 59:48 - manasa reddy
> I would say yes.
>
> 59:50 - lolly
> Okay, let's continue. Let's continue. You say yes. Let's continue. Is somebody typing yes?
>
> 1:00:04 - Muhammad Umer
> Yeah, I just said me. It says send back and confirm one, so it only knows B. So it says when you
> guys already have it in front of you as well. Sorry.
>
> 1:00:19 - lolly
> Don't check, you might miss something important. Maybe if all goes at the belief at the heart of
> it. Maani?
>
> 1:00:27 - manasa reddy
> Mine's loading. Sorry.
>
> 1:00:35 - lolly
> I'm sorry, but I have to walk out. It's after 11. I'm so sorry.
> 1:00:40 - Unidentified Speaker
> That's okay.
>
> 1:00:41 - lolly
> Do you want to continue this? And I could review it?
>
> 1:00:45 - Unidentified Speaker
> Yeah.
>
> 1:00:46 - lolly
> Do you want us to finish until feedback to Muhammad if it works for you? This is your yeah, I'm
> so sorry.
>
> 1:00:55 - manasa reddy
> Okay, that's okay. I hope everything's okay. Bye. B is for belief, so when worries come up as you
> try to relax, the checking is that if you don't check, you might miss something important. So I
> know A was like confirming the pattern or confirming what I wanted to explore. I think I have a
> problem with B being another confirmation because then it feels like, going through the
> framework is just like a yeah, yeah, kind of thing.
>
> Because I would say, yeah.
>
> 1:01:36 - Muhammad Umer
> So, just as a double-check on one thing: so, because of the reason we've had some turns, right,
> before the framework was triggered, and a lot of things have already been identified. So, that's
> why it's been, you know, kind of going, yeah, and yeah, primarily the one stage, which I have
> seen during. The implementation and testing that will 95, 96% of the times will stop at, and the
> normal cadence of that framework will go at is C, or if not C, definitely D.
>
>  Because sometimes in our chat, we probably don't talk about what consequences will be hit at,
> and dispute, I don't think anyone does. So let's just, because I do understand your point as well,
> in terms of the yeah, yeah, there. I could actually make it a bit more in terms of right, so it knows
> C as well. So it says, so you believe that not checking could mean missing something important
> and being at fault if something goes wrong.
>
>
>
>
> 1:02:43 - manasa reddy
> Hold on, I just if we put our videos off, maybe can you share your screen again?
>
> 1:02:49 - manasa reddy
> I bubble check. Just a sec.
> 1:02:52 - manasa reddy
> Sorry, just be a little easier for me to see the share screen.
>
> 1:03:08 - Muhammad Umer
> Alrighty. Okay. Do you see it?
>
> 1:03:13 - manasa reddy
> No, I don't. That's okay. Let me see if I can refresh the admin and see.
>
> 1:03:26 - Unidentified Speaker
> Okay.
>
> 1:03:27 - manasa reddy
> So C is for consequences. So you believe that not checking could mean missing something
> important, being at fault if something goes wrong, that fear leaves you anxious and reaching for
> checking or reviewing for a little relief. Is that how the belief affects you? Yeah, let me know
> when Moni's responded so I can uh refresh.
>
> 1:04:02 - Muhammad Umer
> It just did okay, and it's asked for D because it does not know that.
>
> 1:04:09 - manasa reddy
> Okay, so let's see. D is for dispute. Oh, that's weird, right? M-that's interesting. The intro of that
> sentence. Um, the belief leaves you anxious and scared, and checking or reviewing brings brief
> relief. Since the fear is about missing something and being responsible, what if anything has
> happened that makes it feel like you'd miss something important if you didn't check? Um. I
> would say nothing specific specific has, or I can type it if it's easier.
>
>
>
>
> 1:04:50 - Muhammad Umer
> All right, I'll get it all.
>
> 1:04:52 - manasa reddy
> Okay, say nothing specific has happened. I have noticed a pattern in the past when I forget
> about things and don't check in on them, I go back and feel as though I miss important progress.
> I would send that.
>
> 1:05:32 - Muhammad Umer
> Just to double check, nothing specific has happened. I've noticed a partridge in the past when I
> forget about things and don't check in on them. I go back and I feel that I missed important
> progress.
>
> 1:05:45 - manasa reddy
> Yeah.
>
> 1:05:48 - Unidentified Speaker
> Set.
>
> 1:05:59 - Muhammad Umer
> All right, it responded and it wants to confirm that it got something right.
>
> 1:06:07 - manasa reddy
> Okay, you have noticed that when you forget to check, you later feel you miss something
> important. So we'll reason you feel like that's compelling. There are times you didn't check, you
> later felt that nothing important had to be missed. Yes, there have been many times.
>
> 1:06:35 - Muhammad Umer
> Just side check, tell this is happening in terms of the framework, right? So if we were in a, like, if
> you talk in terms of like a therapist and patient or client session, at that point of time, when a
> patient, when a therapist already knows, you know, from the notes that, so this is the A, this is
> the B. When they say it out, I'm sure the patient won't just say yes, right? They would definitely
> add something on top of it.
>
>
>
>
> 1:07:07 - manasa reddy
> Yeah, it's a little bit different here because, like, for example, if I was doing this with Lolly, she
> would introduce the framework, and then be like, you know, A is for activating belief. Maybe, do
> you think this is the activating belief? Is this the belief that the activating event that you'd like to
> explore? And maybe in conversation, I would be like, yes, and like add something to it.
>
> 1:07:38 - manasa reddy
> But exactly.
>
> 1:07:40 - Muhammad Umer
> Because this is something also that, you know, while testing, I kind of, you know, realized that
> because of the reason we're talking about a chat pair. So, and plus, because we know what the
> flow would of that be like, we kinda just go through that saying yes or no, or if something is
> terribly wrong, we kinda go ahead and try to correct money there. So it picks up on what the
> problem is. But if we talk about, even if we talk about the examples Mukella did.
>
> Or the examples that my friend did. I feel like when they were in the framework, even they kind
> of went a little overboard with like statements during the yes or no part. So I feel like that was
> more natural, if that makes sense.
>
> 1:08:28 - manasa reddy
> Yeah, it's like this is definitely something to discuss with Lolly, but it's like Monty is really caring
> going through the framework. More than I guess as a user, I feel like I'm going through a
> framework.
>
> 1:08:46 - Muhammad Umer
> Oh, sorry, it has already applied for E as well, by the way.
>
> 1:08:50 - manasa reddy
> Okay, let me refresh and see. I would say E seems like the better way to understand whether, I
> mean, actually, no, I have to delete all of that. Sorry, we're going start over. I would say holding
> both beliefs alongside my fear. I feel a more accurate way of understanding whether I have to
> check would be based on what I actually have going on that day. And if there's nothing going on,
> then I don't have to.
>
> Be afraid because I'm not checking, because I know I'm good to relax for a little bit.
>
> 1:10:15 - Muhammad Umer
> I might have to ask you to repeat the last part of it. So I wrote: holding both beliefs alongside my
> fear, I feel a more active way of understanding whether I have to check would be based on what
> I actually have going on that day. And if there is nothing going on that day, I don't have to be
> afraid. And then I wasn't able to type further.
>
> 1:10:39 - manasa reddy
> Okay, I would just change the word active to better, and then I'll finish the sentence.
>
> 1:10:45 - Unidentified Speaker
> Sorry.
>
> 1:10:45 - Muhammad Umer
> Yeah, just did that change. I don't have to be afraid. And what do we say after that?
>
> 1:10:51 - manasa reddy
> I don't have to be afraid that I'm not checking my phone because I know nothing is going on.
>
> 1:11:00 - Muhammad Umer
> I can give myself time to relax freely let me just define the very wrong spelling arrow here okay
> refresh It hasn't responded yet. Just a second. All right, it did. And it's moving out of E and going
> into somatic, which we can refresh.
>
> 1:11:42 - manasa reddy
> Base checking on what actually needs your attention today and let yourself relax when there's
> nothing to check. Before you finish, would you like to take a moment to check in with your body
> and notice what you're feeling physically? Yeah.
> 1:12:12 - Muhammad Umer
> All right, so this all till the last point of the prompt is exactly the documentation from what Lolly
> sent over. The last line is something that Monty picks up on is because in our chat, we have
> mentioned the feeling of anxious, right? And from our conversations, we have also established
> that anxious would relate to chest in terms of quarterly check-ins or I never said I feel anything
> in my chest now.
>
>
>
>
> 1:12:42 - manasa reddy
> So I feel like the question could be: earlier, you mentioned feeling anxious. Where do you feel in
> your body? Or do you still feel that? And then, yes, where do you feel that in your body, chest,
> head, stomach? But saying that's often felt in the chest. Is that still the case for you right now?
> Implies that I had a feeling of anxiety in my chest that I shared, but I didn't. And I could have
> been feeling it in my stomach or my hands or something.
>
>  But I understand what she's trying to do because anxiety in the chest are associated. And that's
> why I think it's good in the first part that Lolly gave: when we're stressed or upset, we might feel
> tightness in our chest, but at the bottom, it's not needed. Like, the way it's framed is a little bit
> off. I think she should have said, Earlier, you mentioned feeling anxious. Is that still the case for
> you right now?
>
> I would have said, um, yes or no, or. Yes, but I'm feeling better. And then Monty could have
> moved into somatic there. Where do you feel it? Chest, head, stomach.
>
> 1:13:54 - Muhammad Umer
> All right. Would you mind just saying that again? I don't think I was able to follow that. Just so
> that what right? So, I'll say what I understood from what he said, and so that I am on the right
> path to get that implementation done again. So, because we've already mentioned the feeling of
> anxious or anxiety in our chat earlier, in the bodily check-in, Mani would talk about that for a
> second, saying, you know, earlier you've mentioned feeling anxious and But we don't tell mind
> the association of anxious and chest.
>
>  And we can just ask the user a little earlier before the you may not realize, but our emotions
> affect our bodies too. Line comes in. We can put this line right after, let's check in with your
> body. Earlier, you mentioned feeling anxious. Do you still feel that way? Then there would be a
> yes or no. If the user says yes, it: chest, head, shoulders, hands, whatever, right?
>
> 1:15:08 - Muhammad Umer
> Kind of
>
> 1:15:09 - Muhammad Umer
> Or did I kind of
> 1:15:11 - manasa reddy
> So, in the beginning of this response, everything is fine until the last line. Like when Moni brings
> up, we might feel tightness in our chest, discomfort in our stomach, or tension in our head.
> That's fine. The last question. It feels a little labeling when it says, and that's often felt in the
> chest. Is that still the case for you right now? I think yes or no, based on the answer, we still take
> the user through somatic, right?
>
>  It's the end of the framework. So you can say, earlier you mentioned feeling anxious. How are
> you feeling now? And the user will respond, and then that's when Moni can be like, Okay, with
> whatever feeling they said, where do you feel that in your body?
>
> 1:16:02 - Muhammad Umer
> Got it, got it, got it. So everything remains the same there, but we just say earlier you mentioned
> feeling anxious. How do you feel right now?
>
> 1:16:11 - manasa reddy
> Or how do you feel now, or some type of way? Yeah, because earlier you said, Now that we've
> worked through your thoughts, let's check in with your body. That could have been. You know, a
> great way to tie back into the first line and be like, earlier you mentioned feeling anxious. Now
> that we've went through the ABCDE framework, how are you feeling right now?
>
> 1:16:33 - Muhammad Umer
> All right, sure, that makes sense. And then once the user says, you know, I feel, but then I think
> won't the cadence of the somatic get a bit modified?
>
> 1:16:50 - manasa reddy
> I think a little bit, but like in a contentual sense, a contextual sense, in the way that, like, you
> know, you're asking me, How are you feeling now? And say, I say, I'm still anxious, or I say, I'm
> better, I feel a little bit lighter. Whatever I say, Moni uses that to transition into the somatic, the
> options being presented. If I say, like, I'm feeling a little bit better after doing ABCDE, Monty
> says, I'm so happy to hear that.
>
>  Where do you feel that in your body? Or something about like, where do you feel better in your
> body? There's a better way to word that. I don't have it, but it's just adding a smoother transition
> into the somatic. Because I don't feel like, is that still the case for you right now? After
> mentioning that's often felt in the chest, I don't feel like I got any of the options, but we're kind of
> running through somatic now.
>
>  I feel like we missed a step. So I don't want to affect the cadence, but I want to go back to what
> it's supposed to be.
>
> 1:18:00 - Muhammad Umer
> All right. So just as a double-check on that one. So, dependent on if you say yes or no, the
> cadence that we have for somatic. That is yet to kick in. So, we are right now in the stage part.
> So, in the transition stage from framework to somatic. So, right now, somatic has not been
> kicked.
>
> 1:18:20 - manasa reddy
> The transition is off here. This transition worked for me because I feel like I'm being pushed into
> saying I'm still anxious because Monty said that's often felt in the chest. Is that still the case for
> you right now? I understand we're not at somatic yet. But I think the transition to somatic could
> be: how are you feeling right now? Earlier, you mentioned this feeling. How's that feeling now
> that we've finished ABCDE?
>
> And then we go to somatic. Does that make sense?
>
> 1:18:51 - Muhammad Umer
> Makes sense. Makes sense. Perfect. Perfect.
>
> 1:18:53 - manasa reddy
> Okay, so just to finish the conversation for here, I would say, um, no, I'm feeling better.
>
> 1:19:21 - Muhammad Umer
> All right, so now it says, where are you noticing any tension or discomfort right now, with the
> options being chest, stomach, head, somewhere else, or no tension?
>
> 1:19:30 - manasa reddy
> So that's where I feel like the now at the end, that could have changed because I just said, No,
> that's not the case for me right now. I'm not feeling anxious in my chest. I mean, I didn't give all
> that explanation, but she's under the assumption that I'm feeling tension and discomfort. But I
> just said I'm feeling better. I know you didn't type that, but I may have so apologies.
>
> 1:20:05 - Muhammad Umer
> Just did it. Sorry. I think I said, please go ahead.
>
> 1:20:10 - manasa reddy
> It's okay. So, where are you noticing any tension or discomfort right now? I'm not noticing
> tension or discomfort. I'm feeling better.
>
> 1:20:22 - Muhammad Umer
> Right.
>
> 1:20:22 - Muhammad Umer
> So, if I go ahead and click the prompt capsule with no tension, it's going to do the same thing. Is
> it okay if I can do that?
>
> 1:20:27 - manasa reddy
> Yeah, go ahead.
> 1:20:41 - Muhammad Umer
> So Monty says, that's good to hear. It sounds like your body is feeling comfortable right now.
> Before we finish, I'd love to know one thing. Thinking back to what brought you here today, do
> you feel this conversation helped you? With yes, it helped somewhat or no, not really.
>
> 1:20:55 - manasa reddy
> Yeah, so we didn't do the somatic. I think just because someone is feeling better doesn't mean
> that we don't give them the option to talk about where I feel that because I said I feel better.
> Manny could have been like, you know, where do you feel that in your body right now? We could
> have done a little grounding exercise. I know we have that somewhere. Or, you know, I know
> you came in earlier with anxiety in the beginning of our conversation.
>
>  Where was that sitting for you? And how do you feel that shift in your body now? Where do you
> feel that shift in your body now? I could have picked a place. We could have explored a little bit
> deeper, but I feel like no tension and no discomfort doesn't mean that we don't do a somatic
> check-in, you know?
>
> 1:21:42 - Muhammad Umer
> Got it. Oh, apologies. So, um, so this entire part is just following uh one document that Lolly sent
> over where we have these exact prompt capsules, and dependent on those capsules, what you
> know, the conditions are mentioned there. I've just primarily followed those, but I can definitely
> go ahead and turn that around.
>
> 1:22:02 - manasa reddy
> I'll take this transcript after our call. I'll also go through and like make some more detail. I'm a
> process person, so I know the feedback that I'm giving over the call is a little bit difficult to take
> in. So I'll go in and give feedback on like my user experience for every Mani response we got in
> this reflective conversation. And I'll also check in with Lolly about my personal feelings about
> Somatic and what we just discussed.
>
>  And see if we need to continue following that document she sent you and like ignore what I
> said, or we can have a conversation about the flow of somatic and what it needs to look like,
>
> 1:22:42 - Unidentified Speaker
> Perfect.
>
> 1:22:43 - Muhammad Umer
> Makes whole sense.
>
> 1:22:45 - manasa reddy
> Okay, great.
>
> 1:22:47 - manasa reddy
> I think we're finished with the conversation. I'm not going to answer this question here, but I just
> want to know: is there anything else we need to cover before? You go off for the day and what
> are you going to be working on? Let's check in and talk before we part ways for the day.
>
> 1:23:07 - Muhammad Umer
> For sure, for sure. So while we were talking, I made a few pointers. So for supportive, obviously
> there are a lot of places that I have to work. For directive, we just did one prompt. So that
> obviously means a lot of work items.
>
> 1:23:27 - manasa reddy
> Now, for just yeah, we gotta get rid of that.
>
> 1:23:33 - Muhammad Umer
> Yeah, yeah, m dashes is definitely one point that we are getting rid of So, the equate two
> equations that Lolly mentioned, I feel like those will take the majority of the day.
>
> 1:23:44 - manasa reddy
> Yeah.
>
> 1:23:45 - Muhammad Umer
> Feeling better, not is equal to. Completion of chat or feeling calmer in the and that which
> primarily is the hurt part in the chat. New thought or a new way to think about the previous
> thought from framework and then the feeling of how body felt, which is primarily the somatic
> part. So I think that those two equations are going to take a lot of my day. But with that being
> said, for supportive There's not a lot of empathy right now in Mani's tone, which I need to bring
> in.
>
>
>
>
> 1:24:20 - manasa reddy
> But don't make it fluffy when you bring in that empathy. Keep the language natural.
>
> 1:24:29 - Muhammad Umer
> Empathetic, not fluffy.
>
> 1:24:36 - manasa reddy
> Like, you know, I think we mentioned once, like, kind of flowery language she uses. I think we
> can keep her empathetic and natural. I'm saying, I think I know this is a lot of work for you. You
> just said it's take all day. And I'm like, I think it's easy. Sorry.
>
> 1:24:56 - Muhammad Umer
> I feel like because, see, it's AI, right? So the biggest problem with AI is you guys have to, keep
> on testing. And even after the point that, you know, we feel like, that supportive, directive,
> reflective, all three are you know, like an eight or a nine, even after that, we will still have to
> continuously monitor as well as continuously, keep on updating it because we don't want it to
> regress at any point of time, even though the screws of that have all been fed into our back end,
> but still we kind of need to go ahead and keep greasing them and keep tightening them, yeah.
>
>  So yeah, sorry, coming back to what I said earlier, acknowledge before insight, acknowledge
> with empathetic tone before insight, I'll change that. Stay with the feeling. I already did that, but
> to feel that a bit more. Something about to go wrong. I will just look at the latency again because
> while I was testing, much faster than what it was today in front of you guys. So, I just want to
> take a double look at that point as well.
>
>  And dashes, I've written easier wording for supportive as well as directive. That is something I'll
> work on as well. So, yeah, I would say seven to eight work items for today. The smaller ones, I'll
> try to get them done as quickly as possible and update you over Slack. But I would. I mean, just
> as a heads up, the equations is going to take some time today.
>
> 1:26:29 - manasa reddy
> Okay. Good to know. I wanted to let you know. I know I sent a message yesterday on Slack, but
> I did run payrolls. So just let me know whenever you do get that. I'm trying to make it on
> QuickBooks so it is on the same day. So just let me know if that's good.
>
> 1:26:56 - Muhammad Umer
> I haven't checked as of now. I haven't checked my phone since morning, but uh, wherever it is,
> I'll try to find it and let you know.
>
> 1:27:02 - manasa reddy
> Okay, sounds good. Um, besides that, Muhammad, do you have any questions for me?
>
> 1:27:10 - Muhammad Umer
> Um, none as if now, other than the one I asked in terms of the edge case that I just mentioned
> short of the call. Whenever we get to the point that the chat is solving or the chat is you guys
> have already answered that. Sorry, I'll scratch that question. Apologies. Okay, so no questions.
>
> 1:27:28 - manasa reddy
> Okay, cool. If anything comes up, just ping me or email Wally and I, and I'm about to start
> working on that feedback and checking in with her about that somatic portion. So I will let you
> know as soon as I hear back. Back.
>
> 1:27:43 - Muhammad Umer
> Perfect.
>
> 1:27:43 - Muhammad Umer
> And if possible, please do send over the transcript notes.
>
> 1:27:47 - manasa reddy
> Yeah, we'll do. I'll do it as soon as they generate.
>
> 1:27:51 - Muhammad Umer
> Thanks, Mamazo.
>
> 1:27:53 - manasa reddy
> Okay, Muhammad. Thank you.
