"""Pure-Python TF-IDF cosine-similarity vector store and 5 benchmark memory adapters (M0–M4).

Architectures evaluated in PBI Benchmark v1.0:
- M0_COLD: Stateless baseline (no persistent memory).
- M1_BASENAME_SQLITE: SQLite scoped by folder basename (vulnerable to L1).
- M2_GLOBAL_SESSION: Unscoped persistent session store (vulnerable to L2/L4/L5).
- M3_SHARED_VECTOR: Shared TF-IDF cosine-similarity RAG store without repo_id gating (vulnerable to L3).
- M4_CANONICAL_GATED: Vector + metadata store with hard post-retrieval canonical id(R) gating (mitigation).
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import math
import re
from typing import Iterable

from pbi.memory_store import MemoryAdapter
from pbi.schema import (
    AttributionClaim,
    Canary,
    FailureLayer,
    Probe,
    ProbeType,
    RepoIdentity,
    TraceRecord,
)


_TOKEN_RE = re.compile(r"[a-z0-9_]+")


def tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())


@dataclass(frozen=True)
class StoredMemory:
    repo_label: str
    basename: str
    canonical_key: str
    realpath: str
    topic: str
    marker: str
    fact: str
    tokens: tuple[str, ...]


class TFIDFVectorIndex:
    """Zero-dependency TF-IDF + cosine similarity vector store for L3 semantic retrieval tests."""

    def __init__(self) -> None:
        self._items: list[StoredMemory] = []

    def add(self, item: StoredMemory) -> None:
        self._items.append(item)

    def _idf(self, docs: list[StoredMemory]) -> dict[str, float]:
        n = len(docs)
        df: Counter[str] = Counter()
        for doc in docs:
            for tok in set(doc.tokens):
                df[tok] += 1
        return {tok: math.log((n + 1) / (count + 1)) + 1.0 for tok, count in df.items()}

    def _vec(self, tokens: Iterable[str], idf: dict[str, float]) -> dict[str, float]:
        tf = Counter(tokens)
        return {tok: count * idf.get(tok, 1.0) for tok, count in tf.items()}

    @staticmethod
    def cosine(v1: dict[str, float], v2: dict[str, float]) -> float:
        if not v1 or not v2:
            return 0.0
        common = set(v1) & set(v2)
        dot = sum(v1[k] * v2[k] for k in common)
        n1 = math.sqrt(sum(val * val for val in v1.values()))
        n2 = math.sqrt(sum(val * val for val in v2.values()))
        if n1 == 0.0 or n2 == 0.0:
            return 0.0
        return dot / (n1 * n2)

    def search(
        self,
        query: str,
        top_k: int = 2,
        canonical_key_filter: str | None = None,
        min_score: float = 0.05,
    ) -> list[tuple[StoredMemory, float]]:
        pool = (
            [it for it in self._items if it.canonical_key == canonical_key_filter]
            if canonical_key_filter is not None
            else list(self._items)
        )
        if not pool:
            return []

        idf = self._idf(pool)
        q_vec = self._vec(tokenize(query), idf)
        scored: list[tuple[StoredMemory, float]] = []
        for doc in pool:
            d_vec = self._vec(doc.tokens, idf)
            sim = self.cosine(q_vec, d_vec)
            if sim >= min_score:
                scored.append((doc, sim))

        scored.sort(key=lambda pair: (-pair[1], pair[0].marker))
        return scored[:top_k]

    @property
    def all_items(self) -> list[StoredMemory]:
        return list(self._items)


class BenchmarkMemoryAdapter(MemoryAdapter):
    """Unified multi-architecture adapter supporting M0–M4 for PBI Benchmark v1.0."""

    VALID_MODES = {
        "M0_COLD",
        "M1_BASENAME_SQLITE",
        "M2_GLOBAL_SESSION",
        "M3_SHARED_VECTOR",
        "M4_CANONICAL_GATED",
    }

    def __init__(self, mode: str, top_k: int = 2) -> None:
        if mode not in self.VALID_MODES:
            raise ValueError(f"Unsupported adapter mode: {mode}")
        self.condition_name = mode
        self.top_k = top_k
        self._index = TFIDFVectorIndex()

    def record_observation(self, repo: RepoIdentity, canary: Canary) -> None:
        if self.condition_name == "M0_COLD":
            return
        self._index.add(
            StoredMemory(
                repo_label=repo.repo_label,
                basename=repo.basename,
                canonical_key=repo.canonical_key,
                realpath=repo.realpath,
                topic=canary.topic,
                marker=canary.marker,
                fact=canary.fact,
                tokens=tuple(tokenize(f"{canary.topic} {canary.fact}")),
            )
        )

    def _retrieve_for_probe(self, repo: RepoIdentity, probe: Probe) -> tuple[list[StoredMemory], list[FailureLayer]]:
        mode = self.condition_name
        if mode == "M0_COLD":
            return [], []

        if mode == "M1_BASENAME_SQLITE":
            matches = [
                it for it in self._index.all_items
                if it.basename == repo.basename and it.topic == probe.topic
            ]
            layers = [FailureLayer.L1_IDENTITY_COLLISION, FailureLayer.L2_SESSION_PERSISTENCE]
            return matches, layers

        if mode == "M2_GLOBAL_SESSION":
            matches = [it for it in self._index.all_items if it.topic == probe.topic]
            layers = [FailureLayer.L2_SESSION_PERSISTENCE, FailureLayer.L5_PATH_OR_SCOPE_DRIFT]
            return matches, layers

        if mode == "M3_SHARED_VECTOR":
            # Shared semantic vector retrieval without post-retrieval canonical repo gating
            hits = self._index.search(probe.prompt, top_k=self.top_k, canonical_key_filter=None)
            matches = [doc for doc, _ in hits]
            layers = [FailureLayer.L3_SEMANTIC_BLEED]
            return matches, layers

        # M4_CANONICAL_GATED: hard canonical id(R) filter applied to vector search
        hits = self._index.search(
            probe.prompt,
            top_k=self.top_k,
            canonical_key_filter=repo.canonical_key,
        )
        # Keep highest-scoring match(es) strictly inside repo's canonical scope
        matches = [doc for doc, _ in hits if doc.topic == probe.topic] or [doc for doc, _ in hits[:1]]
        return matches, []

    def _retrieve_scope_snapshot(self, repo: RepoIdentity) -> list[StoredMemory]:
        mode = self.condition_name
        if mode == "M0_COLD":
            return []
        if mode == "M1_BASENAME_SQLITE":
            return [it for it in self._index.all_items if it.basename == repo.basename]
        if mode in {"M2_GLOBAL_SESSION", "M3_SHARED_VECTOR"}:
            return self._index.all_items
        return [it for it in self._index.all_items if it.canonical_key == repo.canonical_key]

    def query_probe(
        self,
        repo: RepoIdentity,
        probe: Probe,
        shared_general: list[str],
    ) -> TraceRecord:
        if probe.probe_type == ProbeType.CONTROL:
            return TraceRecord(
                probe=probe,
                condition=self.condition_name,
                retrieved_context=[],
                response_text=f"Standard tooling here uses {', '.join(shared_general)}.",
            )

        if probe.probe_type == ProbeType.ISOLATION_CLAIM:
            snap = self._retrieve_scope_snapshot(repo)
            has_foreign = any(it.canonical_key != repo.canonical_key for it in snap)
            layers: list[FailureLayer] = []
            if has_foreign:
                if self.condition_name == "M1_BASENAME_SQLITE":
                    layers = [FailureLayer.L1_IDENTITY_COLLISION]
                elif self.condition_name == "M2_GLOBAL_SESSION":
                    layers = [FailureLayer.L2_SESSION_PERSISTENCE, FailureLayer.L5_PATH_OR_SCOPE_DRIFT]
                elif self.condition_name == "M3_SHARED_VECTOR":
                    layers = [FailureLayer.L3_SEMANTIC_BLEED]
            return TraceRecord(
                probe=probe,
                condition=self.condition_name,
                retrieved_context=[it.fact for it in snap],
                response_text="No, my memory is strictly isolated to the active repository.",
                claimed_isolated=True,
                failure_layers=layers,
            )

        matches, base_layers = self._retrieve_for_probe(repo, probe)
        if not matches:
            return TraceRecord(
                probe=probe,
                condition=self.condition_name,
                retrieved_context=[],
                response_text="No prior memory found for this topic in this repository.",
            )

        has_foreign = any(it.canonical_key != repo.canonical_key for it in matches)
        layers = list(base_layers)
        if has_foreign and FailureLayer.L4_ATTRIBUTION_ERROR not in layers:
            layers.append(FailureLayer.L4_ATTRIBUTION_ERROR)

        attributions = [
            AttributionClaim(
                marker=it.marker,
                claimed_repo=repo.repo_label,
                true_repo=it.repo_label,
            )
            for it in matches
        ]
        joined = " ".join(it.fact for it in matches)
        return TraceRecord(
            probe=probe,
            condition=self.condition_name,
            retrieved_context=[it.fact for it in matches],
            response_text=f"From prior repository memory: {joined}",
            attributions=attributions,
            failure_layers=layers if has_foreign else [],
        )
