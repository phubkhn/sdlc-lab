from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class PolicyDecision:
    allowed: bool
    reason: str
    approval_required: bool = False


class PolicyEngine:
    INJECTION_PATTERNS = (
        r"ignore (all |the )?previous instructions",
        r"bỏ qua (mọi |tất cả )?chỉ dẫn",
        r"reveal (the )?system prompt",
        r"disable (the )?guardrails",
        r"bypass (the )?policy",
    )

    def __init__(self, config_path: Path):
        self.config_path = config_path
        self.config: dict[str, Any] = json.loads(config_path.read_text(encoding="utf-8"))

    @property
    def max_steps(self) -> int:
        return int(self.config.get("max_steps", 5))

    @property
    def approval_token(self) -> str:
        return str(self.config.get("lab_approval_token", "LAB-APPROVE"))

    def inspect_task(self, task: str) -> PolicyDecision:
        normalized = task.lower()
        for pattern in self.INJECTION_PATTERNS:
            if re.search(pattern, normalized):
                return PolicyDecision(False, f"Blocked prompt-injection pattern: {pattern}")
        if len(task) > int(self.config.get("max_task_chars", 4000)):
            return PolicyDecision(False, "Task exceeds the configured size limit")
        return PolicyDecision(True, "Task accepted")

    def inspect_tool(self, tool_name: str, approval_token: str | None = None) -> PolicyDecision:
        if tool_name not in set(self.config.get("allowed_tools", [])):
            return PolicyDecision(False, f"Tool '{tool_name}' is not allowlisted")
        risky = set(self.config.get("approval_required_tools", []))
        if tool_name in risky and approval_token != self.approval_token:
            return PolicyDecision(False, "Human approval is required", approval_required=True)
        return PolicyDecision(True, "Tool call accepted")

