# Hearing them, meeting them, moving them forward

Date: 2026-11-20. Approved approach: muhammad, 2026-11-20 ("go with your recommendation"). Built on
`feat/directive-moves-forward`, on `2026-11-20-understanding-and-honest-challenge-design.md`.

## Intent

Two rounds of prompt rules did not stop MANI saying people's words back, re-asking what they had already told it, and
moving on right after a painful line. Seven chat models on the same prompt failed the same way
([model test](../../reviews/2026-11-20-model-test.md)), so the causes are in our prompt and design. The client's
feedback of 2026-11-20 (their answer to muhammad's email, pasted by muhammad in the session of 2026-11-20 and recorded
word for word in `docs/client/messages/2026-11-20-hearing-meeting-moving-forward.md` with this work) sets what MANI
should do under three headings: hearing them, meeting them where they are, moving them forward. Lolly's test of `main`
the same morning repeated her earlier points (contradictions missed, feelings and reasoning both validated, Directive
too reflective, no practical direction or close); this branch already addresses them (round 2, conversation 8), and
round 3 checks them again.

## Root causes (verified in code and in stored turns, 2026-11-20)

1. **The reply frame makes every reply restate.** "How you work" opens: every reply first lets them feel heard "in a few
   warm words", then takes one step. The acknowledgement slot fills with their story; the step slot fires even after a
   painful line. The client: "MANI should not force a new insight or question into every reply."
2. **The examples retell.** "coming home to a mess that isn't yours, again and again", "Being nagged every day… And two
   weeks of dishes", "loving her and being this tired". One rule says don't; three examples and about six instructions
   ("in their words", "the belief, said to them") say do.
3. **The working picture is a summary written before every reply.** `happened` is rewritten as the whole story each
   turn, and `goal` and `doesnt_fit` are kept "in their words". The reply copies it: round 2, conversation 4, `underneath`
   "this is normal stuff everyone manages and they can't" became "So the sting is that this is normal stuff and you
   can't do it."
4. **Every letter gets its own reply and a question.** The prompt ("none is skipped") and code (`decide.stage_of`: the
   starting turn opens the first stage only, then one step a turn) make the set ask a stage the chat already answered.
   Round 2, conversation 3: A re-asked at [30] ("I already said"), B re-asked at [32] ("I've told you this bit too").
