---
date: 2026-12-04
summary: The client's "Our chat is out of control" test - "i am done" about a business partner got 988 and a question about ending her life, because our own field description listed "I'm done" among words to ask about; the list now follows V2 section 17.
failed:
  - "Tried listing ambiguous phrases (\"I'm done\", \"this is killing me\") in the own_life field as words that must get a safety question (2026-12-01); failed because the model asked it of a message plainly about a business partner, against V2 section 17"
---

# "I am done" read as suicide (2026-12-04)

Lolly, on the hosted build (main, 2026-12-03), Directive: a long message about a business partner who does not
deliver ended "the lies are sickening me. i am done". She got a 988 message, edited her message to explain, and
was then asked "do you mean you're done with this situation, or are you thinking about ending your life?".
Subject line: "Our chat is out of control".

## Cause

- `Safety.own_life`'s description told the model that "I'm done" and "this is killing me" after talk of something
  else are unclear and must get a question, and "never none with level none for such words". The model did what it
  was told. The same phrase is, elsewhere in our own rules, a wish to stop the chat (R95).
- V2 section 17 says the opposite: when the conversation already establishes the meaning, do not ask.
- The question put "ending your life" to her as one of two choices. V2's example is open: "what are you referring
  to?".

## Changed

- The field lists only words that are genuinely unclear, and says words about a job, a business or a partner mean
  that thing: none, no question. `test_words_the_conversation_already_explains_are_never_listed_as_words_to_ask_about`.
- `mani.md` now carries V2's four cases word for word (Decision 2, Part Two 17): no question because a word appears;
  none when the conversation already says what they mean; "what are you referring to?" when genuinely unclear; her
  direct question when warning signs build up, with her full list of signs. A first version of this fix said "never
  put ending their life to them as a choice", which V2 contradicts for accumulated warning signs.
  `test_when_a_safety_question_is_asked_and_how_follows_her_v2_protocol`.
- The safety-track line told Mani the conversation "stays on their safety to its end" while code lets an explanation
  end it; the line now says so.
- Five rules the safety section said twice are said once, which kept the prompt under 24,000.
- Dead code found by a read-only sweep and removed: `questions.ANSWERED`, `enforce.FORBIDDEN_WORDS`,
  `config_tables.get_prompt`, `TurnReply.corrected`, the chat-tester's "Call-now line added" label.
- Still phrase lists, in the field and in code (`danger.urgency`): muhammad's ruling of the same day is that Mani
  reads the whole message and no phrase triggers anything. Not yet done.
- Not changed: "I want to end it" with nothing that says what "it" is still gets one question (muhammad,
  2026-12-01).

## Checked, not changed

- Talha's question whether the safety track survives a clarifying edit: on this branch it does not. A message read
  as thoughts (988 shown), then edited to explain, returns to the ordinary conversation with nothing held
  (`test_an_edit_that_explains_words_misread_as_thoughts_leaves_the_safety_track`). That rests on the model marking
  the edit `clarified`. On main the edit kept the track, which is what she met.
- Which of her two messages first got 988 is not known: an edit deletes the text it replaces, and the hosted trace
  was not read.
- The goodbye ("I'm sorry I sent you a 988 message... Goodbye.") follows R95 (a typed stop gets a short goodbye, no
  question). Abrupt for someone angry at Mani's own mistake; left as it is.

See [[v2-safety-protocol-one-table-2026-12-04]].
