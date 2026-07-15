# Lab 06 - Production Readiness And Rollout

Duration: 75 minutes.

## Goal

Move the POC through value, data, evaluation, safety, operations, and adoption gates.

## What You Need Before Starting

- Labs 01-05 completed or reviewed.
- `templates/runbook.md` ready to fill in.
- One concrete production-like use case from your own team.

## Step-By-Step

1. Run the server with `make serve`.
2. Send one RAG query, one agent run, and one approval-flow request.
3. Check `/metrics`.
4. Open `runtime/traces.jsonl` and connect events using `trace_id`.
5. Fill `templates/runbook.md`: SLO, alert, incident owner, rollback, and recovery verification.
6. Design tests for timeout, tool unavailable, malformed output, retry storm, missing evidence, and prompt injection.
7. Create a rollout plan: internal dry run -> 10% pilot -> named pilot group -> wider release.
8. Define go/no-go gates for every stage.

## Production Checklist

- AuthN/AuthZ and ACL filtering by user.
- Secret management with no credentials or sensitive payloads in logs.
- Timeout, retry/backoff, circuit breaker, and idempotency.
- Persisted trace and audit logs with retention policy.
- Offline eval in CI and online monitoring after rollout.
- Kill switch, fallback, and rollback tested.
- Owner, RACI, incident process, and failed-case review cadence.

## Beginner Notes

- Production readiness is not only code. It includes owners, dashboards, incident handling, and a repeatable review process.
- A pilot should have a clear success threshold before it starts.
- Do not launch because the demo feels good. Launch when the gates are passed and risks are owned.

## Done When

- You can trace one request from task to policy to tool/retrieval to result.
- You have a runbook draft.
- You have a rollout plan with go/no-go gates.
- You know what to turn off if quality or safety drops.

## Stretch

Port the lab to Kotlin/Spring using `docs/SPRING_KOTLIN_MAPPING.md` while keeping the eval cases and API contract stable.
