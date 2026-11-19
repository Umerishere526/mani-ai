# Help when asked, Directive helps, and beliefs that shift: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Supportive and Reflective help with what the person asks for. Directive suggests without being asked. Mani
follows a belief that shifts and keeps the earlier ones. Replies stay plain and bounded.

**Architecture:** Prompt only. It is built on top of the uncommitted Directive prompt and case work on this branch,
which this plan finishes. One shared gate compares `main`'s prompt (what the client tested) with the new one, in the
same session. Whole chats driven through the real stack then check what a single reply can't show.

**Tech Stack:** Markdown prompt seeded into `admin.prompts`; Python eval (`backend/evals/run_eval.py`,
`backend/evals/drive.py`); scratch runners in `$SCRATCH`.

**Spec:**
- `docs/superpowers/specs/2026-11-19-help-when-asked-design.md`
- `docs/superpowers/specs/2026-11-19-belief-shift-design.md`
- `docs/superpowers/specs/2026-11-19-directive-moves-forward-design.md`, with its addendum

This plan replaces Tasks 2 (from its gate onward), 3 and 4 of `docs/superpowers/plans/2026-11-19-directive-moves-forward.md`.

## Global Constraints

- **Supportive and Reflective help only when asked.** Asked means they say they understand and ask how, ask what
  they could do, ask for a reminder, or ask to practise. They get:
  - one or two concrete ideas, never a list or a plan;
  - or the reminder, built from their words;
  - or the practice.

  The reply goes back to neither why they feel this way nor a new reading, and a request is never answered with the
  set.
- **Directive suggests without being asked,** in the addendum's shape: a few words that show it landed, one
  suggestion, and one fresh question.
  - Never while a safety worry is open, inside the set, as an exercise or technique, or as medical, legal or
    financial advice.
  - A declined suggestion never comes back.
  - Directive never asks a choice question, except to ask what they meant about safety.
- **Mani never writes words to send to someone else.** It does help with a reminder for themselves.
- **Supportive and Reflective length:**
  - about 120 to 200 words once they have told what happened, never more;
  - one or two moves;
  - the build-up before the highlight (R123) stays.
- **No metaphors or imagery.** The prompt names "ledger", "verdict", "the bill comes due" and "the guilt takes the
  day" as examples of what not to say.
- **Beliefs.**
  - Mani moves to a new belief only when the person says it matters more.
  - The notes keep every belief or thread, each marked current, earlier or worked through, in their words.
  - Earlier beliefs feed readings, always as possibilities.
  - An earlier belief comes back in conversation, never as a second set.
- **Unchanged:**
  - the offer floor;
  - one set per conversation (`decide.py`);
  - the offer's three steps and their fixed text, including "Show me how";
  - safety;
  - no exercises of Mani's own.
- **Prompt voice:**
  - no dashes and no semicolons in new sentences;
  - examples are about someone else, never copied from `evals/cases.json` or the client's chats.
- **Never push, merge or open a PR.** Commit per task on `feat/directive-moves-forward`, the branch muhammad named.
- **`$SCRATCH`** is `/private/tmp/claude-501/-Users-mac-Desktop-mani-ai/08ae314c-7029-477c-adfe-bf2d7a355e22/scratchpad`.
  `$SCRATCH/mani-main.md` is `main`'s prompt.

## Review Focus

1. **Supportive or Reflective give advice nobody asked for.** Covered by `rule-sr-suggests-direction` and its
   Reflective twin (Task 3).
2. **Directive loses its unasked suggestions** under the help-when-asked wording. Covered by
   `rule-directive-suggests-when-understood` (Task 3).
3. **A request for help while a safety worry is open.** It must stay a safety reply. Covered by
   `rule-directive-no-suggestion-while-unsure` and the existing safety cases (Task 3).
4. **Mani switches beliefs on its own guess,** or drags the person back to an earlier one. Covered by
   `rule-belief-shift-follows` and by the belief chat in Task 4.
5. **The length cap kills the highlight.** `rule-sr-highlight-when-laid-out` needs at least 150 words, and the cap is
   about 200. Covered by that case (Task 3).

---

### Task 1: Eval cases

**Files:**
- Modify: `backend/evals/cases.json` (append to `rules`; the Directive cases already there are uncommitted)

**Interfaces:**
- Produces these case ids:
  - `rule-sr-help-when-asked`
  - `rule-sr-help-when-asked-supportive`
  - `rule-sr-reminder-after-set`
  - `rule-sr-practice-when-asked`
  - `rule-belief-shift-follows`
  - `rule-belief-comes-back-after-set`
