---
type: journal
date: 2026-12-09
tags: [journal, abcde, prompts, openrouter]
summary: "A pushback at stage D ('I can't think of any') moved Mani to E because D counted as answered 'whatever their answer'; the client's ABCDE specification stays on D for one further question. Also: what an OpenRouter 402 does and does not tell us."
failed:
  - "Tried withdrawing the finding that D moved on too soon, because our own ready_when said 'whatever their answer'; wrong because the client's ABCDE specification (sections 16 and 17) covers exactly that answer and stays on D. Our rule was the fault. Check backend/docs/specs before clearing a behaviour, not only before calling it a fault."
  - "Tried reporting the prompt as 27 characters over its budget from the size test's first failure; wrong because the test stops at the first style over the limit (Directive) and Reflective was 388 over. muhammad approved 27,000 on that number and had to be asked again for 27,200. Measure every style before quoting an overflow."
  - "Tried a tiny request (12 tokens, then with max_tokens 2048) to show whether OpenRouter had credit and to see its 402 body; both passed while full chat turns were refused with 402. A small call passing shows the balance is above zero, not that a chat turn can be paid for."
---
2026-12-09

# Stage D stays when they say nothing challenges the belief

muhammad typed a Supportive chat (someone at work who cannot focus) and, at D, pushed back on purpose: asked what
other response from work seemed possible, he answered "other than the questions, i cant think of any". Mani
acknowledged it in one sentence and moved to E. He had said earlier that he had always been the one who completes
every task, which does not fit the belief, and Mani never used it.

## What I got wrong first

I rated that reply 6.5, citing "Mani stays on a stage while anything about it is unclear". Then I read our own stage
text, found D's `ready_when` ("They have responded to the challenge of their conclusion, whatever their answer"),
decided Mani had followed the rule, and withdrew the finding. muhammad told me he had been pushing back on D. Only
then did I read `backend/docs/specs/framework-abcde.md`:

- Section 17, D, no contrary evidence ("Nothing challenges it."): nothing comes to mind yet; has anything happened
  that does not fit the belief; then Mani may point to information already given and ask how it fits. Mani does not
  invent evidence.
- Section 16: D is complete when they have considered what supports the belief, what challenges it and what stays
  uncertain. They do not have to disprove it.

So Mani followed our rule and our rule contradicted hers. The lesson of run 6 was "read the client's requirements
before calling a behaviour a fault" (see [[automated-chat-run-in-visible-chrome-2026-12-09]]). This is the other
half: read them before clearing one too. Our stage text is our reading of her documents, not the standard.

## The change (`cfe16c47`)

D's purpose gains: when they say nothing challenges it, or they can think of nothing else, accept that nothing comes
to mind yet and stay on D; ask whether anything has happened that does not fit the belief, or point to one thing
they already told you and ask how it fits; never invent evidence; if they still find nothing, go on to E. D's
`ready_when` no longer says "whatever their answer". One further question and then on, so it cannot become pressing.
Not seen in a live chat yet.

The other finding from that chat stands in part: the person gave a new fact at A (a choice between approaches with
a large effect on users) and a behaviour at C (over-thinking a wrong choice), and B and D used neither, though B is
to say what leads them to the belief and D is to take up every part. The framework rightly stayed on the belief the
offer named, since they named no other. One chat; watch for it.

## The prompt size

The addition is about 390 characters. The Reflective prompt during ABCDE is the longest (27,088) and had been one
character under the old limit of 26,700. The limit is now 27,200 and the ending reply's ceiling follows it (budget
plus 2,300). The prompt has grown from 24,000 in two days; a pass for repetition is due.

## OpenRouter out of credit

At 10:26 chat turns began failing with 402 (Payment Required) and Mani sent its fixed words. What I learned:

- The backend's key cannot read the organisation's balance (`/api/v1/credits` answers 403). `/api/v1/key` gives the
  key's own spending by day, week and month.
- A small request passing does not mean a chat turn can be paid for (see the failed line above).
- `admin.llm_calls.error_message` held only "APIStatusError: 402". `_openrouters_own` in `mani/llm/client.py` keeps
  OpenRouter's message only when the error body has no `metadata`, a privacy guard against provider bodies that
  quote the person. My guess, unverified, is that the 402 body carries `metadata` and so is dropped. I could not
  reproduce a 402 with small requests, and did not change the code on a remembered body shape. Open.
