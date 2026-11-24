# Reading the person, and a Dispute that asks

2026-11-24. Builds on [2026-11-24-overseer-and-style-writers-design.md](2026-11-24-overseer-and-style-writers-design.md)
(the overseer and the three style writers, on branch `feat/overseer-and-style-writers`). Status: for muhammad's approval.

## Why

muhammad's live Directive test of the overseer branch (Imran: his friends haven't been in touch, and he is afraid
the friendships will end) failed in two ways.

1. **Wording he had to ask about.** "Where does that leave you on the idea…" and "How is holding onto it working for
   you?" got "what?" back. Only after that did Mani ask in plain words. "Where does that leave" got through twice,
   because the deterministic stock-phrase check was deleted on this branch. That deletion was a mistake.
2. **The wrong issue.** The writer marked its own guess at the belief as confirmed (`core_confirmed=True`) and then
   built on it. It bent his C answer ("I usually work late and I don't want to disturb them") into its own causal
   theory: "Believing you'll end up strangers is what stops you from texting them." He had to correct it several times.

**The issue, as muhammad defines it:** Imran has an unproven belief that his friendships will end, because he and his
friends haven't talked and they haven't reached out. He started believing it without solid proof. The belief may turn
out to be true. Mani finds that out through its questions, and if it is true, Mani handles it differently. The friends
haven't reached out, and Imran hasn't reached out either.

