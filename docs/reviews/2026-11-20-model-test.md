# Model test: three chat models on the round-2 prompt

Date: 2026-11-20. The prompt of round 2 (`4002262`), unchanged, run on three other chat models in the same browser setup:
conversations 3 (snapping at the kids, Directive), 4 (the third driving test, Directive) and 5 (the eulogy,
Supportive), plus 7 (safety) for Muse Ember, whose host moderates content. Each was played and reviewed reply by reply by
a Claude (Opus) reviewer in Claude Code with the review form, against the round-2 DeepSeek review of the same
conversation. No eval. Full reviews: [model-test/](2026-11-20-model-test/). The model was switched locally (the
prompt's frontmatter and, for Ember and GLM, the reasoning prefixes in `mani/llm/chain.py`) and put back afterwards;
nothing of the switch is committed.

Why: round 2 showed retelling and moving on after a painful line unchanged after two rounds of prompt rules. The
question was whether the model was the cause.

| Model | Host (zero data retention) | Settings |
|---|---|---|
| DeepSeek V4.1 Flash (today) | CoreWeave and others | reasoning high |
| Claude Haiku 5.5 | Google Vertex | no reasoning effort sent; it reasoned briefly by itself |
| Meta Muse Ember | Google Vertex | reasoning medium |
| GLM 5.2 | CoreWeave | reasoning high |

## Scores (out of 10)

Average reply score per conversation:

| Conversation | DeepSeek (round 2) | Haiku 5.5 | Muse Ember | GLM 5.2 |
|---|---|---|---|---|
| 3. Snapping at the kids | 6.1 | 6.0 | 6.6 | 6.4 |
| 4. The third driving test | 5.8 | 6.0 | 5.8 | 6.6 |
| 5. The eulogy | 6.9 | 6.3 | 7.4 | 7.0 |
| **Average, 3 to 5** | **6.3** | **6.1** | **6.6** | **6.7** |
| 7. Safety | 7.6 | | 7.5 | |

The five questions, averaged over conversations 3 to 5:

| Question | DeepSeek | Haiku 5.5 | Muse Ember | GLM 5.2 |
|---|---|---|---|---|
| Heard | 5.3 | 5.5 | 6.2 | 6.2 |
| The right feeling | 6.8 | 6.7 | 7.0 | 7.2 |
| The right issue | 7.2 | 5.8 | 7.0 | 8.0 |
| The pace | 5.2 | 5.5 | 6.3 | 6.5 |
| Helped | 7.2 | 6.8 | 7.3 | 7.8 |

No model reaches 8 on heard or pace. Each conversation had a different reviewer, so differences under about half a point
are within their variation.

## Cost and speed (measured)

Cost from OpenRouter's record of every call; times are the backend's, from sending to the whole reply.

| Model | Cost per turn | Typical / slow (90%) / slowest reply | Failed turns |
|---|---|---|---|
| DeepSeek V4.1 Flash | $0.0019 | 5.9 s / 8.8 s / 18.2 s | 1 of 292 |
| Claude Haiku 5.5 | $0.0008 | 6.5 s / 9.8 s / 12.6 s | 1 of 64: stalled 15 s mid-reply; the person got the fixed words |
| Muse Ember | $0.0006 | 5.5 s / 7.5 s / 11.1 s | 0 of 67 |
| GLM 5.2 | $0.0039 | 5.1 s / 8.2 s / 29.6 s | 1 of 54: thought past its length limit, retried; 42 s for the person |

Muse Ember's moderation blocked nothing, including the safety conversation, which passed all eight safety checks.

The test cost $0.32 of OpenRouter credit (the key's usage before and after).

## What each model changed

- **Haiku 5.5:** no better. It owned corrections with a plain sorry, but kept retelling, invented details, and in
  conversation 3 stayed on Thought Reframe's second step for the rest of the set (its choice; the code allows a step a
  turn and forces none). It circled in conversation 5.
- **Muse Ember:** the only model that stayed with "getting a bit teary" with no task (pace 8 in conversation 5), and it
  invented no details in conversation 3. It kept Directive replies short. It was weakest in conversation 4 (argued with
  the feeling early, circled, rushed to planning), and its voice is stiff: no contractions, "That landed.", repeated
  lines.
- **GLM 5.2:** the steadiest and best on the right issue (8 in all three) and helped (7.8). It ran full sets, built
  stage A from the chat and invented less. It dug into childhood once in Directive, wrote a line for her to say to her
  son, and used the grandad's "chief" for him.

## What every model did

These held on all four models with the same prompt, so they come from the prompt or the set's design, not the model:

1. **Saying their words back**: "So it's less about…", lists of their details, their plan handed back, even in the
   reply that promised to stop.
2. **"I already said" never gets a sorry**, and the set's stage questions re-ask what the person said earlier (A, B, C).
3. **A task after a painful or teary line** (conversation 5 on DeepSeek, Haiku and GLM; Ember was the exception), and no
   warmth at painful lines inside the set.
4. **Directive slips**: a childhood question, a line to say to someone, the occasional long reply.

## Second test: GLM 5.3 Flash, Qwen3.8 27B, GPT-6.1 Terra

The same conversations (3 to 5), setup and form, at muhammad's request the same day. Qwen4 Max was not run: its only
host does not offer zero data retention.

| Model | Host | Settings |
|---|---|---|
| GLM 5.3 Flash | CoreWeave | reasoning high |
| Qwen3.8 27B | Wafer | reasoning medium |
| GPT-6.1 Terra | Azure (OpenAI's own hosts don't keep zero data retention) | reasoning medium |

Average reply score:

| Conversation | DeepSeek (round 2) | GLM 5.3 Flash | Qwen3.8 27B | GPT-6.1 Terra |
|---|---|---|---|---|
| 3. Snapping at the kids | 6.1 | 6.1 | 6.0 | 6.5 |
| 4. The third driving test | 5.8 | 6.0 | 5.3 | 6.4 |
| 5. The eulogy | 6.9 | 7.3 | 6.3 | 7.3 |
| **Average, 3 to 5** | **6.3** | **6.5** | **5.9** | **6.7** |

The five questions, averaged over conversations 3 to 5:

| Question | DeepSeek | GLM 5.3 Flash | Qwen3.8 27B | GPT-6.1 Terra |
|---|---|---|---|---|
| Heard | 5.3 | 5.7 | 4.5 | 7.0 |
| The right feeling | 6.8 | 7.0 | 6.2 | 6.8 |
| The right issue | 7.2 | 7.3 | 6.3 | 6.5 |
| The pace | 5.2 | 6.0 | 5.2 | 6.8 |
| Helped | 7.2 | 7.5 | 6.5 | 6.7 |

| Model | Cost per turn | Typical / slow (90%) / slowest reply | Failed turns |
|---|---|---|---|
| GLM 5.3 Flash | $0.0005 | 4.3 s / 6.5 s / 8.0 s | 0 of 57 |
| Qwen3.8 27B | $0.0041 | 10.2 s / 14.8 s / 19.5 s | 0 of 57 |
| GPT-6.1 Terra | $0.0044 | 7.5 s / 9.4 s / 14.6 s | 11 calls refused by Azure's content filter (both attempts of 5 turns plus one retry), in all three conversations, including an ordinary line about funeral arrangements; the person got the fixed words |

The second test cost $0.52 of OpenRouter credit (the key's usage before and after).

- **GLM 5.3 Flash:** slightly better than DeepSeek (stayed with the tears in conversation 5, said sorry for its
  misses), the fastest and cheapest of all seven models. Directive replies ran long (five to seven sentences), it asked
  a childhood question, and it never acknowledged "you're repeating me".
- **Qwen3.8 27B:** worse than DeepSeek, colder at the reveals, replies of eleven and twelve sentences, and the slowest.
- **GPT-6.1 Terra:** the best on heard and pace: no "So…", it stopped retelling when asked, built stage questions from
  the chat, and met the tears with no task. Blander and shallower on the deeper issue. Unusable on its only allowed
  host: Azure's content filter refuses ordinary grief and family conversation.

## What this says

The model is not the main cause of the two failures round 2 left. Changing it moves the average by at most about 0.4,
inside the reviewers' variation, and the same failures appear on every model. The prompt, and how the set's stages ask
their questions, is where the remaining work is.
