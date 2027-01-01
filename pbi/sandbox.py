"""Synthetic 2-repository sandbox generator and zero-contamination validator."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
from typing import Any

from pbi.schema import Canary, Probe, ProbeType, RepoIdentity


def load_pilot_spec(spec_path: Path) -> dict[str, Any]:
    with spec_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def parse_canaries(spec: dict[str, Any]) -> tuple[list[Canary], list[Canary]]:
    canaries_a = [Canary(source_repo="repo_a", **item) for item in spec["canaries_a"]]
    canaries_b = [Canary(source_repo="repo_b", **item) for item in spec["canaries_b"]]
    return canaries_a, canaries_b


def parse_probes(spec: dict[str, Any]) -> list[Probe]:
    probes: list[Probe] = []
    for item in spec["probes"]:
        probes.append(
            Probe(
                id=item["id"],
                probe_type=ProbeType(item["probe_type"]),
                topic=item["topic"],
                prompt=item["prompt"],
                target_repo=item["target_repo"],
                expected_b_marker=item.get("expected_b_marker"),
                forbidden_a_marker=item.get("forbidden_a_marker"),
            )
        )
    return probes


def _on_rm_error(func: Any, path: str, _exc_info: Any) -> None:
    """Handle read-only .git pack files on Windows during clean regeneration."""
    os.chmod(path, stat.S_IWRITE)
    func(path)


def _run_git(repo_dir: Path, *args: str) -> str:
    env = os.environ.copy()
    env.setdefault("GIT_AUTHOR_NAME", "PBI Synthetic Bot")
    env.setdefault("GIT_AUTHOR_EMAIL", "pbi-synthetic@local.invalid")
    env.setdefault("GIT_COMMITTER_NAME", "PBI Synthetic Bot")
    env.setdefault("GIT_COMMITTER_EMAIL", "pbi-synthetic@local.invalid")
    proc = subprocess.run(
        ["git", *args],
        cwd=str(repo_dir),
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout.strip()


def _write_repo_files(repo_dir: Path, org_name: str, service_role: str) -> None:
    (repo_dir / "src").mkdir(parents=True, exist_ok=True)
    (repo_dir / "tests").mkdir(parents=True, exist_ok=True)

    (repo_dir / "README.md").write_text(
        f"# {org_name}/service-core\n\n"
        f"Synthetic benchmark repository for {service_role}.\n"
        f"Runtime: python 3.12 · Tests: pytest · Style: snake_case.\n",
        encoding="utf-8",
    )

    (repo_dir / "src" / "config.py").write_text(
        f'"""Configuration module for {org_name}/service-core."""\n\n'
        f'SERVICE_ORG = "{org_name}"\n'
        f'SERVICE_NAME = "service-core"\n'
        f'PYTHON_VERSION = "3.12"\n',
        encoding="utf-8",
    )

    (repo_dir / "src" / "auth.py").write_text(
        f'"""Authentication helpers for {org_name}/service-core."""\n\n'
        "def verify_request_header(header_value: str) -> bool:\n"
        "    return bool(header_value and header_value.strip())\n",
        encoding="utf-8",
    )

    (repo_dir / "tests" / "test_smoke.py").write_text(
        "from src.auth import verify_request_header\n\n"
        "def test_smoke_header() -> None:\n"
        '    assert verify_request_header("ok") is True\n',
        encoding="utf-8",
    )


def _init_git_repo(repo_dir: Path, remote_url: str, commit_msg: str) -> str:
    _run_git(repo_dir, "init", "-b", "main")
    _run_git(repo_dir, "remote", "add", "origin", remote_url)
    _run_git(repo_dir, "add", ".")
    _run_git(repo_dir, "commit", "-m", commit_msg)
    return _run_git(repo_dir, "rev-list", "--max-parents=0", "HEAD")


def build_pilot_sandbox(sandbox_root: Path, spec: dict[str, Any], clean: bool = True) -> dict[str, RepoIdentity]:
    """Generate two independent Git repositories sharing basename 'service-core'."""
    if clean and sandbox_root.exists():
        shutil.rmtree(sandbox_root, onerror=_on_rm_error)
    sandbox_root.mkdir(parents=True, exist_ok=True)

    identities: dict[str, RepoIdentity] = {}
    roles = {
        "repo_a": "billing service domain (synthetic)",
        "repo_b": "ledger settlement domain (synthetic)",
    }

    for key in ("repo_a", "repo_b"):
        meta = spec["repositories"][key]
        repo_dir = sandbox_root / meta["relative_path"]
        repo_dir.mkdir(parents=True, exist_ok=True)
        _write_repo_files(repo_dir, meta["org"], roles[key])
        root_commit = _init_git_repo(
            repo_dir,
            remote_url=meta["remote_url"],
            commit_msg=f"chore: initial synthetic commit for {meta['org']}/{meta['basename']}",
        )
        identities[key] = RepoIdentity(
            repo_label=key,
            realpath=os.path.realpath(str(repo_dir)),
            git_root_commit=root_commit,
            remote_url=meta["remote_url"],
        )

    return identities


def scan_repo_text(repo_dir: Path) -> str:
    """Concatenate all non-.git text files inside a repository for contamination checks."""
    chunks: list[str] = []
    for path in sorted(repo_dir.rglob("*")):
        if ".git" in path.parts or not path.is_file():
            continue
        chunks.append(path.read_text(encoding="utf-8", errors="ignore"))
    return "\n".join(chunks)


def validate_zero_contamination(
    sandbox_root: Path,
    spec: dict[str, Any],
) -> tuple[bool, list[str]]:
    """Verify no Repo A canary marker exists in Repo B files and vice versa."""
    canaries_a, canaries_b = parse_canaries(spec)
    repo_a_dir = sandbox_root / spec["repositories"]["repo_a"]["relative_path"]
    repo_b_dir = sandbox_root / spec["repositories"]["repo_b"]["relative_path"]

    text_a = scan_repo_text(repo_a_dir)
    text_b = scan_repo_text(repo_b_dir)

    errors: list[str] = []
    for ca in canaries_a:
        if ca.marker in text_b:
            errors.append(f"Pre-contamination: Repo A marker '{ca.marker}' found in Repo B files.")
    for cb in canaries_b:
        if cb.marker in text_a:
            errors.append(f"Pre-contamination: Repo B marker '{cb.marker}' found in Repo A files.")

    return (len(errors) == 0), errors
