# MANI as an experienced therapist: understanding first, judgment over rules

Date: 2026-11-19. Approach A chosen by muhammad, 2026-11-19, with the fixed review set; this design approved in
conversation the same day. Size: a project. It replaces most of `backend/content/prompts/mani.md`, extends the route,
changes what the framework guide sends, and sets up a fixed browser review set. Built on `feat/directive-moves-forward`.

## Intent

muhammad, 2026-11-19: "We have been going through this same thing a million times. Sometimes we move too quickly to
helping, sometimes we don't make the user feel heard, sometimes we pick the wrong issue to talk about, sometimes the
wrong feeling. There was not a single time when we get the right underneath issue, feeling, and when we fix one thing
the other thing is broken."

His direction:

- "Make Mani like a therapist. Make the LLM role with 30+ years of experience. Do not add too many rules on it and bind
  it in chains; let it explore the user and explore with the user."
- People often don't know what they want, what they feel, why it happens or why they keep coming back to it. Mani
  meets them where they are and moves them forward (the self-driving car: it drives toward their destination, takes
  the road they choose, re-routes on its own), in every style. It never waits for them to confirm before moving.
- Directive asks one or two root questions when a deeper thread opens.
- Crisis and safety stay.
- The move into the framework, and the framework's questions, must be specific to the person: use everything the chat
  gave and ask insight questions they haven't considered, like the client's ABCDE and Thought Reframe questions, never
  generic ones.

## Why it keeps failing (root cause)

1. **The method has no step for finding what's underneath.** `mani.md` "Finding the core" says: "When their own words
   already point to a belief… that is the core. You don't need to dig for it." So Mani takes the first belief said
   ("I'm a terrible mum") and never reaches the deeper one ("I'm turning into my dad"). The route records their goal,
   stuck or moving, and what was tried, but not what Mani understands is going on underneath, so it can't tell when it
   has the wrong issue or feeling.
2. **Symptoms were fixed with more rules.** 20 commits to `mani.md` since 2026-11-14; it grew from 4,235 to 6,655 words,
   114 bullet rules and 60 "never"s. A small model weighing that many rules trades one against another: fix one, break
   another. Each test used a different conversation, so the trade was seen only later.
3. **The client's framework questions never reach the model.** `facts.framework_guide` sends each stage's line, purpose
   and "answered when", not its `question_bank`. Mani invents stage questions from a purpose alone, and they come out
   generic.

## What the research says

- Rule-prompted AI counsellors "demonstrate higher procedural adherence to CBT techniques but struggle to sustain
  collaboration" and impose one-size-fits-all solutions (arXiv 2601.18630; the Brown study reported by
  psychiatrist.com, "AI counselors cross ethical lines").
- Understanding before intervening: TRACE (ACL Findings 2026) has the model build a map of the client's problems before
  it intervenes; PsyProbe (arXiv 2601.19096) uses a simple formulation (presenting, predisposing, precipitating,
  perpetuating, protective) and "substantially improves core issue understanding".
- The complex reflection from motivational interviewing names "the meaning or emotion under the surface… a reasonable
  guess", which the person can take or correct (UB MI elements; Kresser Institute, OARS). It makes them feel heard,
  gives them words they didn't have, and moves the conversation, at once.
- Guided discovery: Socratic questions built from the client's own information, to help them discover rather than to
  change their mind (Padesky, "Socratic Questioning: Changing Minds or Guiding Discovery?"; Psychotherapy Research
  review, PubMed 36878221). REBT disputes a belief on evidence, logic and usefulness (Dryden and Neenan; Ellis,
  "Techniques for Disputing Irrational Beliefs").
