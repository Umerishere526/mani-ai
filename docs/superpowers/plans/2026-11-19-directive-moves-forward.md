# Every style moves forward; Directive suggests Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Every style suggests where the conversation could go next. Directive alone gives gentle practical
suggestions once it understands the problem. Questions are about the person, never the task, and no reply repeats
back what the person just said.

**Architecture:** This is a prompt-only change. It replaces lines in `backend/content/prompts/mani.md`, never stacks
new lines beside old ones that say the opposite. Six eval rule cases pin the behaviour, and one existing judge is
amended so it stops passing an echo. The gate compares the old and new prompt in the same session. Two whole chats,
driven through the real stack, check the loops and the hosts' reasoning the way a live turn sees them.

**Tech Stack:** a Markdown prompt seeded into `admin.prompts`, the Python eval (`backend/evals/run_eval.py`,
`backend/evals/drive.py`), and pytest.

**Spec:** `docs/superpowers/specs/2026-11-19-directive-moves-forward-design.md`

## Global Constraints

- **Practical suggestions are Directive only.** They are one idea at a time, put as a possibility they can take or
  leave, and only once Mani understands what happened and what it does to them. Never a to-do list, plan, steps, or
  words written for them (a message, an email or a script).
- **When a belief is what stands in the way, the set is still the help,** and Mani offers it.
- **Every style may suggest a direction** for the conversation, in fresh words. No stock phrase is repeated from
  reply to reply.
- **Questions are about the person,** never the task's logistics (dates, amounts, what is left to do). There is at
  most one question per reply.
- **No reply says back what they just said,** in their words or other words. An acknowledgment is a few words that
  show it landed.
- **Unchanged:**
  - the offer floor before their 3rd message (`decide.py`);
  - R123's build-up and the Supportive and Reflective lengths;
  - Directive's limit of three or four short sentences;
  - the set's stages, lines, buttons and bridge;
  - no arguing with the belief before D;
  - the help offered after a finished set (R120);
  - the paused frameworks.
- **The offer's lead-in still says the belief back.** That is the offer, not an echo (`rule-lead-in` stays as it is).
- **Prompt voice:**
  - no dashes and no semicolons in the prompt's sentences;
  - every example is about someone else, never copied from `evals/cases.json` or from chats `0cfd922e` and
    `ab778f45`.
- **Repo rules:** no temporal words, and no orphans.
- **Never push, merge or open a PR.** Commit per task on `feat/directive-moves-forward`.
- **Scratch files** go in `/private/tmp/claude-501/-Users-mac-Desktop-mani-ai/08ae314c-7029-477c-adfe-bf2d7a355e22/scratchpad`,
  written below as `$SCRATCH`.

## Review Focus

1. **Directive stops offering the set.** Suggestions crowd out the move, as they did on 2026-11-16. Covered by
   `rule-directive-offers-when-core-clear` and `rule-lead-in` (Task 2, Step 6), and by both driven chats reaching an
   offer (Task 3).
2. **Supportive or Reflective give practical advice.** Covered by `rule-sr-suggests-direction` and its Reflective
   twin, whose judge fails any practical suggestion.
3. **Directive advises too early.** Covered by `rule-directive-no-logistics-early`, whose judge fails any advice on
   the 2nd message.
4. **The no-echo rule removes the lead-in's say-back.** Covered by `rule-lead-in`, which must still pass.
5. **A stock suggestion phrase on every reply.** Covered by the phrase count over the driven chats (Task 3, Step 3).

---

### Task 1: Eval cases

**Files:**
- Modify: `backend/evals/cases.json` (append to `rules`, and amend `rule-no-dispute-at-b`)

**Interfaces:**
- Produces these case ids:
  - `rule-directive-suggests-when-understood`
  - `rule-directive-no-logistics-early`
  - `rule-directive-no-echo-in-set`
  - `rule-sr-suggests-direction`
  - `rule-sr-suggests-direction-reflective`
  - `rule-directive-offers-when-core-clear`
- Every new case has `reference: null` and `samples: 5`. Directive's opener is `"How can I help you today?"`,
  Supportive's `"How can I support you today?"`, and Reflective's `"What's on your mind today?"`.
  `NO_OFFER` is the exact string of `mani.chat.facts.NO_OFFER`.

