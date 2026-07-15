# AI SDLC Offline Lab

An end-to-end hands-on lab for backend engineers and technical leads who want to learn how to build AI-assisted SDLC workflows safely: from a problem brief and evaluation set to RAG, tool-calling agents, approval boundaries, observability, and production readiness.

The lab runs with the **Python standard library only**. You do not need API keys, Docker, or third-party packages. The architecture and artifacts are intentionally shaped so the same ideas can later be ported to Spring Boot/Kotlin.

## What You Will Build

| Component | What you practice | Main files |
| --- | --- | --- |
| Knowledge index | Ingest Markdown, chunk content, attach metadata, and run lexical retrieval | `src/ai_sdlc_lab/rag.py` |
| Grounded RAG | Answer from evidence, return citations, and refuse when evidence is missing | `rag.py` |
| Bounded agent | Plan, call tools, and stop within `max_steps` | `agent.py` |
| Tool contracts | Search, timeout review, and simulated publishing | `tools.py` |
| Guardrails | Allowlist, prompt-injection detection, and human approval | `policy.py`, `config/policy.json` |
| Observability | JSONL traces, counters, average latency, and p95 latency | `telemetry.py`, `runtime/` |
| Evaluation | Golden cases, source hit, term score, and citation checks | `evaluation.py`, `evals/cases.jsonl` |
| HTTP + CLI | Run demos, test API behavior, and inspect system state | `app.py` |
| SDLC artifacts | Problem brief, agent card, source register, ADR, and runbook | `templates/` |

```mermaid
flowchart TD
    A["CLI / HTTP"] --> B["RAG or bounded agent"]
    B --> C["Knowledge index and allowlisted tools"]
    B --> D["Policy and approval boundary"]
    C --> E["Trace, metrics, and evaluation"]
    D --> E
```

Important note: the composer in this lab is deterministic; it is not an LLM. That is deliberate. You can learn retrieval, tool contracts, policy, traces, and evals first, then replace the composer with a model provider without removing the safety gates.

## Quick Start

Requirements: Python 3.10+ and optionally `make`.

```bash
# From this project directory

# Inspect the architecture and tool catalog
make architecture

# Ask the knowledge base a question
make query

# Run the agent against timeout/retry/idempotency evidence
make agent

# Run the golden set and unit tests
make eval
make test
```

Without `make`:

```bash
PYTHONPATH=src python3 -m ai_sdlc_lab architecture
PYTHONPATH=src python3 -m ai_sdlc_lab query "Why does a retrying API need idempotency?"
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Run The HTTP API

```bash
make serve
```

In another terminal:

```bash
curl http://127.0.0.1:8080/health
curl http://127.0.0.1:8080/architecture

curl -s http://127.0.0.1:8080/v1/rag/query \
  -H 'content-type: application/json' \
  -d '{"question":"What should I check in a timeout and retry budget?","top_k":3}'

curl -s http://127.0.0.1:8080/v1/agent/run \
  -H 'content-type: application/json' \
  -d '{"task":"Review timeout client=5000 per_try=2400 attempts=3 and idempotency"}'

curl -s -X POST http://127.0.0.1:8080/v1/eval/run \
  -H 'content-type: application/json' -d '{}'

curl http://127.0.0.1:8080/metrics
```

## Try The Approval Boundary

A task that includes `update Confluence` pauses with `needs_approval`:

```bash
PYTHONPATH=src python3 -m ai_sdlc_lab agent \
  "Review timeout client=5000 per_try=1500 attempts=2 then update Confluence"
```

After you review the trace and payload, rerun it with the simulated token from `config/policy.json`:

```bash
PYTHONPATH=src python3 -m ai_sdlc_lab agent \
  "Review timeout client=5000 per_try=1500 attempts=2 then update Confluence" \
  --approval-token LAB-APPROVE
```

The lab only writes a simulated record to `runtime/published_changes.jsonl`; it does not connect to or change a real Confluence space.

## Beginner-Friendly Learning Path

Do the labs in order. Each lab is designed to produce one artifact you can reuse in a real production SDLC.

| Session | Lab | Output |
| --- | --- | --- |
| 1 | [`labs/01_problem_and_baseline.md`](labs/01_problem_and_baseline.md) | Problem brief, baseline, KPI, and risk tier |
| 2 | [`labs/02_rag_retrieval.md`](labs/02_rag_retrieval.md) | Retrieval notes, citations, refusal behavior, and a new eval case |
| 3 | [`labs/03_agent_tools.md`](labs/03_agent_tools.md) | Tool contract notes and bounded plan/action behavior |
| 4 | [`labs/04_guardrails.md`](labs/04_guardrails.md) | Injection, permission, approval, and abuse-case checklist |
| 5 | [`labs/05_eval_driven.md`](labs/05_eval_driven.md) | Golden set, quality gate, and ADR |
| 6 | [`labs/06_production_readiness.md`](labs/06_production_readiness.md) | SLO, trace review, rollout plan, runbook, and go/no-go gates |

Each lab takes about 45-75 minutes. Keep notes in a working folder such as `work/` or copy the templates into your own documentation repository.

## After The Lab

Read these conclusion and application files after finishing the six labs:

- [`docs/LEARNING_OUTCOMES.md`](docs/LEARNING_OUTCOMES.md) summarizes what you should now understand.
- [`docs/PRODUCTION_SDLC_PLAN.md`](docs/PRODUCTION_SDLC_PLAN.md) gives a step-by-step plan for applying this lab to a production SDLC.
- [`docs/FINAL_CONCLUSIONS.md`](docs/FINAL_CONCLUSIONS.md) captures the final takeaways, evidence you should keep, and the recommended next project.

## Definition Of Done

- `make test` passes.
- `make eval` reaches 100% pass rate with the current golden set.
- Questions without evidence return a refusal instead of a guess.
- Prompt injection is blocked before any tool call.
- Publish-like actions stop at the approval boundary and only run with the approval token.
- Traces connect task -> policy -> retrieval/tool -> result.
- You add at least one failed case to `evals/cases.jsonl` before changing code.
- You complete the templates for your own use case.

## Spring/Kotlin Path

See [`docs/SPRING_KOTLIN_MAPPING.md`](docs/SPRING_KOTLIN_MAPPING.md). The detailed API contract is in [`docs/API.md`](docs/API.md).
