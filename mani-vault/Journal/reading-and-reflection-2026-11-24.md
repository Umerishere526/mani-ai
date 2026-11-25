---
type: journal
date: 2026-11-24
tags: [journal, overseer, reading, abcde, writer, review]
summary: "The overseer keeps a two-layer reading of the person (what they said, what is underneath); a guess becomes theirs only when they take it up after Mani says it back, and the offer waits for it."
failed:
  - "Tried the writer marking its own guess at the belief confirmed; failed because it built on a guess he never took up and bent his reason into its theory"
  - "Tried deleting the code stock-phrase check in favor of the overseer's prompt list; failed because 'where does that leave' got through twice"
  - "Tried asking whether a guess was right after saying it back; not built, because the next message is the answer and the yes/no is the coaching shape muhammad ruled out"
---

2026-11-24

# The reading: what they said, and what is underneath

Design: `docs/superpowers/specs/2026-11-24-reading-and-reflection-design.md`. Part of [[overseer-and-style-writers-2026-11-24]].
Tested live in [[live-test-reading-and-voices-2026-11-24]].

## Why

muhammad's live Directive chat (a man whose friends have not been in touch, afraid the friendships will end) failed two ways.

- **The wrong issue.** The writer marked its own guess at the belief as confirmed and built on it. It bent his reason
  ("I work late and I don't want to disturb them") into its own cause ("believing you'll end up strangers is what stops
  you texting"). He had to correct it several times.
- **Wording he had to ask about.** "Where does that leave you on the idea" and "How is holding onto it working for
  you?" drew "what?". The stock-phrase check had been deleted on this branch, so the phrase got through twice.

His definition of the issue: an unproven belief that the friendships will end, started without solid proof. It may turn
out true, and then Mani handles it differently. The friends have not reached out, and he has not either.

## What was built

- The overseer returns a reading each turn: what they said in plain words with their own reasons, and what is
  underneath as guesses, each resting on a quote of their words. Code keeps the list in the thread's record, checks the
  quote appears in their messages, and drops a guess with a made-up quote.
- A guess is settled (`fits`) only after Mani said it back and their next message takes it as theirs: building on it,
  giving more of it, answering inside it. No yes is needed. A belief their own quoted words already state needs no
  confirming. A correction always wins and goes to the rejected list.
- The writer says a guess back once, tentatively, with no yes/no question. It no longer grades its own guess.
- Code refuses an offer of any set until a belief stands at `fits`. The set's B stage says back that belief.
- Two new overseer checks send a draft back: it rewrote their reason or built on an unsettled guess, or the person
  would have to ask "what?". A short "what?" from the person is detected by code and both agents are told to ask the
  same thing again in plain words.
- The stock-phrase and repeated-opening check is back in code. Code forces the send-back, and the overseer's prompt
  keeps its own list as well.
- D asks about the proof in their own situation and never tells; E is balanced, not positive. If D shows the belief
  is true, Mani says so plainly and stays with it.

## Lessons

- The judgment that failed cannot be left with the agent that failed. A writer that writes the guess and grades it
  will confirm itself. The reading sits with the overseer, and code stores it and acts on the facts.
- A prompt list is not a guarantee. Where a phrase must never go out, code checks it. The overseer's list and code's
  list do different jobs: the list in the prompt keeps the reviewer from reading the line as fine.
- A correction must never be lost to a quote check: a new entry answered `corrected` goes to the rejected list even
  when its quote fails to verify.
- Examples in a prompt get copied. The scenario that triggered the test appears only in the design and the test, and
  the prompts use other situations (a sister who stopped calling, a coworker). Review rounds caught three examples
  that were still too close to the test scenario.
- The "don't worry" stock pattern may catch an ordinary "don't worry about the dishes"; watch it.
