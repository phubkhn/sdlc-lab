# Agent Card

Use this template before allowing an agent to call tools. The goal is to make the agent reviewable as a production component, not as a black-box chat flow.

## Identity

- Agent name / version:
- Goal:
- Owner:
- Intended users:

## Contract

- Input schema:
- Output schema:
- Definition of done:
- Allowed tools:
- Tool side effects:
- Max steps / time / token budget:
- Stop conditions:

## Safety

- Approval-required actions:
- State and retention:
- Failure policy:
- Retry policy:
- Idempotency policy:
- Safety policy:

## Quality And Operations

- Eval set:
- Eval thresholds:
- SLO:
- Dashboard:
- Alert:
- Rollback / kill switch:

## Done Checklist

- Tool allowlist is explicit.
- Side effects are documented.
- Approval boundary is testable.
- Eval and operational thresholds are named.
