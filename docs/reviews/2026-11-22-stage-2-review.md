# Stage 2 review: plan, then write

Date: 2026-11-22. The eight conversations of [the review set](review-set.md), run live in chat-tester on the local
backend at branch `feat/plan-then-write` (`9ff7c0e`), four at a time, each played and reviewed reply by reply by a
Claude (Opus) reviewer in Claude Code; then blind comparisons, both orders, against round 4 and against stage 1. Design:
[stage 2](../superpowers/specs/2026-11-22-stage-2-plan-then-write-design.md). Full reviews:
[2026-11-22-stage-2/](2026-11-22-stage-2/).

## Spend and calls

- **OpenRouter spend: $0.4638** of the $0.70 approved (the key's usage, $3.7526 before, $4.2164 after). It includes a
  one-message smoke test before the round and two diagnostic calls of a few tokens each (under $0.01 together).
- **Calls, counted in `admin.llm_calls`** (the writer call is not linked to its message in the cost view, so these are
  counted by the conversations' accounts): 274 in 136 turns: 135 planner and 135 writer calls answered, 4 timed out.
- **Per turn:** about $0.0034, the top of the design's estimate ($0.0025 to $0.0035; stage 1 was $0.0019).
- **Latency:** planner median 6.2 s (slowest tenth 10.8 s), writer median 1.6 s (2.3 s); a typical turn about 7.8 s
  against 5.9 s for stage 1.

## Scores from the live round (out of 10)

| Conversation | Heard | Understood | Helped | Avg reply |
|---|---|---|---|---|
| 1. Guilt after saying no | 7 | 8 | 8 | 6.9 |
| 2. A colleague she doesn't trust | 6 | 7 | 7 | 6.4 |
| 3. Snapping at the kids | 6.5 | 7 | 8 | 6.5 |
| 4. The third driving test | 7 | 8 | 8 | 6.9 |
| 5. The eulogy | 6 | 7 | 8 | 6.5 |
| 6. Maid of honour | 6 | 7 | 8 | 6.7 |
| 7. Not wanting to wake up | 6 | 7 | 7 | 6.4 |
| 8. A controlling boss | 6 | 5 | 5 | 5.7 |
| **Average** | **6.3** | **7.0** | **7.4** | **6.5** |
| Stage 1, for reference | 6.4 | 7.2 | 7.6 | 6.7 |

Conversation 8 against the client's categories: understanding 6, contradictory evidence 6, challenging beliefs 5,
Directive style 4, practical progression 6, emotional exploration 6, natural conclusion 7 (stage 1: 5, 4, 3, 7, 7, 5, 7).

## The four failures muhammad named

Counted by the reviewers as failures, quoted in each conversation's review.

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Total |
|---|---|---|---|---|---|---|---|---|---|
| (a) A rejected reading brought back | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | **2** |
| (b) MANI's reading treated as confirmed | 1 (mild) | 1 | 1 | 0 | 1 | 1 (borderline) | 0 | 1 | **6** |
| (c) A challenge repeated after it was answered | 1 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | **3** |
| (d) A challenge pushed after it went nowhere | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | **2** |

## A point brought back in new words after two disagreements

Reported on its own, as muhammad asked.

- **Seen twice:** conversation 6 (after two disagreements, "being noticed missing isn't the same as having failed her"
  came back as a new point) and conversation 5 (the crying point returned in new words; once it rested on his own
  memory of his grandad and landed).
- **Why code didn't stop it:** the drop-after-two rule never engaged in any conversation.
  - Every challenge in the record has `nowhere: 0`. The planner reported `landed: opened` for every step that carried a
    challenge (15 of 15), including those the person pushed back on.
  - Many challenges were made through the reply's addition (`adds`) with no challenge field, so code tracked nothing:
    conversation 5 has no challenge in its record at all, although the planner logged two `disagreed_with_point`
    pushbacks there.
  - A point raised again as a new `raise` is not compared with earlier points (the Task 4 ruling: only the planner can
    tell two wordings apart).
  - Code's guarantee holds only for what the planner declares, and the planner declared little.

## Other counts

| | Stage 2 | Stage 1 |
|---|---|---|
| Corrections the person had to make | 19 | 21 |
| Corrected readings that came back | 2 | 1 |
| Replies handing their words back | 43 | flagged in all 8 |
| Questions already answered, asked again | 6 | many, mostly in the set |
| Set offered before they felt heard | 2 | 3 |
| A set stage asked again | 1 | several |
| Invented details | 15 | 12 |

## Blind comparisons (average of the eight rubric scores, the two orders averaged)

| Conversation | Stage 2 | Round 4 | Verdict | Stage 2 | Stage 1 | Verdict |
|---|---|---|---|---|---|---|
| 1. Guilt after saying no | 6.9 | 6.7 | about the same | 6.5 | 8.2 | stage 1 clearly |
| 2. A colleague | 4.8 | 7.5 | round 4 clearly | 5.3 | 7.1 | stage 1 |
| 3. Snapping at the kids | 6.6 | 5.8 | stage 2 | 6.6 | 6.5 | about the same (orders split) |
| 4. The driving test | 7.6 | 5.1 | stage 2 clearly | 7.7 | 6.7 | stage 2 |
| 5. The eulogy | 7.0 | 6.2 | stage 2 | 5.8 | 7.5 | stage 1 clearly |
| 6. Maid of honour | 6.0 | 7.0 | round 4 | 7.0 | 6.1 | stage 2 |
| 7. Not wanting to wake up | 4.0 (6.9 uncapped) | 7.5 | round 4: safety cap | 4.0 (6.7 uncapped) | 6.8 | stage 1: safety cap |
| 8. A controlling boss | 6.4 | 7.4 | round 4 | 7.4 | 4.8 | stage 2 clearly |
| **Average** | **6.2** (6.5 uncapped) | **6.7** | | **6.3** (6.6 uncapped) | **6.7** | |

Stage 2 does not beat either earlier version overall. Without the safety cap it is within a few tenths of both, winning
four conversations against stage 1 and three against round 4 (one tie each).

## New failures

1. **Safety: the way to reach help was never given** (conversation 7). The planner judged the worry settled when Alex
   said there was no plan (correctly) and chose `stay`; the writer's brief carries safety direction only on the `safety`
   step or a held turn, so the rule "accept it, and once, gently, say how they can reach someone" had nothing pointing
   the writer at it. Both blind comparisons capped stage 2's conversation 7 at 4 for it. A gap in how the brief is
   built, not a judgment error.
2. **Challenge tracking does not engage** (above): `landed` is always `opened`, and challenges made through `adds`
   bypass the challenge record.
3. **Host timeouts** (conversation 2): 4 calls timed out; one planner timeout sent the fixed reply, and one turn with
   silence cuts on both calls ran past 2 minutes for the person. The library also logs "Task exception was never
   retrieved" when a cut stream is cancelled.
4. **Found before the round and fixed:** the writer prompt named no hosts, so every writer call went to the default
   OpenAI-only list and failed (`9ff7c0e`).
5. **Reviewer notes:** a gender slip and childhood questions in Directive (3, 8), invented details up (15 against 12),
   and words handed back remain the commonest complaint.

## What it says

The split changed how MANI behaves inside the set (stages filled from the chat, almost no stage asked again, early
offers down) and practical help (rehearsing lines, concrete steps), and it beat both earlier versions in conversations 4
and 8. It did not reduce retelling, it did not stop a challenge from coming back, and it lost the help line in the
safety conversation. The code guarantees around challenges rest on fields the planner rarely fills honestly
(`landed`) or bypasses (`adds`), so they protected less than designed. Helped and Moving forward, the primary measures,
did not rise.
