from __future__ import annotations

import json
import threading
import time
import uuid
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


class Telemetry:
    """Tiny trace/metrics store that mirrors OpenTelemetry concepts."""

    def __init__(self, runtime_dir: Path):
        self.runtime_dir = runtime_dir
        self.runtime_dir.mkdir(parents=True, exist_ok=True)
        self.trace_file = runtime_dir / "traces.jsonl"
        self._lock = threading.Lock()
        self._counters: Counter[str] = Counter()
        self._latencies: dict[str, list[float]] = defaultdict(list)

    def new_trace_id(self) -> str:
        return uuid.uuid4().hex[:16]

    def event(self, trace_id: str, name: str, attributes: dict[str, Any] | None = None) -> None:
        record = {
            "ts": round(time.time(), 3),
            "trace_id": trace_id,
            "event": name,
            "attributes": attributes or {},
        }
        with self._lock:
            with self.trace_file.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    def increment(self, metric: str, value: int = 1) -> None:
        with self._lock:
            self._counters[metric] += value

    def latency(self, operation: str, seconds: float) -> None:
        with self._lock:
            self._latencies[operation].append(seconds)

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            latency = {}
            for operation, values in self._latencies.items():
                ordered = sorted(values)
                if not ordered:
                    continue
                p95_index = max(0, min(len(ordered) - 1, int(len(ordered) * 0.95) - 1))
                latency[operation] = {
                    "count": len(ordered),
                    "avg_ms": round(sum(ordered) * 1000 / len(ordered), 2),
                    "p95_ms": round(ordered[p95_index] * 1000, 2),
                }
            return {"counters": dict(self._counters), "latency": latency}

