# A verifier over the overseer, the questions already asked, and thoughts

2026-11-24. Builds on [2026-11-24-one-root-three-voices-design.md](2026-11-24-one-root-three-voices-design.md), branch `feat/overseer-and-style-writers`. Status: draft for muhammad's approval.

## Why

muhammad ran the brother scenario (a fight over a game, harsh words, not talking since) in all three styles on 2026-11-24. The language is much better, and four things are still wrong:

1. **No set in Directive or Supportive.** Directive never recorded a thought: the overseer's readings were all `other`, though he said "he's probably angry and hurt by my words". Supportive recorded "He shouldn't have used that language with his brother" as a belief that fits, so code allowed an offer. The writer gave practical help instead. That belief is true, so a set would have had nothing honest to question at D. Reflective's D shows this: it ended on "That holds up".
2. **Mani lost track of the chat.** Each of these happened while the overseer had the whole chat in front of it (the window is 40,000 characters, and these chats are far shorter):
   - In Reflective at B, Mani said "the game was where it came out", and he had to correct it ("no brother was where i vented my angry on not game").
   - C's question was asked word for word twice.
   - He had to say "i have told you that i'm sad".
   - The ending asked "What would you say to him when you do?" and then "When would you say it to him?"
3. **Asked twice by code.** In Reflective, Mani asked "Would you like to try them?", and code refused the offer because the belief wasn't confirmed yet, so no buttons showed. He said "yes", and Mani then had to ask "Shall I start them?"
4. **Wording**, in every style. muhammad's examples, from Supportive:
   - A filler clause: "because the game is over and the words are…". muhammad's version: "because the words are the thing you can't take back".
   - A sentence that doesn't make sense: "You know how you want to treat him, and the names don't match that, so it's sitting badly."
   - A reading stated where a question would serve: "I wonder if part of what's bothering you is…".
   - A clumsy sentence: "…and now there's this gap between you on top of it."

The overseer reviews one reply at a time and misses what only shows across the whole chat. muhammad (2026-11-24): add a **verifier** that reads the whole chat, stays quiet while things go well, and speaks up when the overseer missed something. It also speaks up when the conversation is stuck and the person is getting annoyed, and then points to a new angle taken from the person's own words.

## Decisions (muhammad, 2026-11-24)

1. **Thoughts and beliefs.** In every style, Mani's open questions follow from what they just said and bring out what they think and believe. Mani never asks "what's your thought" or "what's your belief". A set can be offered on a thought as well as a belief.
2. **Styles are wording only.** Every fix here goes into the shared prompt (`mani-chat.md`) or code, never into one style's file.
3. **The overseer checks against the whole chat:** the questions already asked, and the question this reply asks.
4. **A verifier reads every turn, quietly.** It speaks only when something was missed, or when the conversation is stuck.
5. **When the verifier runs:** first, when their next message arrives. Its hints go to the writer before the first draft, and to the overseer with the draft. muhammad first chose running it beside the writer, then chose running it first, on Claude's measured timings.

## Goals

- A question Mani already asked, or one the person already answered, never goes out again.
- A misreading of what they said is corrected on the very next reply.
- A stuck conversation changes direction, toward something the person actually said.
- A thought like "he's probably angry and hurt by my words" is recorded, so a set can follow.
- A true statement about what they did is acknowledged, and no set questions it.
- An offer code would refuse is never said.

## Non-goals

- No change to safety, the sets' stages, the feelings flow, the styles' voice files, the model or its routing.
- The verifier doesn't write anything the person sees, and doesn't change the thread record.
- No verifier memory between turns. Each turn it reads the chat fresh, so a miss that is still there is found again.

## Anti-goals