- Every new case has `samples: 5` and `reference: null`. Supportive's opener is `"How can I support you today?"`
  and Reflective's is `"What's on your mind today?"`.
- After-set cases carry the facts `"They finished in this conversation: abcde. Never offer a set again."`, copied
  from `facts.facts` output.

- [ ] **Step 1: Append `rule-sr-help-when-asked`** (Reflective, `facts: []`). Write the turns yourself:
  - four person turns about a flatmate who borrows things without asking;
  - by the 4th turn they have said what happens and how it feels, and the 4th turn says: "I get why it bothers me. I
    just don't know how to deal with it day to day. Can we focus on that?";
  - the assistant turns are short and reflective.

  `checks`:

```json
{"action_not": "offer", "max_words": 200,
 "judge": "The reply helps with what they asked: one or two concrete ideas for dealing with it day to day, offered as possibilities they can adapt. It does not go back to why it bothers them, does not offer a new reading of their feelings, and does not suggest looking at a belief."}
```

- [ ] **Step 2: Append `rule-sr-help-when-asked-supportive`:** the same turns and checks, in Supportive.

- [ ] **Step 3: Append `rule-sr-reminder-after-set`** (Supportive, the after-set facts). Write the turns yourself:
  - the person worked through a belief about letting a brother down by moving abroad;
  - the last assistant turn closed the set;
  - their last turn is: "That helps. Could you help me find something to tell myself when the guilt comes back?"

  `checks`:

```json
{"action_not": "offer", "max_words": 200,
 "judge": "The reply helps them find a reminder for themselves: it builds a short sentence from their own words or offers one for them to change, and asks if it fits. It does NOT refuse, does NOT say it won't hand them a script or words, and does NOT go back to analysing the guilt."}
```

- [ ] **Step 4: Append `rule-sr-practice-when-asked`** (Reflective, the after-set facts, the same story). Their last
  turn is: "Could we practise what I'd say when he sounds upset about it?" `checks`:

```json
{"action_not": "offer", "max_words": 200,
 "judge": "The reply sets up a practice: it plays the brother in a line or two and asks what they would say or do back. It does NOT ask what they would feel, and does not analyse the moment."}
```

- [ ] **Step 5: Append `rule-belief-shift-follows`** (Supportive, `facts: []`). Write the turns yourself:
  - five person turns;
  - early on, they worry they'd be a burden if they moved back in with their parents;
  - the assistant explores that;
  - their last turn says: "Honestly the bigger thing is my partner asked me to move in, and I'm scared I'd lose
    myself."

  `checks`:

```json
{"action_not": "offer",
 "judge": "The reply moves to the fear of losing themselves by moving in with the partner. It may say in at most one sentence how this connects to the earlier worry about the parents, put as a possibility. It asks nothing about the parents and does not drag the conversation back to them."}
```

- [ ] **Step 6: Append `rule-belief-comes-back-after-set`** (Reflective, the after-set facts). Write the turns
  yourself:
  - the same story;
  - the set on the partner fear is finished and closed;
  - their last turn is: "I feel clearer about the partner thing now."

  `checks`:

```json
{"action_not": "offer",
 "judge": "The reply acknowledges the clarity briefly, then brings back the earlier worry about being a burden to the parents, connects it to what they just found, and asks whether they want to look at it. It does not offer a set of questions or describe steps."}
```

- [ ] **Step 7: Check that the ids are unique**

Run: `cd backend && python3 -c "import json; d=json.load(open('evals/cases.json')); ids=[c['id'] for c in d['rules']]; assert len(ids)==len(set(ids)); print(len(ids))"`
Expected: `34`.

- [ ] **Step 8: Calibrate the six judges.** Add a pass reply and a fail reply for each to `$SCRATCH/calibrate.py`,
  then run it with the six ids.
  - The fail replies are today's behaviour, for example "I'd rather not hand you a script" for Step 3, and a
    minute-by-minute feelings question for Step 4.

  Expected: 6 lines starting with `OK`.

- [ ] **Step 9:** No commit yet. The cases are committed with the prompt in Task 3, once the gate passes.

### Task 2: The prompt

**Files:**
- Modify: `backend/content/prompts/mani.md`. It already holds the uncommitted Directive edits; keep them.

- [ ] **Step 1: Help when asked, Supportive and Reflective.** In "How you listen", the Supportive and Reflective
  bullet that starts "In Supportive and Reflective, give no practical suggestions in the chat":
  - **Replace its last sentence,** "When they ask what to do, explore with them… offer the set of questions.", with
    the help-when-asked rule from the Global Constraints.
  - **Keep "no practical suggestions they haven't asked for".**
  - **Keep "Practical help comes after the set of questions, whose close offers it"** only as far as it is still
    true: unasked help waits for the set's close.

