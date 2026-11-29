---
summary: 2026-11-25, Manasa's four Reflective chats (crisis 2/10, good day 5/10, friendship 4/10, work 3/10); what in them was code, the prompt or a prompt contradiction, and what changed
failed:
  - Tried leaving the closing line to the prompt alone; failed because the facts block said "carrying their new way of seeing it forward" and "recap nothing" in one line, so replies recapped
  - Tried 'give any advice or warning once' as a safety rule; failed because it stopped Mani repeating the way to get help while the danger stood
---

2026-11-25

- The two lines she called extremely inappropriate ("heavier than I can hold on my own", "I'm not going anywhere") were
  `crisis.CRISIS_REPLY`, the fixed reply for a failed or empty call on a held turn, not the model. Why the call failed is
  not known without her thread's trace (`unanswered`, the host's attempts). Reworded; it now asks about safety and makes no claim
  of presence.
- "That's a real reason to stay quiet" was the model; the prompt had nothing on confirmed ideation. Added.
- Refusal to help with words after a finished set came from mani.md saying "never write it" with no exception, while
  the same file promises practical help after a set. Added the exception and the same line in each style's facts.
- The set-close recap came from a contradiction in the facts line itself ("carrying it forward" and "recap nothing"),
  in all three styles, and in the eval case's hand-copied facts. Fixed in all four places.
- A stage line inside the lead-in's answer showed Step 1 twice: `repairs.without_stage_opening` now drops it in code.
- Prompt example sentences were copied verbatim into replies; replaced with described shapes. Good-day and
  no-unsupported-claim rules added, each with an eval case.
- Not built: what happens when someone returns still in danger (longer pause, other wording, a person told). That is
  the client's to decide.

See [[styles-separated-into-their-own-files-2026-11-24]], [[directive-considers-feelings-without-showing-them-2026-11-25]].