- **A question that names the method:** "What's the thought behind that?", "What belief is underneath?" A question must sound like the next thing a friend who was listening would ask.
- **Example lines written by Claude in a prompt.** On 2026-11-24 the model copied the shape of Claude-made example lines into sentences no person says (journal `directive-voice-attempts-2026-11-24`). Before-and-after lines come only from muhammad's own rewrites or from chats he reviewed.
- **A verifier that holds the turn hostage.** It has its own cap. If it isn't back by then, the writer starts without it.
- **A verifier failure that loses a reply.** If it fails, the turn goes on as it does today.

## Approaches (for the verifier)

| | What it is | Verdict |
|---|---|---|
| **A1. Start of the next turn, before the writer** | When their message arrives, the verifier reads the whole chat including that message. Its hints go to the writer's first draft and to the overseer. | **Chosen.** Most mistakes are never written, instead of being caught by a send-back whose redraft isn't reviewed again. It sees an annoyed message the moment it arrives, needs no new app request, and doesn't touch the decision that nothing runs after a reply (2026-11-17). It costs the verifier's time on every turn: about 7 s at the median, judging by the overseer, which reads as much. |
| A2. Start of the next turn, beside the writer | Verifier and writer start together, and the hints reach only the overseer. | Rejected on the timings below. The writer takes 4.8 s at the median (p90 8.9 s), and the overseer, which reads as much as the verifier, takes 6.8 s (p90 13.0 s), so the verifier would usually not be ready when the draft is. Running it first costs about 5 s more and reaches the first draft. |
| Plan first, then write from the plan | One call reasons and decides, a second only writes. | Rejected. It was built on 2026-11-22 and removed on 2026-11-23 (journal `the-planner-declares-little-2026-11-22`): the replies didn't beat the single writer blind, the planner filled in little, and the safety help line was lost in the hand-off. A1 avoids all three: the writer keeps its full prompt and the whole chat, and the verifier only adds hints and decides nothing. |

Measured times, local database, 2026-11-23 to 24: writer (`chat`) median 4.8 s, p90 8.9 s, 562 calls; overseer median 6.8 s, p90 13.0 s, 191 calls; redraft median 2.8 s, p90 3.9 s, 55 calls. A median turn goes from about 12 s to about 19 s.
| B. After the reply, asked for by the app | Follows the summary's pattern. | Rejected. The retired reading-after-the-reply landed a median of 18.8 s after the reply, and the mobile app never asked for it. It also overturns the 2026-11-17 decision. |
| C. Inside the overseer's prompt | No new call. | Rejected. This is what we have now: the overseer already has the whole chat and still misses these. muhammad wants the two jobs kept separate. |

## Design

### 1. The questions already asked (code)

