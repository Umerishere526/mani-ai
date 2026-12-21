---
summary: OpenAI models on OpenRouter have a zero-data-retention endpoint only on Azure; the public ZDR list answers this before any paid call
failed:
  - "Tried the chat turn on openai/gpt-6.1-terra with routing {only: [openai], zdr: true}; failed with 404 on the first message because OpenAI's own endpoints are not zero-retention for any GPT-6 model, only Azure's are"
---

> Superseded 2026-12-21 — see [[azure-fallback-blocks-suicide-messages-2026-12-21]] (OpenAI's own endpoints are on the zero-retention list now; the public list is still the check to run first)

2026-12-02

muhammad asked to switch the chat model from DeepSeek V4.1 Flash to `openai/gpt-6.1-terra`. I changed the `mani`
prompt row to `only: [openai]` with `zdr: true` and said zero retention was unconfirmed. The first real message
returned `OpenAIModelNotFoundError: 404` and the turn sent its fixed words.

What the 404 means: OpenRouter found no endpoint that satisfies every routing condition. It is the same failure the
note [[patching-the-prompt-stopped-working-2026-11-25]] recorded ("Claude and OpenAI models have no zero-retention
host under our routing"), and that reason still holds.

How to check for free, before switching a model or adding a host:

- `GET https://openrouter.ai/api/v1/endpoints/zdr` needs no key and lists every zero-retention endpoint with its
  model and provider tag.
- On 2026-12-02 every `openai/gpt-6*` model appears there once, on `azure`. `openai`, `google-vertex` and
  `amazon-bedrock` do not appear for them.
- `GET https://openrouter.ai/api/v1/models/<id>/endpoints` lists a model's hosts and prices, also without a key.

Open, not verified: summaries are configured for `openai/gpt-6-luna` on `only: [openai]` with `zdr: true`. By the same
list that route has no zero-retention endpoint, so summary calls may be failing with the same 404. The local
`admin.llm_calls` has no summary call in the last 14 days, so there is no evidence either way.

Azure is the one zero-retention host, and `mani/config.py` records that its content filter stops replies to ordinary
conversations without raising an error. Whether that is still true has not been re-tested.
