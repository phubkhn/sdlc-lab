# Learning Outcomes

After completing the six labs, you should be able to explain and demonstrate the following skills.

## Core Skills

- Convert an AI idea into a problem brief with baseline, KPI, owner, and risk tier.
- Build a small RAG flow that retrieves evidence, cites sources, and refuses unsupported questions.
- Treat an agent as a bounded orchestrator with explicit tool contracts.
- Define approval boundaries for side-effecting actions.
- Turn failed examples into eval cases before changing code.
- Read traces and metrics well enough to debug quality, policy, and operational failures.

## Production Mindset

- Evidence beats confident wording.
- Approval must bind to the exact target and payload being reviewed.
- Evals protect prompts, retrieval, tools, and policy, not only model output.
- Production readiness includes runbooks, owners, alerts, rollback, and review cadence.

## Personal Checklist

- I can run `make test` and `make eval`.
- I can explain why an unsupported question should be refused.
- I can identify which tool calls are read-only and which require approval.
- I can add one new eval case from a real failure.
- I can draft a rollout plan with go/no-go gates.
