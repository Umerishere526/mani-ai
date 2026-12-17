---
type: journal
date: 2026-12-16
tags: [journal, chat, abcde, dispute, closing, prompts]
summary: "Manasa's two points of 2026-12-16: D asks one side at a time and only a side not yet given (all styles, a per-turn stage line), and the line before 'what feels most helpful' answers the person instead of listing what they have. Three local chats; one new fault found."
failed:
  - "Tried a fixed sequence in the Reflective style line ('ask first only what makes them think it. Stay with their answer, then ask whether anything points another way'); muhammad's standard is to ask only for the side that is missing, so a fixed order asks for what the person already gave. Replaced the same day, before any chat."
  - "Tried the natural closing sentence in phases.md alone ('respond to what they just said in one natural sentence'); the first chat still described what she had ('You have a reply that feels like yours ready…'). The clause 'as you would to a person, never a list of the steps or words they now have' was on the two other paths and not on the gather path. With it on the per-turn line the Supportive chat answered the thanks."
  - "Tried telling the reply to leave answer_changes empty when a stage has all it needs ('asks nothing for this stage and goes on to the next'); at Thought Reframe's last stage a Directive reply moved there, asked nothing, set action finish and ready_for_steps, and the next reply began the options unasked. The sentence has no word for the last stage."
  - "Tried adding 'go on to the next, whose question this reply then asks. At the last stage, ask what the facts say follows it' to that sentence; in the Directive rerun the last stage again asked nothing and finished, and two earlier replies entered a stage whose content the person had already given and ended with no question, because a reply may move one stage only. Two fixes to one sentence: stop. The fault is letting a stage's reply ask nothing, not its wording."
---

# A stage's question asks only for what is missing (2026-12-16)

2026-12-16. Manasa ran a Reflective chat on hosted and sent two points
([[2026-12-16-manasa-one-question-at-d-and-a-warm-close]] in `docs/client/messages/`, R548 to R550, which carry out R514 to R516 of her call list), with a line
over Slack: ask for missing context when it would change the next response, use what the person already shared.

## The causes

- **D.** Our own Reflective line of 2026-12-14 said "ask first what makes them think it and whether anything points
  another way", and MANI asked both in one question. Her Reflective threshold conversations ask one question at D.
- **Inside the framework the standard did not apply.** `question.answer_changes` said "the stage's own question is
  asked for the stage: write the stage's name", so at a stage MANI never weighed what it already knew.
- **The close.** The practical phase told the gathering reply to "say what they now have in one sentence". Lolly's
  Personal threshold chat reads that way too; her Workplace one reads naturally.

## What changed (muhammad approved each wording)

- `facts.STAGE_ASKS_WHAT_IS_MISSING`, on every framework turn in every style and both frameworks: one thing, only
  what the stage still needs; of the two sides of a belief, only a side not given, one side in a reply. It is a
  per-turn line because Supportive has 3 characters of room in the framework prompt.
- Reflective: "ask first what makes them think it **or** whether anything points another way". Directive and
  Supportive style lines are unchanged: they still challenge at D, as her appendix says.
