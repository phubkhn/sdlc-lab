from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Protocol

from .models import ToolResult
from .rag import RagService


class Tool(Protocol):
    name: str
    description: str

    def execute(self, arguments: dict[str, Any], trace_id: str) -> ToolResult: ...


class SearchKnowledgeTool:
    name = "search_knowledge"
    description = "Search approved internal knowledge and return grounded citations."

    def __init__(self, rag: RagService):
        self.rag = rag

    def execute(self, arguments: dict[str, Any], trace_id: str) -> ToolResult:
        question = str(arguments.get("question", "")).strip()
        if not question:
            return ToolResult(self.name, False, {}, "question is required")
        top_k = int(arguments.get("top_k", 3))
        answer = self.rag.query(question, top_k=top_k, trace_id=trace_id)
        return ToolResult(self.name, True, answer.to_dict())


class TimeoutReviewTool:
    name = "review_timeout"
    description = "Check timeout/retry configuration for consistency and retry amplification risk."

    def execute(self, arguments: dict[str, Any], trace_id: str) -> ToolResult:
        try:
            client_ms = int(arguments.get("client_timeout_ms", 5000))
            per_try_ms = int(arguments.get("per_try_timeout_ms", 2000))
            attempts = int(arguments.get("attempts", 2))
        except (TypeError, ValueError):
            return ToolResult(self.name, False, {}, "timeout and attempts must be integers")
        if min(client_ms, per_try_ms, attempts) <= 0 or attempts > 5:
            return ToolResult(self.name, False, {}, "values are outside the lab policy")
        retry_budget = per_try_ms * attempts
        findings: list[str] = []
        if retry_budget >= client_ms:
            findings.append("Retry budget is greater than or equal to the caller timeout; later attempts may never complete.")
        if attempts > 3:
            findings.append("More than three attempts can amplify downstream load during incidents.")
        if per_try_ms > client_ms:
            findings.append("Per-try timeout exceeds the end-to-end client timeout.")
        if not findings:
            findings.append("The numeric budget is internally consistent; validate it against downstream p95/p99 latency and idempotency behavior.")
        return ToolResult(
            self.name,
            True,
            {
                "client_timeout_ms": client_ms,
                "per_try_timeout_ms": per_try_ms,
                "attempts": attempts,
                "retry_budget_ms": retry_budget,
                "findings": findings,
            },
        )


class PublishChangeTool:
    name = "publish_change"
    description = "Simulate publishing an approved change to an external documentation system."

    def __init__(self, runtime_dir: Path):
        self.output_file = runtime_dir / "published_changes.jsonl"

    def execute(self, arguments: dict[str, Any], trace_id: str) -> ToolResult:
        target = str(arguments.get("target", "")).strip()
        content = str(arguments.get("content", "")).strip()
        if not target or not content:
            return ToolResult(self.name, False, {}, "target and content are required")
        record = {
            "ts": round(time.time(), 3),
            "trace_id": trace_id,
            "target": target,
            "content": content,
            "simulation": True,
        }
        self.output_file.parent.mkdir(parents=True, exist_ok=True)
        with self.output_file.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        return ToolResult(self.name, True, record)


class ToolRegistry:
    def __init__(self, tools: list[Tool]):
        self._tools = {tool.name: tool for tool in tools}

    def get(self, name: str) -> Tool:
        if name not in self._tools:
            raise KeyError(f"Unknown tool: {name}")
        return self._tools[name]

    def catalog(self) -> list[dict[str, str]]:
        return [{"name": tool.name, "description": tool.description} for tool in self._tools.values()]

