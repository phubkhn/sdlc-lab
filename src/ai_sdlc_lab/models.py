from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    source: str
    title: str
    text: str
    version: str = "1.0"
    acl: str = "lab-user"


@dataclass(frozen=True)
class SearchHit:
    chunk: Chunk
    score: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "chunk_id": self.chunk.chunk_id,
            "source": self.chunk.source,
            "title": self.chunk.title,
            "score": round(self.score, 4),
            "text": self.chunk.text,
        }


@dataclass
class RagAnswer:
    question: str
    answer: str
    citations: list[str]
    hits: list[SearchHit]
    grounded: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "question": self.question,
            "answer": self.answer,
            "citations": self.citations,
            "grounded": self.grounded,
            "hits": [hit.to_dict() for hit in self.hits],
        }


@dataclass
class ToolResult:
    tool: str
    ok: bool
    output: dict[str, Any]
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class AgentStep:
    number: int
    action: str
    rationale: str
    result: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class AgentRun:
    trace_id: str
    task: str
    status: str
    summary: str
    steps: list[AgentStep]
    citations: list[str] = field(default_factory=list)
    approval_required: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "trace_id": self.trace_id,
            "task": self.task,
            "status": self.status,
            "summary": self.summary,
            "steps": [step.to_dict() for step in self.steps],
            "citations": self.citations,
            "approval_required": self.approval_required,
        }

