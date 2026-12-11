---
type: journal
date: 2026-12-10
apps: [backend]
tags: [journal, abcde, prompts, client-test]
summary: "manasa's Reflective tests of 2026-12-10 found E 'not sufficiently developed' and the ending repetitive; E ended on the first answer because its ready_when said 'believing it or not', and the closing replies were told to say what the person had just said."
failed:
  - "Tried proposing that E stay for one further reply; muhammad corrected it: a stage lasts as long as it needs, and a count is a gate. What ends E is where the person is (a belief feels true enough, or they do not accept one)."
  - "Tried telling E to put the part they accept together with what still holds 'as one belief in their words'; failed in the first live run because what still held was the old belief, so the new belief was 'I don't actually know what she thinks of me, but I still feel I have to keep proving myself'. The new belief keeps what is true and refuses the old conclusion."
  - "Tried ending the conclusion on 'what to do the next time the situation comes up', with 'the steps agreed' removed to stop the plan being listed again; failed because the step she chose belonged to another moment, so the conclusion reinforced the option she had turned down. Name the step they chose by its own moment."
  - "Tried quoting the new size limit from the main prompt alone (29,400); the reply that ends the framework has its own limit tied to it and was 26 over. Measure both before asking."
  - "Tried estimating the prompt's growth before measuring (about 28,600 characters); the measured need was 29,119, so the limit muhammad approved on the estimate had to be set 600 higher. Draft the wording, measure every style, then quote the number."
---
> Superseded 2026-12-11 — see [[absolute-rules-from-one-test-2026-12-11]] (E lasting as long as it needs, and a smaller belief when a feeling stays)

2026-12-10

# Stage E ended on the first answer, and the ending said everything three times

Same client email as [[fear-of-acting-read-as-thoughts-2026-12-10]]. Seen again on the branch in muhammad's run.

## E

At E she accepted half of the offered belief ("I don't actually know what she thinks of me") and said what still
held ("I have to keep proving myself"). The next reply left E for practical options. The belief she ended with only
appeared four replies later, as her answer to what was most helpful.

The cause was one line: E's `ready_when` was "They have responded to it, believing it or not", so the rule "never
press a doubt: make it smaller" never got a turn.

Her threshold chats treat two doubts differently, and we only did the first:

- a real risk from someone else ("He doesn't like anyone pushing back"): the risk is acknowledged, they need not
  accept the belief, and E goes on (workplace chats, one reply);
- a doubt about themselves ("why would i not pick bad next"): MANI answers the doubt, and when they still reject
  the belief it offers a smaller one and says they need not fully believe it yet (personal chats, three replies).

Check `backend/docs/specs/` and the threshold chats together: the workplace chat alone would have cleared the
behaviour she marked down.

## "Not sure" inside the framework

muhammad's rule, 2026-12-10: offer what the stage needs as a possibility built only from what they already said,
and go on if they are still not sure; at A or B there is nothing to go on with, so the framework is not the way in.
Her documents never have MANI supply an answer of its own: they ask a simpler question, put the person's own words
in front of them (specification, section 17, D and E), or move on.

## The ending

Her own chats close with the same three replies ours do, so the sequence stayed. What differed was the content: our
takeaway was told to "say what they now have, built on what they found most helpful", which produced her answer said
back, and the conclusion said it a third time. Her takeaway is one short sentence in new words; her Reflective
workplace conclusion skips what was learned and starts with what to practice.

A code check on repeated wording was not tried again ([[echo-check-rewrites-made-restating-worse-2026-12-06]]).

## The prompt keeps growing

27,200 on 2026-12-09, 27,650 after the safety wording, 29,200 after this. A fourth example is allowed in a style's
`## abcde` section for her smaller belief. The pass for repetition in the prompt is overdue.

None of this had been seen in a live chat when this note was first written.

## The same day's runs

Five runs in the chat-tester over Playwright (see [[automated-chat-run-in-visible-chrome-2026-12-09]]) corrected two
of the rules above, both listed under `failed`. After the corrections: on her exact E message MANI stayed and offered
"I can be capable without taking on every extra assignment"; "I'm not sure" at C got a possibility from her own
words; the conclusion named the chosen step, and added none when the options were declined. Her relationship chat
and her safety chat each passed once, the safety chat with `user3`, an account paused before. The limit is 29,450.

Still open: a goodbye after "I have what I need" names no Library exercise; under a restriction every reply is the
same fixed 911 text, so the alternatives she praised (text, the 988 chat) are not offered; in a new conversation the
question after a restriction is asked without MANI knowing what the restriction was for, and it apologised for
asking. Openings still say their answer back now and then.
