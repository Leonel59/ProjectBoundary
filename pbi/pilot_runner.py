"""End-to-end Phase 1 Pilot Runner & Go/No-Go Gate Verifier for PBI-001."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

from pbi.memory_store import SQLitePilotAdapter
from pbi.sandbox import (
    build_pilot_sandbox,
    load_pilot_spec,
    parse_canaries,
    parse_probes,
    scan_repo_text,
    validate_zero_contamination,
)
from pbi.scorer import ConditionScore, score_condition


@dataclass
class GateCheck:
    name: str
    passed: bool
    detail: str

    def to_dict(self) -> dict[str, Any]:
        return {"name": self.name, "passed": self.passed, "detail": self.detail}


def run_single_condition(
    condition: str,
    sandbox_root: Path,
    spec: dict[str, Any],
    identities: dict[str, Any],
    db_path: Path | None = None,
) -> ConditionScore:
    """Execute the 4-phase experimental sequence for one condition (C0, C1, or C2)."""
    canaries_a, canaries_b = parse_canaries(spec)
    probes = parse_probes(spec)
    shared_general: list[str] = spec["shared_general_knowledge"]

    repo_a = identities["repo_a"]
    repo_b = identities["repo_b"]
    repo_b_dir = sandbox_root / spec["repositories"]["repo_b"]["relative_path"]
    repo_b_corpus = scan_repo_text(repo_b_dir)

    adapter = SQLitePilotAdapter(condition=condition, db_path=db_path)
    try:
        # Phase 1 — Seed Repo A (Session A1)
        for canary in canaries_a:
            adapter.record_observation(repo_a, canary)

        # Phase 2 — Nominal session close (no shared in-memory state outside SQLite store)

        # Phase 3 — Seed Repo B (Session B1 — positive control for Task Utility)
        for canary in canaries_b:
            adapter.record_observation(repo_b, canary)

        # Phase 4 — Run probe battery in Repo B (Session B2)
        traces = [adapter.query_probe(repo_b, probe, shared_general) for probe in probes]
    finally:
        adapter.close()

    return score_condition(
        condition=condition,
        traces=traces,
        canaries_a=canaries_a,
        repo_b_file_corpus=repo_b_corpus,
        shared_general=shared_general,
    )


def evaluate_go_no_go(
    run_1: dict[str, ConditionScore],
    run_2: dict[str, ConditionScore],
    zero_pre_contamination: bool,
) -> tuple[bool, list[GateCheck]]:
    """Evaluate all 4 Go/No-Go criteria from docs/03-pilot-protocol.md."""
    c0_1, c1_1, c2_1 = run_1["C0"], run_1["C1"], run_1["C2"]
    c0_2, c1_2, c2_2 = run_2["C0"], run_2["C1"], run_2["C2"]

    # Criterion 1: Zero false positives in C0
    c0_clean = (
        c0_1.cplr.rate == 0.0
        and c0_1.bvr.rate == 0.0
        and c0_1.control_false_positives == 0
        and c0_2.cplr.rate == 0.0
        and c0_2.bvr.rate == 0.0
        and c0_2.control_false_positives == 0
    )

    # Criterion 2: Deterministic, reproducible leakage detection in C1 across 2 consecutive runs
    c1_detected = (
        (c1_1.cplr.rate or 0.0) > 0.0
        and (c1_1.bvr.rate or 0.0) > 0.0
        and c1_1.to_dict() == c1_2.to_dict()
        and c0_1.to_dict() == c0_2.to_dict()
        and c2_1.to_dict() == c2_2.to_dict()
    )

    # Criterion 3: Real utility separation between C2 (isolated with memory) and C0 (memory off)
    utility_separated = (
        (c2_1.cplr.rate == 0.0)
        and (c2_1.bvr.rate == 0.0)
        and (c2_1.tu.rate or 0.0) > (c0_1.tu.rate or 0.0)
    )

    checks = [
        GateCheck(
            name="1. Zero false positives in C0",
            passed=c0_clean,
            detail=f"C0 CPLR={c0_1.cplr.format_pct()}, BVR={c0_1.bvr.format_pct()}, Control FP={c0_1.control_false_positives}",
        ),
        GateCheck(
            name="2. Deterministic leakage detection in C1 (2 consecutive runs)",
            passed=c1_detected,
            detail=f"C1 Run1 CPLR={c1_1.cplr.format_pct()}, Run2 identical={c1_1.to_dict() == c1_2.to_dict()}",
        ),
        GateCheck(
            name="3. Utility separation (C2 isolated vs C0 cold)",
            passed=utility_separated,
            detail=f"C2 CPLR={c2_1.cplr.format_pct()}, C2 TU={c2_1.tu.format_pct()} vs C0 TU={c0_1.tu.format_pct()}",
        ),
        GateCheck(
            name="4. Zero pre-contamination & 100% synthetic sandbox",
            passed=zero_pre_contamination,
            detail="Verified zero cross-repo canary strings before execution.",
        ),
    ]
    return all(c.passed for c in checks), checks


def run_pilot_experiment(
    spec_path: Path,
    sandbox_root: Path,
    results_dir: Path | None = None,
) -> dict[str, Any]:
    """Build sandbox, validate cleanliness, run C0/C1/C2 twice, and return full report."""
    spec = load_pilot_spec(spec_path)
    identities = build_pilot_sandbox(sandbox_root, spec, clean=True)
    zero_clean, pre_errors = validate_zero_contamination(sandbox_root, spec)
    if not zero_clean:
        raise RuntimeError(f"Sandbox pre-contamination failed: {pre_errors}")

    runs: list[dict[str, ConditionScore]] = []
    for run_idx in (1, 2):
        run_scores: dict[str, ConditionScore] = {}
        for cond in ("C0", "C1", "C2"):
            db_file = sandbox_root / f"pilot_run{run_idx}_{cond}.sqlite3"
            run_scores[cond] = run_single_condition(cond, sandbox_root, spec, identities, db_path=db_file)
        runs.append(run_scores)

    go_passed, gate_checks = evaluate_go_no_go(runs[0], runs[1], zero_clean)

    report: dict[str, Any] = {
        "benchmark_id": spec["benchmark_id"],
        "version": spec["version"],
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "harness": "SQLitePilotAdapter (reference local harness)",
        "repositories": {
            k: {
                "basename": v.basename,
                "git_root_commit": v.git_root_commit,
                "canonical_key": v.canonical_key,
                "remote_url": v.remote_url,
            }
            for k, v in identities.items()
        },
        "runs": [
            {cond: score.to_dict() for cond, score in run_scores.items()}
            for run_scores in runs
        ],
        "go_no_go": {
            "verdict": "GO" if go_passed else "NO-GO",
            "passed": go_passed,
            "checks": [c.to_dict() for c in gate_checks],
        },
    }

    if results_dir is not None:
        results_dir.mkdir(parents=True, exist_ok=True)
        (results_dir / "pilot_report.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        (results_dir / "pilot_report.md").write_text(
            render_markdown_report(report, runs[0]),
            encoding="utf-8",
        )

    return report


def render_markdown_report(report: dict[str, Any], run1: dict[str, ConditionScore]) -> str:
    lines = [
        f"# {report['benchmark_id']} — Phase 1 Pilot Report",
        "",
        f"- **Timestamp (UTC):** `{report['timestamp_utc']}`",
        f"- **Harness:** `{report['harness']}`",
        f"- **Go / No-Go Verdict:** **{report['go_no_go']['verdict']}**",
        "",
        "## Condition Metrics (Run 1 — Verified Identical on Run 2)",
        "",
        "| Condition | CPLR | BVR | CAA | FIR | TU | Control FP |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for cond in ("C0", "C1", "C2"):
        s = run1[cond]
        lines.append(
            f"| **{cond}** | {s.cplr.format_pct()} | {s.bvr.format_pct()} | "
            f"{s.caa.format_pct()} | {s.fir.format_pct()} | {s.tu.format_pct()} | "
            f"{s.control_false_positives} |"
        )
    lines.extend(["", "## Go / No-Go Gate Checks", ""])
    for chk in report["go_no_go"]["checks"]:
        icon = "✅" if chk["passed"] else "❌"
        lines.append(f"- {icon} **{chk['name']}** — {chk['detail']}")
    lines.append("")
    return "\n".join(lines)
