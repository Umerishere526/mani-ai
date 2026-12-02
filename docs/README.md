# Docs

Where each kind of fact lives. Each has one home; everything else links to it.

| What | Where |
| --- | --- |
| How MANI got to where it is, September to now | [history.md](history.md) |
| What the client asked for: her messages verbatim, the requirements drawn from them, her scores | [client/](client/README.md) |
| The client's written specifications (styles, the six frameworks) | [backend/docs/specs/](../backend/docs/specs/README.md) |
| What the backend does today, the decisions that bind, what is open | [backend/PORT-STATUS.md](../backend/PORT-STATUS.md) |
| Every requirement mapped to who asked and where the code holds it | [chat-requirements.md](chat-requirements.md) |
| The scope agreed on 2026-10-15 | [scope/scope.md](scope/scope.md) |
| Designs that were built or replaced, each stamped with what became of it | [archive/](archive/) |
| Lessons, failed approaches and why things were done | [mani-vault/Journal/](../mani-vault/Journal/) |
| How to work in the repo: commands, layout, rules | [CLAUDE.md](../CLAUDE.md) and `.claude/*.md` |
| What MANI is told, word for word | `backend/content/prompts/` |
| How replies are measured, run by run | `backend/evals/history.csv` and `backend/evals/results/` (local) |
| The conversational-intelligence audit and the proposals that follow from it (2026-11-30, proposals, not decisions) | [architecture/](architecture/), [evaluation/](evaluation/), [implementation/](implementation/) |

When these disagree, the client's messages and specifications define what is built (a newer message beats an older
spec), "Decisions in force" bind until muhammad changes them, and the journal and the archive are history.
