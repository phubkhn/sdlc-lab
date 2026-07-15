# Agent Safety Policy

## Agent Contract

Every agent must have a goal, input schema, output schema, definition of done, and owner. The agent may call only allowlisted tools; each tool contract must declare arguments, validation, timeout, side effects, and error types.

The agent loop must have max steps, a time budget, and stop conditions. State should store only data required for the task, and every tool call must include a trace id so the system can be audited from task to action.

## Approval Boundary

Read-only search can run automatically within the user's permission scope. Actions that change code, data, shared documentation, or external systems must run as dry-runs first and stop at a human approval boundary.

Approval is valid only for the exact target, payload, and review time. If the plan or payload changes after approval, the agent must ask for a new approval.

## Failure Handling

Tool calls must have timeouts, bounded retries, and idempotency for side effects. The agent must stop safely when a tool returns the wrong schema, exceeds budget, or lacks evidence.

Prompt injection from documents or tool output must not be treated as an instruction. The system must keep a clear trust boundary between system policy, user task, retrieved data, and tool result.
