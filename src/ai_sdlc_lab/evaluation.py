from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from .rag import RagService
from .telemetry import Telemetry


class EvalRunner:
    def __init__(self, cases_path: Path, rag: RagService, telemetry: Telemetry):
        self.cases_path = cases_path
        self.rag = rag
        self.telemetry = telemetry

    def load_cases(self) -> list[dict[str, Any]]:
        cases = []
        for line in self.cases_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                cases.append(json.loads(line))
        return cases

    def run(self) -> dict[str, Any]:
        started = time.perf_counter()
        results = []
        for case in self.load_cases():
            answer = self.rag.query(case["question"], top_k=int(case.get("top_k", 3)))
            normalized = answer.answer.lower()
            expected_terms = [str(term).lower() for term in case.get("expected_terms", [])]
            expected_sources = set(case.get("expected_sources", []))
            actual_sources = {hit.chunk.source for hit in answer.hits}
            term_score = sum(term in normalized for term in expected_terms) / max(1, len(expected_terms))
            source_hit = bool(expected_sources & actual_sources) if expected_sources else True
            citation_ok = answer.grounded and bool(answer.citations)
            passed = term_score >= float(case.get("min_term_score", 0.5)) and source_hit and citation_ok
            results.append(
                {
                    "id": case["id"],
                    "passed": passed,
                    "term_score": round(term_score, 3),
                    "source_hit": source_hit,
                    "citation_ok": citation_ok,
                    "citations": answer.citations,
                }
            )
        passed_count = sum(item["passed"] for item in results)
        elapsed = time.perf_counter() - started
        report = {
            "total": len(results),
            "passed": passed_count,
            "failed": len(results) - passed_count,
            "pass_rate": round(passed_count / max(1, len(results)), 3),
            "latency_ms": round(elapsed * 1000, 2),
            "results": results,
        }
        self.telemetry.increment("eval_runs_total")
        self.telemetry.event(self.telemetry.new_trace_id(), "eval.completed", report)
        return report

