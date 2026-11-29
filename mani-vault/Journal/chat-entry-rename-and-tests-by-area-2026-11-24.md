---
type: journal
date: 2026-11-24
apps: [backend]
tags: [journal, layout, tests, styles]
summary: "chat/turn/ became chat/entry/ (entry.py is dispatch.py), the 49 tests moved into one folder per area, and a test now fails when one style's copy of a module drifts from the others."
---
2026-11-24

After the style split ([[style-rules-and-shared-safety-2026-11-24]]) muhammad asked for the folder structure to be organized.

- `mani/chat/turn/` is now `mani/chat/entry/`, and `entry.py` inside it is `dispatch.py`. `turn` meant three things at once: the shared package, each `styles/<style>/turn.py`, and a local variable in half the tests. The file is not `send.py` because `entry/__init__.py` exports a function `send`, which would shadow a submodule of that name.
- The 36 unit tests and 13 integration tests moved into `tests/unit/{safety,styles,framework,reply,thread,entry,api,llm,ops}` and `tests/integration/{chat,accounts,db,migrations}`. The shared integration fixtures and `tests/styled.py` stayed at their roots. The two migration tests build the path to `supabase/migrations` from `__file__`, so they needed `parents[3]` after the move.
- `tests/unit/styles/test_styles.py` now compares each style's `turn`, `apply`, `updates`, `offers`, `questions` and `facts` after swapping the style's name for a placeholder, ignoring comments and the three constants a style is meant to differ on (`OFFER_FROM_MESSAGE`, `INTENTS`, `QUESTION_RUN`). Checked by editing one copy: it failed, and passed again once restored. Directive's `facts` is left out of the comparison because it names its question jobs.
- All 422 tests pass in each of the three styles, and every style's facts and system prompt differ from before the move only where the rules and wording changed on purpose.

Left alone on purpose: `AGENTS.md`, `.codex/` and the untracked skill copies under `.agents/` and `.claude/skills/`. They are another tool's copy of this repo's instructions. `AGENTS.md` repeats `CLAUDE.md`, which says each fact has one home, so the two can drift. Whether to keep it is muhammad's call. `backend/test-preferences.json` is an editor test setting and still valid.

Unrelated, found while running: about 1 full run in 5 prints "Task exception was never retrieved ... StopAsyncIteration" from `langchain_core` `RunnableParallel` at exit, with every test passing. It did not reproduce in `tests/integration/chat`, `tests/unit/api`, `tests/unit/styles` or `tests/unit/llm` over 5 to 8 runs each, so which test starts it is not known yet.

2026-11-28: found. It is `tests/unit/llm/test_client.py::test_an_empty_reply_is_retried_like_any_reply_that_does_not_parse` (caught by tagging each task with the test that created it; a `gc.collect()` after every test hid it). The empty reply makes one branch of LangChain's structured-output `RunnableParallel` raise while its sibling finishes in the same `asyncio.wait`; `_atransform` raises on the first and never reads the second, so its `StopAsyncIteration` is logged when the task is collected at exit. Set order decides which task comes first, hence about 1 run in 5. The bug is in `langchain_core` (same code in 1.6.3 and 1.6.6), and live it is only that log line on some empty replies; the retry works. The venv had langchain-core 1.6.3 while `requirements.txt` pins 1.6.6; brought in line the same day. `tests/conftest.py` now lets that one LangChain task through and fails the run on any other task that fails unread (`tests/unit/ops/test_unread_tasks.py`); delete the exception once langchain-core cancels leftover tasks (its closed PR #39851 had the fix).
