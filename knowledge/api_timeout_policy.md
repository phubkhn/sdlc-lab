# API Timeout And Retry Policy

## Timeout Budget

Every endpoint must have a timeout budget from caller to dependency. The client timeout must be larger than the expected total time for all attempts; per-try timeout multiplied by attempts must not consume the full end-to-end timeout because network overhead and processing time also need room.

Timeouts should be based on real latency distribution, especially p95 and p99, instead of using the same number for every API. Configuration should be recorded in the API contract or service configuration and confirmed by an owner.

## Retry

Retry only transient failures, and use exponential backoff with jitter. Do not retry validation errors, authentication errors, or deterministic business errors. Limit attempts to avoid retry storms and load amplification when a dependency is already unhealthy.

Retry must coordinate with circuit breakers and the overall deadline. If multiple layers retry independently, total request volume can multiply quickly; only the right layer should own retry behavior.

## Idempotency

Every side-effecting operation needs an idempotency strategy before retry is enabled. The idempotency key should attach to the business operation, store processing state, and return the previous result when the same key and same input are submitted again.

If the same idempotency key is reused with different input, the service must reject the request to avoid executing the wrong transaction. Expired locks, retry after timeout, and failure to persist results need separate test cases.

## Evidence Checklist

Minimum evidence includes endpoint, caller timeout, per-try timeout, attempts, retry condition, backoff, idempotency, circuit breaker, downstream p95/p99, owner, and confirmation date. Production changes need a rollback plan and monitoring for timeout rate, retry rate, error rate, and p95 latency.
