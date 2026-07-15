# Lab 03 - Agent, Tool Contract, And Bounded Execution

Duration: 60 minutes.

## Goal

Design an agent as a bounded orchestrator. The agent should have a plan, call approved tools, stop on errors, and avoid open-ended loops.

## What You Need Before Starting

- Run Lab 02 once so you know how RAG answers are grounded.
- Open `src/ai_sdlc_lab/agent.py`, `src/ai_sdlc_lab/tools.py`, and `config/policy.json`.
- Keep a note of every tool name, input, output, error, and side effect.

## Step-By-Step

1. Run `make agent`.
2. Find the two expected steps: `search_knowledge` and `review_timeout`.
3. Run a risky retry budget:

   ```bash
   PYTHONPATH=src python3 -m ai_sdlc_lab agent \
     "Review timeout client=5000 per_try=2400 attempts=3 and idempotency"
   ```

4. Explain why `per_try * attempts` can exceed the safe client timeout budget.
5. Read `ToolResult` and write down the validation, error type, and side effect for each tool.
6. Add a read-only tool idea called `list_endpoints` on paper first. Define its schema before adding code.
7. Write or update a unit test before connecting a new tool into the plan.

## Tool Contract Checklist

- Tool name is stable.
- Input schema is explicit.
- Output schema is explicit.
- Validation failure returns a structured result.
- Timeout and retry behavior are known.
- Side effects are declared.
- Idempotency is designed for any side effect.
- Approval requirement is listed in policy.

## Done When

- The agent never calls a tool outside the allowlist.
- The plan never exceeds `max_steps`.
- Tool errors return structured results and the agent stops with a reason.
- Any side effect has an approval and idempotency design.

## Stretch

Add `correlation_id` and an idempotency key to `PublishChangeTool` so duplicate requests return the previous result.
