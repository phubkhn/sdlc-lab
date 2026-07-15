# Final Conclusions

This lab teaches a production-oriented AI SDLC pattern: define the problem, ground answers in evidence, bound agent behavior, gate risky actions with approval, measure quality with evals, and operate the system with traces, owners, and rollback.

## Main Takeaways

- Start with a problem brief, not a model choice.
- Keep sources owned, permissioned, versioned, and measurable.
- Use RAG only when citations and refusal behavior are part of the contract.
- Treat tools as production APIs with schemas, errors, timeouts, side effects, and idempotency.
- Add approval before any shared-document, code, data, or external-system change.
- Make every important failure a regression case.
- Do not pilot without SLOs, runbook, alerts, rollback, and an owner.

## Evidence To Keep

- Filled `templates/problem-brief.md`.
- Filled `templates/source-register.md`.
- Filled `templates/agent-card.md`.
- At least one ADR based on `templates/adr.md`.
- Filled `templates/runbook.md`.
- Passing `make test` output.
- Passing `make eval` output.
- Trace examples from `runtime/traces.jsonl`.

## Recommended Next Project

Apply this pattern to one real but low-risk workflow: API documentation review, timeout/retry policy review, release note drafting, incident summary drafting, or internal policy Q&A. Keep the first production candidate narrow enough that humans can review every output during the pilot.

## Production Go/No-Go Summary

Go when the problem brief is approved, source ownership is clear, eval thresholds pass, approval boundaries are tested, SLOs are observable, rollback works, and the pilot owner accepts the risk.

No-go when evidence is missing, ACL behavior is unclear, side effects are not idempotent, prompt-injection tests fail, eval coverage is too thin, or no owner is ready to operate the workflow.
