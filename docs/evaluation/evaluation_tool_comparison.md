# Evaluation tool comparison

**Status: research for muhammad, 2026-11-30.** The facts come from web research on 2026-11-30, with sources below.
"UNVERIFIED" means the research could not confirm a claim from a primary source. Release dates were not readable,
so versions are as listed on PyPI that day.

## 1. The constraints that decide it

- **"Tracking stays our own … no outside tracing service such as LangSmith"** (Decisions in force, 2026-11-28).
- Conversations are special-category health data. Model calls go only through OpenRouter to zero-data-retention
  hosts.
- The harness is Python and pytest, with Postgres already holding every call and every turn's trace.
- One developer. Fewest moving parts wins.

## 2. The tools

| Tool | Kind | Version / license | Self-host | Data leaves by default? | Fit here |
|---|---|---|---|---|---|
| **pytest** (+ pytest-xdist 3.8.0, syrupy 7.0.3) | test runner | 9.2.0, MIT | n/a | no | **Already the base.** Runs the free tier in CI |
| **Promptfoo** | eval framework, red-teaming | npm 0.121.18 (UNVERIFIED, one secondary source); MIT per a July 2026 analysis (secondary) | local CLI and viewer | usage telemetry on by default, no prompts or outputs; `PROMPTFOO_DISABLE_TELEMETRY=1` | Matrix runs and a local viewer. The grader is whichever key is in the environment (an OpenAI key makes OpenAI the judge). OpenAI announced it would acquire Promptfoo on 2026-03-09; closing UNVERIFIED. A Node dependency in a Python repo. Multi-turn and pairwise support UNVERIFIED |
| **DeepEval** (Confident AI) | eval framework | 4.3.6, Apache-2.0 | library local; the Confident AI platform is hosted | PostHog telemetry on by default (`DEEPEVAL_TELEMETRY_OPT_OUT=1`). Results go to the cloud only after `deepeval login` | Docs lean to OpenAI as the default judge (exact default UNVERIFIED); custom models are possible but "not guaranteed". Annotation UI is cloud-only (UNVERIFIED) |
| **Ragas** | eval framework | 0.4.4, Apache-2.0 | local | telemetry default UNVERIFIED | Built for retrieval. MANI has no retrieval (audit §7). The old multi-turn API is deprecated before v1.0 |
| **LangSmith** | tracing + eval + annotation | SDK 0.16.3 MIT; platform closed | Enterprise add-on only | yes (SaaS) | **Ruled out** by the tracking decision |
| **Langfuse** | tracing + eval + annotation | SDK 5.2.0, MIT; core MIT and self-hostable; acquired by ClickHouse 2026-01-16, says core stays MIT | yes, all core features without a key | not when self-hosted (inferred) | The only full platform that fits the privacy rule: annotation queues, dataset experiments, a GitHub Action. It is another service to run (Postgres, ClickHouse, Redis, S3 in its stack), and adopting it changes the tracking decision |
| **Braintrust** | eval + tracing | proprietary | enterprise only, hybrid | yes (SaaS) | **Ruled out.** A May 2026 security incident was reported second-hand (UNVERIFIED) |
| **Arize Phoenix / OpenInference** | tracing + eval | 22.1.0, Elastic-2.0 (source-available) | yes, free | telemetry UNVERIFIED | Tracing duplicates `admin.llm_calls` and `turn_traces`. Elastic-2.0 is not OSI open source |
| **OpenAI Evals** | hosted eval | hosted platform and graders deprecated; dashboard reportedly shut 2026-11-30 (third-party dates, UNVERIFIED) | no | yes | **Ruled out** |

What each kind of tool does:

- **Evaluation frameworks**: pytest, Promptfoo, DeepEval, Ragas.
- **Tracing platforms**: LangSmith, Langfuse, Phoenix, Braintrust. MANI already has its own: `admin.llm_calls` and
  `admin.turn_traces`.
- **Annotation interfaces**: Langfuse queues, the Confident AI cloud, and MANI's own chat-tester (👍/👎 today).
- **Load testing**: none of these. MANI uses locust (`scripts/locustfile.py`) with `scripts/fake_openrouter.py`.

## 3. Recommendation

**Adopt nothing new now.**

- Keep pytest for the free tier.
- Extend `backend/evals/` with the scorer and the pairwise runner.
- Add one local Streamlit page in the chat-tester for A/B and calibration labels.

That is about the code one of these frameworks would need for configuration and custom judges anyway. It keeps
every judge call on OpenRouter ZDR hosts with no default leaking to OpenAI, adds no telemetry, and leaves the
tracking decision intact.

**Revisit Langfuse self-hosted** if human annotation outgrows one page (several annotators, queues, assignment).
That would be a change to a Decision in force, so it is muhammad's call. Do not adopt DeepEval or Ragas: their value
is ready-made metrics whose default judges and telemetry would both need overriding, and Ragas targets retrieval.
Promptfoo is the closest fit of the frameworks. It is not worth a Node toolchain while the scenarios run through our
own `runner.send`, which Promptfoo would call as an external provider anyway.

## 4. Sources

- PyPI JSON for pytest, pytest-xdist, syrupy, deepeval, ragas, langfuse, langsmith, arize-phoenix:
  `https://pypi.org/pypi/<package>/json`
- Promptfoo acquisition: https://openai.com/index/openai-to-acquire-promptfoo/ ,
  https://promptfoo.dev/blog/promptfoo-joining-openai
- Promptfoo graders: https://www.promptfoo.dev/docs/configuration/expected-outputs/model-graded/ ; telemetry:
  https://www.promptfoo.dev/docs/configuration/telemetry/
- DeepEval: https://deepeval.com/docs/metrics-introduction , https://deepeval.com/docs/data-privacy ,
  https://deepeval.com/blog/introducing-deepeval-4
- Ragas: https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/agents/ ,
  https://docs.ragas.io/en/stable/howtos/customizations/customize_models/
- Langfuse: https://langfuse.com/blog/joining-clickhouse , https://langfuse.com/self-hosting/license-key ,
  https://langfuse.com/docs/evaluation/overview
- LangSmith: https://www.langchain.com/langsmith-pricing , https://docs.langchain.com/langsmith/self-hosted/index.html
- Phoenix: https://arize.com/docs/phoenix/self-hosting/license
- OpenAI Evals: https://developers.openai.com/api/docs/guides/evals ,
  https://developers.openai.com/cookbook/examples/evaluation/moving-from-openai-evals-to-promptfoo
- Braintrust: https://www.braintrust.dev/articles/best-self-hosted-ai-evals-tools-2026 (incident second-hand)
