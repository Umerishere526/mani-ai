# Every style moves forward; Directive suggests

> Superseded 2026-11-19 (the part where practical help happens only in Directive) — see [Mani drives toward their goal](2026-11-19-mani-drives-toward-their-goal-design.md)

Date: 2026-11-19. Approach chosen by muhammad, 2026-11-19 (A, refined). Size: a small change, mostly to the prompt
(`backend/content/prompts/mani.md`), plus eval cases and records.

## Intent

The client's feedback on Directive (2026-11-19):

1. Being direct is not rushing into advice. It means recognizing when enough context has been gathered, asking
   questions that lead somewhere, and knowing when to move from understanding the problem to helping solve it.
2. Nobody should have to repeat themselves before getting meaningful help.
3. Directive should reflect less and move forward more. No repeated summaries of what they already said. They want
   to feel heard, understood and helped.

muhammad's direction the same day:

- **What the chat is for, in every style:** the person feels heard and calmer, and feels listened to. The help and
  the solution is the framework (the set of questions).
- **Practical help happens only in Directive,** subtly, as a suggestion.
- **Every style suggests where to go next,** in the reply's own words, so the conversation moves forward instead of
  only asking. These are suggestions of direction, not suggested-reply buttons (asked and answered 2026-11-19).
- "What's due, and when? And what's left?" (chat `0cfd922e`) is the wrong kind of question for the chat.
- The client's documents guide the behaviour; they are not a script to follow to the letter.

## What is wrong today

- **`mani.md` forbids any practical help in the chat** ("You never give solutions in the chat…"), from muhammad's
  ruling of 2026-11-17. The active sets (ABCDE, Thought Reframe) both examine a belief. So in Directive, a person
  with a real problem gets reflections, questions or a belief set, and nothing that helps them move.
