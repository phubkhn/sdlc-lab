# Lab 01 - Problem Brief, Baseline, And KPI

Duration: 45 minutes.

## Goal

Turn a vague idea like "use AI for SDLC" into a clear use case with an owner, baseline, risk tier, and success criteria.

## Scenario

Your team needs to review API endpoints, timeout settings, retry behavior, idempotency, and failure-handling strategy before updating shared engineering documentation.

## What You Need Before Starting

- A terminal in this project directory.
- The template `templates/problem-brief.md`.
- A note-taking file where you can capture observations.
- No Python knowledge is required for this first lab.

## Step-By-Step

1. Copy `templates/problem-brief.md` into your own working file, for example `work/problem-brief.md`.
2. Fill in the current workflow: input, person doing the work, time spent, common mistakes, and review step.
3. Pick 2-4 KPIs. Good beginner examples are completion time, defect escape rate, review acceptance rate, and percentage of endpoints with evidence.
4. Assign a risk tier. Reading and drafting are usually low or medium risk; updating shared documentation is a higher-risk action that requires approval.
5. Write acceptance criteria for three cases: happy path, missing evidence, and conflicting evidence.
6. Mark the approval boundary: what the AI can draft by itself, and what a human must review before publishing.

## Example Output

```text
Use case: Review API timeout and retry configuration before documentation update.
Baseline: Manual review of 20 endpoints takes 2 hours and misses evidence links.
Target KPI: Reduce review preparation time by 40% while keeping 100% cited evidence.
Approval boundary: AI may draft findings; human approves any shared-doc update.
```

## Check Yourself

- Can another engineer understand the problem without asking you for extra context?
- Is the baseline measurable, not just "make it faster"?
- Does each KPI have an owner and a data source?
- Is there a clear line between an AI draft and a human decision?

## Done When

- You have a filled problem brief.
- You know what evidence is needed.
- You know which action requires approval.
- You have at least one KPI you can compare before and after the AI workflow.

## Stretch

Write an ADR explaining why you chose a RAG-assisted review workflow instead of allowing an agent to update Confluence directly.
