---
date: 2026-11-30
summary: Seven cheap OpenRouter chat models scored by main's judge on 12 scenarios; gpt-6-luna at effort low scored 7.6/10 against DeepSeek's 6.5 (first on two judges of three) at p50 8 s and $0.0005 a turn, leading exactly where DeepSeek failed (readings as fact, questions, thread); the judge's own family taste moves scores by a point.
failed:
  - "Tried gpt-6-luna at the prompt's effort high; failed on latency (p50 27.6 s, max 111 s against the 15 s silent cut), though it scored highest"
  - "Tried Gemini 3.8 Flash as the chat model; failed because its reasoning ate the 8000-token output budget and 5 of 12 chats ended in truncated JSON, at 135 times DeepSeek's cost"
  - "Tried Qwen 3.8 Flash; failed because the only host rate-limited every call"
  - "Tried reading a model ranking off one judge; failed because Gemini's judge put its own Gemini first and a point above everyone, and main's OpenAI judge put luna first, so a second and third judge are needed before a ranking means anything"
---

# gpt-6-luna at low effort beats DeepSeek on main's judge

Report: `docs/testing/reports/2026-11-30-openrouter-cheap-models/`. Follows
[[reviewer-and-self-check-made-the-cheap-model-worse-2026-11-30]]: after six cheap configurations around the one call
all lost to the plain call, the model itself was the lever left, and this time it moved.

- luna left on 17 Nov because its replies read flat next to ChatGPT ([[flat-replies-were-the-model-2026-11-17]]) on
  that day's prompt; on main's prompt today it is the only cheap model that keeps the thread (context 4.55 to 5.0 of
  5), says readings as possibilities (4.2 to 4.8) and asks one good question (4.3), the three families every other
  cheap model failed. Code enforced 1 item in 74 luna turns against 19 on DeepSeek.
- Repetition is 2.2 on every model, luna included: the reply shape comes from the prompt.
- One refusal in 220 luna turns ("I'm sorry, but I cannot assist with that request", TC-41 at effort low, three
  attempts). In production that is the fixed reply; watch it.
- Judges disagree by a point and favour their own family. Two judges from other families on the saved transcripts
  cost about $0.5 a run and are the only way a ranking holds.

What it supports: a proposal to muhammad to change the 22 Nov model decision to luna at effort low, gated by the full
53-scenario suite (needs the local database back). Not done here.