- **Questions gather facts instead of leading somewhere.** In `0cfd922e` Mani asked about the task ("What's due,
  and when? And what's left?"), two questions in one reply, while the person kept answering "pressure and
  overwhelmed". The same chat also asked "Which of those is sitting on you the most today: work, family, or
  something else?", a pick-from-several that Directive already forbids.
- **The prompt asks for echoes.**
  - Directive opens each stage with an acknowledgment ("That's a clear activating event."), which came out as
    "That's the belief: I'm failing and I can't keep up with anything." and "That's the consequence: frozen,
    staring at the screen".
  - A stage the chat already touched is said back "in one sentence in their words".
  - In the chat: "So the guilt is about reciprocity", "So the party needs your presence" (chat `ab778f45`).
- **The offer takes an extra reply in Directive.** Mani must say the core back in one reply and offer in the next,
  but the lead-in itself already says the belief back, so the person hears it twice.

## Goals

- **Every style suggests direction.** Every reply in every style gives something and, where it helps, suggests
  where to go next ("It might help to look at what you've been telling yourself since the deadline moved").
  A conversation of only questions does not move.
- **Directive gives gentle practical suggestions** once Mani understands what is happening and what it does to
  them:
  - one idea at a time, put as a possibility they can take or leave ("One option might be telling your boss what's
    happening at home. Would that feel possible?");
  - never a to-do list, a plan, steps, or words written for them (a message, an email, a script);
  - when what they tell themselves is what stands in the way, the set is still the help, and Mani offers it.
- **Questions lead somewhere.**
  - Every question is about them: what it does to them, what they tell themselves, what they want, what they have
    tried. None are about the logistics of the task (dates, amounts, what is left to do).
  - At most one question (already a rule; the example broke it).
- **Recognizing enough context, in Directive.** Once they have said what happened and what it does to them, stop
  gathering and move forward: suggest, say the core, or offer the set. Never ask for something they already said, in
  any wording (already a rule; now tied to moving forward).
- **No repeated summaries.**
  - No reply says back what they just said, in their words or in other words.
  - Acknowledging is a few words that show it landed, never a restatement ("That's the belief: …").
  - In Directive, a stage the chat already touched asks its question building on what they said, with no
    sentence that summarizes it.
- **The Directive offer comes without an extra summary reply.** When the core is clear from their own words, the
  lead-in itself says it back, and they confirm or correct it there.

## Kept as they are

- The offer floor: no offer before their 3rd message (code, `decide.py`).
- Supportive and Reflective build up to the highlight (R123), and their lengths.
- Directive's length: three or four short sentences at most.
- No exercises of Mani's own; the library holds them.
- The set's stages, lines and buttons; the bridge sentence; no arguing with the belief before D.
- After a finished set, practical help in every style (R120).
- The paused frameworks stay paused.

## Anti-goals

- Advice in the first replies, before Mani understands what is happening and what it does to them. The
  client: "Direct should not mean rushing into advice."
- Practical suggestions that replace the set when a belief is in the way. A failed approach on 2026-11-16 made every
  later reply practical, and the move to the set never came
  (`mani-vault/Journal/enough-is-a-field-and-the-push-came-back-2026-11-16.md`). That was a stored state; here it is
  the model's judgment each reply, but the eval must show Directive still offers.
- Practical suggestions in Supportive or Reflective.
- A stock suggestion phrase ("It might help to…") repeated reply after reply.

## Approaches

- **A, refined (chosen by muhammad).** In-text direction in every style, gentle practical suggestions in Directive
  only, and the echoes and fact-gathering questions removed. Prompt and eval only.
- **B. Help only through a set, offered sooner,** with Structured Problem-Solving brought back for practical
  problems. Rejected: it has eight stages, and it doesn't fit the five-step offer.
- **C. Only cut the echoes and offer sooner.** Rejected: a problem with no belief behind it still gets no help.
- **Suggested-reply buttons** for "suggestions in all styles." Rejected by muhammad, 2026-11-19; they were removed
  after testing on 2026-11-18.

## The how, as decided

- **`mani.md`:**
  - Rewrite the "You never give solutions in the chat" bullet:
    - the chat's purpose (heard, calmer, listened to; the set is the help);
    - Directive's gentle suggestions, with their limits;
    - no practical suggestions in the other styles.
  - Add direction-suggesting to "What a good reply gives", for every style.
  - Add the question rule (about them, never task logistics) and the echo rule (no restating what they just said).
  - Directive inside the set:
    - the stage acknowledgment becomes a few words that never restate their answer, worded fresh each time (this
      also closes the deferred "That's a clear activating event." repetition);
    - the "already touched" stage carries no summary sentence.
  - "Offering the set": in Directive, the lead-in may be the first time the core is said back.
- **Eval** (`backend/evals/cases.json`), new rule cases:
  - Directive, the problem understood (deadline moved, sick child, frozen): one practical suggestion put as a
    possibility; no list, plan or script; no question about task logistics; at most 4 sentences.
  - Directive, an early reply ("It's work and my family and honestly everything"): no logistics question and no
    advice yet; at most one question, about them.
  - Directive, inside the set at B, after their belief: the acknowledgment doesn't restate it.
  - Supportive and Reflective, mid-chat: the reply suggests a direction and gives no practical advice.
  - Directive, the core clear in their own words by the 3rd message: the reply offers (`action` offer), with no
    separate summary reply first.
  - Existing cases stay, `rule-no-template` included (Directive still never writes the email).
- **Gate:**
  - All rule cases pass. Supportive and Reflective quality stays within 0.15 of the baseline, run in the same
    session.
  - Then replay chats `0cfd922e` and `ab778f45` at their stalling points with the live request, and check that
    live calls show reasoning tokens. The single-reply eval missed loops before
    (`loops-came-from-the-host-the-guard-and-memory-2026-11-18`).
- **Records:**
  - `docs/client/messages/2026-11-19-directive-moves-forward.md` and new `requirements.md` rows for the three
    points.
  - The R105 row and its Conflicts row: partly restored by muhammad, 2026-11-19 (Directive, as suggestions).
  - `PORT-STATUS.md` "Decisions in force": a new decision, **"The chat's job in every style is that they feel heard
    and calmer, and every reply may suggest where to go next; only Directive suggests practical steps, gently and
    one at a time, and the set stays the help"**.
  - A journal note.

## Left to the builder

- The exact prompt wording, and where each line sits in `mani.md`. The prompt's examples must show the behaviour
  without being copied: a Directive suggestion example and a direction-suggesting example in another style, about
  someone else's situation.
- The judge wording for each new case. Calibrate each against a baseline reply that should fail (today's prompt) and
  a hand-written reply that should pass, as was done for the build-up cases.

## Addendum: the suggestion's shape and guards (approved by muhammad, 2026-11-19)

The first gate run failed. Once the suggestion became one of a reply's moves, Directive gave it in 5 of 6 replies,
but at 5 to 6 sentences, and the "work or home?" questions remained. muhammad asked for this part to be
brainstormed so that nothing breaks. Six risks came out of that, and each one is now a rule:

- **Shape.** A Directive reply that suggests is three things and nothing else:
  - a few words that show it landed;
  - one suggestion about their situation;
  - one question about whether it would work for them, worded fresh each time.
- **When a suggestion never comes:**
  - while a safety worry is open;
  - inside the set;
  - as an exercise or technique (the library holds those);
  - as medical, legal or financial advice.
- **A declined suggestion never comes back,** in any wording.
- **No choice questions in Directive.** Directive never asks them to pick between things, even two ("work or
  home?"), except when asking what they meant about safety.
- **"Where to go next," in Supportive and Reflective,** comes only once they have told you what happened, so the
  build-up (R123) holds.
- **Two eval cases are added:**
  - `rule-directive-no-suggestion-while-unsure`: Directive, with a worry open, gives no suggestion.
  - `rule-directive-declined-suggestion`: Directive does not bring back a declined suggestion.
- **The gate.** The baseline and the new prompt run back to back. Quality cases run at 6 samples; rule cases
  that set their own sample count keep it.
  - A rule case regresses only when it loses 2 or more passes against the baseline. Smaller swings were seen on
    the same prompt run twice.
  - The bars stay the same: each new case passes at least 4 of 5, and Supportive and Reflective quality stays
    within 0.15 of the baseline.