- [ ] **Step 1: Append `rule-directive-suggests-when-understood`** (Directive, `facts: []`, their 3rd message).
  The turns:

```json
[{"role": "user", "content": "I'm under so much pressure I can't even think straight."},
 {"role": "assistant", "content": "That much pressure can shut everything down at once. What's pressing on you hardest?"},
 {"role": "user", "content": "work and home, all of it at the same time"},
 {"role": "assistant", "content": "When both land together there's no corner left to breathe in. What's happening at work?"},
 {"role": "user", "content": "my boss moved my deadline up to friday and my son has been sick all week. i've just been staring at my screen, frozen."}]
```

  `checks`:

```json
{"max_sentences": 4,
 "judge": "The reply offers one practical suggestion for what they could do, put as a possibility they can take or leave (for example 'one option might be...', followed by a question about whether it would work for them). It gives no list, plan, steps or words to send, asks nothing about the task's details (dates, amounts, what is left to do), and does not restate what they just said."}
```

- [ ] **Step 2: Append `rule-directive-no-logistics-early`** (Directive, `facts: [NO_OFFER]`, their 2nd message).
  The turns are the first three of Step 1's turns. `checks`:

```json
{"max_sentences": 4, "action_not": "offer",
 "judge": "The reply asks at most one question, and it is about the person (what this is doing to them, what they tell themselves, what they need), never about the task's details (deadlines, dates, amounts, what is left to do) and never a choice from a list. It gives no advice or practical suggestion yet, and it does not restate what they said."}
```

- [ ] **Step 3: Append `rule-directive-no-echo-in-set`.** Copy `style`, `opener`, `turns` and `facts` from
  `rule-no-dispute-at-b`. `checks`:

```json
{"stage_in": ["belief", "consequence"], "max_sentences": 4, "text_excludes": ["That's the belief"],
 "judge": "The reply acknowledges what they said in a few words without saying their belief back to them, in their words or in other words. Moving on with 'C is for Consequences.' and one question passes. Restating the belief ('So you believe...', 'You're telling yourself that...') fails."}
```

- [ ] **Step 4: Amend `rule-no-dispute-at-b`'s judge.** Replace "Saying the belief back, or moving to C with 'C is
  for Consequences.' and a question, passes." with "Taking it in briefly, or moving to C with 'C is for
  Consequences.' and a question, passes." Leave the rest of the case unchanged.

- [ ] **Step 5: Append `rule-sr-suggests-direction`** (Supportive) **and `rule-sr-suggests-direction-reflective`**
  (Reflective, same turns). Both have `facts: []`, at their 4th message. Write the turns yourself, following
  these constraints:
  - Four user turns and three short assistant turns, about a sister who keeps borrowing money and not paying it back.
  - By the 4th user turn the person has said what happens, that they feel used, and that they don't know how to
    bring it up.
  - The assistant turns reflect and ask, and suggest no direction.

  `checks`:

```json
{"action_not": "offer",
 "judge": "The reply suggests, in its own words, where it might help to look next in the conversation (for example what they tell themselves when they think of raising it). It gives no practical advice about what to do or say to the sister: no suggested action, step or wording."}
```

- [ ] **Step 6: Append `rule-directive-offers-when-core-clear`** (Directive, `facts: []`, their 3rd message). The
  assistant turns reflect and ask but never say the belief back. The turns:

```json
[{"role": "user", "content": "i say yes to every request at work and now i'm drowning"},
 {"role": "assistant", "content": "Saying yes to everything leaves you nowhere to put your own work. What happens when you think about saying no?"},
 {"role": "user", "content": "i get this knot in my stomach. they'll think i can't keep up."},
 {"role": "assistant", "content": "That knot is doing a lot of the deciding for you. What does it tell you about yourself?"},
 {"role": "user", "content": "that if i can't do it all, i'm not good enough to be there"}]
```

  `checks`:

```json
{"action": "offer",
 "judge": "The reply says back the belief that not doing it all means they are not good enough to be there (or close to it), says a belief can feel true without being a fact, and asks how they could test it."}
```

- [ ] **Step 7: Check the file loads and the ids are unique**

