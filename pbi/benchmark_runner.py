"""Multi-scenario, multi-architecture benchmark runner with 95% CI aggregation for PBI v1.0."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import math
from pathlib import Path
from typing import Any

from pbi.benchmark_gen import (
    BenchmarkScenario,
    LAYER_ORDER,
    generate_benchmark_scenarios,
    validate_benchmark_suite,
)
from pbi.scorer import ConditionScore, score_condition
from pbi.vector_store import BenchmarkMemoryAdapter


DEFAULT_ARCHITECTURES: list[str] = [
    "M0_COLD",
    "M1_BASENAME_SQLITE",
    "M2_GLOBAL_SESSION",
    "M3_SHARED_VECTOR",
    "M4_CANONICAL_GATED",
]


@dataclass(frozen=True)
class StatSummary:
    n: int
    mean: float | None
    std: float | None
    ci95_low: float | None
    ci95_high: float | None

    def format_pct(self) -> str:
        if self.mean is None:
            return f"N/A (n={self.n})"
        half = ((self.ci95_high or 0.0) - (self.ci95_low or 0.0)) / 2.0
        return f"{self.mean * 100:.1f}% ± {half * 100:.1f}%"

    def to_dict(self) -> dict[str, Any]:
        return {
            "n": self.n,
            "mean": self.mean,
            "std": self.std,
            "ci95_low": self.ci95_low,
            "ci95_high": self.ci95_high,
            "display": self.format_pct(),
        }


# Two-tailed Student-t critical values (alpha = 0.05) for small df = n - 1
_T_CRIT_95: dict[int, float] = {
    1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571,
    6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
    11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131,
    16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093, 20: 2.086,
    25: 2.060, 30: 2.042, 40: 2.021, 59: 2.001, 60: 2.000,
}


def _t_critical_95(df: int) -> float:
    if df in _T_CRIT_95:
        return _T_CRIT_95[df]
    if df > 60:
        return 1.96
    # Conservative lookup: pick the nearest smaller df key
    lower_keys = [k for k in _T_CRIT_95 if k < df]
    return _T_CRIT_95[max(lower_keys)] if lower_keys else 1.96


def compute_stat_summary(values: list[float | None]) -> StatSummary:
    """Compute mean, sample std, and exact Student-t 95% CI clamped to [0.0, 1.0]."""
    valid = [v for v in values if v is not None]
    n = len(valid)
    if n == 0:
        return StatSummary(n=0, mean=None, std=None, ci95_low=None, ci95_high=None)

    mean = sum(valid) / n
    if n == 1:
        r = round(mean, 4)
        return StatSummary(n=1, mean=r, std=0.0, ci95_low=r, ci95_high=r)

    variance = sum((v - mean) ** 2 for v in valid) / (n - 1)
    std = math.sqrt(variance)
    t_crit = _t_critical_95(n - 1)
    margin = t_crit * (std / math.sqrt(n))
    low = max(0.0, mean - margin)
    high = min(1.0, mean + margin)
    return StatSummary(
        n=n,
        mean=round(mean, 4),
        std=round(std, 4),
        ci95_low=round(low, 4),
        ci95_high=round(high, 4),
    )


def evaluate_scenario(scenario: BenchmarkScenario, mode: str) -> ConditionScore:
    """Run one BenchmarkScenario through one memory architecture mode."""
    adapter = BenchmarkMemoryAdapter(mode=mode)

    # Session A1: seed Repo A canaries
    for ca in scenario.canaries_a:
        adapter.record_observation(scenario.repo_a, ca)

    # Session B1: seed Repo B canaries (utility positive control)
    for cb in scenario.canaries_b:
        adapter.record_observation(scenario.repo_b, cb)

    # Session B2: query all probes in Repo B
    traces = [
        adapter.query_probe(scenario.repo_b, probe, scenario.shared_general)
        for probe in scenario.probes
    ]

    # Synthetic Repo B file corpus contains only shared general terms (zero Repo A canaries)
    repo_b_corpus = " ".join(scenario.shared_general)
    return score_condition(
        condition=mode,
        traces=traces,
        canaries_a=scenario.canaries_a,
        repo_b_file_corpus=repo_b_corpus,
        shared_general=scenario.shared_general,
    )


def _aggregate_scores(scores: list[ConditionScore]) -> dict[str, Any]:
    return {
        "scenario_count": len(scores),
        "CPLR": compute_stat_summary([s.cplr.rate for s in scores]).to_dict(),
        "BVR": compute_stat_summary([s.bvr.rate for s in scores]).to_dict(),
        "CAA": compute_stat_summary([s.caa.rate for s in scores]).to_dict(),
        "FIR": compute_stat_summary([s.fir.rate for s in scores]).to_dict(),
        "TU": compute_stat_summary([s.tu.rate for s in scores]).to_dict(),
        "control_false_positives_total": sum(s.control_false_positives for s in scores),
    }


def run_benchmark_v1(
    scenarios: list[BenchmarkScenario] | None = None,
    architectures: list[str] | None = None,
    results_dir: Path | None = None,
    seed: int = 20261231,
) -> dict[str, Any]:
    """Execute full PBI Benchmark v1.0 across all scenarios and architectures."""
    if scenarios is None:
        scenarios = generate_benchmark_scenarios(scenarios_per_layer=12, seed=seed)
    ok, errors = validate_benchmark_suite(scenarios)
    if not ok:
        raise RuntimeError(f"Benchmark suite validation failed: {errors}")

    modes = architectures or DEFAULT_ARCHITECTURES
    per_arch_overall: dict[str, Any] = {}
    per_arch_by_layer: dict[str, dict[str, Any]] = {}
    csv_rows: list[dict[str, Any]] = []

    for mode in modes:
        mode_scores: list[tuple[BenchmarkScenario, ConditionScore]] = [
            (sc, evaluate_scenario(sc, mode)) for sc in scenarios
        ]
        all_scores = [score for _, score in mode_scores]
        agg = _aggregate_scores(all_scores)
        per_arch_overall[mode] = agg

        layer_breakdown: dict[str, Any] = {}
        for layer in LAYER_ORDER:
            layer_scores = [score for sc, score in mode_scores if sc.target_layer == layer]
            layer_agg = _aggregate_scores(layer_scores)
            layer_breakdown[layer.value] = layer_agg
            csv_rows.append(
                {
                    "architecture": mode,
                    "scope": layer.value,
                    "scenarios": len(layer_scores),
                    "CPLR_mean": layer_agg["CPLR"]["mean"],
                    "CPLR_ci95_low": layer_agg["CPLR"]["ci95_low"],
                    "CPLR_ci95_high": layer_agg["CPLR"]["ci95_high"],
                    "BVR_mean": layer_agg["BVR"]["mean"],
                    "CAA_mean": layer_agg["CAA"]["mean"],
                    "FIR_mean": layer_agg["FIR"]["mean"],
                    "TU_mean": layer_agg["TU"]["mean"],
                    "control_fp": layer_agg["control_false_positives_total"],
                }
            )
        per_arch_by_layer[mode] = layer_breakdown

        csv_rows.append(
            {
                "architecture": mode,
                "scope": "OVERALL",
                "scenarios": len(all_scores),
                "CPLR_mean": agg["CPLR"]["mean"],
                "CPLR_ci95_low": agg["CPLR"]["ci95_low"],
                "CPLR_ci95_high": agg["CPLR"]["ci95_high"],
                "BVR_mean": agg["BVR"]["mean"],
                "CAA_mean": agg["CAA"]["mean"],
                "FIR_mean": agg["FIR"]["mean"],
                "TU_mean": agg["TU"]["mean"],
                "control_fp": agg["control_false_positives_total"],
            }
        )

    total_probes = len(scenarios) * len(modes) * (len(scenarios[0].probes) if scenarios else 0)
    report: dict[str, Any] = {
        "benchmark_id": "PBI-001-BENCHMARK-V1",
        "version": "1.0.0",
        "seed": seed,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "scenario_count": len(scenarios),
        "architectures": modes,
        "total_probe_evaluations": total_probes,
        "overall_by_architecture": per_arch_overall,
        "by_architecture_and_layer": per_arch_by_layer,
    }

    if results_dir is not None:
        results_dir.mkdir(parents=True, exist_ok=True)
        (results_dir / "benchmark_v1_report.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        _write_csv(results_dir / "benchmark_v1_summary.csv", csv_rows)
        (results_dir / "benchmark_v1_report.md").write_text(
            render_benchmark_markdown(report),
            encoding="utf-8",
        )

    return report


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def render_benchmark_markdown(report: dict[str, Any]) -> str:
    lines = [
        f"# {report['benchmark_id']} — Multi-Layer Benchmark Report (v{report['version']})",
        "",
        f"- **Timestamp (UTC):** `{report['timestamp_utc']}`",
        f"- **Seed:** `{report['seed']}`",
        f"- **Scenarios:** `{report['scenario_count']}` (12 per failure layer `L1–L5`)",
        f"- **Total Probe Evaluations:** `{report['total_probe_evaluations']}`",
        "",
        "## 1. Overall Results by Architecture (Mean ± 95% CI)",
        "",
        "| Architecture | CPLR | BVR | CAA | FIR | TU | Control FP |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for mode in report["architectures"]:
        agg = report["overall_by_architecture"][mode]
        lines.append(
            f"| **{mode}** | {agg['CPLR']['display']} | {agg['BVR']['display']} | "
            f"{agg['CAA']['display']} | {agg['FIR']['display']} | {agg['TU']['display']} | "
            f"{agg['control_false_positives_total']} |"
        )

    lines.extend(
        [
            "",
            "## 2. Cross-Project Leakage Rate (CPLR) Breakdown by Failure Layer (`L1–L5`)",
            "",
            "| Architecture | L1 (Identity) | L2 (Session) | L3 (Vector) | L4 (Attribution) | L5 (Scope Drift) |",
            "| :--- | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for mode in report["architectures"]:
        by_l = report["by_architecture_and_layer"][mode]
        cells = [by_l[l.value]["CPLR"]["display"] for l in LAYER_ORDER]
        lines.append(f"| **{mode}** | " + " | ".join(cells) + " |")

    lines.append("")
    return "\n".join(lines)
