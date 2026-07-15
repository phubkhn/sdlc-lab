from __future__ import annotations

import math
import re
import time
from collections import Counter
from pathlib import Path

from .models import Chunk, RagAnswer, SearchHit
from .telemetry import Telemetry


TOKEN_RE = re.compile(r"[\wÀ-ỹ]+", re.UNICODE)
SENTENCE_RE = re.compile(r"(?<=[.!?])\s+|\n+")
STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in", "is", "of", "on", "or", "the", "to", "with",
    "có", "của", "cho", "được", "gì", "khi", "là", "như", "nào", "tôi", "trong", "và", "với",
}


def tokenize(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_RE.findall(text) if len(token) > 1 and token.lower() not in STOPWORDS]


class KnowledgeIndex:
    """In-memory lexical index. Replace with a vector DB in the stretch lab."""

    def __init__(self, knowledge_dir: Path):
        self.knowledge_dir = knowledge_dir
        self.chunks: list[Chunk] = []
        self._term_counts: list[Counter[str]] = []
        self._idf: dict[str, float] = {}

    def rebuild(self) -> int:
        chunks: list[Chunk] = []
        for path in sorted(self.knowledge_dir.glob("*.md")):
            chunks.extend(self._chunk_file(path))
        self.chunks = chunks
        self._term_counts = [Counter(tokenize(chunk.title + " " + chunk.text)) for chunk in chunks]
        document_frequency: Counter[str] = Counter()
        for counts in self._term_counts:
            document_frequency.update(counts.keys())
        total = max(1, len(chunks))
        self._idf = {term: math.log((1 + total) / (1 + df)) + 1 for term, df in document_frequency.items()}
        return len(chunks)

    def _chunk_file(self, path: Path) -> list[Chunk]:
        lines = path.read_text(encoding="utf-8").splitlines()
        title = path.stem.replace("_", " ").title()
        section = title
        buffer: list[str] = []
        result: list[Chunk] = []

        def flush() -> None:
            nonlocal buffer
            text = "\n".join(buffer).strip()
            if not text:
                buffer = []
                return
            chunk_id = f"{path.stem}#{len(result) + 1}"
            result.append(Chunk(chunk_id, path.name, section, text))
            buffer = []

        for line in lines:
            if line.startswith("#"):
                flush()
                section = line.lstrip("#").strip() or title
                continue
            if not line.strip() and len("\n".join(buffer)) > 500:
                flush()
            else:
                buffer.append(line)
            if len("\n".join(buffer)) >= 900:
                flush()
        flush()
        return result

    def search(self, query: str, top_k: int = 3, acl: str = "lab-user") -> list[SearchHit]:
        query_terms = Counter(tokenize(query))
        if not query_terms:
            return []
        hits: list[SearchHit] = []
        for chunk, doc_terms in zip(self.chunks, self._term_counts):
            if chunk.acl != acl:
                continue
            numerator = 0.0
            query_norm = 0.0
            document_norm = 0.0
            for term, query_tf in query_terms.items():
                weight = self._idf.get(term, 1.0)
                document_tf = doc_terms.get(term, 0)
                numerator += query_tf * document_tf * weight * weight
                query_norm += (query_tf * weight) ** 2
            for term, document_tf in doc_terms.items():
                weight = self._idf.get(term, 1.0)
                document_norm += (document_tf * weight) ** 2
            score = numerator / math.sqrt(query_norm * document_norm) if query_norm and document_norm else 0.0
            title_overlap = len(set(tokenize(chunk.title)) & set(query_terms))
            score += title_overlap * 0.08
            if score > 0:
                hits.append(SearchHit(chunk, score))
        return sorted(hits, key=lambda hit: hit.score, reverse=True)[: max(1, min(top_k, 8))]


class GroundedComposer:
    """Deterministic stand-in for an LLM so the lab runs without API keys."""

    def compose(self, question: str, hits: list[SearchHit]) -> tuple[str, list[str], bool]:
        if not hits or hits[0].score < 0.04:
            return "Not enough evidence in the knowledge base to answer.", [], False
        query_terms = set(tokenize(question))
        selected: list[tuple[str, str]] = []
        for hit in hits:
            candidates = [sentence.strip(" -•") for sentence in SENTENCE_RE.split(hit.chunk.text) if len(sentence.strip()) > 25]
            ranked = sorted(
                candidates,
                key=lambda sentence: len(query_terms & set(tokenize(sentence))),
                reverse=True,
            )
            if ranked and len(query_terms & set(tokenize(ranked[0]))) > 0:
                selected.append((ranked[0], hit.chunk.chunk_id))
            if len(selected) >= 3:
                break
        if not selected:
            return "Not enough direct evidence in the retrieved chunks.", [], False
        answer = " ".join(f"{sentence} [{citation}]" for sentence, citation in selected)
        citations = list(dict.fromkeys(citation for _, citation in selected))
        return answer, citations, True


class RagService:
    def __init__(self, index: KnowledgeIndex, composer: GroundedComposer, telemetry: Telemetry):
        self.index = index
        self.composer = composer
        self.telemetry = telemetry

    def query(self, question: str, top_k: int = 3, trace_id: str | None = None) -> RagAnswer:
        trace_id = trace_id or self.telemetry.new_trace_id()
        started = time.perf_counter()
        self.telemetry.event(trace_id, "rag.query.started", {"question": question, "top_k": top_k})
        hits = self.index.search(question, top_k=top_k)
        answer, citations, grounded = self.composer.compose(question, hits)
        elapsed = time.perf_counter() - started
        self.telemetry.increment("rag_queries_total")
        self.telemetry.increment("rag_grounded_total" if grounded else "rag_refusals_total")
        self.telemetry.latency("rag_query", elapsed)
        self.telemetry.event(trace_id, "rag.query.finished", {"grounded": grounded, "citations": citations, "latency_ms": round(elapsed * 1000, 2)})
        return RagAnswer(question, answer, citations, hits, grounded)