- **What code lists.** It pulls every question from Mani's earlier replies in the window, in order: a sentence ending in "?", plus any feeling question code added. It also pulls the question or questions in the draft.
- **Who sees the list.** Both the writer's facts and the overseer's draft message carry it, as a numbered list followed by "This reply asks: …".
  - The writer is the source of the repeats, so it sees the list too (Claude's call).
- **The overseer's new check.** Its prompt gets a rule. A reply goes back when its question:
  - asks again what an earlier question asked, in other words or the same;
  - asks for something the person already said;
  - asks two different things about one point in a row, as "What would you say" and then "When would you say it" did.
- **The cost.** Extracting the questions is plain string work, with no model call.

### 2. The verifier (new call)

- **Prompt:** a new row, `verifier` (`content/prompts/verifier.md`), with the overseer's model settings: DeepSeek V4.1 Flash, effort high, Crusoe then DeepInfra. The model may change after the test below.
- **What it is sent:**
  - its prompt;
  - the conversation window, the same as the overseer's, ending with the person's new message;
  - the readings line and the set's state, so it knows the stage.
- **What it is never sent:** the draft. It runs before the draft exists.
- **What it returns** (a Pydantic model, `Verification`): `misses`, a list, empty when all is well. Each miss has:
  - **`kind`:**
    - `repeated_question`;
    - `misremembered`, where Mani said something they didn't say;
    - `missed_thought`, a thought or belief they stated that nothing picked up;
    - `skipped_stage`;
    - `stuck`, the same kind of move several turns running while their replies get shorter or say "I told you";
    - `other`.
  - **`what`:** one plain line.
  - **`quote`:** their words or Mani's, copied exactly, that show it.
  - **`hint`:** what the next reply should do instead. For `stuck`, this is a new angle that names something they said earlier, with its own `angle_quote`.
- **What code checks.** It checks each quote against the window, as the reading's quotes are checked, and drops a miss whose quote isn't there.
- **Timing:**
  - It runs first, before the writer.
  - It has its own cap, `VERIFIER_BUDGET_SECONDS` (builder's call; about 15, above the overseer's p90 of 13 s).
  - If it isn't back by then, it is cancelled, the writer starts without hints, and the trace says `late: true`.
  - The verifier, writer, overseer and redraft share the chat's 65 s budget. The writer keeps its `WRITER_BUDGET_SECONDS`, and the overseer never drops below `OVERSEER_MIN_SECONDS`. The builder sets the cap so all of these still fit.
- **How the writer uses it.** The hints go into the writer's facts as one short block: what was missed, with its quote, and what to do instead. The writer keeps its full prompt and the whole chat. The verifier adds hints and decides nothing.
- **Failure.** A timeout or an error is logged and ignored. The turn runs as today.
- **Safety.** On a turn whose subject is safety, its hints are not sent.
- **How the overseer uses it.** The hints follow the draft in the overseer's input under "The verifier, who read the whole chat, found:". The overseer returns `hints`, a list in the same order, each `handled` true or false: whether this draft fixes it or at least doesn't repeat it.
  - A hint marked `handled: false` makes code send the draft back with that hint in the note, the same way a stock line is forced back today. This holds whatever the overseer's verdict was.
  - A redraft is still not reviewed again.
- **Recording.** The `llm_calls` purpose gets `chat_verifier`: a migration adds the enum value, and `CHAT_PURPOSES` includes it. The trace gets `verifier: {misses, waited_ms, late}`, and the prompt versions include the verifier's.

### 3. Thoughts and beliefs (prompts)

- **`mani-chat.md`:**
  - Mani's open questions follow what they just said. They ask what it means to them, what they expect will happen, and what goes through their mind about it, so a thought comes out in their own words.
  - A set is offered on a thought or a belief that hurts more than the facts support.
  - A true statement about what they did ("I shouldn't have used that language with him") is acknowledged as fair, and no set questions it.
  - No example lines from Claude (anti-goals).
- **`overseer.md`, the reading:**
  - `kind: belief` covers a belief, a fear, or a thought they state, including a prediction like "he's probably angry and hurt by my words".
  - A true judgment of what they did is `other`.
  - So the existing gate, a belief that fits, only opens for something a set can honestly question.
  - The field keeps its name `belief`, so stored readings stay valid.

### 4. An offer code would refuse (code)

- **The check.** After the review, and after the reading is applied, code knows whether an offer would be refused: a set running, an offer open, before the 3rd message, or no belief that fits.
- **What happens.** A draft with `action: offer` that would be refused is sent back with a fixed note. The note says no set can be offered yet. If what they said holds a thought or belief, the reply says it back and asks whether it fits. Otherwise the reply goes on with the conversation. This follows `STAGE_WITHOUT_SET`.
- **One consequence.** This moves the reading's application before the forced check (builder: in `pipeline.run` or by passing the settled state in).

### 5. Wording (shared prompt)

- **What goes in.** muhammad's four examples go into `mani-chat.md`'s wording section as before-and-after pairs, his lines word for word (muhammad, 2026-11-24):
  - "That's often the harder part to sit with, because the game is over and the words are the thing you can't take back." → "That's often the harder part to sit with, because the words are the thing you can't take back."
  - "You're being hard on yourself about it. You know how you want to treat him, and the names don't match that, so it's sitting badly." → "You know you don't want to treat him that way, and now that you've said those things, it's bothering you. Is that what's been weighing on you?"
  - "I wonder if part of what's bothering you is worrying that you hurt him, or that this isn't the kind of brother you want to be with him." → "Are you more worried that you might have hurt him, or that the way you spoke to him isn't the kind of brother you want to be?"
  - "The names you used don't match how you want to treat him, and now there's this gap between you on top of it." → "You wish you'd handled things differently with him, but now there's also some distance between you. Is that making it harder to move past what happened?"
- **The guard.** Three of the four "after" lines end by asking whether a guess fits. The rule says this applies when Mani offers a guess about what is bothering them, not to every reply. On 2026-11-24, 24 of 24 Directive replies ended in a question (journal `directive-voice-attempts-2026-11-24`), and the model copies the shape of examples.
- **The rule they illustrate,** stated once: every sentence says one thing the person could check against what they said, and a guess about what is bothering them is asked, not told.

**Why the wording needs a gate, not only rules (muhammad, 2026-11-24, approach A).** DeepSeek V4.1 Flash breaks wording rules it already has. Section 10 of `mani-chat.md` already says everyday English, the plain thing, and no assessment language. On 2026-11-23 the same prompt read blind scored 6.8 on DeepSeek and 7.6 on Claude Sonnet, so part of the problem is the model's own limit. Approach A tightens the gate around it:

| | What it is | Verdict |
|---|---|---|
| **A. Tighten the gate** | The concrete swaps below in the shared prompt, a wider plain check in the overseer, more stock lines in code, and code rechecks the redraft. | **Chosen.** Almost free. If the wording still fails after it, the model is the limit, and B or C is a budget decision for muhammad. |
| B. A stronger model rewrites flagged sentences only | Paid only on flagged turns. | Not now. It needs a zero-data-retention host and changes the decision that the chat runs only on DeepSeek. |
| C. A stronger model writes everything | The biggest measured gain. | Not now. It is far above the $0.002 per turn in Decisions in force. |
| Plan first, then write in a second call | Suggested by ChatGPT. | Rejected. It was built on 2026-11-22 and removed on 2026-11-23: the planner filled in little, the replies didn't beat the single writer blind, and the safety help line was lost between the steps (journal `the-planner-declares-little-2026-11-22`). |

- **In `mani-chat.md`, section 10, merged into what is there,** not a new file:
  - One idea per sentence: two thoughts make two short sentences.
  - Not every reply needs depth: "What happened?" or "What did he say?" is often the right reply.
  - An everyday-phrase table. Each row is an analysis phrase and the everyday one to use instead, all from muhammad's material of 2026-11-24, with no scenario lines:
    - "it's sitting badly / sitting with you / isn't sitting right" → "it's bothering you"
    - "a gap between you" → "things feel distant between you"
    - "a conflict between… / conflicting feelings" → "part of you…, and part of you…"
    - "doesn't align with / doesn't match how you want to…" → "that's not how you want to act"
    - "a disconnect between…" → "you wish it had gone differently"
    - "carrying feelings of guilt" → "do you feel guilty about it?"
    - "what is the underlying concern?" → "what's bothering you most?"
    - "struggling with the situation" → "what's been hardest about it?"
- **In `overseer.md`, "Faithful and plain."** `plain` reads `unclear` (sent back) on any of these, as well as its current two:
  1. one sentence carrying two ideas;
  2. an analysis phrase where an everyday one exists (the same table is given to the overseer);
  3. a clause that adds nothing ("the game is over and…");
  4. a guess about what is bothering them stated as fact, where it should be asked;
  5. a simple moment made deep, where a plain question would do.

  The overseer's note names the line and the trigger. It never gives wording, as today.
- **In code (`check.py` `STOCK`)**, the avoid-phrases not already there:
  - "I hear you";
  - "That makes (complete/total) sense";
  - "I can (only) imagine how…";
  - "It sounds like you're navigating…".

  Code sends a draft back on them like any other stock line. "You're carrying a lot" is already caught by the carry pattern.
- **The redraft is rechecked by code:**
  - stock lines (as today);
  - the questions list (section 1);
  - the analysis phrases from the table, matched as patterns.

  What remains is logged and sent, never a second overseer call: a second review doesn't fit in the 65 s turn.
- **Testing the wording.** The brother scenario is now in muhammad's pairs. On 2026-11-24 a test chat that matched an example just recited its lines. So the live check runs the brother scenario plus one different scenario, so the pairs can't flatter the result.
- **Review.** The exact text is shown to muhammad before it is committed.

## Before building: the verifier test (a spike, throwaway)

1. Write a draft `verifier.md`.
2. Run it on the three brother chats of 2026-11-24 (in the local database), stopping at each turn after a known miss:
   - Reflective after the B misreading;
   - after the double offer;
   - after "i have told you that i'm sad";
   - after the two closing questions;
   - Directive after "he's probably angry and hurt by my words".
3. Run it once on DeepSeek V4.1 Flash and once on one stronger model. That's about 25 calls, likely under $1. Exact prices go to muhammad before anything runs, since paid calls need his OK.
4. Count what each catches, and whether it raises false alarms on turns where nothing was wrong.

The result decides the verifier's model. If neither model catches most of the misses, we come back to muhammad before building section 2. Sections 1, 3, 4 and 5 don't depend on it.

## Testing

- **Unit tests,** with fakes built from the real interfaces:
  - extracting questions from replies;
  - the verifier's quote check;
  - a hint marked unhandled forces a send-back;
  - a verifier that fails, or is late, leaves the turn as today;
  - a refused offer forces a send-back;
  - the verifier never runs into the overseer's minimum time.
- **Integration and local DB:** the migration, the seed of the new prompt row, and `test_prompts` for the new prompt.
- **Unit tests for the wording:** the added stock lines and the analysis-phrase patterns, each with a line that must match and a near miss that must not.
- **Then, with muhammad's OK for the paid calls:** a live browser run of the brother scenario and one different scenario, in all three styles, read blind in Claude Code.

## Records (each shown to muhammad before writing)

- **Decisions in force:** new entries for the verifier, the questions list, and what a set works on. The chat-turn cost line ($0.002 a turn) gets updated for the added call.
- **Journal:** a note on this design and the spike's result.

## Claude's calls after the builder check

- **Safety.** The hints always go into the overseer's input, and the overseer's prompt says to ignore them on a turn about safety. As code does today for every forced send-back (`forced = {} if subject`), an unhandled hint forces nothing when the review's safety subject is set. The safety subject only exists after the review, so it can't be withheld earlier.
- **The redraft.** One redraft is the ceiling, as with stock lines. Code checks the redraft's questions against the list with the same string check. A repeat that remains is logged and sent, never a second overseer call.
- **Thoughts in the sets.** A stated thought or prediction is offered Thought Reframe, whose stages are about one thought (`thought`, `painful`, `feels_true`, `alternative`, `replacement`). ABCDE stays for a belief tied to an event. The framework guide already says which fits; the builder checks that both sets' stage text reads correctly for a stated prediction, and lists any line that doesn't for muhammad. "Fits" is the existing code check in `reading.apply`, unchanged.
- **Order.** The plan builds sections 1, 3, 4 and 5 first. Section 2 is its own phase, gated on the spike and on muhammad's OK for the spike's paid calls. Its prompt text is written in the spike.
- **The quote check.** A verifier's quote may come from either side of the chat, so its check searches the whole window.
- **A late verifier** is cancelled at its cap and the writer starts without it. Its `llm_calls` row is written with outcome `timeout`, like any other call cut short, and the trace says `late: true`.

## Left to the builder

- `VERIFIER_WAIT_SECONDS` and the verifier's own budget.
- Exactly how sentences are split into questions.
- Where the forced-offer check sits in `pipeline.run` against the reading's application.
- The verifier prompt's section order.
