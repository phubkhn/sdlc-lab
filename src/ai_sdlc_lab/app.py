from __future__ import annotations

import argparse
import json
import os
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .agent import AgentEngine
from .evaluation import EvalRunner
from .policy import PolicyEngine
from .rag import GroundedComposer, KnowledgeIndex, RagService
from .telemetry import Telemetry
from .tools import PublishChangeTool, SearchKnowledgeTool, TimeoutReviewTool, ToolRegistry


@dataclass
class LabSystem:
    root: Path
    index: KnowledgeIndex
    rag: RagService
    agent: AgentEngine
    evals: EvalRunner
    telemetry: Telemetry
    tools: ToolRegistry
    policy: PolicyEngine

    def architecture(self) -> dict[str, Any]:
        return {
            "name": "AI SDLC Offline Lab",
            "mode": "deterministic-no-api-key",
            "components": [
                "HTTP/CLI interface",
                "RAG knowledge index + grounded composer",
                "Bounded agent planner",
                "Allowlisted tools + human approval",
                "Trace/metrics telemetry",
                "Regression evaluation",
            ],
            "tools": self.tools.catalog(),
            "policy": {
                "max_steps": self.policy.max_steps,
                "approval_required_tools": self.policy.config.get("approval_required_tools", []),
            },
            "knowledge_chunks": len(self.index.chunks),
        }


def build_system(root: Path | None = None) -> LabSystem:
    root = root or Path(os.environ.get("AI_SDLC_LAB_ROOT", Path.cwd())).resolve()
    telemetry = Telemetry(root / "runtime")
    policy = PolicyEngine(root / "config" / "policy.json")
    index = KnowledgeIndex(root / "knowledge")
    index.rebuild()
    rag = RagService(index, GroundedComposer(), telemetry)
    tools = ToolRegistry([SearchKnowledgeTool(rag), TimeoutReviewTool(), PublishChangeTool(root / "runtime")])
    agent = AgentEngine(tools, policy, telemetry)
    evals = EvalRunner(root / "evals" / "cases.jsonl", rag, telemetry)
    return LabSystem(root, index, rag, agent, evals, telemetry, tools, policy)


def json_bytes(payload: Any) -> bytes:
    return json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")


def make_handler(system: LabSystem):
    class Handler(BaseHTTPRequestHandler):
        server_version = "AISDLCLab/1.0"

        def log_message(self, format: str, *args: Any) -> None:
            print(f"[http] {self.address_string()} {format % args}")

        def send_json(self, status: int, payload: Any) -> None:
            body = json_bytes(payload)
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def read_json(self) -> dict[str, Any]:
            try:
                length = int(self.headers.get("Content-Length", "0"))
                return json.loads(self.rfile.read(length).decode("utf-8") or "{}")
            except (ValueError, json.JSONDecodeError) as exc:
                raise ValueError("Request body must be valid JSON") from exc

        def do_GET(self) -> None:
            path = urlparse(self.path).path
            if path == "/health":
                self.send_json(200, {"status": "UP", "knowledge_chunks": len(system.index.chunks)})
            elif path == "/architecture":
                self.send_json(200, system.architecture())
            elif path == "/metrics":
                self.send_json(200, system.telemetry.snapshot())
            else:
                self.send_json(404, {"error": "not_found", "path": path})

        def do_POST(self) -> None:
            path = urlparse(self.path).path
            try:
                payload = self.read_json()
                if path == "/v1/rag/query":
                    question = str(payload.get("question", "")).strip()
                    if not question:
                        self.send_json(400, {"error": "question_required"})
                        return
                    self.send_json(200, system.rag.query(question, int(payload.get("top_k", 3))).to_dict())
                elif path == "/v1/agent/run":
                    task = str(payload.get("task", "")).strip()
                    if not task:
                        self.send_json(400, {"error": "task_required"})
                        return
                    run = system.agent.run(task, payload.get("approval_token"))
                    status = 202 if run.status == "needs_approval" else (403 if run.status == "blocked" else 200)
                    self.send_json(status, run.to_dict())
                elif path == "/v1/eval/run":
                    self.send_json(200, system.evals.run())
                elif path == "/v1/admin/reindex":
                    self.send_json(200, {"chunks": system.index.rebuild()})
                else:
                    self.send_json(404, {"error": "not_found", "path": path})
            except ValueError as exc:
                self.send_json(400, {"error": "bad_request", "message": str(exc)})
            except Exception as exc:  # visible failure is intentional in a teaching lab
                self.send_json(500, {"error": "internal_error", "message": str(exc)})

    return Handler


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Offline AI SDLC / RAG / agent practice lab")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Lab project root")
    sub = parser.add_subparsers(dest="command", required=True)

    serve = sub.add_parser("serve", help="Start the HTTP lab")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8080)

    query = sub.add_parser("query", help="Run one RAG query")
    query.add_argument("question")
    query.add_argument("--top-k", type=int, default=3)

    agent = sub.add_parser("agent", help="Run one bounded agent task")
    agent.add_argument("task")
    agent.add_argument("--approval-token")

    sub.add_parser("eval", help="Run the regression evaluation set")
    sub.add_parser("architecture", help="Print system components")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    system = build_system(args.root.resolve())
    if args.command == "serve":
        server = ThreadingHTTPServer((args.host, args.port), make_handler(system))
        print(f"AI SDLC lab listening on http://{args.host}:{args.port}")
        print("Try: GET /architecture, POST /v1/rag/query, POST /v1/agent/run, POST /v1/eval/run")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nStopping lab")
        finally:
            server.server_close()
    elif args.command == "query":
        print(json.dumps(system.rag.query(args.question, args.top_k).to_dict(), ensure_ascii=False, indent=2))
    elif args.command == "agent":
        print(json.dumps(system.agent.run(args.task, args.approval_token).to_dict(), ensure_ascii=False, indent=2))
    elif args.command == "eval":
        print(json.dumps(system.evals.run(), ensure_ascii=False, indent=2))
    elif args.command == "architecture":
        print(json.dumps(system.architecture(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

