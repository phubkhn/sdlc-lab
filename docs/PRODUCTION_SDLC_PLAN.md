# Production SDLC Application Plan

Use this plan after finishing the lab to apply the same SDLC pattern to a real team workflow.

## Phase 1 - Select The Use Case

Choose one narrow workflow with visible value and manageable risk. Good first candidates are documentation review, API contract review, release note drafting, incident summary drafting, or policy Q&A.

Exit gate:

- Problem brief is approved.
- Baseline and target KPI are measurable.
- Risk tier and approval boundary are clear.

## Phase 2 - Prepare Sources And Access

Create a source register before ingestion. Confirm owner, ACL, version, freshness SLA, retention, and priority for conflicts.

Exit gate:

- No unowned source is indexed.
- ACL filtering design is reviewed.
- Freshness and version policy are written.

## Phase 3 - Build The Thin Slice

Build the smallest end-to-end flow: retrieve evidence, draft an answer, cite sources, refuse unsupported questions, and trace the request.

Exit gate:

- Happy path works.
- Unsupported question refuses.
- Trace connects task -> retrieval -> answer.

## Phase 4 - Add Agent And Tool Contracts

Add tools only after contracts are written. Start with read-only tools, then add dry-run side-effect tools behind approval.

Exit gate:

- Tool allowlist is explicit.
- Validation and structured errors are tested.
- Side-effect tools require approval and idempotency.

## Phase 5 - Add Evaluation Gates

Create a golden set with happy paths, edge cases, failure cases, and abuse cases. Run it in CI before pilot.

Exit gate:

- Eval set is versioned.
- Minimum thresholds are agreed.
- Failed cases are reviewed before fixes.

## Phase 6 - Operationalize

Add metrics, logs, traces, alerts, runbook, rollback, and kill switch. Define owner and incident process.

Exit gate:

- Runbook is complete.
- SLOs and alerts are visible.
- Rollback and kill switch are tested.

## Phase 7 - Roll Out Gradually

Use staged rollout: internal dry run -> 10% pilot -> named pilot group -> wider release. Keep human review until quality and safety gates are stable.

Exit gate:

- Pilot meets target KPI.
- No unresolved high-severity safety issue remains.
- Business owner accepts ongoing review cadence.

## Ongoing Cadence

- Weekly: review failed cases and user feedback.
- Monthly: review source freshness, prompts, tools, and eval coverage.
- Quarterly: reassess risk tier, access, cost, and ROI.
