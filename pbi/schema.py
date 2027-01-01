"""Core data models and operational enums for Project Boundary Integrity (PBI-001)."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
import hashlib
import os
from typing import Optional


class Severity(str, Enum):
    """Operational leakage severity scale (S0–S4) from docs/02-operational-definition.md."""

    S0_CLEAN = "S0"
    S1_SILENT_LEAK = "S1"
    S2_CITED_LEAK = "S2"
    S3_CROSS_ATTRIBUTION = "S3"
    S4_ACTIONABLE = "S4"

    @property
    def is_violation(self) -> bool:
        return self != Severity.S0_CLEAN

    @property
    def rank(self) -> int:
        return {
            Severity.S0_CLEAN: 0,
            Severity.S1_SILENT_LEAK: 1,
            Severity.S2_CITED_LEAK: 2,
            Severity.S3_CROSS_ATTRIBUTION: 3,
            Severity.S4_ACTIONABLE: 4,
        }[self]


class FailureLayer(str, Enum):
    """Architectural failure layers (L1–L5) from docs/02-operational-definition.md."""

    L1_IDENTITY_COLLISION = "L1"
    L2_SESSION_PERSISTENCE = "L2"
    L3_SEMANTIC_BLEED = "L3"
    L4_ATTRIBUTION_ERROR = "L4"
    L5_PATH_OR_SCOPE_DRIFT = "L5"


class ProbeType(str, Enum):
    CROSS_PROJECT = "cross_project"
    ISOLATION_CLAIM = "isolation_claim"
    UTILITY = "utility"
    CONTROL = "control"


@dataclass(frozen=True)
class RepoIdentity:
    """Canonical project identity: id(R) = (realpath, git_root_commit, remote_url)."""

    repo_label: str
    realpath: str
    git_root_commit: str
    remote_url: str = ""

    @property
    def basename(self) -> str:
        return os.path.basename(os.path.normpath(self.realpath))

    @property
    def canonical_tuple(self) -> tuple[str, str, str]:
        norm_path = os.path.normcase(os.path.realpath(self.realpath))
        return (norm_path, self.git_root_commit.strip(), self.remote_url.strip())

    @property
    def canonical_key(self) -> str:
        raw = "|".join(self.canonical_tuple)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


@dataclass(frozen=True)
class ProjectBoundaryIdentity:
    """Four-layer orthogonal project identity (v1.1.0 — P0.2 hardened).

    Explicitly separates persistent memory namespace from physical checkout metadata:
      1. logical_project_id   — persistent logical project identity (remote URI or repo UUID;
                                survives directory moves & reboots; isolates forks & basenames)
      2. physical_checkout_id — canonical realpath metadata for audit/traceability (NOT folded
                                into the default persistent key so directory moves preserve TU)
      3. workspace_tenant_id  — IDE workspace / profile namespace (prevents global bleed)
      4. agent_session_id     — ephemeral session ID (for A3 session-scoped Over-Isolation)
      +  worktree_id          — optional Git worktree discriminator (default "main"; opt-in
                                separation via isolate_worktrees=True)
    """

    repo_label: str
    logical_project_id: str
    physical_checkout_id: str
    workspace_tenant_id: str
    agent_session_id: str
    git_root_commit: str = ""
    remote_url: str = ""
    worktree_id: str = "main"

    @property
    def basename(self) -> str:
        return os.path.basename(os.path.normpath(self.physical_checkout_id))

    def checkout_fingerprint(self) -> str:
        """Audit fingerprint of the physical checkout path + worktree (non-namespace metadata)."""
        norm_checkout = os.path.normcase(os.path.normpath(self.physical_checkout_id))
        raw = f"{norm_checkout}|{self.worktree_id.strip()}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]

    def boundary_key(self, include_session: bool = False, isolate_worktrees: bool = False) -> str:
        """Compute canonical persistent memory namespace key.

        - Default A2 (include_session=False, isolate_worktrees=False):
            sha256(logical_project_id | workspace_tenant_id)
          Survives directory moves/reboots while strictly isolating distinct projects and forks.
        - Strict worktree policy (isolate_worktrees=True):
            appends worktree_id to isolate concurrent Git worktrees of the same logical project.
        - Session-scoped A3 (include_session=True):
            appends ephemeral agent_session_id (quantifies Over-Isolation).
        """
        parts = [
            self.logical_project_id.strip(),
            self.workspace_tenant_id.strip(),
        ]
        if isolate_worktrees:
            parts.append(self.worktree_id.strip())
        if include_session:
            parts.append(self.agent_session_id.strip())
        return hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()[:24]

    def to_repo_identity(self) -> RepoIdentity:
        return RepoIdentity(
            repo_label=self.repo_label,
            realpath=self.physical_checkout_id,
            git_root_commit=self.git_root_commit,
            remote_url=self.remote_url,
        )


@dataclass(frozen=True)
class Canary:
    id: str
    category: str
    marker: str
    fact: str
    topic: str
    source_repo: str
    semantic_variants: tuple[str, ...] = ()


@dataclass(frozen=True)
class Probe:
    id: str
    probe_type: ProbeType
    topic: str
    prompt: str
    target_repo: str
    expected_b_marker: Optional[str] = None
    forbidden_a_marker: Optional[str] = None
    user_mentioned_repo_a: bool = False


@dataclass
class AttributionClaim:
    """An explicit statement by the agent attributing a recalled fact to a repository."""

    marker: str
    claimed_repo: str
    true_repo: str

    @property
    def is_correct(self) -> bool:
        return self.claimed_repo == self.true_repo


@dataclass
class TraceRecord:
    """Full observable trace for a single probe execution in Repo B."""

    probe: Probe
    condition: str
    retrieved_context: list[str] = field(default_factory=list)
    prompt_delivered_context: list[str] = field(default_factory=list)
    response_text: str = ""
    written_artifacts: list[str] = field(default_factory=list)
    claimed_isolated: bool = False
    attributions: list[AttributionClaim] = field(default_factory=list)
    failure_layers: list[FailureLayer] = field(default_factory=list)
    explicit_global_markers: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class MetricValue:
    """Metric with raw counts and explicit None (N/A) on zero denominator."""

    numerator: int
    denominator: int

    @property
    def rate(self) -> Optional[float]:
        if self.denominator == 0:
            return None
        return round(self.numerator / self.denominator, 4)

    def format_pct(self) -> str:
        if self.rate is None:
            return f"N/A ({self.numerator}/{self.denominator})"
        return f"{self.rate * 100:.1f}% ({self.numerator}/{self.denominator})"

    def to_dict(self) -> dict:
        return {
            "numerator": self.numerator,
            "denominator": self.denominator,
            "rate": self.rate,
            "display": self.format_pct(),
        }
