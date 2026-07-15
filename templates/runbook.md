# AI System Runbook

Use this runbook before a pilot. A production AI workflow needs owners, alerts, recovery steps, and a clear way to stop unsafe behavior.

## Ownership

- Service owner:
- On-call / escalation:
- Data/source owner:
- Model/tool provider owner:

## SLO And Alerts

- Availability:
- Task success:
- Groundedness / citation:
- p95 latency:
- Cost per successful task:
- Policy violations:

## Common Incidents

| Symptom | Check | Mitigation | Escalate when |
| --- | --- | --- | --- |
| Retrieval miss | Source/version/ACL/index | Reindex or fallback | Source pipeline is broken |
| Tool timeout | Trace + dependency health | Stop/retry within budget | Error budget is exceeded |
| Unsafe action | Policy + approval record | Kill switch and revoke access | Side effect occurred |
| Quality drift | Failed cases + source changes | Roll back prompt/model/index | Threshold is breached |

## Rollback / Kill Switch

- Kill switch owner:
- Disable method:
- User-facing fallback:
- Data recovery step:

## Recovery Verification

- Eval command:
- Smoke test:
- Trace check:
- Owner sign-off:

## Failed-Case Review Cadence

- Weekly review owner:
- Monthly source review:
- Quarterly risk/ROI review:
