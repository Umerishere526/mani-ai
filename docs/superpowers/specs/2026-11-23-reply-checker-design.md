# Design: a checker reads every reply before it is sent

Date: 2026-11-23. Approach C approved by muhammad ("approach C is fine for me"), with about $0.50 of OpenAI calls to
test the checker offline first. On `feat/framework-as-chat`.

## Why

We have looped: a live chat shows faults, rules and examples go into `mani.md`, the next chat shows the same kinds of
faults in other words. The prompt grew from about 3,600 to about 6,000 words in one day, and each fix was judged on one
new chat. The live runs of 2026-11-23 (`docs/reviews/2026-11-23-client-openings-round/`, 15 conversations, blind
reviews against the client's standards) scored DeepSeek 4.7 and Claude Sonnet 5.7 out of 10. The faults that survive
are shared by both models, so a stronger model does not remove them: stock lines (up to 11 in one conversation, even
named in the prompt), asking for what was already said or plain, readings and details not in their words, a feeling or
want at the end of a message passed over, arguing with a real circumstance, a set carried on after it missed.

A rule in the prompt is read once among 6,000 words. A checker reads one reply against five faults, with the
conversation in front of it.

## Goals

- Every eligible reply is read against a short, fixed list of faults before the person sees it; a reply with a fault
  is rewritten once, told exactly what was wrong.
- Measured, not hoped: the checker is tested offline on today's conversations before it is built in, and the product
  is measured on a fixed set before and after.

## Non-goals

- New prompt rules while this is tested (the measurement must mean something).
- A different chat model.
- Judging safety: safety stays with the chat model and code, as today.

## Anti-goals

- A checker that flags good replies and makes them worse.
- A turn that fails or waits because the checker is slow or down.
- Two rewrite paths side by side: the words-handed-back rewrite and the checker share one.

## The design

**Two layers, one rewrite.**

1. **Code checks** (free, instant), in `mani/chat/check.py`:
   - a stock phrase from a list kept in code, built from the 2026-11-23 reviews ("a heavy thing to carry", "a lot to
     carry", "a hard thing to sit with", and the others the reviews quote);
   - more than one question in the reply;
   - their words handed back (the existing `echo.handed_back`, moved under the same check).
2. **The model check**: one call to an OpenAI model (the decision in force sends every call but the chat turn only to
   OpenAI), with its own prompt file `content/prompts/reply_check.md`, seeded like `summarization`. It gets their last
   messages, the reply, and five faults to answer yes or no, each with a one-line instruction for the rewrite when yes:
   1. asks for something they already said or that their words made plain;
   2. states a reading, detail, cause or name that is not in their words as if it were fact;
   3. moves a fact to someone else, stretches it, or puts something still ahead in the past;
   4. passes over a feeling, a want or a question in their latest message;
   5. argues with a real circumstance or another person's character, or carries on with a set after they said it
      missed the point.
3. **One rewrite**, in the slot the words-handed-back rewrite uses today: the chat model is asked once more with every
   fault found, named. The rewrite is not checked again. It runs only while a full attempt is left of the turn's budget;
   if it fails or comes back empty, the first draft is sent.

**What is checked.** Every reply the model writes, except: a turn held for safety, a crisis or pause reply, and a
tapped Not sure, Show me how or I need an example (they use the person's situation on purpose, as today).

**Failing open.** The model check has its own short deadline; an error or a timeout sends the first draft. Every check,
its faults and whether a rewrite ran go in the turn's trace, and the call is recorded with its own purpose.

**Switch.** A setting turns the model check on or off without a deploy, so it can be compared and withdrawn.

## Cost and time

About $0.002 and 1 to 3 seconds more per turn for the check; a rewrite adds a chat call (about $0.0002 and about 5
seconds) on the turns that fail. A turn comes to about $0.002 to $0.003. Two decisions in force change: "one model call
per turn" and the $0.002 turn budget (text shown to muhammad before it is written).

## Testing

1. **Offline, before building in** (about $0.50, approved): today's 11 DeepSeek conversations, every MANI reply put
   through the model check with the conversation up to it. Against the turns the blind reviewers flagged for these
   five faults: the checker must catch at least 7 in 10, and flag no more than 2 in 10 of the replies no reviewer
   flagged. If it does not, stop and report before building anything. The model and its reasoning level are chosen
   here (start: GPT-6.1 Terra, low reasoning).
2. **Unit and integration tests**, written first: each code check; the faults merged into one rewrite note; no check on
   held, crisis or explanation turns; a checker error or timeout sends the first draft; the rewrite is not rechecked.
3. **Live, on the fixed set**: the same four openings, three runs each, played and reviewed blind exactly as on
   2026-11-23. It must beat 4.7 on average and 3.8 on Hearing. The baseline set is kept and reused for every later
   change.

## Approaches considered

- **A. Code checks only:** free and instant, but blind to meaning faults (asking again, guesses as fact, arguing with a
  real fact).
- **B. A model check only:** catches meaning, but pays a model to find a phrase code can find.
- **C. Both, in layers, one rewrite (chosen).**
- Rejected: more prompt rules (today's evidence); a planner and writer (stage 2, failed 2026-11-22); a stronger chat
  model (about one point better at ten times the cost, with the same faults).

## Left to the builder

The exact stock-phrase list, the checker prompt's wording, test names, how many of their messages the checker sees.
