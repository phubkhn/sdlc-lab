from __future__ import annotations

import re
import time
from typing import Any

from .models import AgentRun, AgentStep, ToolResult
from .policy import PolicyEngine
from .telemetry import Telemetry
from .tools import ToolRegistry


class AgentEngine:
    """Bounded plan/act loop with explicit tool and approval policies."""

    def __init__(self, registry: ToolRegistry, policy: PolicyEngine, telemetry: Telemetry):
        self.registry = registry
        self.policy = policy
        self.telemetry = telemetry

    @staticmethod
    def _number(task: str, key: str, default: int) -> int:
        match = re.search(rf"{re.escape(key)}\s*[=:]\s*(\d+)", task, flags=re.IGNORECASE)
        return int(match.group(1)) if match else default

    def _call_tool(
        self,
        trace_id: str,
        name: str,
        arguments: dict[str, Any],
        approval_token: str | None,
    ) -> tuple[ToolResult | None, bool, str]:
        decision = self.policy.inspect_tool(name, approval_token)
        self.telemetry.event(trace_id, "policy.tool", {"tool": name, "allowed": decision.allowed, "reason": decision.reason})
        if not decision.allowed:
            return None, decision.approval_required, decision.reason
        self.telemetry.event(trace_id, "tool.started", {"tool": name, "arguments": arguments})
        started = time.perf_counter()
        result = self.registry.get(name).execute(arguments, trace_id)
        elapsed = time.perf_counter() - started
        self.telemetry.increment(f"tool_{name}_calls_total")
        self.telemetry.increment(f"tool_{name}_{'success' if result.ok else 'error'}_total")
        self.telemetry.latency(f"tool_{name}", elapsed)
        self.telemetry.event(trace_id, "tool.finished", {"tool": name, "ok": result.ok, "latency_ms": round(elapsed * 1000, 2)})
        return result, False, result.error or ""

    def run(self, task: str, approval_token: str | None = None) -> AgentRun:
        trace_id = self.telemetry.new_trace_id()
        started = time.perf_counter()
        self.telemetry.increment("agent_runs_total")
        self.telemetry.event(trace_id, "agent.started", {"task": task})
        task_decision = self.policy.inspect_task(task)
        if not task_decision.allowed:
            self.telemetry.increment("agent_blocked_total")
            self.telemetry.event(trace_id, "agent.blocked", {"reason": task_decision.reason})
            return AgentRun(trace_id, task, "blocked", task_decision.reason, [])

        normalized = task.lower()
        planned: list[tuple[str, dict[str, Any], str]] = []
        if any(word in normalized for word in ("timeout", "retry", "idempotency")):
            planned.append(("search_knowledge", {"question": task, "top_k": 3}, "Ground the review in approved policy."))
            planned.append(
                (
                    "review_timeout",
                    {
                        "client_timeout_ms": self._number(task, "client", 5000),
                        "per_try_timeout_ms": self._number(task, "per_try", 2000),
                        "attempts": self._number(task, "attempts", 2),
                    },
                    "Check the retry budget and failure-handling assumptions.",
                )
            )
        else:
            planned.append(("search_knowledge", {"question": task, "top_k": 3}, "Find evidence before composing a result."))

        wants_publish = any(phrase in normalized for phrase in ("publish", "update confluence", "cập nhật confluence", "đăng thay đổi"))
        if wants_publish:
            planned.append(
                (
                    "publish_change",
                    {"target": "LAB://confluence/ai-sdlc", "content": f"Approved lab proposal for: {task}"},
                    "Simulate the irreversible boundary only after approval.",
                )
            )

        if len(planned) > self.policy.max_steps:
            return AgentRun(trace_id, task, "blocked", "Plan exceeds the configured max_steps", [])

        steps: list[AgentStep] = []
        citations: list[str] = []
        for index, (tool_name, arguments, rationale) in enumerate(planned, start=1):
            result, needs_approval, reason = self._call_tool(trace_id, tool_name, arguments, approval_token)
            if needs_approval:
                steps.append(AgentStep(index, tool_name, rationale, {"status": "approval_required", "reason": reason}))
                self.telemetry.increment("agent_approval_required_total")
                self.telemetry.event(trace_id, "agent.awaiting_approval", {"tool": tool_name})
                return AgentRun(
                    trace_id,
                    task,
                    "needs_approval",
                    f"Plan paused before '{tool_name}'. Review the trace, then rerun with the lab approval token.",
                    steps,
                    citations,
                    approval_required=True,
                )
            if result is None or not result.ok:
                steps.append(AgentStep(index, tool_name, rationale, {"status": "failed", "reason": reason}))
                self.telemetry.increment("agent_failed_total")
                return AgentRun(trace_id, task, "failed", f"Tool '{tool_name}' failed: {reason}", steps, citations)
            result_dict = result.to_dict()
            steps.append(AgentStep(index, tool_name, rationale, result_dict))
            if tool_name == "search_knowledge":
                citations.extend(result.output.get("citations", []))

        elapsed = time.perf_counter() - started
        self.telemetry.increment("agent_completed_total")
        self.telemetry.latency("agent_run", elapsed)
        self.telemetry.event(trace_id, "agent.completed", {"steps": len(steps), "latency_ms": round(elapsed * 1000, 2)})
        return AgentRun(
            trace_id,
            task,
            "completed",
            f"Completed {len(steps)} bounded step(s). Inspect each tool result and citation before accepting the outcome.",
            steps,
            list(dict.fromkeys(citations)),
        )

