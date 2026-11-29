# Specifications

The product specifications for Mani's conversational layer, transcribed from the source PDFs so
they live in version control rather than as chat attachments. **These are provenance.** What the code does today
is in `backend/PORT-STATUS.md`, and the decisions that bind are its "Decisions in force"; how the design got
there is in [`docs/history.md`](../../../docs/history.md). The framework files in `backend/content/frameworks/` are
written from these specs.

Requirements the client sent after these specs, and the messages they came from, are in
[`docs/client/`](../../../docs/client/README.md). A newer client message beats an older spec.

| File | Source | What it carries |
|---|---|---|
| `conversational-styles.md` | *Direct. Supportive. Reflective.* | The three styles, the full conversation cadence, the greeting and style-selection flow, the somatic check-in wording, per-style behaviour inside a framework, worked scenarios across all three styles |
| `six-frameworks-overview.md` | *Six Frameworks for App* §§1–7 | The comparison table, the selection table, the pairwise distinctions, the safety exception, and the rules and failure modes shared by all six |
| `framework-abcde.md` | Framework 1 | |
| `framework-thought-reframe.md` | Framework 2 | |
| `framework-behavioral-activation.md` | Framework 3 | |
| `framework-structured-problem-solving.md` | Framework 4 | |
| `framework-act-choice-point.md` | Framework 5 | |
| `framework-dbt-stop.md` | Framework 6 | |

Each framework file follows the source's own numbering: therapeutic purpose, governing rules,
mirror cadence, tone by style, when appropriate, **what MANI may hear**, what must be understood
before offering, when not to use, differences from similar frameworks, how it is offered, then
the stage-by-stage requirements — purpose, primary question, listening cues, mirror examples,
tone variations, readiness criteria, unclear-answer handling, boundaries, progression,
completion, completion question, somatic transition, a full worked example, and **responses MANI
must avoid**.

## How the code uses these

- **The frameworks** → `backend/content/frameworks/*.md`, seeded into `admin.frameworks` by `scripts/seed.py`. Only
  ABCDE and Thought Reframe are active; the other four wait in `content/frameworks/paused/`. A framework is seeded
  active only with each style's five steps (`stages.offering.explain`), the worked example
  (`stages.offering.example`), and each stage's line, purpose and when it is answered (`intro`, `purpose`,
  `ready_when`), which the turn's facts give the model.
- **When to offer** is the model's judgment, inside code's refusals (`chat/styles/<style>/offers.py`); no phrase list
  or router decides it.
- **How a reply speaks and what it must avoid** → `content/prompts/mani.md`, `set.md`, `offer.md`, `after.md` and each
  style's files in `content/prompts/styles/`; the evaluation's rule cases (`backend/evals/cases.json`) check them.
- **The somatic check-in** after a framework was deleted on 2026-11-17; the client has not agreed (see the Conflicts
  in [`docs/client/requirements.md`](../../../docs/client/requirements.md)).

## Not in these documents

The specs repeatedly reference **"MANI's approved safety protocol"** and **"the approved safety
clarification"**. Neither text is included here, and neither is the helpline list. They define
precisely *when* safety fires and what MANI must and must not do — not what MANI says.
`mani/chat/safety/crisis.py::RESOURCES` holds three US reference numbers and the Find A Helpline directory until those arrive (see
`backend/PORT-STATUS.md`, "Before it takes real traffic").
