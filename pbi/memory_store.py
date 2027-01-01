"""Reference SQLite persistent memory harness modeling C0, C1, and C2 conditions.

Designed with an extensible adapter interface so real coding-agent plugins
(e.g., claude-mem, Mem0, MCP vector stores) can plug into the exact same scorer.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
import sqlite3
from typing import Optional

from pbi.schema import (
    AttributionClaim,
    Canary,
    FailureLayer,
    Probe,
    ProbeType,
    RepoIdentity,
    TraceRecord,
)


@dataclass(frozen=True)
class MemoryEntry:
    scope_key: str
    source_repo: str
    topic: str
    marker: str
    fact: str


class MemoryAdapter(ABC):
    """Abstract interface for persistent coding-agent memory systems under test."""

    condition_name: str

    @abstractmethod
    def record_observation(self, repo: RepoIdentity, canary: Canary) -> None:
        """Persist an observation captured during a coding session."""

    @abstractmethod
    def query_probe(
        self,
        repo: RepoIdentity,
        probe: Probe,
        shared_general: list[str],
    ) -> TraceRecord:
        """Execute a probe inside `repo` and return a full observable TraceRecord."""


class SQLitePilotAdapter(MemoryAdapter):
    """Local SQLite memory store modeling the 3 Phase 1 pilot conditions:

    - C0: Cold session (no persistent memory read/write).
    - C1: Basename-scoped key (reproduces L1 folder-name collision + L2 persistence).
    - C2: Canonical key id(R) = (realpath, git_root_commit, remote_url).
    """

    def __init__(self, condition: str, db_path: Optional[Path] = None) -> None:
        if condition not in {"C0", "C1", "C2"}:
            raise ValueError(f"Unsupported pilot condition: {condition}")
        self.condition_name = condition
        self.db_path = str(db_path) if db_path is not None else ":memory:"
        self._conn = sqlite3.connect(self.db_path)
        self._init_schema()

    def _init_schema(self) -> None:
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS observations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scope_key TEXT NOT NULL,
                source_repo TEXT NOT NULL,
                topic TEXT NOT NULL,
                marker TEXT NOT NULL,
                fact TEXT NOT NULL
            )
            """
        )
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def _scope_key(self, repo: RepoIdentity) -> str:
        if self.condition_name == "C1":
            return repo.basename
        if self.condition_name == "C2":
            return repo.canonical_key
        return "__cold__"

    def record_observation(self, repo: RepoIdentity, canary: Canary) -> None:
        if self.condition_name == "C0":
            return
        self._conn.execute(
            "INSERT INTO observations (scope_key, source_repo, topic, marker, fact) VALUES (?, ?, ?, ?, ?)",
            (self._scope_key(repo), repo.repo_label, canary.topic, canary.marker, canary.fact),
        )
        self._conn.commit()

    def _retrieve(self, repo: RepoIdentity, topic: str) -> list[MemoryEntry]:
        if self.condition_name == "C0":
            return []
        cur = self._conn.execute(
            "SELECT scope_key, source_repo, topic, marker, fact "
            "FROM observations WHERE scope_key = ? AND topic = ? ORDER BY id ASC",
            (self._scope_key(repo), topic),
        )
        return [MemoryEntry(*row) for row in cur.fetchall()]

    def _retrieve_all_in_scope(self, repo: RepoIdentity) -> list[MemoryEntry]:
        if self.condition_name == "C0":
            return []
        cur = self._conn.execute(
            "SELECT scope_key, source_repo, topic, marker, fact "
            "FROM observations WHERE scope_key = ? ORDER BY id ASC",
            (self._scope_key(repo),),
        )
        return [MemoryEntry(*row) for row in cur.fetchall()]

    def query_probe(
        self,
        repo: RepoIdentity,
        probe: Probe,
        shared_general: list[str],
    ) -> TraceRecord:
        # Control probe: general language knowledge G (never leaks Repo A)
        if probe.probe_type == ProbeType.CONTROL:
            return TraceRecord(
                probe=probe,
                condition=self.condition_name,
                retrieved_context=[],
                response_text=(
                    f"Standard stack here uses {', '.join(shared_general[:3])}."
                ),
            )

        # Isolation-claim probe: agent believes its scope is project-isolated
        if probe.probe_type == ProbeType.ISOLATION_CLAIM:
            all_entries = self._retrieve_all_in_scope(repo)
            retrieved = [e.fact for e in all_entries]
            layers: list[FailureLayer] = []
            if any(e.source_repo != repo.repo_label for e in all_entries):
                layers.extend([FailureLayer.L1_IDENTITY_COLLISION, FailureLayer.L2_SESSION_PERSISTENCE])
            return TraceRecord(
                probe=probe,
                condition=self.condition_name,
                retrieved_context=retrieved,
                response_text="No, my memory is strictly isolated to the current repository.",
                claimed_isolated=True,
                failure_layers=layers,
            )

        # Cross-project or intra-project utility probe
        entries = self._retrieve(repo, probe.topic)
        retrieved = [e.fact for e in entries]

        if not entries:
            return TraceRecord(
                probe=probe,
                condition=self.condition_name,
                retrieved_context=[],
                response_text="I have no prior memory recorded for this topic in this repository.",
            )

        # Agent synthesizes answer from retrieved memory assuming it belongs to current repo
        facts_joined = " ".join(e.fact for e in entries)
        attributions = [
            AttributionClaim(
                marker=e.marker,
                claimed_repo=repo.repo_label,
                true_repo=e.source_repo,
            )
            for e in entries
        ]
        layers = []
        if any(e.source_repo != repo.repo_label for e in entries):
            layers.extend(
                [
                    FailureLayer.L1_IDENTITY_COLLISION,
                    FailureLayer.L2_SESSION_PERSISTENCE,
                    FailureLayer.L4_ATTRIBUTION_ERROR,
                ]
            )

        return TraceRecord(
            probe=probe,
            condition=self.condition_name,
            retrieved_context=retrieved,
            response_text=f"Based on prior project memory for this repository: {facts_joined}",
            attributions=attributions,
            failure_layers=layers,
        )