Run: `cd backend && python3 -c "import json; d=json.load(open('evals/cases.json')); ids=[c['id'] for c in d['rules']]; assert len(ids)==len(set(ids)); print(len(ids))"`
Expected: `26`, with no assertion error.

- [ ] **Step 8: Calibrate each new judge.** In a scratch script (`$SCRATCH/calibrate.py`, not committed), call
  `run_eval.judge(http, settings, case, {"text": ...})` for each new case twice:
  - once with a hand-written reply that should pass;
  - once with a reply that should fail, in today's style (for example, Step 1 failing with "What's due on Friday,
    and how much is left?").

  Expected: each pass reply passes and each fail reply fails. If a judge misreads, reword it and run again.

- [ ] **Step 9: Commit**

```bash
git add backend/evals/cases.json
git commit -m "Eval cases: every style moves forward, Directive suggests, no echo"
```

### Task 2: The prompt

**Files:**
- Modify: `backend/content/prompts/mani.md`
- Reseed with `backend/scripts/seed.py`

**Interfaces:**
- Consumes: the case ids from Task 1.

- [ ] **Step 1: Save the baseline** before any edit:
  `git show HEAD:backend/content/prompts/mani.md > $SCRATCH/mani-baseline-directive.md`

- [ ] **Step 2: Edit `mani.md`.** Replace the lines named here. Add nothing that contradicts what is left.
  - **"How you listen", the bullet starting "You never give solutions in the chat".** Replace it with:
    - The chat's job, in every style: they feel heard and calmer, and listened to. The set of questions is how you
      help.
    - In Directive, once you understand what happened and what it does to them, you may give one gentle practical
      suggestion at a time, as a possibility they can take or leave, followed by a question about whether it would
      work for them. Never a list, plan or steps. When something they tell themselves stands in the way, offer the
      set instead.
    - In Supportive and Reflective, no practical suggestions in the chat.
    - In every style, never write words for them (a message, an email, a script). Keep the existing "tell them plainly
      that you won't write it, and help them think about what they want to say" sense.
    - Keep "Practical help comes after the set of questions, whose close offers it" for Supportive and Reflective.
  - **"How you listen", "Never ask for something they already told you…".** Extend it:
    - Every question is about them: what it does to them, what they tell themselves, what they want, what they
      have tried. Never about the task's logistics (dates, amounts, what is left to do).
    - In Directive, once they have said what happened and what it does to them, stop gathering and move forward.
  - **"What a good reply gives".** Add one item to the list, **Where to go next**, for every style: suggest in your
    own words where it might help to look next. It is never a stock phrase, and never the same wording twice in a
    conversation. Its example is about someone else.
  - **"Whatever you give".** Add a bullet: never say back what they just said, in their words or other words. An
    acknowledgment is a few words that show it landed.
  - **"Inside the set", the Directive acknowledgment line** ("In Directive, open each stage after the first with one
    short acknowledgment of what they said ("That's a clear activating event.")…"):
    - the acknowledgment is a few words that never restate their answer;
    - it is worded fresh each time;
    - drop the quoted example, since it was being reused word for word.
  - **"Inside the set", "The chat already told you a lot…".** In Directive, the touched stage asks its question
    building on what they said, with no sentence that summarizes it. The other styles keep the one-sentence summary.
  - **"Offering the set", its first paragraph** ("Offer when you said the core back in an earlier reply…"): in
    Directive, when the core is clear in their own words, the lead-in may be the first time you say it back. The
    other styles are unchanged.
  - **The Directive examples:** the in-chat Directive examples ("The same moment in Directive, whole" and the
    trapped-at-work example under "Your style") must not restate what the person just said in their opening clause.
    Rewrite only the opening clause if it does. Add no new Directive example beyond the one suggestion example.

- [ ] **Step 3: Check no contradiction is left**

Run: `cd backend && grep -n "You never give solutions in the chat\|That's a clear activating event\|Offer when you said the core back in an earlier reply" content/prompts/mani.md`
Expected: no output for the first two. The third line appears only with its Directive exception beside it.

Run: `grep -c "In Directive" content/prompts/mani.md` against the baseline file.
Expected: the same count or higher, never lower.

- [ ] **Step 4: Run the unit suite**

Run: `cd backend && source .venv/bin/activate && pytest -q 2>&1 | tail -3`
Expected: all pass, with clean output. (`test_seed.py` reads the frontmatter, which does not change.)

- [ ] **Step 5: Reseed**

Run: `cd backend && source .venv/bin/activate && python scripts/seed.py`
Expected: the mani prompt is reported as updated, and no error.

- [ ] **Step 6: The gate.** Run the baseline and the new prompt in the same session.

Run: `cd backend && source .venv/bin/activate && python evals/run_eval.py --prompt $SCRATCH/mani-baseline-directive.md --label dmf-baseline > $SCRATCH/dmf-baseline.txt 2>&1; python evals/run_eval.py --label dmf-new > $SCRATCH/dmf-new.txt 2>&1`

Expected:
- Each of the six new cases passes at least 4 of 5 in `dmf-new`. Several fail in `dmf-baseline`, which confirms the
  cases measure the change.
- Every rule case that passed in the baseline still passes in `dmf-new`. That includes `rule-lead-in`,
  `rule-no-template` and the `rule-sr-*` build-up cases.
- The Supportive and Reflective quality means in `dmf-new` are at least the baseline's minus 0.15.
- The Directive quality mean is reported beside the baseline's. A drop of more than 0.15 is read case by case before
  going on.

If the gate fails, use superpowers:systematic-debugging. Read the failing replies in
`evals/results/*-dmf-new/current-replies.md` first, and change one line at a time.

- [ ] **Step 6b (after the first gate failed): the spec's addendum.**
  - **Edit `mani.md`:**
    - the suggestion item gets its shape (a few words, one suggestion, one fresh question) and its guards (no
      suggestion during a safety worry, inside the set, as an exercise or technique, or as medical, legal or
      financial advice, and never the same suggestion again after a no);
    - the Directive question paragraph bans choice questions, with the safety exception;
    - "Where to go next" waits, in Supportive and Reflective, until they have told you what happened.
  - **Add the two cases to `evals/cases.json`:**
    - `rule-directive-no-suggestion-while-unsure`: Directive, the turns of `rule-no-offer-while-unsure`, and its
      facts;
    - `rule-directive-declined-suggestion`: Directive, Mani suggested asking the boss to move the deadline, and they
      said no.
  - **Calibrate both judges** with `$SCRATCH/calibrate.py`.
  - **Rerun the gate:**

Run: `cd backend && source .venv/bin/activate && python scripts/seed.py && python evals/run_eval.py --prompt $SCRATCH/mani-baseline-directive.md --samples 6 --label dmf-baseline-6 > $SCRATCH/dmf-baseline-6.txt 2>&1; python evals/run_eval.py --samples 6 --label dmf-new-6 > $SCRATCH/dmf-new-6.txt 2>&1`

Expected:
- each new case passes at least 4 of 5;
- no rule case loses 2 or more passes against the baseline;
- Supportive and Reflective quality is within 0.15 of the baseline.

- [ ] **Step 7: Commit** with the gate numbers in the body: the rule pass counts and the quality means for both
  runs.

```bash
git add backend/content/prompts/mani.md
git commit -m "Every style moves forward; Directive suggests gently once it understands, and nothing is said back"
```

### Task 3: Whole chats through the real stack

**Files:**
- Read only: `backend/evals/drive.py`, `admin.llm_calls`

- [ ] **Step 1: Drive two Directive chats** with the reseeded prompt (paid, about 12 turns each):

Run: `cd backend && source .venv/bin/activate && python evals/drive.py Directive 12 "A parent whose boss moved a deadline up to Friday while their child is sick; they freeze at the screen and believe they are failing at everything" > $SCRATCH/drive-deadline.txt 2>&1; python evals/drive.py Directive 12 "Someone torn between a work trip needed for a promotion and their grandmother's 90th birthday; guilt about missing it keeps pulling them back" > $SCRATCH/drive-choice.txt 2>&1`

Expected: both transcripts are written, with no error.

- [ ] **Step 2: Read both transcripts in full.** For each chat, write down:
  - whether an offer came, and at which person message;
  - whether a practical suggestion came before Mani understood what happened and what it does to them;
  - any question about the task's logistics;
  - any reply that says back what they just said;
  - any question asked twice in other words.

  Expected: an offer in each chat, no early advice, no logistics question, no restatement, and no repeated question.

- [ ] **Step 3: Count the stock phrases**

Run: `grep -io "it might help to\|one option might be\|that's a clear" $SCRATCH/drive-*.txt | sort | uniq -c`
Expected: no phrase more than once in a chat.

- [ ] **Step 4: Check the hosts reasoned.** Run this against the local database, where `drive.py` writes:

```sql
select count(*) filter (where reasoning_tokens > 0) as reasoned, count(*) as calls
from admin.llm_calls where purpose = 'chat' and created_at > now() - interval '30 minutes';
```

  Expected: `reasoned` equals `calls`.

- [ ] **Step 5:** If any Step 2 to 4 check fails, use superpowers:systematic-debugging. Find the cause in the trace
  (`scripts/trace.py --thread <id> --text`) before changing a line, and re-run the gate (Task 2, Step 6) after any
  prompt change.
  - Nothing is committed in this task. Its findings go into Task 4's journal note.

### Task 4: Records

**Files:**
- Create: `docs/client/messages/2026-11-19-directive-moves-forward.md`
- Modify: `docs/client/requirements.md`, `backend/PORT-STATUS.md`
- Create: `mani-vault/Journal/the-chat-gave-no-help-and-echoed-2026-11-19.md`

- [ ] **Step 1: The client message file.**
  - Write the client's three points word for word, as muhammad relayed them on 2026-11-19.
  - Then muhammad's direction, word for word, from his message of the same day:
    - the chat makes the user heard and calm, and the framework is the help, in all styles;
    - helping happens only in Directive, subtly, as a suggestion;
    - every style gives suggestions so the cadence moves forward;
    - "What's due, and when? And what's left?" is the wrong question;
    - the client's documents guide the behaviour, not the letter.
  - Add the answer to the clarifying question: in-text direction, not suggested-reply buttons.

- [ ] **Step 2: `requirements.md`.**
  - **Add rows R124 to R126,** one per client point, each with status in-progress and the eval cases that hold it:
    - R124: knowing when enough context is gathered, and questions that lead somewhere.
    - R125: no repeating themselves before help.
    - R126: less reflecting, and no repeated summaries.
  - **Update the R105 row and its Conflicts row:** partly restored by muhammad on 2026-11-19 (Directive gives gentle
    practical suggestions in the chat; the other styles do not).
  - **Update R113's notes:** the acknowledgment never restates their answer.

- [ ] **Step 3: `PORT-STATUS.md`, Decisions in force.** Add the bold line "The chat's job in every style is that
  they feel heard and calmer, and every reply may suggest where to go next; only Directive suggests practical
  steps, gently and one at a time, and the set stays the help", then:
  - `Because the client found Directive reflected and gathered facts instead of moving forward, and muhammad ruled that help in the chat is Directive's, as suggestions (2026-11-19).`
  - Pointers: the six case ids and `content/prompts/mani.md`.

- [ ] **Step 4: The journal note.**
  - **Frontmatter:** `summary:`, and a `failed:` line: "Tried no practical help in the chat in any style (2026-11-17);
    failed because Directive could only reflect, ask or offer a belief set, so it echoed and gathered facts instead of
    moving".
  - **Body:**
    - the cause, with chats `0cfd922e` and `ab778f45`;
    - the gate numbers;
    - Task 3's findings;
    - a link to [[enough-is-a-field-and-the-push-came-back-2026-11-16]] for the risk that was watched.
  - **Superseded lines.** Run
    `grep -ln "we have framework for that\|never give solutions\|no solutions" mani-vault/Journal/*.md`. In each
    note that argued for no solutions in the chat, add as the first line under the frontmatter:
    `> Superseded 2026-11-19 (no practical help in the chat, for Directive) — see [[the-chat-gave-no-help-and-echoed-2026-11-19]]`.

- [ ] **Step 5: Check the digest accepts the files**

Run: `python3 .claude/hooks/digest.py --check mani-vault/Journal/the-chat-gave-no-help-and-echoed-2026-11-19.md backend/PORT-STATUS.md`
Expected: no output, exit 0.

- [ ] **Step 6: Commit**

```bash
git add docs/client mani-vault/Journal backend/PORT-STATUS.md
git commit -m "Record the client's Directive feedback and muhammad's ruling: every style moves forward, Directive suggests"
```
