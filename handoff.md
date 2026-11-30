# Handoff: chat quality work, 2026-11-25 session

Worktree `/Users/mac/Desktop/mani-ai-overseer`, branch `feat/overseer-and-style-writers`, HEAD `196f7e5`. Nothing
uncommitted except this file. muhammad merges; never push, merge or open a PR.

## 1. The goal

Make Mani's chat replies feel like a person who hears them, in every style (Directive, Supportive, Reflective), without
breaking what muhammad says already works ("it is working amazing, the response, the question everything. please don't
change that"). This session took on, in order:

1. Three problems from muhammad's two Reflective chats, for every style:
   - feelings or guesses stated as fact;
   - questions that ask for what they already told;
   - stage lines ("A is for…") in the wrong places.
2. Directive moving to a solution before understanding the person ("if it follows the same cadence as supportive and
   reflective with be direct and concise or issue will be resolve"). Supportive and Reflective were not to change.

## 2. Current state

- **(1) is built and tested**, and a blind reading was done:
  - stage lines are fixed in code: 0 of 106 replies with two;
  - re-asks fell in Reflective but not to zero;
  - feelings are partly fixed.
- **(2) is built and tested**, and a blind reading was done.
  - Directive's first unasked help in the birthday story moved from reply 4 to after the set. 2 of 3 Directive pairs
    are better.
  - The brother story is worse: it offered the set at reply 3, took the wrong belief, and Mani wrote E.
- **Waiting on muhammad, asked and not yet answered:** two items from the final review of (2), both his approved text or
  his record (see Next step). The plan's work folder `.superpowers/sdd/2026-11-25-directive-takes-the-same-steps/` is
  kept until he answers, then deleted.
- The backend (:8000) and chat-tester (:8501) of this worktree are **stopped**. To run them:
  - `cd backend && source /Users/mac/Desktop/mani-ai/backend/.venv/bin/activate && fastapi dev main.py`
  - `cd chat-tester && source /Users/mac/Desktop/mani-ai/chat-tester/.venv/bin/activate && streamlit run app.py`
- Suite: 717 passed, 11 skipped. The prompts are seeded into the local Supabase, which both checkouts share.

## 3. Active files

- `backend/content/prompts/mani-chat.md`: the shared writer prompt. Relevant parts: §3.1 (feelings), §3.8 (when an
  idea may come), "A practical suggestion", §6.1 (stage lines, other aspect).
- `backend/content/prompts/overseer.md`: the checker. Relevant parts: the Style section, "No labeling", the circling
  rule.
- `backend/content/prompts/voice-directive.md`, `voice-supportive.md`, `voice-reflective.md`: wording only, per the
  one-root decision.
- `backend/content/prompts/verifier.md`.
- `backend/content/frameworks/abcde.md`: the B question list, line 136.
- `backend/mani/chat/check.py` (`one_stage_line`), `turn.py` (`_apply`), `facts.py` (framework guide lead-in,
  `CONFUSED_FACT`).
- `backend/tests/unit/test_prompts.py`, `test_check.py`, `test_turn.py`, `test_facts.py`.
- `backend/PORT-STATUS.md`, "Decisions in force".
- Specs:
  - `docs/superpowers/specs/2026-11-25-stage-lines-aspects-and-guesses-design.md`
  - `docs/superpowers/specs/2026-11-25-directive-takes-the-same-steps-design.md`
- Plans: the matching files in `docs/superpowers/plans/`.
- Reviews:
  - `docs/reviews/2026-11-25-stage-lines-aspects-guesses-live-test.md`
  - `docs/reviews/2026-11-25-baseline-blind-reading.md`
  - `docs/reviews/2026-11-25-one-bar-for-unasked-help-live-test.md`
  - the blind readings and transcripts beside them.
- Journal (`mani-vault/Journal/`):
  - `verifier-and-questions-2026-11-25.md`
  - `stage-lines-and-feelings-live-test-2026-11-25.md`
  - `one-bar-for-unasked-help-2026-11-25.md`
- Replay tools (scratchpad, may be cleared): `/private/tmp/claude-501/-Users-mac-Desktop-mani-ai/1ac90161-01af-4ef7-ac75-c9cdbebcac01/scratchpad/replay/`.
  - `drive.py`: start / say / show through the chat-tester client, run from `chat-tester/`.
  - Person files for the friend, brother and birthday stories.

## 4. Changes made

**Problem (1), commits up to 7ece218, then reviews 55e89e4 and 299037b:**
- Code keeps only the stage line of the stage the set reaches: it removes any other where it stands and writes the
  reached one at the top if missing (`check.one_stage_line`).
- The writer, overseer and verifier ask from another aspect or another person's point of view, never for what the chat
  holds. A later stage's question before D is allowed.
- muhammad's three feeling principles are in §3.1:
  - name back the feeling they named, in their word;
  - offer a reading tentatively only when the feeling is unclear;
  - don't interpret when nothing needs it.
- Example lines that stated unnamed feelings were rewritten (his rewrites).
- Directive may ask a two-part question about one thing, "if it makes sense but not always".
- "what?" gets a short plain re-ask.
- Decisions in force were recorded for each of the above.

**Problem (2), commits 4a57465..196f7e5:**
- One bar for unasked help, word for word in `mani-chat.md` §3.8, `mani-chat.md` "A practical suggestion" and
  `overseer.md` "No labeling": "what happened, what it is doing to them, what it means to them and what they want".
- Directive's file gained two example lines:
  - "You said you dread Monday mornings. What goes through your mind when you picture walking in?"
  - "You feel you have to say yes. What do you think would happen if you didn't?"
  - and "don't copy their shape every time".
- A new decision in force records it. Two tests hold it.

## 5. What failed and why

| Wrong assumption | Ruled out by |
|---|---|
| A prompt rule can stop Mani re-asking for what they told it | The fourth round of prompt fixes ("ask from another aspect") still left 4 re-asks MANI caused in six chats. The patch limit has tripped: the fix is in how the set starts and moves, not another line |
| Fixing the three surface problems would raise the scores | The baseline of muhammad's original chats scored the same (4–5). What holds the score down is older: the wrong belief taken through the set, E written by MANI, and the "What do you make of X next to Y" formula |
| Directive's rushing could be fixed in Directive's own file and the overseer's Directive drift line | It breaks the decision that a voice file holds only wording and that advice is not a style matter. The real cause was shared: the overseer's bar ("said back what they are going through") was lower than the writer's |
| An example line muhammad approves is safe to put in | "What would it say about you" is on the shared Avoid list, and "You said" is a word the writer is told to leave out. Both reached approved text. Grep the Avoid lists and Habits before showing him a line |
| "Directive is one question per reply" | muhammad: a two-part question about one thing is allowed "if it makes sense but not always" |
| "Never ask about known things, even from another angle" | muhammad: if you have to ask, ask from a different aspect or another person's point of view |
| A softer feeling word ("That sounds disappointing") is fine | It still names a feeling they didn't name. Offer it only as "I wonder…" |
| The leading B question is MANI's habit | It comes from the client's ABCDE question list (`abcde.md:136`, "What did it seem to say about you?") |
| Matching muhammad's chat by its first message finds his chat | It caught the replay that started from the same message. Take the earliest thread |

## 6. Next step

1. **Get muhammad's answer on the two open items** (exact text was shown to him):
   - Directive examples: put the setup outside the quote. "Staying with a feeling they named, after they said they dread
     Monday mornings: "You dread Monday mornings. What goes through your mind when you picture walking in?"" and "Asking
     what it means to them, after they said they feel they have to say yes: "You feel you have to say yes. What do you
     think would happen if you didn't?""
   - The older decision "The chat's job in every style…": change "not before Mani understands what this is like for
     them" to "not before Mani understands what happened, what it is doing to them, what it means to them and what they
     want".
   - On approval: edit, reseed (`python scripts/seed.py`), run the suite, commit by path, then delete the plan's work
     folder.
2. **Then the parked design discussion** (brainstorming), as three pieces in this order:
   - (a) the wrong belief taken through the set. The last open question to muhammad was "In the friend chat, what was
     the thought that kept you stuck? And in the brother chat?", and it is unanswered;
   - (b) how the set starts and moves, so A and B stop re-asking;
   - (c) E written by MANI.
   - Before proposing, check the journal's failed approaches: filling in already-answered stages at the start of a set,
     and recaps of each stage.
3. **Raise with muhammad, not fixed:**
   - `abcde.md:136`'s leading B question (the client's file);
   - the set offer stating the belief and its cost as fact;
   - the overseer passing a reading said twice in a row;
   - the chat closing after one practical step without the feelings question;
   - `mani-chat.md:855` "if enough context exists" pulling against "give it in that reply";
   - from earlier, never approved: PORT-STATUS lacks a verifier decision, and its overseer-failure paragraph was
     reversed by c203578.
4. **Deferred minors:**
   - `mani-chat.md:48` names three of the four things;
   - the Directive test doesn't check for "say about you";
   - two Directive examples say "picture".
5. Unanswered offer from early in the session: update `mani-vault/Journal/context7-slugs-checked-2026-11-19.md` in
   `mani-ai` with the new Next.js ranking.
