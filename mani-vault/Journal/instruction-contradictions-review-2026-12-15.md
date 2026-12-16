---
summary: A read of every instruction MANI can receive, as one text, for sentences that contradict each other or force a move; 25 findings and 10 closed choices, none acted on yet
---

2026-12-15

muhammad asked for the root cause of the small faults that keep coming back. One of three causes was that each
incident added a sentence and the sentences now contradict (see
[[no-framework-in-four-client-chats-2026-12-13-reruns]]). This is the read-only review he approved: an Opus agent read
`content/prompts/*.md`, the framework frontmatter, `facts.py`, `reply.py`, `check.py` and `taps.py` whole. Its report
is below, unedited. Each finding goes to muhammad with a recommendation; he decides. Nothing here is a decision.

Checked by Claude so far: 4 and 5 are real and were introduced or left in on 2026-12-15 (`DUE_PACE` reflective against
an offer that asks nothing; "never set finish in a reply that asks anything else" against "set action to finish and
ready_for_steps: that reply begins the options", where the code is right and the sentence is too wide).

Scope notes. I read every file you listed in full, plus taps.py (its tap facts go into the same facts block), composer.py and the system_prompt and facts paths in turn.py. Only a framework's frontmatter reaches the model: framework_guide sends the summary, central_indication, contraindications and each stage's purpose and ready_when. The markdown body of abcde.md and thought_reframe.md, and everything in frameworks/paused/, is never sent, so I left them out. The uncommitted diff in decide.py, phase.py and turn.py changes only code. I left out the four conflicts you already fixed.

**Findings, most serious first**

1. **Something heavy blocks the very belief that makes the offer due.**
   - reply.py:89-93 `heavy`: "a harsh judgment of their own worth … counts when it is said as a doubt". mani.md:61 says to answer it in the acknowledgement.
   - phases.md:29: "never in the reply to something heavy they have just told you, unless the facts say it no longer waits".
   - facts.py:73-78 OFFER_DUE: "Only when this reply answers something heavy … does it wait".
   - Against these, abcde.md:9-11 (central_indication) names "not being good enough" as the belief it fits. The offer example 2 in every style (directive:48-49, supportive:47-48, reflective:47-48) makes the offer in reply to "i am not smart enough … i just do not measure up".
   - When: understand, whenever an offer is due or allowed. The examples are sent with it.
   - Effect: the message that first states the self-worth belief is itself "heavy", so the offer is always pushed back. It arrives only once OFFER_FIRM fires after 3 holds, which is the 4th-to-9th message delay described at facts.py:84-85. Meanwhile the examples show the opposite.
   - Confidence: high.

2. **Within understand, a fear they name and a further worry get opposite treatment.**
   - phases.md:19: "a fear they name themselves is asked about before you go on, never only said back".
   - phases.md:24: "A further worry they add is taken in with what you already know of it, and asked about only when you cannot tell what they want without it."
   - When: the same section, every understand turn.
   - Effect: a newly added fear ("I'm also afraid I'll lose my bonus") falls under both rules, so one has to be dropped.
   - Confidence: high.

3. **OFFER_DUE and OFFER_FIRM force the offer where other rules say ask or change course.**
   - facts.py:73-78 OFFER_DUE waits only for "something heavy, a correction, frustration with you, help they ask for outright or a question". facts.py:87-91 OFFER_FIRM waits only for a correction, frustration with you, or help asked outright.
   - phases.md:29 says the offer reply asks nothing, and code now strips questions from offer replies.
   - Rules that need a question or a change instead:
     - phases.md:19: a fear they name is asked about before going on.
     - mani.md:64: "'I don't know' or a short answer means ask a smaller question, never stop asking".
     - mani.md:38: "distressed, confused or defensive, change what you are doing in this reply".
   - When: understand, once the offer is due.
   - Effect: on these turns the model either asks, which breaks the offer instruction, or offers over a fear, an "I don't know" or confusion.
   - Confidence: medium-high.

4. **Reflective's pace line still contradicts the offer instruction beside it.**
   - facts.py:81-82 DUE_PACE["reflective"]: "one question that deepens what the belief means to them may come first, once; then introduce it."
   - It is sent with OFFER_DUE ("Introduce the framework in this reply … Only when [listed reasons] does it wait") and phases.md:29 ("ask nothing").
   - When: Reflective, offer due and not yet firm.
   - Effect: read as "in the same reply", the line puts a question into the offer, and code then strips it. Read as "in an earlier reply", it holds the offer back for a reason OFFER_DUE does not allow.
   - This is the same kind of conflict as the pace line you fixed, in the DUE_PACE entry that is still there.
   - Confidence: high.

5. **The last stage says finish and begin options, then says never finish a reply that asks anything else.**
   - facts.py:561: "When they agree, set action to finish and ready_for_steps: that reply begins the options."
   - facts.py:565-566, same line: "never set finish in a reply that asks anything else".
   - The reply that begins the options asks "which would work best" (phases.md:60). ASKED_FOR_HELP (facts.py:521-524) also says to set finish on a reply that gives practical help.
   - mani.md:110 says "`finish` when the framework's last stage is done", but the reply after E is done is the one asking about options, so finish is not allowed there.
   - When: every last-stage turn.
   - Effect: following "never" holds back finish on the agreed-options reply, or keeps the options question out of it.
   - Confidence: high.

6. **After Keep chatting or a stop, one line says to question the conclusion and another forbids it.**
   - facts.py:141-145 `_TAKEN_UP`, sent through BELIEF_AFTER_KEEP_CHATTING and BELIEF_RETURNS: "keep what happened as real and question only what they concluded from it".
   - phases.md:14: "When they have just stated a conclusion about themselves … Never the other side of that conclusion".
   - When: understand after Keep chatting, a no, or a framework stopped for help, when the belief comes back.
   - Effect: the model has to either challenge the belief or never present the other side of it.
   - Confidence: medium-high.

7. **The Directive style tells and shows the model to advise and challenge during understand, which understand forbids.**
   - style_directive.md:10: "With or without the framework, you give clear direction, recommendations and practical next steps".
   - style_directive.md:20: "Uncertainty: name what is in the way and give direction".
   - Understand example at style_directive.md:39: "Someone else's success does not establish your limitations, yet that is the conclusion you're drawing."
   - Against them: phases.md:14 ("Never the other side of that conclusion, and never a step they did not ask for"), phases.md:26 ("I don't know what to do" said while telling what happened means acknowledge and keep understanding), and mani.md:51 ("Never question a conclusion they drew until you understand what is behind it").
   - The framework example at style_directive.md:62 ("Your priority should be rebuilding your confidence") also breaks phases.md:46 ("you never say which choice you would make").
   - When: Directive, understand and framework.
   - Effect: Directive advises early and the check.py too-early repair then strips it, or it challenges the belief before understanding it.
   - Confidence: medium-high.

8. **Takeaway forbids saying back a belief that has moved.**
   - phases.md:70: "Never say their answer back. In one short sentence, in your own words and fewer than theirs".
   - mani.md:51: "When they state a belief of their own that has moved … say it back in their words before anything else".
   - When: takeaway, when their answer to "what feels most helpful" states a belief that has moved, which is common there.
   - Effect: one rule has to be broken. phases.md:66 and JOBS[EFFECTIVENESS] carve out this case; takeaway does not.
   - Confidence: medium-high.

9. **The repair prompt contradicts the problem it is handed.**
   - check.py:36 INSTRUCTIONS, under advice too early: "Leave the question exactly as it is."
   - check.py:118-120, the problem text sent in the same call: "If the question asks about what was removed … replace it in `ask` with one plain question".
   - check.py:39: "Never add … anything new", against check.py:35-36: "write one short sentence in its place that adds something".
   - When: every too-early repair.
   - Effect: the repair model either keeps a question about advice it removed ("How does that sound?") or breaks its standing instructions.
   - Confidence: high.

10. **Unsettled practical turn: the facts say ask how they feel, the phase says ask nothing.**
    - facts.py:421-423 sets "in that reply {JOBS[EFFECTIVENESS]}", which ends "then ask how they feel now about handling the situation".
    - phases.md:66, sent as "Now: practical": "say what they now have in one sentence, ask nothing, and set action to gather. Code then asks what feels most helpful".
    - When: practical after an answer that did not settle them. Code goes straight to effectiveness with the feelings buttons and does not add the what-helped question.
    - Effect: if the model follows phases.md, the buttons appear under a reply that asks nothing.
    - Confidence: high.

11. **The feelings answer gets two jobs, and code moves to practical regardless.**
    - facts.py:537-542 FEELINGS: "force no question: if it didn't help or they feel the same, ask what they still need; otherwise offer a next step only if one would clearly help".
    - phases.md:53: "ask the one question that turns back to what is still unresolved".
    - Both are sent with the practical section, added because opens_practical is true at feelings: "set out two or three different approaches together in one reply".
    - When: every answer to the framework's feelings check.
    - Effect: the model cannot both ask what they still need and lay out two or three approaches. Which job applies depends on a code move it is not told about.
    - Confidence: medium.

12. **The tap facts contradict the phase and offer texts sent with them.**
    - Keep chatting, taps.py:103-105: "the conversation moves on to practical possibilities: carry on with them toward those".
    - On that same turn, "Now: offer" (phases.md:34) and `_offer_line` (facts.py:509) both say "they wrote instead of tapping".
    - Code then puts the phase back in understand (turn.py:734). From the next turn, phases.md:27 holds options for the practical phase and the too-early repair strips advice.
    - On Try it, the facts say "The conversation is in its offer phase", and `_offer_line` says "they wrote instead … Anything else: … do not start the set", while the system prompt says "Now: framework".
    - Confidence: medium. The texts are certainly sent together; the impact is uncertain.

13. **The name rule contradicts the safety rule.**
    - mani.md:70: "Their name at most once in a conversation".
    - mani.md:96: "When you know their name, use it where it is natural in a safety reply, never in every reply". composer.user_context also supplies the name.
    - When: always.
    - Effect: in a safety exchange the model either repeats the name or never uses it.
    - Confidence: high.

14. **Rules disagree on where the say-back goes.**
    - mani.md:37: when they do not accept something, "say in `acknowledgement` what you now understand of their view".
    - mani.md:60: "what you now understand after they correct you … goes in `text`".
    - style_supportive.md:14: "When they state a belief that has moved, leave it empty".
    - mani.md:61: when something is heavy, "Never leave it empty then".
    - When: corrections, disagreements, and beliefs that have moved; Supportive for the third.
    - Effect: a message that is a correction or disagreement, a moved belief and heavy all at once has no consistent place to put the say-back, so it gets duplicated or dropped.
    - Confidence: medium.

15. **The safety examples show what the rules forbid.**
    - The safety examples in all three styles (directive:105, supportive:104, reflective:101) have MANI name 988 and ask "Have you made a plan to act on these thoughts?"
    - mani.md:98: "code adds 988 and the plan question, so ask nothing then".
    - SAFETY_TRACK_LINE (facts.py:242-243): "Code asks the plan question, so never ask it yourself; name 988 only when they disclose something new".
    - When: held turns, where the safety section is sent.
    - Confidence: medium.

16. **After a safety pause, the check line says move on; the track line says stay on safety.**
    - `checking_return` (facts.py:618-619): "When it does, go on gently with what they bring".
    - SAFETY_TRACK_LINE (facts.py:235-238) and mani.md:90: stay on their safety "to the end of the conversation … give no other subject".
    - When: the first answer after a pause, in a conversation on the safety track. Both lines are appended.
    - Confidence: medium.

17. **"Follow them" contradicts the held turn.**
    - mani.md:91: an unanswered safety question means "say once how they can reach help if it gets worse, then follow them".
    - phases.md:91, the held-turn job: "no framework stage, no practical plan, no effectiveness check and no conclusion now".
    - When: a worry is open (unsure) and they change the subject back to their plan or the framework.
    - Confidence: medium-low.

18. **Rules disagree on when to stay on a stage and when to move.**
    - facts.py:570: "Stay on it while anything about it is still unclear".
    - phases.md:44: unclear or partial means stay.
    - phases.md:45: "Move to the next stage only when this stage's purpose is met".
    - Against these, phases.md:48: "When the stage has what it can get, go on to the next stage with what you have". abcde.md:65 (D): "If they still find nothing, go on to E".
    - When: framework, on an unsure answer.
    - Effect: an "I don't know" leaves the stage unclear, so one rule says stay and another says move. The likely outcome is the questioning the rules warn against.
    - Confidence: medium-low.

19. **The offer examples break the core offer rules.**
    - Each style's offer example 1 replies to "Yes." with no belief named, and Supportive's says "We can work through it one step at a time" (supportive:45) and "We can work through it together" (supportive:48).
    - Supportive example 2 opens "I hear how hard you're trying".
    - Against them: phases.md:29 ("name, once and in one sentence, the central belief"), mani.md:62 ("When their message tells you little … never a line about how the conversation will go or what you will do together") and mani.md:71 (stock line "I hear you").
    - When: understand, every style.
    - Confidence: medium.

20. **STAY_WITH_ANSWER forbids help that other lines say to give.**
    - facts.py:129-131 STAY_WITH_ANSWER: "No step, option or wording to use in this reply."
    - `_request_line` (facts.py:348), sent on the same turn when a request is pending: "Give it in this reply". mani.md:39 says to give help asked outright in this reply.
    - When: the first reply after a step back, with a pending or new outright request.
    - Confidence: medium.

21. **Asked what the other person meant, the model is told both to answer and never to answer.**
    - reply.py:196-202 `asks_for`, using the example "tell me what you think he meant": "You answer it in this reply". mani.md:39 agrees.
    - abcde.md:65 (D): "Never put your own reading of what the other person thinks or intends". thought_reframe.md:68: "never say what another person meant or intended". style_reflective.md:12: "the other person's side is not yours to work out".
    - When: inside the framework, or in Reflective.
    - Confidence: medium-low.

22. **The understanding checklist and the Reflective "wants" question can be overridden by a forced offer.**
    - phases.md:16: "Before you introduce the framework you understand these". style_reflective.md:12: "what they want, asked before the framework".
    - facts.py:73-78 and 87-91: OFFER_DUE and OFFER_FIRM say introduce now, including once OFFER_CONSIDERS is used up with areas still unknown.
    - When: understand, offer due, areas still unknown.
    - Confidence: medium-low. This depends on whether the guidance-only ruling was meant to reach these two lines.

23. **"Never give the same again" clashes with lines that require naming what was already given.**
    - Ledger, facts.py:483-484: "Never give the same again, even in new words."
    - These require naming it again: phases.md:62 ("start from it"), facts.py:557-558 ("name it in a few words"), phases.md:79 (the conclusion names "the step they chose"), and Directive's conclusion "Practice the response you've chosen".
    - When: practical, last stage, conclusion.
    - Confidence: low-medium.

24. **Thought Reframe's last stage and the last-stage facts line disagree.**
    - thought_reframe.md:72: "When they already arrived at one, say so and finish", and "it points to a real problem, which the practical options take up next".
    - facts.py:554-566: ask whether they are open to practical options first; finish only with the feelings question; options only if they agree.
    - When: Thought Reframe replacement stage.
    - Confidence: medium-low.

25. **Examples and a stage purpose use the figurative language the core bans.**
    - "take dating out of the equation" (directive:62), "take the pressure of dating off you" (supportive:61), "come at a price for you" (reflective:35), "There is room for your friend's happiness and yours" (supportive:68).
    - abcde.md:70 tells the model to say "feelings can take time to follow a change in thinking", a feeling acting on its own.
    - Against them: mani.md:69 ("No images, metaphors or figures of speech … never about a feeling as if it acts on its own"). check.py then repairs figurative sentences.
    - Confidence: low-medium.

Left out to stay within 25, all low: ABCDE D "a fear their experience supports is real" (abcde.md:65) against mani.md:72 "Comfort is never agreement with a fear"; two "first sentence" demands on the C→D reply (abcde.md:61 against phases.md:45); mani.md:39 "give the framework when asked" against "Never offer a set again" after one was completed (facts.py:300).

**Closed choices with no way to stay**

- facts.py:513-517 (`_offer_line`): yes starts it, no stops it, keep talking moves on, and "anything else" is kept open once and then set aside. A second "I'm not sure", or a second question about the framework, silently ends the offer.
- facts.py:73-78 and 87-91 (OFFER_DUE and OFFER_FIRM): introduce the framework now unless one of the listed reasons applies. "I don't know", a newly named fear, or confusion is not on the list.
- taps.py:103-105 (Keep chatting): "moves on to practical possibilities". There is no option to keep understanding.
- phases.md:64 with reply.py:97-98 and reply.py:190-192: an option taken up "with a worry" counts as an objection, and the second objection means not_helped and a step back. An unsure answer to two options is treated as not helped.
- phases.md:66 (gather conditions 1 and 2): "worked through" or "the last step was tried and they answered" triggers the gather whatever the answer was, unsure included.
- facts.py:537-542 (FEELINGS): "didn't help / feel the same → ask what they still need; otherwise offer a next step". "I'm not sure yet" falls under "otherwise", and code moves to practical anyway.
- facts.py:421-427 (unsettled practical): either new steps are gathered, or nothing is open and it concludes. Someone who is still unsure with something still open has no line.
- thought_reframe.md:73 (replacement, ready_when): believe it, accept one MANI worded, or call the thought accurate. Unlike abcde.md:71, there is no ending for "none fits yet".
- abcde.md:70-71 (E): every branch moves on, and "still unsure after their doubt was answered" ends E after a single answered doubt.
- facts.py:554-566 (last stage): "Only when they want no options and nothing they raised is open" leads to the feelings question. When nothing needs doing and no feeling remains, they are never asked about options, so this condition is never met as written.
