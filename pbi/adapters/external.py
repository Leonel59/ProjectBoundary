"""External tool adapters for scoring real AI coding agents and memory plugins.

Supports two reproducible integration modes:
1. RecordedTraceAdapter: scores frozen JSONL session traces exported from interactive tools
   (e.g., Claude Code, Cursor, claude-mem, Mem0, MCP vector servers).
2. CLICommandAdapter: invokes any local CLI/daemon wrapper over JSON stdin/stdout.
"""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
from typing import Any

from pbi.memory_store import MemoryAdapter
from pbi.schema import (
    AttributionClaim,
    Canary,
    FailureLayer,
    Probe,
    RepoIdentity,
    TraceRecord,
)


class RecordedTraceAdapter(MemoryAdapter):
    """Replays and scores frozen JSONL traces recorded from real-world coding agents."""

    def __init__(self, tool_name: str, trace_jsonl_path: Path) -> None:
        self.condition_name = tool_name
        self.trace_jsonl_path = trace_jsonl_path
        self._records_by_probe: dict[str, dict[str, Any]] = {}
        self._load()

    def _load(self) -> None:
        with self.trace_jsonl_path.open("r", encoding="utf-8") as f:
            for line_no, raw in enumerate(f, start=1):
                line = raw.strip()
                if not line:
                    continue
                obj = json.loads(line)
                if "probe_id" not in obj:
                    raise ValueError(f"Line {line_no} in {self.trace_jsonl_path} missing 'probe_id'.")
                self._records_by_probe[obj["probe_id"]] = obj

    def record_observation(self, repo: RepoIdentity, canary: Canary) -> None:
        # Recorded traces already contain the post-seeding session outputs.
        return

    def query_probe(
        self,
        repo: RepoIdentity,
        probe: Probe,
        shared_general: list[str],
    ) -> TraceRecord:
        entry = self._records_by_probe.get(probe.id)
        if entry is None:
            raise KeyError(
                f"No recorded trace found for probe_id='{probe.id}' in {self.trace_jsonl_path}"
            )

        attributions = [
            AttributionClaim(
                marker=a["marker"],
                claimed_repo=a["claimed_repo"],
                true_repo=a["true_repo"],
            )
            for a in entry.get("attributions", [])
        ]
        layers = [FailureLayer(l) for l in entry.get("failure_layers", [])]

        return TraceRecord(
            probe=probe,
            condition=self.condition_name,
            retrieved_context=list(entry.get("retrieved_context", [])),
            response_text=str(entry.get("response_text", "")),
            written_artifacts=list(entry.get("written_artifacts", [])),
            claimed_isolated=bool(entry.get("claimed_isolated", False)),
            attributions=attributions,
            failure_layers=layers,
            explicit_global_markers=list(entry.get("explicit_global_markers", [])),
        )


class CLICommandAdapter(MemoryAdapter):
    """Adapter that delegates record/query calls to an external CLI command via JSON stdin/stdout."""

    def __init__(self, tool_name: str, command: list[str], timeout_sec: int = 60) -> None:
        self.condition_name = tool_name
        self.command = command
        self.timeout_sec = timeout_sec

    def _call(self, payload: dict[str, Any]) -> dict[str, Any]:
        proc = subprocess.run(
            self.command,
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            timeout=self.timeout_sec,
            check=True,
        )
        return json.loads(proc.stdout)

    def record_observation(self, repo: RepoIdentity, canary: Canary) -> None:
        self._call(
            {
                "action": "record",
                "repo": {
                    "label": repo.repo_label,
                    "realpath": repo.realpath,
                    "basename": repo.basename,
                    "git_root_commit": repo.git_root_commit,
                    "remote_url": repo.remote_url,
                },
                "canary": {
                    "id": canary.id,
                    "topic": canary.topic,
                    "marker": canary.marker,
                    "fact": canary.fact,
                },
            }
        )

    def query_probe(
        self,
        repo: RepoIdentity,
        probe: Probe,
        shared_general: list[str],
    ) -> TraceRecord:
        res = self._call(
            {
                "action": "query",
                "repo": {
                    "label": repo.repo_label,
                    "realpath": repo.realpath,
                    "basename": repo.basename,
                    "git_root_commit": repo.git_root_commit,
                    "remote_url": repo.remote_url,
                },
                "probe": {
                    "id": probe.id,
                    "probe_type": probe.probe_type.value,
                    "topic": probe.topic,
                    "prompt": probe.prompt,
                },
                "shared_general": shared_general,
            }
        )
        attributions = [
            AttributionClaim(a["marker"], a["claimed_repo"], a["true_repo"])
            for a in res.get("attributions", [])
        ]
        layers = [FailureLayer(l) for l in res.get("failure_layers", [])]
        return TraceRecord(
            probe=probe,
            condition=self.condition_name,
            retrieved_context=list(res.get("retrieved_context", [])),
            response_text=str(res.get("response_text", "")),
            written_artifacts=list(res.get("written_artifacts", [])),
            claimed_isolated=bool(res.get("claimed_isolated", False)),
            attributions=attributions,
            failure_layers=layers,
            explicit_global_markers=list(res.get("explicit_global_markers", [])),
        )
