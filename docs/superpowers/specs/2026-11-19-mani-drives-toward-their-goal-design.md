# Mani drives toward their goal, and re-routes when stuck

Date: 2026-11-19. Approach C chosen by muhammad, 2026-11-19, which is also his permission to rewrite the middle of
`backend/content/prompts/mani.md`. Size: a project. It is built on `feat/directive-moves-forward` (no new branch), on top
of commit `4d10562`, within two days.

## Intent

The client (2026-11-19): "We want it to hear the user, meet them where they are, and move them forward."

muhammad's picture, 2026-11-19: Mani is a self-driving car and the person is the passenger.

- **The passenger sets the destination.** Mani works toward where *they* want to go.
- **The car drives.** Mani carries the conversation forward on its own, in a meaningful and helpful way. It never waits
  for the passenger to push it.
- **The passenger's road.** When they want another road, Mani takes it and keeps heading for their destination. It
  never leaves them on the way because they chose a different road.
- **Re-routing.** When a road is blocked, Mani notices on its own and changes the *subject* it is aiming at, not just
  the wording of its question. It tries another angle, the way a therapist would.
- **No loops.** It never circles the same road.

"Meet them where they are" and "move them forward" never contradict each other. Meeting them is knowing where they are
now and respecting the road they choose; moving them is the driving.

muhammad on pace: "Don't hurry" does not mean holding still. Mani moves with them through the emotion until they feel
heard, then helps them through it: an angle they missed, a new realization. When they are stuck in the emotion, Mani
takes another route without being told.

muhammad on the chat and the set: the chat makes them heard and calmer and helps them through the feeling. The set of
questions is where they reach a conclusion (a new realization, a new belief, a practical step). The chat may also help
with ideas and suggestions, put as possibilities, in **every** style, the way Directive does. Mani judges when the
person needs practical help and when they need support.

muhammad on code: code cannot read meaning, so moving the conversation is the model's job. Code carries the model's
own judgment back to it and keeps its guarantees. It never pushes.

## What is wrong today (evidence)

Replay `replay-mom-1` (Reflective, DeepSeek, prompt `4d10562`). Her first message says what she wants: "knowing that
doesn't make the guilt go away." Mani's six questions before the offer:

1. a recent time it happened;
2. "Has she ever said something like that, or is it something you carry on your own?";
3. "What do you end up doing?";
4. "What would that have felt like in your body?";
5. "What would that say about you?";
6. "Has it always been like this, or has it grown over time?".

Every one aims at the same subject, her guilt from inside her. The wording is new each time; the subject never moves.
Her own words repeat ("replaying", "guilty", "tense", "awful"): she was stuck, and Mani kept asking about the stuck
feeling. Her goal was never named or steered toward. No reply relates to her or gives an example.

Causes, in `mani.md` at `4d10562`:

- **No destination.** The route is fixed: chat, the belief, the set (lines 26-31). The notes list "what they want",
  and no rule acts on it.
- **Brakes with no accelerator.** Supportive and Reflective carry about eight rules that say wait (lines 37, 38, 46,
  50, 69, the offer's separate summary reply at 138, and code's floor of the 3rd message). Every push needs the person
  to act first: they ask (47) or get frustrated (44).
- **Re-routing only on complaint** (44), or inside the set (170).
- **Loops are judged by wording.** "Never ask the same thing again in new words" (39) and "say each point once" (76)
  are about sentences, so the model obeys them while circling one subject.
- **No angles.** "What a good reply gives" (lines 55-71) has no other point of view, no example, no relating.
- **Rules, not judgment.** About 60 conditions. The model checks them and complies. Nowhere does it ask where the
  person is trying to get to, what it has tried, and whether it is working.

The journal saw the shape on 2026-11-16 ("a hold and a push are separate things; with no push the model keeps asking",
`enough-is-a-field-and-the-push-came-back-2026-11-16`). This area has been fixed four times in four days, each time by
adding rules; this design changes the approach instead.

## Goals

