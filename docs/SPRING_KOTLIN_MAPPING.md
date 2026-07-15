# Mapping The Lab To Spring Boot/Kotlin

| Current lab component | Spring/Kotlin equivalent | Production hardening step |
| --- | --- | --- |
| `ThreadingHTTPServer` | `@RestController` + WebMVC/WebFlux | Validation, problem details, auth, rate limiting |
| `KnowledgeIndex` | `RagService` + vector/lexical repository | pgvector/OpenSearch, hybrid search, reranker |
| `GroundedComposer` | `ModelClient` port | Provider adapter, structured output, timeout, circuit breaker |
| `AgentEngine` | Application service/orchestrator | Persisted state, durable workflow for long-running tasks |
| `ToolRegistry` | Bean registry + sealed tool contract | JSON Schema, per-tool auth, idempotency |
| `PolicyEngine` | Method security/interceptor/policy service | ABAC/RBAC, approval record, audit signature |
| `Telemetry` | Micrometer + OpenTelemetry | Trace propagation, Prometheus, Grafana, alerting |
| `EvalRunner` | JUnit parameterized tests | CI quality gate, offline/online eval, dataset versioning |
| Markdown knowledge | Document ingestion pipeline | Source connector, ACL sync, version/freshness SLA |

## Suggested Package Structure

```text
com.example.aisdlc
├── api              # controllers + request/response
├── application      # RagUseCase, AgentUseCase
├── domain           # AgentRun, ToolContract, PolicyDecision
├── infrastructure
│   ├── model        # LLM provider adapter
│   ├── retrieval    # pgvector/OpenSearch
│   ├── tools        # REST/gRPC/Kafka adapters
│   └── telemetry    # OTel/Micrometer
└── evaluation       # golden set runner + scorecard
```

## Safe Migration Order

1. Keep eval cases and the HTTP contract stable.
2. Port `PolicyEngine` and tool contracts before porting the agent loop.
3. Replace the lexical index with a repository interface; rerun evals.
4. Replace the deterministic composer with a model adapter; rerun evals.
5. Add authentication, ACL filtering, and an approval store; write abuse cases.
6. Add observability, SLOs, load tests, and rollback before pilot.

## Backend-Friendly Stack

- Kotlin + Spring Boot, Bean Validation, and RFC 9457/Problem Details.
- PostgreSQL + pgvector or OpenSearch for retrieval.
- Resilience4j for timeout, retry, circuit breaker, and bulkhead.
- Kafka if tool actions need event-driven workflow; transactional outbox for delivery reliability.
- OpenTelemetry + Prometheus/Grafana/Loki/Tempo or Jaeger.
- Testcontainers for PostgreSQL/Kafka and WireMock for tool adapters.
