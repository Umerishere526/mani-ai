---
type: journal
date: 2026-12-01
apps: [backend]
tags: [journal, judge, deepseek, latency]
summary: "The judge is back, smaller: the chat's own DeepSeek model at medium effort, reading exactly what the chat call was sent plus a six-point checklist, with a 20 s deadline and a fail-open path."
failed:
  - "Ran the judge on Kimi at high effort (2026-11-30); failed because it took 38 to 62 s against a 30 s deadline, so it was dropped on 8 of 10 turns and the person still waited the full 30 s for nothing."
  - "Gave the judge Qwen4-max with zero-data-retention routing; failed because OpenRouter lists no such host for it, so every call returned 404 and went out unjudged."
---

2026-12-01. Rebuilt after the whole of 2026-11-30's work was reverted at muhammad's request (backup in `Mani Repos/mani-ai-backup-before-revert-20261201`).

## Design

- Same model as the chat, so it is fast and its input shares the chat call's prefix in the cache. The judge's messages are the chat call's own messages followed by one user message with the checklist and the draft.
- Checklist of six: safety, what they said, the question (one, not already answered, rests on their words, no second list), the facts, voice, the notes. Narrow on purpose: the same model shares the chat's blind spots.
- Order: model call, judge, one rewrite on a clear break, then the write. Nothing is held in a transaction meanwhile.
- Fail-open: a missing row, `JUDGE_ENABLED=false`, a turn already too slow, a failed or late judge, or a failed rewrite all send the draft.

## Not measured

Nothing paid was run. First things to read in a real chat: `judge` and `question_off_topic` in `scripts/trace.py --latest`, the judge's seconds in `scripts/latency_report.py`-style numbers from `admin.llm_calls` (purpose judge), and how often replies are rewritten.

## Later the same day: the prompt manifest

Each turn's trace carries `prompt_manifest` (every prompt row's version and whether its text is in the system prompt, in the facts or absent, plus the size of the system prompt, the conversation and the facts), read back from the messages actually sent, and `prompt_missing` when `mani` or the style's row is not in the system prompt. `scripts/trace.py` prints both. Whether a set is "finished" is not in it: that is the technique row's phase, already traced as `stage` and `action`.
