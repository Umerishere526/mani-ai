---
type: journal
date: 2026-12-10
tags: [journal, chat, offer, reply-fields, supportive]
summary: "After Tell me more, the goal line said 'makes them a bad daughter': code puts the model's purpose phrase after 'to help you', and the field's description spoke of the person as 'them'. The description now says the phrase is written as 'you'."
---
2026-12-10

# The offer's purpose phrase said "them" for "you"

Found in a Supportive chat Claude ran over Playwright with a scenario of its own (a daughter caring for her mother
alone; see [[automated-chat-run-in-visible-chrome-2026-12-09]]). After Tell me more, her fixed explanation showed:
"The goal is to help you examine the belief that asking for help makes them a bad daughter."

`greeting.explanation` builds the line as "The goal is to help you {purpose}", and the purpose is
`signals.offer_purpose`, written by the model. Its description read "what ABCDE would help them with, as a phrase
that follows 'to help you'": the model is told about the person in the third person everywhere, and nothing said
this one phrase is shown to them. The description now says it is said to them as "you" and "your", never "they" or
"them", and quotes her own goal line. `test_the_offer_purpose_is_written_to_the_person_as_you` in `test_reply.py`.

Seen once after the fix: "The goal is to help you explore whether needing a break makes you a bad daughter."

## Lesson

A field the model fills in that code shows to the person word for word needs its description to say so. The other
such fields are worth the same check: the reply's text and question are written to the person already, and
`request_open` and `notes` are never shown.

## Also from the two runs

- The chat scored about 8.8 of 10. "I'm not sure yet" at the last check was handled well: no push to feel better,
  one question about which part was uncertain.
- B said the whole belief as one question of about 60 words, for the third run today. It follows the rule and is
  hard to read.
- Twice today the offer came two questions after they said what they want, where the rule puts it in the next reply.
  One of the two questions, what the standard they feel they fail means to them, is called for; the other was a detour.
