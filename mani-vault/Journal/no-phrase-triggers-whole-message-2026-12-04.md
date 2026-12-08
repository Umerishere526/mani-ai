---
date: 2026-12-04
summary: muhammad's ruling after the client's "Our chat is out of control" - Mani judges the whole message and its intent in the whole conversation; the word check is out of code, the safety fields quote no phrase, evals are deleted, and a second review of PR 66 is fixed.
failed:
  - "Tried a word check in code that picks 988 or 911 for a message no model read (2026-12-04, morning); removed the same day because code cannot read meaning: 'why would i kill myself over that' would have got 988 during an outage"
  - "Tried fixing 'I'm done' by moving the phrase from a list of words to ask about into a list of words not to ask about; failed as a design because it is still a phrase list and still teaches matching (muhammad, 2026-12-04)"
  - "Tried a dictionary edit with str.replace on a key that two sections share ('colReason'); it rewrote both, and only the type check caught it"
---

# No phrase triggers a safety response (2026-12-04)

Follows [[im-done-read-as-suicide-2026-12-04]] and [[v2-safety-protocol-one-table-2026-12-04]].

## The ruling

Mani understands the complete message: what they are saying, why, and what it is about in the whole chat. It never
looks for a phrase and jumps to a conclusion. Hard checks that can put a danger pop-up or a number in front of
someone are removed from code and from the prompt.

## What changed

- `danger.urgency` takes no message. When no model reads one (an outage, a limit, a restriction with no host), the
  words follow only what the conversation had already established. `pause.tells_of_an_emergency` is gone.
- `Safety.own_life`, `self_harm`, `clarified`, `resolved` and `says_safe` describe meaning and quote no phrase.
  `unclear` keeps the client's own list of unclear answers (V2, Decision 3), and the prompt keeps her two example
  questions: those are what Mani says or what counts as an answer, not triggers.
- Known cost, accepted by muhammad: a first disclosure that meets an outage or the minute's limit gets the plain
  text with no number, and one past the day's limit (300) is refused unread. Reading over-limit messages with the
  model would close that gap and remove the cap on spend per account; not done.

## The second review of PR 66 (six findings confirmed, one moot)

- A danger the client gives no return question for (a threat to someone else) is no longer recorded as asked about;
  that record had walked the conversation into the safety track.
- Words explained as misread on return mark the restriction reassessed.
- A danger of another kind told during a restriction gets its own words whatever its rank (`danger.same_kind`).
- Whether a turn is restricted is decided once, on the read, and carried to the write (`runner._Request.during_pause`).
- A fixed reply with a help line added still counts as unread, so a retry runs the turn.
- "hope" and "hoping" are one word to the echo check.
- The eval reading `corrected`: moot, evals are deleted.

## Still open, seen on the way

- After a return that stays unclear, the conversation is put in the safety track whatever the danger was, and the
  track's line speaks of their own life. Right for thoughts; misleading after danger from another person.
- A stored reply from before this deploy (the older fixed texts) is not recognised as unread on hosted data.
  Recognising it would be backward compatibility, which needs muhammad's word.
- The fifth-message floor on the offer stays (muhammad, 2026-12-04), against V2 Part Four 3.
- `web/` type check reports four `PageProps`/`LayoutProps` errors that predate this work (generated route types
  are missing until a build).

## The third review of PR 66 (nine findings)

Fixed, each with a test that failed first:

- A retry of the message that restricted the chat brings the restriction and its pop-up back with the stored reply.
- A settled 911 emergency no longer marks the conversation for good: the fixed words follow an emergency only while
  the turn is held for safety (`danger.urgency`).
- A 911 emergency told during a timed restriction keeps 911 leading until it ends. The pause keeps a flag
  (`chat_pauses.emergency`, migration `20261204120000`); reclassifying the pause would have taken the question about
  their own safety away on return.
- A style tapped in a conversation begun during a restriction is kept.
- `crisis_until_resolved` is checked at startup.
- PORT-STATUS no longer names `IN_DANGER`, `RETURN_CHECK_REPLY`, `CRISIS_REPLY`, `TROUBLE_REPLY`, `pause_reply`.

Not changed:

- "I was misread" lifting a restriction for a plan (finding 4). The review reads it as breaking "a plan is never
  undone by saying it was not meant". It is the client's own exception (Lolly, 2026-12-04: a clearly established
  misclassification should not cost 24 hours), behind a setting that is off until her clinical review. Applying
  worry.step's check would make the setting do nothing, since every restriction rests on a plan or worse.
- Older fixed texts on hosted data (finding 7): backward compatibility, muhammad's call.