- `answer_changes`: inside a framework, what this stage still needs that they have not told you.
- The gathering reply responds to what they just said in one natural sentence (`facts.RESPONDS_NATURALLY`, on all
  three paths to "most helpful"), and the question begins "From everything" (muhammad; Lolly's text says "Of").

## Three local chats, one each: an impression, not a measurement

| Chat | D or its equivalent | The close |
|---|---|---|
| Reflective, Manasa's own messages, ABCDE | One question on what supports it; in the next reply, one on what goes against it, built on something she had said | Before the clause reached this path: "You have a reply that feels like yours ready if she asks again…", then "From everything…" |
| Directive, weekend shifts, Thought Reframe | Step 3 named the support already given and asked only what made her less certain | Not reached: the second thanks was read as a goodbye and the conclusion came directly |
| Supportive, the birthday dinner, ABCDE | A gentle challenge, then one question, only on what does not fit the belief | "I'm glad the short message sounds like you, and you have a plan for tonight." then "From everything…" |

Seen and not fixed: the Directive chat's last stage (the third `failed:` line); in the same chat step 2 asked "what
feeling comes up most strongly?" after she had said "that's the part that hurts". The offers came at the fourth,
third and third message.

## Fourth chat: Directive again, after the last-stage sentence (about $0.70)

Same person as the second chat, giving more per message. Thought Reframe at the third message.

- Step 2 and step 4: the person had already given what the step needs. The reply said the step's line, said back
  what they had given and asked nothing (`answer_changes` empty, action none). They had to carry the conversation.
- Step 5, the last: the same, with action finish and `ready_for_steps` (set since their third message). The next
  reply set out three options that nobody had agreed to.
- Step 3 named nothing of the support and asked only what complicates the thought: one side, as intended.
- The close, after "I feel clear on what I'm doing": "You feel clear about your conversation with your lead and
  think you'll sleep fine once you've had it. From everything…". Not a list, but her message said back.

What this says about the design: inside the framework a reply has two ways to give them somewhere to go, a
question or a move to the next stage, and it may move one stage only. Telling it to ask nothing when a stage is
already answered leaves neither. Put to muhammad: take the field's sentence back to "the stage's own question is
asked for the stage" and keep only the per-turn line, which says what a stage's question may ask for.

## Recheck: one chat per style after the field's sentence went back (muhammad approved)

`answer_changes` reads again "the stage's own question is asked for the stage"; only the per-turn line
(`STAGE_ASKS_WHAT_IS_MISSING`) carries the standard inside the framework.

| Chat | D or its equivalent | A stage already answered | The close |
|---|---|---|---|
| Directive, weekend shifts, Thought Reframe | Step 3: one question, only what complicates the thought | Step 4 named what she had given and asked one new thing; no silent reply at steps 2 or 4 | An echo, twice: "You expect the rereading to settle once you've talked with him. You feel clear about your next step." |
| Reflective, Manasa's messages, ABCDE | "What makes canceling feel necessary to be a good daughter…?", then in the next reply one question on the other side | not met | "I'm glad you found words that feel like yours." |
| Supportive, the birthday dinner, ABCDE | A gentle challenge, then one question on what does not fit | not met | "That sounds like a thoughtful way to ask her, in words that feel like your own." |

**A correction.** Thought Reframe's last step still said "You've already put yours into words", asked nothing and
finished, and the options followed. That is the framework file's own rule (`replacement`: "When they already
arrived at one, say so and finish without asking them to repeat it"), with `ready_for_steps` set since her third
message. Claude had told muhammad it came from the new field sentence; only the silent replies at steps 2 and 4
did. Whether the options should be asked about first on that path is open and was not changed.

Open: Directive's line before "most helpful" says the person's message back. Not reworded; to be put to Manasa
with the three closings.

## Directive's own line before "most helpful" (muhammad approved)

Cause of the echo: the shared line says "respond to what they just said", and Directive's style file had nothing
for that moment while telling it to move on from feelings. Lolly's Directive threshold chat confirms the plan there
("Use these three steps whenever you catch yourself comparing"), and Manasa's call list asks for an acknowledgement
of the decision, outcome or next step, with Directive concise. Added to `style_directive.md`: "Before 'what feels
most helpful': name the decision or next step they reached in one plain sentence and what it gives them, in your
own words, never their message said back."

One Directive chat, the same person: "You're welcome, and you know how you want to approach your lead. From
everything…". Short, answers the thanks and names the decision; it does not say what the decision gives her, and
"you know how you want to" is still close to her words. Better than the echo, not all the line asks for.

In the same chat step 4 said its line and asked nothing after she had given the other reading already, with the
field's sentence back in place. So a stage's reply can still end without a question when the stage is already
answered; in the recheck chat the same step asked one new thing. Not traced further.

The standard before the framework is still the open fault of [[reply-decides-whether-to-ask-2026-12-16]]: nothing
here touches it.