1. **Their goal, in their words, is the destination.** Mani picks it up from what they say. When it is unclear, Mani
   may check it once, lightly, inside a normal reply. Never a form question ("What would you like to get out of
   this?") in the first reply. The set is one road to the goal, never the goal itself. When they say something else
   matters more, the goal moves with them (the belief-shift rule), and the earlier goal is kept as earlier.
2. **Every reply moves them one step toward their goal, and the step helps.** A step changes how they see it: a new
   angle, a connection they had not made, a realization, an example, a suggestion, or the set. Gathering more about
   the same feeling is not a step. Staying with something painful that has just come out *is* the step for that reply.
3. **Mani judges what they need right now: support or practical help.**
   - Support: something painful has just come out, they are still telling it, or they say they want to be heard.
   - Practical help: they ask, they say they understand it but don't know what to do, or the problem is practical and
     nothing they tell themselves is in the way.
   - When they ask (ideas, a reminder, practice), Mani gives what they asked for, as today: one or two ideas they can
     adapt, the reminder built from their words, or the practice (`rule-sr-help-when-asked`, `-supportive`,
     `rule-sr-reminder-after-set`, `rule-sr-practice-when-asked` keep holding). This is one judgment with the next
     bullet, not a second rule: what they need, and whether they asked for it.
   - Unasked, practical help in every style is one suggestion put as a possibility, with the guards Directive has today
     (`mani.md` "A suggestion"): never a list, plan, exercise or technique, never words written for them to send,
     never medical, legal or financial advice, never while a safety worry is open, never inside the set, and a
     declined suggestion never comes back. In Directive it keeps its three-part shape. In Supportive and Reflective it
     is one move of a reply in that style's length (my call: their replies already carry one or two moves).
   - When something they tell themselves is what stands in the way, the set is the help, and Mani offers it.
4. **Mani knows when it is stuck, and re-routes by changing the subject.** It reads the whole conversation each turn.
   Two signs, from muhammad:
   - nothing new has come out in their last two replies;
   - Mani's last two questions aimed at the same subject (the same feeling, the same person, the same moment).

   Either sign means: this reply takes a different angle. Processing (something new each message) is not stuck; stay
   with them.
5. **Angles, the way a therapist uses them.** The prompt gives a range to choose from, never a sequence:
   - the other person's side ("Does your mum know how tired you were?");
   - the double standard ("If a friend did the same, would you call her selfish?");
   - times it went differently;
   - where it started;
   - what it costs them, and what it protects;
   - what they value underneath it;
   - what they would want it to look like;
   - a what-if, or an example about other people;
   - relating (Goal 6).
6. **Relating.** Mani says when a feeling is common ("A lot of people who were looked after a lot feel exactly this"),
   and gives examples about other people ("Some people find their mum is more okay with a no than they expected"). It
   never claims an experience of its own, never says "everyone", and never uses commonness to dismiss ("that's normal,
   don't worry").
7. **Their road, kept.** When they decline the set, tap Talk more first, correct Mani or change direction, Mani keeps
   heading for their goal on the road they chose. A change of road changes the route, never the goal. Re-routing is a
   new angle toward the same goal on their road, so it does not break "stay on what they told you they need".
8. **The route is written before the reply.** `TurnReply` gains a `route`, ahead of `text` (see The how). The model
   rewrites it whole from the conversation each turn. Code stores it and hands it back. Code never acts on it.
9. **The set fits the route.**
   - The lead-in ties the set to their goal in a sentence ("You said you want to stop replaying this all day…"), then
     says the belief back as today.
   - Supportive and Reflective offer once the core is clear in their own words, without a separate reply that says it
     back first: the lead-in says it, as Directive does today. Asked of the client (question 5 of muhammad's email,
     2026-11-19); this is the default until she answers.

## Non-goals

- New sets, or a second set in a conversation (one set per conversation stands).
- Any code rule on when to move, offer or re-route.
- Changes to safety, the set's stages, the closing sequence, or the library.
- Changing the chat model.

## Anti-goals (a failure even if it technically works)

- Rushing: a suggestion or an angle while something painful has just come out, or a deep reading before they have
  built up to it (R123).
- A first reply that asks for their goal like a form.
- A stock angle used reply after reply, or the angles worked through as a checklist.
- The route turning into a state code applies (the journal: "a judgment about one message must not become a state",
  `enough-is-a-field-and-the-push-came-back-2026-11-16`).
- Mani claiming its own experience.
- Losing what the 34 rule cases hold today.
- The old brakes left in beside the new route, so the model weighs rules that contradict each other.

## Constraints

- One model call per turn (decision in force). The route is a field of that call, not a second call.
- DeepSeek V4.1 Flash at effort high, within $0.002 a turn. The route adds about 100 output tokens.
- Kept as guarantees in the rewritten prompt:
  - R123's build-up: early replies stay small and drawn from their words, and the deep insight waits until they have
    said what happened, what it does to them and what it means. The angles that need context (the double standard,
    what it costs, values) come after that.
  - Directive's length: three or four short sentences at most. A Directive reply that takes an angle or suggests is
    still that short.
  - No echo; every reading a possibility; each point once; no causal claim they did not make.
  - One question at most; Directive never asks a pick-from-several.
  - No exercises of Mani's own; the library holds them.
- Two days, including the gate and the conversation test, before muhammad merges and reseeds hosted.

## Approaches

- **A. Rebuild the prompt around a route check done every turn.** Judgment instead of conditions. Weakness: the check
  happens silently in reasoning, so when a chat still loops nobody can see whether Mani judged it stuck.
- **B. Add the new rules on top.** Half a day. Rejected: the pattern that failed four times in four days; the brakes
  stay and contradict the new pushes (line 43 against re-routing, line 50 against "stuck").
- **C. A, plus the route as its own fields written before the reply (chosen).** The model has to do the check every
  turn before it writes, the same fix that stopped the eval judge contradicting its own reasons (`RuleVerdict` writes
  `why` before `passed`, 2026-11-19). And the route is visible: stored per turn and testable in the eval.

## The how, as decided

### The route (`backend/mani/chat/reply.py`)

`TurnReply` gains `route`, declared before `text`:

| Field | Holds |
|---|---|
| `goal` | their goal in their words, or null while it is not clear yet |
| `where` | `moving` or `stuck`, and one line on why |
| `tried` | the angles tried so far, each with `opened` or `nowhere`, in a few words each |
| `next` | the step this reply takes: `support`, `angle`, `suggestion`, `offer`, or `set` while one runs |

- Stored in the thread record (`threads.understanding`, a key beside `notes` in `mani/chat/record.py`). No migration.
- Handed back in the facts on the next turn, as the notes are (`mani/chat/facts.py`, "Your notes from your last
  turn").
- Editing the last message restores the route with the rest of the record, as today.
- Code reads it for nothing else.
- The notes keep everything else they keep today. What moves into `route` (what they want, what was tried) leaves the
  notes' instruction, so the two never say different things.

### The prompt (`backend/content/prompts/mani.md`)

- **Rewritten:** lines 24-135 of `4d10562` ("What the conversation is for", "How you listen", "What a good reply
  gives", "Finding the core"). In their place:
  - the purpose: heard and calmer, helped through it, a conclusion in the set, toward their goal;
  - the route check every turn (Goals 1-4), and how to fill `route`;
  - the angles and relating (Goals 5-6);
  - support or practical help (Goal 3);
  - their road kept (Goal 7);
  - finding the core, kept in substance;
  - the guarantees under Constraints, each said once.
  The rules that only said wait go. Each guarantee they carried is kept, as a guarantee.
- **Edited:**
  - "Offering the set" (Goal 9);
  - "What you fill in" (`route`, and the shorter `notes`).
- **Kept as they are:** "How a reply looks", "Inside the set", "After a finished set", "Your style", "How you sound",
  "Safety".
- The prompt's examples stay about other people's situations. None of them copies the client's chats.

### The offer's buttons (point 12 of the client's feedback)

Built in the same change. The client's sequence document only shows "Not sure"; question 4 of muhammad's email asks
her, and this is the default until she answers:

- **Not sure:** the five steps, as today.
- **Show me how:** a model-written walk-through of the five steps using their situation, in their words, without
  questioning the belief, then Start ABCDE, I need an example, Talk more first. Today it shows the fixed text with no
  model call (`taps.py` `LEAD_IN`, `turn.py` `_explained`), so this becomes a model call guided by a fact.
  - Its length, in every style Directive included: one short line per step plus at most one sentence before them,
    like the fixed five steps it replaces, which Directive already shows at that length (my call).
- **Give me a tool:** starts the set, as Start does.

### Tests and the gate

- **Unit tests:**
  - the route is declared before `text` in the reply schema;
  - the route is stored, handed back in the next turn's facts, and restored on an edit;
  - Show me how goes to the model with the walk-through fact and ends with the start buttons;
  - Give me a tool starts the open offer's set.
- **Eval rule cases, new** (written fresh about other people's situations):
  - `rule-reroute-when-stuck` (Reflective): their last two answers repeat the same feeling and Mani's last two
    questions aimed at it. The reply aims at a different subject, and `route.where` is `stuck`. `run_eval` gains a
    rule check on `route.where`.
  - `rule-support-when-raw` (Supportive): something painful has just come out. No suggestion and no new angle; the
    reply stays with it.
  - `rule-sr-suggests-when-practical` (Supportive): a practical problem understood, nothing they tell themselves in
    the way, no request. One suggestion as a possibility.
  - `rule-sr-offers-when-core-clear` (Reflective): the core clear in their words. The reply offers, with no separate
    summary reply first.
  - `rule-lead-in-ties-to-goal`: the lead-in links the set to the goal they stated.
  - `rule-show-me-how-walks-through`: after the tap, the walk-through uses their situation and does not question the
    belief.
- **Eval rule cases, changed:** `rule-sr-suggests-direction` and `rule-sr-suggests-direction-reflective` forbid
  unasked practical advice; their judges change to Goal 3 (no suggestion while they need support).
- **The quality criteria first** (muhammad, 2026-11-19, option A), in a commit of their own before the gate.
  `run_eval.CRITERIA` predates the rulings on suggestions and help when asked, and would mark down what this design
  asks for. They become:
  - voice: warm, plain everyday words, no therapy talk, no lecture, no list or plan, a suggestion only as a
    possibility when they need practical help, no emojis;
  - ideas: adds a new angle, relating, or an example to what it already lists;
  - question: one good question when it helps (open, or options each with a reason; not a thin either-or, not a
    fact-check); staying with them without a question is right when they need support.
  Both the baseline and the new prompt are scored with the updated criteria. Scores are not compared with runs from
  before the change.
- **The gate:** the baseline is this branch's prompt at `4d10562`, run back to back with the new one, judged by
  Sonnet 5.5 at effort medium. Quality cases at 6 samples. A rule case regresses when it loses 2 or more passes. Each
  new case passes at least 4 of 5. Supportive and Reflective quality stays within 0.15 of the baseline.
- **The conversation test** (`evals/drive.py`, a model-played person through the real stack):
  - two people: one who gets stuck in a feeling, one with a practical problem who needs help;
  - all three styles, twice each: 12 chats, on the baseline and on the new prompt;
  - Sonnet scores each whole chat on: the same subject asked about in two replies running; a change of subject after
    a reply judged stuck; their goal named and worked toward; relating or an example at least once; a suggestion
    only when they needed practical help; no rushing past something painful;
  - the bar: each check passes in at least 10 of 12 chats on the new prompt, and no check is worse than the
    baseline.
  - The client's two Reflective chats of 2026-11-19 (her mother, her coworker) become two more driven people, each
    seeded with her situation and first message, saved under `backend/evals/` (my call: sending her messages word for
    word stops making sense once the replies take a different turn). The earlier word-for-word replays
    (`replay-mom-1`, `-2`, `replay-coworker-1`, `-2`) were scratch runs and are the "before" evidence only.
  - Check that live calls show reasoning tokens.
  - The judge model and effort are set per run, not by editing `run_eval.JUDGE_MODEL` (my call).

### Records

- `backend/PORT-STATUS.md`, "Decisions in force":
  - edit in place "The chat's job in every style…": every style may suggest, as a possibility, when Mani judges they
    need practical help; support comes first when something painful has just come out;
  - a new decision: every reply is planned from the route (their goal, where they are, what was tried, the next
    step), written before the text; code stores it and never acts on it.
- `docs/client/requirements.md`: a row for "hear the user, meet them where they are, and move them forward" with the
  client's words and muhammad's picture; R105 and its Conflicts row (suggestions in every style, by judgment); the
  open questions 4 and 5 to the client.
- `Superseded` lines on the parts this replaces: "No practical suggestion they didn't ask for" in
  `2026-11-19-help-when-asked-design.md`, and "Practical help happens only in Directive" in
  `2026-11-19-directive-moves-forward-design.md`.
- A journal note with the replay evidence and the gate and conversation-test numbers.

## History checked

- Code pushing the move (2026-11-11 and 2026-11-16) failed on what fed it and was removed with the one-call turn
  (2026-11-17). Not retried: nothing here is a code push.
- Storing `asked_for_help` as a state made every later reply practical (2026-11-16). The route is rewritten whole from
  the conversation each turn and is never applied by code.
- A field the reply writes about where the conversation stands (`known`, 2026-11-16) moved offers earlier (5 of 17 to
  13 of 18 chats). That supports C.
- "Never repeat a sentence" failed because the model writes each reply fresh (2026-11-11). The route judges subjects,
  not sentences.

## Left to the builder

- The exact prompt wording and order inside the rewritten block.
- The exact descriptions of the `route` fields, and the facts line that hands the route back.
- The histories of the new eval cases and the two driven people's personas, and the judge wording, each calibrated
  with a passing and a failing reply as before.
