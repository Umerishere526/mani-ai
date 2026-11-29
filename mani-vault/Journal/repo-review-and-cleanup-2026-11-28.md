---
summary: "A full review of the repo (approaches rated, harness, docs, data, bugs) and the clean-up that followed: a privacy leak, sixteen bugs, an eval that scored the wrong text with a self-judging model, the client's emails filed, the docs given one history"
failed:
  - "Tried proving each style with MANI_TEST_STYLE alone; failed because the whole-turn fixture opened every conversation as Supportive, so about 60 of 66 turn tests ran one style three times"
  - "Tried the eval with the chat's own model as judge; failed because it graded its own replies, and it scored a joined text the person never reads (questions and dashes code removes)"
  - "Tried trusting the scripted model's call id in integration tests; failed because it named no llm_calls row, so every trace written through the route failed its foreign key and the warning was swallowed"
  - "Tried calling the digest's superseded-whole test broken because it skips lines with a parenthesis; failed because the parenthesis after the link is how a note says only part is superseded, so the test was right"
---

2026-11-28

# Repo review and clean-up

muhammad asked for every approach in the backend and chat rated, the harness reviewed, and the repo made standard.
Five read-only agents read the code, the tracking, the harness, the docs and data, and hunted bugs. The ratings, the
harness review and the build are in the approved plan (`~/.claude/plans/zazzy-foraging-sketch.md`); what was decided
is in PORT-STATUS. This note keeps the lessons.

## What the review found that nobody had seen

- **A privacy leak.** The retry rows of `admin.llm_calls` and the rate-limit error kept the provider's message whole,
  which can quote what the person wrote; the 2026-11-06 decision forbids it. A test reproduced it before the fix.
- **The facts said "This is their message 1" on long chats.** The count ran over the trimmed window, so once the
  window dropped its oldest messages the offer floor blocked every offer. Worse than the undercount the audit named.
- **An offer the facts invited and code refused** after a lead-in lapsed: the lead-in went out with no buttons.
- **The eval measured the wrong thing** (see failed). The new judge restarts the baseline: 117 of 154 rules, gate 3.30.
- **The git index held a layout that no longer existed**, and the live chat code was untracked.

## Filing the client's emails

The 2026-11-25 handoff (from the mbox export) went into `docs/client/messages/` by script, verbatim, with every
source line checked present (8,466 lines, none missing); email addresses were left out, screenshots transcribed. The
handoff's issue map and gaps list became R135 to R167, sources added to 31 restated rows, conflicts and owed answers
recorded. The handoff folder was deleted; the backup is `../mani-backups/pre-cleanup-20261128.tgz`.

## The pattern, for muhammad to weigh

The handoff's own read, which the scorecard bears out: across fifteen client chats the same classes return
(questions repeated, recovery that changes only wording, facts moved between people, the framework aimed at the wrong
thing). Lolly: "MANI does not simply have a memory problem. She has a problem with using the conversation's history to
decide what to say next." Under the patch limit that is a design question, not more prompt rules. Main keeps people
and events as fields and checks a reply after it is written (`enforce.py`, `check.py`); both are known gaps here.
Before more prompt rules for these classes, read [[transcript-is-the-memory-2026-10-13]] and
[[client-list-in-the-prompts-2026-11-27]].

## The harness

- **The session digest was silently cut.** A hook's output is capped at 10,000 characters per command, and the digest
  stopped at 9,000, so 15 decisions in force and 104 failed approaches never reached a session. The fix pages the decisions:
  one hook command per page, each under the cap (58 decisions on two pages); the failed approaches still show only
  the newest 44. `.claude/hooks/` and `settings.json` are write-protected for Claude, so
  it went to muhammad as a patch (`../mani-backups/harness-2026-11-28.patch`).
- **`check.sh` never ran eslint**: `ls a* b* >/dev/null` exits 1 when either pattern matches nothing. `compgen -G`
  tests one pattern at a time.
- **CI** (`.github/workflows/backend.yml`) runs ruff, the database suites, the seed and the suite per style against a
  throwaway Postgres with dummy keys. The seed step doubles as the check that the database is reachable: without one,
  the integration tests skip and the run would pass on unit tests alone.