5. **The set example re-asks A and B**, and the models copy it nearly word for word ("what was happening for you right
   then?", "what did you tell yourself?").
6. **Nothing marks a painful moment.** The route's `next` has no step for it, and `needs` fills with "to have the label
   examined", so the next step is a challenge or the offer (round 2, conversation 4, "the joke gets to me more than I
   let on" got the offer).
7. **"Go deeper" asks "what it was like for them back then"** in every style: the childhood question every model asked
   in Directive.

## Goals

The client's points are numbered as in her reply (1a to 3e).

### Hearing them

1. **One purpose a reply (3a, 1a).** Each reply does what this moment needs: helps them feel understood, understands
   more, or moves forward. No reply has to carry a question or an insight. Feeling heard comes from a few words about
   what it means to them, never their words handed back. Replaces the "acknowledge, then one step" frame.
2. **No retelling anywhere outside the set's filled-in lines.** The examples are rewritten so none restates; the
   instructions that ask for their words are cut, except where their words are the point (the belief named in the
   lead-in, a filled-in stage, the new belief in E).
3. **Never ask again (1b).** When they say they already told it, MANI says sorry in a few words and uses what they said.
4. **Corrections (1c).** Acknowledge in a few words ("You're right."), adjust at once, never go back to the mistaken
   reading. Replaces "with no apology and no explanation".
5. **Possibilities, only when helpful (1d); natural words, no stock phrases (1e).** As now, plus: no scripted openers
   repeated across replies ("That sounds…", "It makes sense…").

### Meeting them where they are

6. **Understand first, no fixed count (2a).** In Supportive and Reflective, the deeper observation waits until MANI
   knows what happened and how they feel; never a number of messages.
7. **A painful moment (2c).** The route's `next` gains `stay`: something painful, or the deeper thing, has just come
   out. That reply says what it means to them and leaves room to go on: no task, no new angle, no offer, and a question
   only if it opens room. One reply, then follow them; never prolonged by default.
8. **Their need, their direction (2b, 2d)** as now: follow at once; keep the earlier concern in mind without going back
   to it uninvited.
9. **Styles shape tone, not help (2e).** Every style helps when asked. Directive moves toward a solution sooner without
   rushing to advice. Directive's root questions stay in the present; Supportive and Reflective may ask about the past.
   The "what it was like for them back then" line leaves the shared section.

### Moving them forward

10. **Help when asked (3b)** in that reply, as now.
11. **When to offer (3c, "When to offer").** Only when all hold: the belief is clear, it stands in the way of what they
    want, and what they need now is another way to see it (`needs`), not to be heard or a practical step. A belief
    alone never triggers it. Never in a `stay` reply.
12. **The offer in one reply (3d).** A short lead-in that ties the questions to what they want, in their situation, and
    names the belief once (as a possibility if they haven't said it). No separate reply that says the belief back
    first: "name it as a guess in one reply, offer in a later one" is removed.
13. **After the set (3e).** Respond to what they found; a next step only when it would help (today the closing reply
    always asks about one). When they have what they came for, let it end: Keep Chatting, Go to Library and Finish for
    Now stay as they are.

### The three buttons ("A few decisions")

14. **Not sure:** MANI writes, in their style, what ABCDE is, how its five steps work and how it might help with their
    concern (the client's five-steps text by style is the material, no longer sent word for word), then the start
    buttons (Start, I need an example, Talk more first).
15. **Show me how:** as now (each letter shown with their situation), and never a detail they didn't give: a letter the
    chat hasn't reached says what they would look at there. Then the start buttons.
16. **Give me a tool, and Start:** the set begins at once. The starting reply shows each stage the chat already
    answers as its letter line and one short line from what they said, then asks the first stage still missing. No
    confirmation round (muhammad, 2026-11-20): they can correct any line, and a correction is taken as in Goal 4. Each
    missing stage after that gets its own reply, in order, as now.
    - **Only stages the person answered in their own words are filled in.** A belief MANI named only as a possibility
      in the lead-in is not answered: B is asked, built on that possibility ("Is it closer to '…', or something else?"),
      never re-asked from scratch. (My call.)
    - **The filled-in stages are always the first ones, in order** (A; A and B; A to C; A to D). The start asks the first
      stage not answered; a later stage the chat touched is asked one layer further when the set reaches it, never told
      again. Code changes only for the starting turn; one step a turn afterwards stays. (My call: a gap would need code
      to know which stages were filled, and that is the retired stage store.)
17. **A typed answer to the lead-in** no longer gets the five steps. A clear yes starts the set as in Goal 16; a clear no
    declines; a question or reply about the offer is answered in a sentence or two, and the lead-in's three buttons are
    shown again. Anything else (another subject, something painful, a safety worry) lets the offer lapse, as today, and
    the reply follows them; the set may be offered again later. (My call.)
18. **Both sets.** Goals 11 to 17 apply to every set, ABCDE and Thought Reframe, worded from each set's own stages,
    lines and five-steps text (`explain`), never ABCDE's letters for another set. (My call.)

## Non-goals

- Changing the chat model (DeepSeek stays; GLM 5.3 Flash and Muse Ember are retested only after this, as muhammad's
  call).
- The failed-reply text with 911/988 and a more concrete safety help line: raised separately, unchanged here.
- Any eval.

## Anti-goals

- MANI turning cold to avoid retelling: a few meaningful words still come first when the moment needs them.
- A filled-in stage that invents anything: a stage the chat hasn't answered is asked, never guessed.
- The set feeling like a form, or Supportive and Reflective losing depth.
- Offering the set whenever a belief appears.

## Constraints

- One model call a turn; code keeps only its guarantees (decisions in force).
- The prompt does not grow: it is 3,637 words now, and the rewrite aims at 3,400 or fewer.
- Examples are about other people, never the review set's scenarios. `# Safety` is unchanged.
- No evals. Testing is round 3 of the review set in the browser, reviewed in Claude Code. MANI's replies cost about
  $0.30 a round (measured $0.0019 a turn); said to muhammad before the run.
- muhammad's records (decisions in force, requirements, the client message) are shown as exact text before writing.

## Approaches

- **Remove each cause at its source (chosen).** The prompt's frame, examples and set section rewritten; the route loses
  `happened` and gains `stay`; two code changes: the starting turn may open at the first missing stage, and the three
  buttons and a typed answer follow Goals 14 to 17.
- **More rules on top of the current prompt (rejected).** Two rounds showed rules lose to the reply frame and the
  examples.
- **A code-owned stage walk with a store of known stages (rejected).** Tried 2026-10-13 and retired 2026-11-17: it felt
  like a questionnaire, held about 2,000 lines, and still re-asked.
- **A second call that strips echo before sending (rejected).** Breaks the one-call turn and doubles cost; it treats the
  symptom.

## The how

- `backend/content/prompts/mani.md`:
  - "How you work": Goals 1 to 9 (frame, corrections, "I already said", `stay`, root questions in the present for
    Directive moved to "Your style").
  - "Your working picture": no `happened`; `goal` and `doesnt_fit` briefly, not in their words; `next` gains `stay`.
  - "The set of questions": Goals 11 to 13 and 16: the offer's conditions and one-reply lead-in; the starting reply's
    filled-in stages; "each stage gets a reply of its own… none is skipped" becomes "each stage still missing".
  - "How it sounds": rewritten; none restates, and the set example shows a Give me a tool start with A and B filled in
    and C asked, then D from what didn't fit.
- `backend/mani/chat/reply.py`: `Route` without `happened`; `next` allows `stay`.
- `backend/mani/chat/facts.py`: `PICTURE` without `happened`; a stored route that still has `happened` reads without it;
  the running and feelings lines follow Goals 13 and 16; the framework guide says the example questions are only for
  what the chat doesn't already hold.
- `backend/mani/chat/techniques.py`: `FIRST_STAGE_OPENING` describes the filled-in start.
- `backend/mani/chat/decide.py`: `stage_of` lets the starting turn open at any stage (one step a turn afterwards,
  finish only on the last stage); a clear yes to the lead-in starts from the lead-in itself; a typed answer that is
  neither shows the lead-in buttons again instead of the five steps.
- `backend/mani/chat/turn.py` and `taps.py`: Not sure goes to the model with a fact (Goal 14) and the start buttons;
  Show me how's fact gains "never a detail they didn't give".
- Tests for each code change (fakes from real interfaces, as now), including: a stored route with `happened` still
  reads; the starting turn opens at a later stage; a typed "maybe not yet" shows the lead-in buttons, not the steps.
- `docs/reviews/review-set.md`: the client's three scores (hearing, meeting, moving forward) beside the five questions;
  conversations 1, 3 and 6 tap Not sure, Give me a tool and Show me how in turn.
- Round 3 of all eight conversations; the bar is 8 or more on all five questions and the client's three.
- Records, shown first: the client's message file and requirement rows from R129; decisions in force changed: one stage
  a turn (Goal 16), the offer's three steps (Goals 14, 17), the set's opening sentence (Goal 16), the closing reply's
  next step (Goal 13), the route (root cause 3, Goal 7). The conflict with the client's sequence document ("every letter
  on its own reply") goes in `requirements.md`: her newer message wins.

## Left to the builder

- The prompt's wording and the rewritten examples, within the word cap.
- The fact texts for Not sure, Show me how and a typed answer.
- How the lead-in buttons are shown again after a typed answer (a new lead-in row or the same one, kept current).
