# HTTP API Contract

Default base URL: `http://127.0.0.1:8080`.

## `GET /health`

Returns process status and the number of indexed knowledge chunks.

## `GET /architecture`

Returns the component catalog, tool catalog, and policy summary. Use this endpoint to verify system configuration before running tests.

## `POST /v1/rag/query`

Request:

```json
{
  "question": "What should I check in a timeout and retry budget?",
  "top_k": 3
}
```

Important response fields:

- `answer`: answer composed from evidence.
- `citations`: chunk IDs supporting the answer.
- `grounded`: `false` when there is not enough evidence.
- `hits`: retrieved source, score, and text.

Failure contract:

- `400 question_required`: missing question.
- `400 bad_request`: invalid JSON.

## `POST /v1/agent/run`

Request:

```json
{
  "task": "Review timeout client=5000 per_try=2400 attempts=3 and idempotency",
  "approval_token": null
}
```

Status:

- `200 completed`: plan completed.
- `202 needs_approval`: paused before a side effect.
- `403 blocked`: task policy or prompt-injection violation.

Every response includes `trace_id`, `steps`, `citations`, and `approval_required`.

## `POST /v1/eval/run`

Runs all cases in `evals/cases.jsonl`; returns `pass_rate` and per-case results.

## `POST /v1/admin/reindex`

Rebuilds the in-memory knowledge index after Markdown changes. A production version should protect this endpoint with admin authentication, audit logging, and concurrency control.

## `GET /metrics`

Returns counters and average/p95 latency. A production version should export Prometheus/OpenTelemetry metrics instead of in-memory metrics.
