---
type: journal
date: 2026-12-23
tags: [journal, cost, prompt-cache, openrouter, lessons]
summary: "On GPT-6.1 Terra through OpenRouter a turn reads the prompt cache only when its schema and whole system prompt match an earlier turn's; any change to either pays full price."
failed:
  - "Tried blaming the per-turn schema switch for the lost cache; the saved calls showed 94% of turns whose system prompt changed with the schema unchanged also read nothing. Compare both before naming one."
  - "Tried reading cached tokens from `chain.usage_from` after `ainvoke`; it reported 0 on calls billed at the cached price. Only the streamed path carries the count: judge a non-streamed call by `cost_usd`."
---

# The prompt cache is all or nothing on the system prompt (2026-12-23)

muhammad asked what the per-turn schema ([[PORT-STATUS]] "The reply's schema is chosen per turn") costs in prompt
cache, which that decision marks as unchecked.

## Saved calls (local `admin.llm_calls` with `admin.llm_call_contents`, 1,375 answered chat calls, 137 conversations, 2026-12-08 to 12-18)

Each call compared with the one before it in its conversation, under 5 minutes apart:

| Against the previous turn | Calls | Read nothing from cache | Mean cost |
|---|---|---|---|
| System prompt and schema unchanged | 815 | 1% | $0.018 |
| System prompt changed, schema unchanged | 223 | 94% | $0.043 |
| System prompt changed, schema switched | 193 | 99% | $0.043 |

The schema never switched with the system prompt unchanged. A conversation averaged 10 calls and 3 changed turns:
about $0.08 of $0.28, 27% of chat spend. Latency did not differ. On every changed turn that read nothing, at least
17,900 characters at the start of the system prompt (all of `mani.md`) matched the turn before.

## Experiment (13 live calls, effort low, about $0.25, one made-up message, judged by `cost_usd`)

- The same prompt and schema again: $0.004 against $0.032.
- Only the end of the system prompt changed: full price. The same end again: cached. Back to the first end: cached.
- Only the schema switched: full price. Back to the first schema: cached.
- `mani.md` as its own system message with the changing part in a second one: still full price when the second changed.

So nothing partial is reused, a schema switch alone loses everything, and a combination seen earlier in the
conversation is still cached when the conversation returns to it. Why a shared start is not reused here, when a
growing conversation after an unchanged system prompt is (93%), I do not know.

One repetition per condition; not run at effort high or on Azure.
