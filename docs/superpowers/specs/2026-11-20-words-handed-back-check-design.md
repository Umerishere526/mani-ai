# A check in code for words handed back

Date: 2026-11-20. Size: a small change. Approach chosen by muhammad, 2026-11-20 ("go with A"), after round 3.

## Why

Saying the person's words back has had three rounds of prompt work (the therapist prompt, explicit rules, and removing
its causes in the reply frame, the examples and the working picture) and seven chat models. Hearing stayed at about 6
([round 3](../../reviews/2026-11-20-review-set-round-3.md)): "So it's not X, it's Y", lists of their details and their
phrases quoted back, even in a reply that promised to stop. The model cannot hold the rule on its own; code can see the
copy.

## The how

- **The check** (a new `backend/mani/chat/echo.py`, plain code, no model): a chat reply hands their words back when its
  text has
  - a run of 6 or more words copied from one of their last three messages (lowercased, punctuation ignored), or
  - a sentence that opens with "So " or "So," and then uses 3 or more words in a row from those messages, or
  - "it's not … it's" / "it isn't … it's" / "not … but" built on their words (3 or more words of theirs in it).
  It returns the copied words it found, or nothing.
- **Not checked:** a reply that starts a set or answers a stage (its filled-in lines and stage answers may use their
  words), a lead-in (`action: offer`, which names the belief), a turn held for safety, and Show me how's walk-through.
- **One rewrite.** When the check finds words handed back, the turn asks once more with the same messages and a note
  after them: "Your draft said their own words back to them: "<the copied words>". Write the reply again without saying
  back what they said; keep its step, its route and everything else." The second reply is used whatever it says; it is
  not checked again. If the second call fails, runs out of the turn's budget, or comes back empty, the first draft is
  sent. A turn never fails because of the check.
- **Budget.** The rewrite runs only while the turn's model budget (`CHAT_BUDGET_SECONDS`, 65 s) still has a full attempt
  left; otherwise the first draft is sent. Every wait on a turn stays under 90 s.
- **Records.** The rewrite is a second chat row in `admin.llm_calls`; the turn's trace notes that it was rewritten and
  the copied words' length (never the words: no conversation content in a trace).

## Decision in force it changes

"One model call per turn" gains: "plus one rewrite when code finds the person's words handed back". The earlier
redraft loop (2026-10-12) was dropped for latency (effort high, up to three calls, median 12.6 s); this one is a single
rewrite at most, on flagged turns only. Round 4 measures how often it fires and the time it adds.

## Tests

Unit tests for the check (a copied run of six words is found; five is not; "So it's not the roundabout, it's…" built on
their words is found; a reply starting a set, a lead-in and a held turn are not checked). Integration tests with a
scripted model: a flagged reply is rewritten and the second text sent; a failed rewrite sends the first draft; an
unflagged reply makes one call.

## Then

Round 4 of the review set in the browser (about $0.35 with the rewrites), asked for before it runs, which also checks the
two fixes from round 3 (the empty-answer retry and Show me how) and the prompt lines for the other four failures, if
muhammad approves them (D given room and E theirs, the two truths together, no unsafe practical advice, "I already said"
answered with sorry).

## Left to the builder

The exact matching of runs, the note's wording, and where the check sits in `turn._turn`.