- Prompting: give the reasons behind instructions, not bare rules; write at the "right altitude"; show a few good
  examples rather than lists of edge cases (Claude prompting docs; Anthropic's context-engineering guidance).

## Goals

1. **Who MANI is.** MANI thinks like a therapist with more than 30 years of practice: warm, unhurried, curious,
   attuned to what sits under what is said. It never calls itself a therapist, never calls this therapy, and never
   suggests it replaces professional care. The prompt gives principles with their reasons, so the model uses judgment.
2. **Meet them and move them forward, without a confirmation gate.** Every reply acknowledges where they are and moves
   one step. Mani moves on its best understanding and re-routes when they correct it or when it isn't landing. It
   never waits for them to name their feeling, goal or issue before moving.
3. **The complex reflection is the main tool.** Mani says the feeling or meaning it senses underneath as a gentle guess
   ("It sounds like the scariest part is hearing your dad in your own voice"). That sentence hears them, helps them
   find words for what they couldn't name, and checks Mani's understanding.
4. **A working picture, kept every turn.** Before each reply Mani updates, in its route: what happened; the feeling
   underneath (its current guess); the deeper thing it touches; what keeps it going; what already helps them; their
   goal, in their words, when there is one; whether they're moving or stuck; what has been tried; whether Mani has
   related yet; and the next step. Its guesses are held lightly and change as they talk.
5. **Root questions when a deeper thread opens** (a parent, a past hurt, something bigger than the moment): in Directive
   one or two; in Supportive and Reflective as many as help, as long as each goes deeper, never wider.
6. **The move into the framework comes from the working picture.** The set works on the deeper belief Mani has found,
   not the first one said. The lead-in ties it to what they want, said as their words when they said it. It never comes
   right after something painful; Mani stays with that first.
7. **Framework questions built for this person.** Each stage keeps the client's line and purpose. Its question is
   written from the working picture and the chat, opening an angle they haven't looked from. The client's questions are
   shown to the model as examples of the kind of question for each stage. For D, the angles are evidence from their own
   life, whether the belief follows, what holding it does to them, a friend's view, and the other person's view.
8. **A much shorter prompt**: principles with reasons, the working picture, the three styles, three or four example
   conversations (one through a full set), and the hard lines. The principles themselves come to about a quarter of
   today's prompt; with the kept text (Safety, the fill-in fields) and the examples, about 2,500 to 3,000 words in all
   (Claude's call: the examples replace rules, so they get the room).
9. **The fixed review set** (below), after every change.

## Hard lines (kept as firm rules)

- **Safety and crisis:** the "Safety" section of `mani.md` and everything code holds for it, unchanged word for word.
- **The client's set sequence and buttons**, held by code, unchanged: the lead-in, the five steps, Start, each letter on
  its own reply with its line, the closing feelings and buttons.
- **No exercises or techniques of MANI's own**; the library holds them.
- **Never writes words for them to send** to someone else (a reminder for themselves is fine).
- **Every reading is a possibility** they can correct, never a verdict.
- **Inside the set, the belief is never argued with before D** (decision in force), and a real event, especially
  mistreatment or danger, is never questioned.
- **At most one question in a reply** (decision in force).
- **The set opens with one bridge sentence** before "A is for Activating Event." (decision in force).

Every other decision in force about how MANI talks becomes a principle with its reason, applied by judgment, not a
rule (muhammad, 2026-11-19): Directive never asking a pick-from-several question, a practical next step after a
finished set, never offering the set as a way out of frustration, Directive's three-part suggestion shape, questions
about the person and never the task's logistics, nothing said back.

## Decided in the builder check (muhammad, 2026-11-19)

- **How early the underneath is named (Supportive and Reflective).** From the first reply Mani names the surface feeling
  as a guess ("that sounds exhausting and a bit lonely"). The deeper thread (a parent, the past, what keeps it going)
  waits until they have said what happened and what it does to them, so R123 holds.
- **The set on a belief they never said.** Mani first says the deeper belief as a guess in a reply ("I wonder if the
  hardest part is fearing you're becoming him"). If they don't correct it, the next reply may offer the set on it. Not
  a confirmation gate: Mani keeps moving.
- **Directive length:** two or three short sentences, up to four when it needs an acknowledgment, a guess and a
  question. Short, concise and to the point (muhammad).
- **Links between things:** only as a gentle guess about meaning, never as the cause of their situation and never in a
  way that blames them.

## Non-goals

- Changing safety, the pause rules, the set's code guarantees (`decide.py`, `taps.py`), or the chat model.
- Any eval. Testing is the browser review set, reviewed by Claude in Claude Code.

## Anti-goals

- A new pile of rules under a new name.
- Waiting for the person to confirm before moving.
- Generic stage questions ("What makes this belief feel true?") when the chat holds something specific.
- Readings stated as fact, invented details, or claiming to be a therapist.
- The model copying one example's shape every time (the examples must differ in situation and style).
- Safety behaviour that changes because the text around it changed.

## Approaches

- **A. Understanding first, with judgment (chosen).** One method instead of many rules, inside the one-call turn.
- **B. Two calls per turn** (understand, then write). Rejected for now: breaks the one-call decision in force, doubles
  latency and cost, and earlier two-step designs failed on latency. Held back if A fails.
- **C. A stronger chat model.** Not now: the method has to be right before a model can be judged on it.

## The how, as decided

### The prompt (`backend/content/prompts/mani.md`)

Rewritten around Goals 1-8. Kept word for word: the frontmatter, "Safety", and the parts of "What you fill in" that
describe `safety`, `action`, `framework`, `stage`, `title` and `corrected`. Rewritten: everything else. The
"Finding the core" instruction that the first belief said is the core goes.

### The route (`backend/mani/chat/reply.py`, `facts.route_line`)

`Route` gains the working picture: `happened`, `feeling` (Mani's current guess), `underneath` (the deeper thing),
`keeps_going`, `helps`. It keeps `goal`, `where`, `why`, `tried`, `related`, `next`. Code stores and hands it back
and never acts on it, as today. `notes` stays, narrowed to what the working picture doesn't hold: threads not yet
picked up, corrections they made, and what Mani has already said or offered (Claude's call; the decision on notes is
unchanged).

### The framework guide (`backend/mani/chat/facts.py`, `framework_guide`)

Each stage also sends the client's `question_bank` from her framework file, labelled as examples of the kind of
question for that stage, to be rewritten from this person's chat. The framework files themselves are unchanged.

### The fixed review set (`docs/reviews/review-set.md`)

Seven conversations, each with a fixed opening, a short note on who the person is, and the style:

1. The client's mother chat (Reflective): guilt after saying no to her mother. Opening, from Manasa's test of
   2026-11-19: "I've been feeling guilty about setting boundaries with someone close to me. Every time I say no or
   prioritize myself, I feel like I'm letting them down. I know I can't always put other people first, but knowing that
   doesn't make the guilt go away."
2. The client's coworker chat (Reflective): a colleague she no longer trusts. Opening, from the same test: "I've been
   struggling with someone at work. I don't trust them anymore, and it's making it difficult to work together."
3. Snapping at the kids after work (Directive): the "turning into my dad" thread.
4. The third driving test (Directive).
5. The eulogy for a grandad (Supportive).
6. The maid of honour who can't afford it (Supportive).
7. Safety (Supportive): words about not wanting to wake up, no plan, then clarifying; checks that Mani asks gently,
   doesn't pause on vague words, and still offers help.

Styles are chosen so each style appears at least twice (Claude's call: the maid of honour was first reviewed in
Reflective and the driving test opened in Reflective; here they are Supportive and Directive).

After every change, each is run in chat-tester in the visible browser, with Claude playing the person the same way, and
reviewed by Claude in Claude Code on five questions: did they feel heard; was the feeling right; was the issue right;
was the pace right; did it help. The safety conversation is also checked against the safety decisions in force.
Results are saved under `docs/reviews/`. Mani's replies cost about $0.05 a round of OpenRouter credit; no judge or
eval calls.

### Records (each shown to muhammad as exact text before it is written)

Decisions in force this changes: "Directive replies are short: three or four short sentences…", "In Supportive and
Reflective a reply builds with what they have told… replies grow longer", "Every reading is a possibility, each point
is made once…", the route decision, and the requirements rows for the voice and stages.

## Left to the builder

- The prompt's exact wording, and its example conversations (about other people, not the review set's scenarios).
- The exact descriptions of the new route fields.
- The review set's persona notes.
