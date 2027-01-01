"""Frozen reproducibility & environment manifest builder for Phase 3 evaluations."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
from pathlib import Path
import platform
import subprocess
import sys
from typing import Any


def sha256_file(path: Path) -> str | None:
    if not path.exists() or not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _git_head_sha(repo_root: Path) -> str:
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            check=True,
        )
        return proc.stdout.strip()
    except Exception:
        return "unknown"


def capture_environment_manifest(
    repo_root: Path,
    tool_name: str,
    tool_version: str,
    model_name: str = "deterministic-local",
    memory_config: str = "default",
    dataset_path: Path | None = None,
    seed: int = 20261231,
) -> dict[str, Any]:
    """Capture all frozen variables required by Reviewer 2 (Section 4.4)."""
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "pbi_git_commit": _git_head_sha(repo_root),
        "os": platform.platform(),
        "python_version": sys.version.split()[0],
        "tool_name": tool_name,
        "tool_version": tool_version,
        "model_name": model_name,
        "memory_config": memory_config,
        "dataset_path": str(dataset_path.name) if dataset_path else None,
        "dataset_sha256": sha256_file(dataset_path) if dataset_path else None,
        "seed": seed,
    }
