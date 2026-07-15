# AI SDLC Playbook

## Discover And Specify

Every AI use case should start with a problem brief that names the user, pain point, baseline, KPI, owner, and risk tier. Acceptance criteria should describe functional quality, safety, latency, cost, and behavior when evidence is missing.

Artifacts matter more than chat history. Requirements, API contracts, ADRs, threat models, eval cases, and runbooks should be version-controlled so reviewers can inspect and reproduce decisions.

## Build And Evaluate

AI-generated changes should be small, traceable to requirements, and reviewed like normal code. The golden set should cover happy paths, edge cases, failure cases, and abuse cases before a pilot.

The evaluation scorecard should track task success, groundedness, policy violations, tool error rate, human acceptance, p95 latency, and cost per successful task. Do not roll out only because a visual demo looks good.

## Operate And Improve

Production readiness requires SLOs, dashboards, alerts, incident owners, rollback, and a feedback loop. Review failed cases weekly, review sources/prompts/tools monthly, and reassess access, risk, and ROI quarterly.

Every important bug or failed case should become an eval case before the fix. This prevents regression and turns operational experience into a reusable asset.