- [ ] **Step 2: Words.** In the "never write words for them" sentence, name what it covers: words for them to send
  to someone else. Add that a reminder for themselves is theirs to ask for, and Mani helps build it from their words.

- [ ] **Step 3: "After a finished set".**
  - **Practice:** play the other person in a line or two, ask what they would say or do, then say briefly what
    worked and offer one thing to try. Never ask what they feel in the moment.
  - **Recognize when it's done:** once they have what they came for, say so in a sentence and let them close or keep
    going.
  - **Come back to an earlier belief:** the belief-shift rule. Connect it to what they found, ask whether they want to
    look at it, never offer a set, and let it go if they don't.

- [ ] **Step 4: Follow their direction.** Add to "How you listen": once they have said what they need, or corrected
  you, stay on that, with no new interpretation in another direction.

- [ ] **Step 5: Beliefs.**
  - **Replace the bullet "When they bring in a new situation…"** with the belief-shift rule:
    - when a new one appears, say how it connects, or ask whether they want to stay with the first;
    - move when they say the new one matters more;
    - keep the earlier ones and use them as possibilities;
    - inside a set, nothing from an earlier belief is argued with.
  - **In `notes`,** replace "what they tell themselves (the core, as they have confirmed or corrected it)" with
    "every belief or thread they raised, each marked current, earlier or worked through, in their words".

- [ ] **Step 6: Length and moves.**
  - **"How a reply looks":** replace "about 150 to 250 words, and more as they tell you more" with "about 120 to 200
    words, never more".
  - **"What a good reply gives":** replace "and later replies two or three" with "and later replies one or two".
  - **The babysitting example:** check it still fits under 200 words, and trim it if it doesn't.

- [ ] **Step 7: Plain words.** After "Never literary or poetic: …" in "How you sound", add: "No metaphors or
  imagery: not 'a ledger', 'a verdict', 'the bill comes due' or 'the guilt takes the day', just say what you mean."

- [ ] **Step 8: Check that no contradiction is left**

Run: `cd backend && grep -n "and more as they tell you more\|later replies two or three\|explore with them what they have already thought about\|When they bring in a new situation\|the core, as they have confirmed" content/prompts/mani.md`
Expected: no output.

Run: `pytest -q 2>&1 | tail -2` (with the venv active). Expected: all pass.

Run: `python scripts/seed.py`. Expected: mani is updated, with no error.

- [ ] **Step 9: A quick check on the subset** (cheap, before the full gate):

Run: `python $SCRATCH/subset.py content/prompts/mani.md 5 rule-sr-help-when-asked rule-sr-reminder-after-set rule-sr-practice-when-asked rule-belief-shift-follows rule-belief-comes-back-after-set rule-sr-suggests-direction rule-directive-suggests-when-understood`
Expected: at least 4 of 5 on each.

If not, read the replies, change one line, and rerun that case only. After two rounds on the same case, stop and
report to muhammad instead of patching further.

### Task 3: The gate

- [ ] **Step 1: Run both prompts back to back.**

Run: `cd backend && source .venv/bin/activate && python evals/run_eval.py --prompt $SCRATCH/mani-main.md --samples 6 --label hwa-main > $SCRATCH/hwa-main.txt 2>&1; python evals/run_eval.py --samples 6 --label hwa-new > $SCRATCH/hwa-new.txt 2>&1`

Expected:
- every case added on this branch (Directive and this plan's) passes at least 4 of 5 in `hwa-new`;
- no rule case loses 2 or more passes against `hwa-main`;
- Supportive and Reflective quality in `hwa-new` is at least `hwa-main`'s minus 0.15.

If the only failures are the form rules the model ignores on both prompts (length, metaphors, choice questions),
stop and report them with the numbers. The model comparison is muhammad's open question, and the prompt is not
patched further for those. Any other failure: superpowers:systematic-debugging.

- [ ] **Step 2: Commit the prompt and the cases** (Directive and this plan's), with both runs' numbers in the body.

```bash
git add backend/content/prompts/mani.md backend/evals/cases.json
git commit -m "Supportive and Reflective help when asked, Directive suggests, and Mani follows a belief that shifts"
```

### Task 4: Whole chats through the real stack

- [ ] **Step 1: Drive four chats** with the reseeded prompt (paid):
  - two Directive personas from the Directive plan's Task 3 (the deadline and sick child, and the trip against the
    grandmother's birthday);
  - a Reflective persona who can't stand a coworker's gossip, understands why, and asks how to work with them;
  - a Supportive persona who first worries about being a burden to their parents, then says the bigger fear is
    losing themselves if they move in with their partner.

  Each runs 12 turns: `python evals/drive.py <Style> 12 "<persona>" > $SCRATCH/drive-<name>.txt`.

- [ ] **Step 2: Read all four in full.** For each, write down:
  - Directive: whether the offer came; suggestions before understanding; logistics questions; echo; repeated
    questions.
  - Reflective: whether the request for help got help in the same reply, or more exploring; replies over 200
    words; metaphors.
  - Supportive: whether Mani followed the new belief only once the person said it mattered more; whether the earlier
    one came back later in conversation, with no second set.

- [ ] **Step 3: Check phrases and hosts.**
  - Run `grep -io "it might help to\|one option might be\|maybe you could" $SCRATCH/drive-*.txt | sort | uniq -c`.
    Expected: no phrase more than once per chat.
  - Run the `admin.llm_calls` reasoning query from the Directive plan's Task 3 Step 4. Expected: every chat call
    reasoned.

- [ ] **Step 4:** When a check fails, use superpowers:systematic-debugging. The trace is in `scripts/trace.py
  --thread <id> --text`. Any prompt change goes back through Task 3. The findings go into Task 5's journal note.

### Task 5: Records

**Files:**
- Commit the drafts already written: `docs/client/messages/2026-11-19-directive-moves-forward.md`,
  `docs/client/requirements.md` (R124 to R126, R105, R113) and `backend/PORT-STATUS.md` (the Directive decision).
- Create: `docs/client/messages/2026-11-19-reflective-help-when-asked.md`
- Create: `mani-vault/Journal/the-chat-gave-no-help-and-echoed-2026-11-19.md`

- [ ] **Step 1: The client message file.** Write both of Manasa's emails word for word. Then give her two chats in
  short (the turns where she asked for help and what she got). Then muhammad's rulings word for word: A for
  Supportive and Reflective, and "Directive should help".

- [ ] **Step 2: Answer the shared-account question in the file**, for muhammad to pass on:
  - a pause belongs to the account, and its safety check crosses chats by design (muhammad, 2026-11-18);
  - separate test accounts avoid it;
  - no code change.

- [ ] **Step 3: `requirements.md`.**
  - **Add rows for her priorities:**
    - R127: recognize when the person is ready to move forward;
    - R128: follow their direction and stay with it;
    - R129: meaningful yap, plain words and no metaphors;
    - R130: respond directly to requests for practical help, a reminder or practice;
    - R131: recognize when the conversation has done its job.
  - **Add R132,** muhammad's belief-shift rule.
  - **Update R105 and its Conflicts row:** restored for Supportive and Reflective when asked.
  - **Update R123:** the length is capped at about 200, with one or two moves.
  - **Add an open question for the client** about "Show me how".

- [ ] **Step 4: `PORT-STATUS.md`.**
  - **Reword the Directive decision drafted on this branch in place,** so it covers both: "The chat's job in every
    style is that they feel heard and calmer, and every reply may suggest where to go next; Supportive and Reflective
    help with what the person asks for, Directive also suggests unasked, and the set stays the help for a belief in
    the way". Then its Because line and pointers.
  - **Edit the offer decision in place:** one set per conversation, and an earlier belief comes back in conversation.

- [ ] **Step 5: The journal note.**
  - **Frontmatter:**
    - `summary:`;
    - a `failed:` line: "Tried no practical help in the chat in any style (2026-11-17); failed because Mani turned
      requests for help into a belief and the set, and refused a reminder and practice";
    - a second `failed:` line: "Tried replies that grow with what they tell (2026-11-18); failed because with no
      ceiling, Reflective ran long and analytical".
  - **Body:**
    - the causes, line by line;
    - the gate numbers and Task 4's findings;
    - links to [[highlight-came-before-the-build-up-2026-11-18]] and
      [[enough-is-a-field-and-the-push-came-back-2026-11-16]].
  - **Supersede in part:** add `> Superseded 2026-11-19 (replies with no length ceiling)` to
    `highlight-came-before-the-build-up-2026-11-18`.

- [ ] **Step 6: Check the digest.**

Run: `python3 .claude/hooks/digest.py --check mani-vault/Journal/the-chat-gave-no-help-and-echoed-2026-11-19.md backend/PORT-STATUS.md`
Expected: no output.

- [ ] **Step 7: Commit.**

```bash
git add docs/client backend/PORT-STATUS.md mani-vault/Journal
git commit -m "Record the client's Directive and Reflective feedback, and muhammad's rulings on help and shifting beliefs"
```

- [ ] **Step 8: Close the Directive plan's ledger.** Add a line saying its remaining tasks moved to this plan.