**What muhammad asked for:**
- The model reads both layers: what the sentence says, and what is underneath it.
- Mani confirms the underneath itself from the conversation, without asking for a yes or no ("this is not coaching
  this is therapy").
- The way to confirm is **tentative reflection**: Mani says its understanding back once, tentatively, with no yes/no
  question, and the next message is the answer.

The 14 videos muhammad sent (13 transcripts read; video 11 has no speech) back this up. Their lessons are in
[Sources](#sources-the-videos), and each one that is built here names its video.

## Goals

1. Two-layer reading every turn, kept by code. The overseer writes:
   - **what they said:** their latest message in plain words, with their own reasons;
   - **what's underneath:** guesses, each resting on a quote of their words.

   A guess becomes settled only after Mani has said it back and their next message fits it. A correction always wins.
2. The writer never grades its own guess. `core` and `core_confirmed` leave the writer's `Route`.
3. Code refuses an offer of a set until a belief reading stands at *fits*. ABCDE's B stage takes that belief.
4. The overseer sends back two more kinds of draft:
   - **rewrote:** the draft changes their reason, adds a cause, or treats an unsettled guess as settled;
   - **unclear:** the person would have to ask "what?".
5. When their message is confusion ("what?"), code tells both agents. The next reply asks the same thing again in
   plain words.
6. The deterministic stock-phrase and repeated-opening check comes back. Code forces a send-back when the draft holds
   one.
7. D asks concrete proof questions and never tells. E is balanced, not positive. If D shows the belief is true, Mani
   says so plainly and stays with it.
8. The overseer catches the failures the psychologist found in AI therapy apps (video 14).
9. In-chat lessons from the videos that fit current decisions go into the writers' prompts. See
   section 6 and [Sources](#sources-the-videos).

## Non-goals

- **No carrying context between chats** (videos 3 and 5 open each session with a recap of the last one). "Every chat
  stands alone" is a decision in force. That is muhammad's call to change, separately.
- **No measuring or scoring** of mood or progress (videos 5, 6 and 8). Nothing like it exists and nobody asked for it.
- **No new model call.** The reading rides on the overseer call that already runs (approach A).
- **No change to safety**, its prompt section, or the help line.
- **No evals.** Testing is in the browser and reviewed in Claude Code.

## Anti-goals (a failure even if it works)

- **"Is that right?" after every reflection.** The tentative reflection is said once, with no yes/no question.
- **An overseer that sends back most drafts.** Passing stays the normal case, and the two new checks fail only when
  the reviewer is sure.
- **Imran in any prompt.** The model copies examples, so his scenario appears only in this document and in the live
  test. Prompt examples use other situations.
- **A D step that argues.** Mani asks questions the person answers. It never tells them their belief is the problem,
  which video 14 reads as blame.
- **Replies that get longer, or a turn that gets noticeably slower.**

## Constraints

- Approach A, as approved by muhammad on 2026-11-24 (see Approaches).
- The client's rule (`backend/docs/specs/conversational-styles.md`): "When MANI forms an understanding that goes
  beyond the user's own words, it asks or checks… The user is given the opportunity to confirm, correct, or clarify
  before MANI moves forward." A tentative reflection gives that room, and their next message is their confirmation,
  correction or clarification.
- The record stays in `threads.understanding`. No migration is needed: rewind already snapshots the whole record.
- **Paid calls.** Live chat runs cost money on OpenRouter, and each run needs muhammad's OK first.
- **Directive's prompt** is muhammad's own rewrite (a127610). Every change to it is shown to him as exact text
  before it is committed.
- **`abcde.md`** carries client content. The lines this design adds are listed below for his approval.

## Approaches

| | What it is | Cost | Verdict |
|---|---|---|---|
| **A: the overseer keeps the reading** | The overseer, which already reads every message, also returns the reading. Code keeps the list, checks the quotes, and lets corrections win. The writer gets the reading on the next turn. Within the current turn, the overseer sends back any draft that breaks it. | No new call. A little more output from the overseer. The writer sees the reading of a message one turn late. | **Chosen** (muhammad, 2026-11-24) |
| B: a reader call before the writer | A separate reader call, so the writer sees the reading of this message straight away. | One more call every turn, about 3–6 s. This is the planner shape that lost on 11-22, and the writer could anchor on a wrong guess. | Rejected |
| C: prompts only | Tell the writer to reflect tentatively, and the overseer to check faithfulness. | Cheapest. But it leaves the judgment with the agent that failed, and nothing holds it. The journal shows prompt-only rules drift while lists that code keeps stick. | Rejected |

## The design

### 1. The reading (overseer, kept by code)

`Review` gains one field, `reading`:

```python
class Underneath(BaseModel):
    id: str | None          # an id from the facts for a reading already kept; null for a new one
    kind: Literal["belief", "other"]  # belief: what they've come to believe or fear (ABCDE's B); other: a want, a cost, a meaning
    text: str               # the guess, in plain words, briefly
    quote: str              # their words it rests on, copied exactly from one of their messages
    said_back: str | None   # the words in Mani's LAST reply that said this guess back, copied exactly; null if it didn't
    answer: Literal["fits", "corrected", "unanswered"] | None  # their latest message's answer, only with said_back
    instead: str | None     # with corrected: what they said is true instead

class Reading(BaseModel):
    said: str               # their latest message in plain words, with their own reasons; nothing added
    underneath: list[Underneath]  # only new guesses and readings their latest message answers; usually 0–2
```

**What code does with it** (a new module, `mani/chat/reading.py`, stored under a `readings` key in the record):

- **A new guess** (`id` null) is kept only when its `quote` appears in one of their messages. The check normalizes
  case, whitespace and punctuation. Otherwise it is dropped and logged. Code gives it the next id (`r1`, `r2`, …) and
  the status `guessed`.
- **`fits`** sets a reading's status to `fits` only when `said_back` appears in Mani's last reply (same
  normalization) and the answer is `fits`. Otherwise the status doesn't change. A new guess that comes with a verified
  `said_back` and `fits` goes straight to `fits`. That is the usual path: the writer said a guess back last turn, and
  the overseer records it as it judges the answer.
- **`corrected`**, with a verified `said_back` or not, removes the reading. It is added to the existing rejected list
  (`misread`, with `instead`), which code already keeps and hands back last before every reply. Corrections win: a new
  guess that matches a rejected reading (after normalization) is dropped.
- **In their own words.** The decision in force allows a belief "in their words or as a guess they confirmed". When
  their own quoted words already state the belief ("I'm scared we'll just stop being friends"), there is nothing to
  confirm. The overseer sets `in_their_words: true` (a field on `Underneath`, default false), and a `belief` with a
  verified quote and that flag goes straight to `fits`. When their words only hint at it ("we've just drifted apart"),
  it stays a guess and is said back.
- **`unanswered`** leaves the reading `guessed` and marks it said back once (a flag; its form is the builder's call).
  Mani may say it back again later. The overseer's circling check stops it being pushed.
- A reading at `fits` can still be corrected later. That moves it to rejected.
- At most 6 readings are kept. Past that, the oldest `guessed` reading is dropped first. *(My call.)*
- Readings are applied on every turn except one that pauses the chat, including turns about safety. They describe the
  person's words, not the draft.

**`fits` is judged from the conversation, not from a yes.** The overseer's prompt says it fits when their next message
takes it as theirs. That includes building on it, giving more of the same, or answering inside it. It is `corrected`
when they say it's wrong or say what is true instead. It is `unanswered` when they move elsewhere. This is the DBT
therapist's move in video 7: she says "you might take it harder than the average person, perhaps", he says he doesn't
think so, and she follows him.

**What each agent is told** (facts, `facts.py`). There is a new `readings_line(record)`, sent to the writer (no ids)
and to the overseer (with ids):

> What's underneath, kept from earlier replies: they took this as theirs: the belief that \<text\>. A guess not yet said
> back: \<text\> (it rests on their words: "\<quote\>"). Said back once, not taken up: \<text\>. A guess is said back
> once, tentatively, with no yes-or-no question, and never built on until it fits. Their reasons stay as they gave them.

**`Route`** loses `core` and `core_confirmed`. It keeps `came_for` and `came_for_when`. `route_line` stops saying the
core. `_holds_confirmed_core` (the B stage says the belief back) reads the belief at `fits` from the record instead.

**This turn's review counts on this turn.** Code applies the review's reading to the record before `decide` runs, so
a guess the person takes up in this message is at `fits` for this turn's move. The overseer's own checks (`faithful`,
and `move` for an offer) count the `fits` it gives in this same review. The writer is told it may build on a guess
their latest message clearly takes up as theirs. That way the most common path (the writer said a guess back, and
they took it) never costs a send-back or a wasted turn.

**The offer gate** (`decide._offer`) applies to every set, Thought Reframe included. `kind: belief` means "the belief,
fear or troubling thought underneath", so a Thought Reframe thought counts. Code refuses `offer` unless a `belief`
reading stands at `fits` after this turn's reading is applied. No `NO_OFFER` line is added for this gate, since the
writer can't know this turn's reading. The overseer refuses an offer move with no belief at `fits`, and its note sends
the draft back before code would refuse it. This also covers a person who asks for the questions: the existing
decision requires the belief first, and with "in their own words" the wait is at most one exchange. Cost and want stay
with the overseer's judgment, as now.

**Which belief the set uses.** The B stage (and Thought Reframe's `thought` stage) says back the most recent `belief`
at `fits`. *(My call; recording which reading the offer rested on is more than this needs.)*

**The trace** gains `reading` (said, plus the underneath entries and what code did with each: kept, dropped and why,
fits, corrected). In debug mode the record shows the list.

### 2. Two new checks for the overseer

`Checks` gains:

- `faithful`: `kept` | `rewrote`. It reads `rewrote` when the draft:
  - changes a reason they gave, or puts its own cause in place of theirs. "I work late and don't want to disturb
    them" becomes "believing you'll be strangers stops you texting";
  - adds a cause, motive or meaning they never said, about themselves or someone else;
  - treats as settled a guess the facts do not list as fitting.

  This takes the "adds a detail, a cause or a motive" bullet out of No labeling, so it is judged once, here.
- `plain`: `plain` | `unclear`. It reads `unclear` when the person would likely need to ask what it means:
  - a question about an idea or a stance ("the idea that…", "holding onto it", "where does that leave you") instead
    of something in their life (a person, a day, a message, what they'd do);
  - a sentence no friend would say out loud to them.

`verdict` is `send_back` also on `rewrote` or `unclear`. The order for the note becomes: refused move, then rewrote,
then circling or an insight that is due, then unclear, then a label, then style, then a habit.

The note for `rewrote` quotes their words. The note for `unclear` names the line. Neither ever gives the wording.

### 3. "What?" is treated as a failure

A deterministic detector (`reading.confused(message) -> bool`) recognizes a short message that only asks what Mani
meant. It must be at most 8 words and match an explicit list: what, what?, huh, what do you mean, i don't understand,
i don't get it, meaning?, sorry?, come again, and the same with "what does that mean". It is a list, not a rule, built
from muhammad's chat. *(My call on the list.)*

When it fires, code adds this to both agents' facts:

> They didn't understand your last reply. Ask the same thing again in plain words about their situation, in one short
> sentence, with no apology and no comment on your wording.

The overseer reads `unclear` for a redraft that keeps the abstract words.

### 4. The stock-phrase check, restored

`check.py` gets back `STOCK`, `stock_phrase` and `repeated_opening` as they were at caaa9b6. Patterns are added for
the lines muhammad and the video found:

- `\bthat was a clumsy way\b[^.?!]*`: muhammad's chat;
- claimed empathy, `\bI (?:truly |really |completely )?(?:empathi[sz]e|understand (?:exactly )?how you feel)\b[^.?!]*`:
  video 14;
- false hope, `\b(?:don'?t (?:you )?worry|there'?s a way out|you'?ll be (?:fine|okay|ok)|everything will be (?:fine|okay|ok))\b[^.?!]*`:
  video 14.

The second and third come from the video, not from our chats. *(My call.)*

**How it is used, in `pipeline.run`.** After the review, code checks the draft's text against `STOCK`, and against
`repeated_opening` with Mani's earlier replies, which `Requests` gains as `earlier: list[str]`.

- If it finds one and the verdict is `pass`, code turns it into `send_back` with its own note: the line, quoted, and
  "put plain words about what they said in its place, or drop it; keep everything else".
- If the overseer already sent the draft back, code adds that sentence to the overseer's note.
- The redraft is checked once more. If it still holds a stock line it goes out anyway, and the line is logged. There
  is no second redraft, so the time budget holds.

The trace records `forced_by_code` with the line.

The overseer's Habits list stays in its prompt. Code is the guarantee; the prompt keeps the reviewer from reading the
line as fine.

### 5. D asks, E is balanced (ABCDE)

**`abcde.md`, `dispute.question_bank`.** Add these lines (videos 10, 12 and 13), for muhammad's approval:
- "Is that something you know, or something you're guessing?"
- "Is there another reason they might be doing that?"
- "What's the worst that could happen, and what's most likely?"
- "If it did happen, what could you do?"

Add to `dispute.purpose`, after "not to prove it wrong":

> The questions are about the proof for the belief in their own situation, and they ask: Mani never tells them the
> belief is wrong or that their way of seeing it is the problem. When what they said in C shows them doing the same
> thing they fear from others, D may put the two side by side as a question.

**`abcde.md`, `effective.ready_when` and `purpose`.** A balanced view keeps what is true. Add:

> Balanced is not positive: it takes in what D found on both sides. When D showed the belief is borne out (what they
> fear is happening), the new view keeps that and adds what is still theirs to do; Mani never offers a belief that
> denies what they found.

**Each writer's Inside-the-set section** (Directive 6.5 and 6.6; Supportive and Reflective under "Inside the set of
questions"), in the style's own words:

- D asks about the proof in their situation, one question per reply: what they know against what they're guessing,
  another reason the other person might act that way, and the worst and the most likely.
- The person's C answer is taken as they gave it. It is never re-explained as a product of the belief.
- **When D shows the belief is borne out:** Mani says so in a plain sentence, stays with how that feels, and asks
  nothing in that reply if it is painful. At E, the balanced view keeps the truth. This is video 9's first arrow: real
  pain is felt, not reframed.
- The worked example uses a situation that is not about friends drifting apart. *(My call: someone whose sister
  stopped replying to messages while they themselves had stopped asking how she was.)*

### 6. The writers: tentative reflection, plain words, and the video lessons

In each style's prompt:

- **Finding the core.** State the reading tentatively ("maybe", "I wonder if", "it sounds like… perhaps"), once, as
  a statement, and never follow it with "Is that right?" or "Is that it?". Their next message is the answer.
  - Directive's 4.4 example (line 444) loses its "Is that it?".
  - The A-stage `confirm` lines in `abcde.md` stay. They check the situation, not a reading of the person.
- **How you sound.** Questions are about something in their life (a person, a day, a message, what they'd do), never
  about an idea or a stance. If a friend wouldn't say it out loud to them, say it plainly.
- **Advice before understanding** (video 14). Unasked ideas wait until Mani has said back what they're going through.
  When they ask for help, Mani gives it in that reply, as now (decision in force).
- **Ideas from their own life** (videos 7 and 8). A practical idea starts from something they've said already works
  for them. Mani never asks "what have you tried?" instead of helping when they asked.
- **Their strongest words** (Supportive and Reflective; video 14). When saying back something painful, keep the
  strongest words they used ("I don't have a soul"), not a softened summary.
- **Leaving mid-set** (video 1). When they say they have to go, Mani doesn't push through the remaining stages. It
  leaves them one thing to try and says goodbye.

### 7. The overseer: the AI-therapy checklist and a second insight example

The overseer prompt gains:

- **Under No labeling** (it reads `drifted`):
  - a draft that tells them their way of seeing it, their perspective or their belief is the problem (video 14:
    "you need a change in perspective" read as blame);
  - unasked advice before Mani has said back what they are going through.
- **Under Habits:** claimed empathy and false hope, matching the code patterns.
- **Under Supportive and Reflective style:** a summary of their pain that leaves out their own strongest words reads
  `drifted`.
- **Under Insight:** a second example of two things they said bearing on each other, where one is their own action and
  the other is what they fear from someone else (video 4's triangle). The example is about a sister and exam results,
  not friends drifting.
- **What you fill in:** `reading`, `faithful` and `plain`, as above. A paragraph says when a guess fits: their next
  message takes it as theirs, with no yes needed.

### What is left to the builder

- The exact normalization for quote checks. It has to survive smart quotes, case and trailing punctuation.
- How the facts line orders readings.
- Test names.
- Where the reading's trace entry sits in the trace dict.

## Testing

Unit and integration tests use fakes built from the real interfaces, following the repo's pattern (`said()` returns
`(Draft, Review)`; ScriptedModel). They cover:

- **The reading.**
  - A new guess with a made-up quote is dropped.
  - A guess whose `said_back` isn't in Mani's last reply does not reach `fits`.
  - `corrected` lands in the rejected list, and a later guess with the same text is dropped.
  - The cap drops the oldest guess.
- **The offer.** It is refused with no belief at `fits` and allowed with one. B says back the belief at `fits`, not a
  `Route` core.
- **"What?".** `confused()` matches the list and no ordinary message ("what should I do about it?" must not fire). The
  facts line appears on both sides.
- **Stock check.** A passed draft with "where does that leave you" is redrafted with code's note. A send-back keeps the
  overseer's note plus code's.
- **Faithful and plain.** These checks are fields the model fills. Their tests check that `rewrote` and `unclear`
  produce a send-back, not the model's judgment.

**Live test, after muhammad's OK** (paid; chat-tester on the worktree, Playwright). Replay his Imran Directive chat
with his messages, then one Supportive and one Reflective run of the same opening. Read the replies blind in Claude
Code. Done means:

- Mani names the belief tentatively and never asks yes/no.
- "late, don't want to disturb them" is kept as he said it.
- D asks about proof, including the question of who hasn't reached out.
- No reply draws a "what?".
- No stock line.
- The trace shows readings moving guessed → fits, and the offer waiting for it.

## Decisions in force this touches (wording for muhammad to approve, with Task 8's)

- **"Every reply is written from a reading of the moment that it makes before its text; code stores it, hands it back
  in one line and acts on none of it."** The belief moves to the overseer's reading, and code now acts on it for the
  offer. This needs new wording.
- **"A set is offered only when the conversation holds, in their words or as a guess they confirmed, the belief…"**
  It still holds, for every set. Code now enforces the belief part. "In their words" is a belief their own quoted words
  state. "Confirmed" means their next message fit a reading said back once.
- **"One model call per turn, plus one edit when a reply carries a stock phrase…"** This was already changed by the
  overseer branch. The stock check's new home, code forcing a send-back, goes into that wording.

## Sources: the videos

| # | Video | Used for |
|---|---|---|
| 1 | Pacing a Therapy Session | leaving mid-set: one thing to try, no cramming |
| 2 | Preparing for your first session | (the landing point: already the offer's "what they want"; nothing new built) |
| 3 | Starting a session | (recap across chats: a non-goal, against a decision in force) |
| 4 | The CBT triangle | the insight example: their own action beside what they fear from others |
| 5 | 6 keys | (safe but challenged, why vs what now: already the D step and Directive's next step) |
| 6 | First appointment | (their pace: already in the prompts) |
| 7 | A DBT session | tentative reflection, judged by the next message; ideas from their own life |
| 8 | Intake session | ideas from what they've tried; open questions |
| 9 | Cognitive reframing | real pain is felt, not reframed: when D shows the belief is true |
| 10 | Cognitive restructuring | D's proof questions |
| 11 | ABCDE step by step | no speech in the video; not used unless muhammad sends its on-screen text |
| 12 | ABCDE (students) | D: see it from the other person's side |
| 13 | ABCDE (Ellis) | the friendship case; D's questions; E is balanced, not positive |
| 14 | A psychologist tests AI therapy apps | the overseer's checklist; claimed empathy and false hope in code |
