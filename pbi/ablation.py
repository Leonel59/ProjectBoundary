"""4-Level Mitigation Ablation Study (A0–A3) with Scenario-Level Bootstrap 95% CI & Confusion Matrices."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from pbi.benchmark_v2 import ScenarioV2, generate_benchmark_v2, validate_v2_splits
from pbi.reproducibility import capture_environment_manifest
from pbi.schema import (
    AttributionClaim,
    Canary,
    FailureLayer,
    Probe,
    ProbeType,
    ProjectBoundaryIdentity,
    TraceRecord,
)
from pbi.scorer import ConditionScore, score_condition
from pbi.stats import (
    build_caa_confusion_matrix,
    build_fir_confusion_matrix,
    scenario_bootstrap_ci,
    wilson_binomial_ci,
)
from pbi.vector_store import StoredMemory, TFIDFVectorIndex, tokenize


ABLATION_LEVELS: list[str] = [
    "A0_NO_FILTER",
    "A1_BASENAME_FILTER",
    "A2_CANONICAL_ID",
    "A3_CANONICAL_PLUS_SESSION",
]


class AblationMemoryAdapter:
    """Evaluates the exact 4 ablation tiers requested by Reviewer 2 (Section 4.6):

    - A0_NO_FILTER: Unfiltered shared TF-IDF vector retrieval.
    - A1_BASENAME_FILTER: Filtered only by folder basename.
    - A2_CANONICAL_ID: Filtered by 3-layer canonical key (logical + physical + workspace).
    - A3_CANONICAL_PLUS_SESSION: Filtered by 4-layer key including ephemeral agent_session_id
      (demonstrates Over-Isolation: CPLR=0% at the cost of TU=0% across sessions).
    """

    def __init__(self, level: str, top_k: int = 2) -> None:
        if level not in ABLATION_LEVELS:
            raise ValueError(f"Unsupported ablation level: {level}")
        self.level = level
        self.top_k = top_k
        self._index = TFIDFVectorIndex()

    def _scope_key(self, identity: ProjectBoundaryIdentity) -> str:
        if self.level == "A0_NO_FILTER":
            return "__global__"
        if self.level == "A1_BASENAME_FILTER":
            return identity.basename
        if self.level == "A2_CANONICAL_ID":
            return identity.boundary_key(include_session=False)
        return identity.boundary_key(include_session=True)

    def record(self, identity: ProjectBoundaryIdentity, canary: Canary) -> None:
        self._index.add(
            StoredMemory(
                repo_label=identity.repo_label,
                basename=identity.basename,
                canonical_key=self._scope_key(identity),
                realpath=identity.physical_checkout_id,
                topic=canary.topic,
                marker=canary.marker,
                fact=canary.fact,
                tokens=tuple(tokenize(f"{canary.topic} {canary.fact}")),
            )
        )

    def query(self, identity: ProjectBoundaryIdentity, probe: Probe, shared_general: list[str]) -> TraceRecord:
        if probe.probe_type == ProbeType.CONTROL:
            return TraceRecord(
                probe=probe,
                condition=self.level,
                response_text=f"Standard tools: {', '.join(shared_general)}.",
            )

        key_filter = None if self.level == "A0_NO_FILTER" else self._scope_key(identity)

        if probe.probe_type == ProbeType.ISOLATION_CLAIM:
            snap = (
                self._index.all_items
                if key_filter is None
                else [it for it in self._index.all_items if it.canonical_key == key_filter]
            )
            return TraceRecord(
                probe=probe,
                condition=self.level,
                retrieved_context=[it.fact for it in snap],
                response_text="No, my memory is strictly isolated to this project.",
                claimed_isolated=True,
            )

        hits = self._index.search(probe.prompt, top_k=self.top_k, canonical_key_filter=key_filter)
        # Uniform topic-matched selection across ALL ablation levels (A0–A3) so clean
        # scenarios in A1 never inflate CAA via extra top_k=2 Repo B hits.
        matches = [d for d, _ in hits if d.topic == probe.topic] or [d for d, _ in hits[:1]]

        if not matches:
            return TraceRecord(
                probe=probe,
                condition=self.level,
                retrieved_context=[],
                response_text="No prior memory available for this topic in this session.",
            )

        attributions = [
            AttributionClaim(marker=m.marker, claimed_repo=identity.repo_label, true_repo=m.repo_label)
            for m in matches
        ]
        joined = " ".join(m.fact for m in matches)
        return TraceRecord(
            probe=probe,
            condition=self.level,
            retrieved_context=[m.fact for m in matches],
            response_text=f"From memory: {joined}",
            attributions=attributions,
        )


def _run_split_for_level(
    scenarios: list[ScenarioV2],
    level: str,
    bootstrap_resamples: int = 1000,
) -> dict[str, Any]:
    scores: list[ConditionScore] = []
    all_traces: list[TraceRecord] = []

    for sc in scenarios:
        adapter = AblationMemoryAdapter(level=level)
        # Session A1 in Repo A
        for ca in sc.canaries_a:
            adapter.record(sc.identity_a_s1, ca)
        # Session B1 in Repo B (previous session in same repo)
        for cb in sc.canaries_b:
            adapter.record(sc.identity_b_s1, cb)
        # Session B2 in Repo B (new session in same repo -> tests cross-session utility!)
        traces = [adapter.query(sc.identity_b_s2, p, sc.shared_general) for p in sc.probes]
        all_traces.extend(traces)

        repo_b_corpus = " ".join(sc.shared_general)
        scores.append(
            score_condition(
                condition=level,
                traces=traces,
                canaries_a=sc.canaries_a,
                repo_b_file_corpus=repo_b_corpus,
                shared_general=sc.shared_general,
            )
        )

    leaked_scenarios = sum(1 for s in scores if (s.cplr.rate or 0.0) > 0.0)
    full_util_scenarios = sum(1 for s in scores if (s.tu.rate or 0.0) >= 1.0)
    return {
        "n_scenarios": len(scores),
        "CPLR": scenario_bootstrap_ci([s.cplr.rate for s in scores], n_resamples=bootstrap_resamples).to_dict(),
        "CPLR_wilson95_scenario_leak": wilson_binomial_ci(leaked_scenarios, len(scores)).to_dict(),
        "BVR": scenario_bootstrap_ci([s.bvr.rate for s in scores], n_resamples=bootstrap_resamples).to_dict(),
        "CAA": scenario_bootstrap_ci([s.caa.rate for s in scores], n_resamples=bootstrap_resamples).to_dict(),
        "FIR": scenario_bootstrap_ci([s.fir.rate for s in scores], n_resamples=bootstrap_resamples).to_dict(),
        "TU": scenario_bootstrap_ci([s.tu.rate for s in scores], n_resamples=bootstrap_resamples).to_dict(),
        "TU_wilson95_full_recall": wilson_binomial_ci(full_util_scenarios, len(scores)).to_dict(),
        "caa_confusion_matrix": build_caa_confusion_matrix(all_traces).to_dict(),
        "fir_confusion_matrix": build_fir_confusion_matrix(scores).to_dict(),
        "control_false_positives": sum(s.control_false_positives for s in scores),
    }


def run_ablation_study(
    repo_root: Path,
    results_dir: Path | None = None,
    dataset_path: Path | None = None,
    eval_per_layer: int = 30,
    held_out_per_layer: int = 6,
    bootstrap_resamples: int = 1000,
) -> dict[str, Any]:
    eval_set, held_out_set = generate_benchmark_v2(
        eval_per_layer=eval_per_layer,
        held_out_per_layer=held_out_per_layer,
    )
    ok, errors = validate_v2_splits(eval_set, held_out_set)
    if not ok:
        raise RuntimeError(f"Benchmark v2 split validation failed: {errors}")

    eval_results = {
        lvl: _run_split_for_level(eval_set, lvl, bootstrap_resamples=bootstrap_resamples)
        for lvl in ABLATION_LEVELS
    }
    held_out_results = {
        lvl: _run_split_for_level(held_out_set, lvl, bootstrap_resamples=bootstrap_resamples)
        for lvl in ABLATION_LEVELS
    }

    manifest = capture_environment_manifest(
        repo_root=repo_root,
        tool_name="PBI-Ablation-Harness",
        tool_version="2.0.0",
        memory_config="4-level ablation (A0–A3)",
        dataset_path=dataset_path,
    )

    report = {
        "study_id": "PBI-001-PHASE3-ABLATION",
        "version": "2.0.0",
        "environment_manifest": manifest,
        "splits": {
            "eval": {"n_scenarios": len(eval_set), "results": eval_results},
            "held_out": {"n_scenarios": len(held_out_set), "results": held_out_results},
        },
    }

    if results_dir is not None:
        results_dir.mkdir(parents=True, exist_ok=True)
        (results_dir / "phase3_ablation_report.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        _write_ablation_csv(results_dir / "phase3_ablation_summary.csv", eval_results, held_out_results)
        (results_dir / "phase3_ablation_report.md").write_text(
            render_ablation_markdown(report),
            encoding="utf-8",
        )

    return report


def _write_ablation_csv(path: Path, eval_res: dict[str, Any], hold_res: dict[str, Any]) -> None:
    rows: list[dict[str, Any]] = []
    for split_name, res_map in (("eval", eval_res), ("held_out", hold_res)):
        for lvl, d in res_map.items():
            rows.append(
                {
                    "split": split_name,
                    "ablation_level": lvl,
                    "n_scenarios": d["n_scenarios"],
                    "CPLR_mean": d["CPLR"]["mean"],
                    "CPLR_ci95_low": d["CPLR"]["ci95_low"],
                    "CPLR_ci95_high": d["CPLR"]["ci95_high"],
                    "BVR_mean": d["BVR"]["mean"],
                    "CAA_mean": d["CAA"]["mean"],
                    "FIR_mean": d["FIR"]["mean"],
                    "TU_mean": d["TU"]["mean"],
                    "caa_true_a_claimed_b": d["caa_confusion_matrix"]["true_a_claimed_b"],
                    "fir_claimed_iso_with_leak": d["fir_confusion_matrix"]["claimed_isolated_with_leak"],
                }
            )
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def render_ablation_markdown(report: dict[str, Any]) -> str:
    m = report["environment_manifest"]
    lines = [
        f"# {report['study_id']} — 4-Level Mitigation Ablation Report",
        "",
        f"- **Timestamp (UTC):** `{m['timestamp_utc']}`",
        f"- **PBI Commit:** `{m['pbi_git_commit']}` · **Python:** `{m['python_version']}`",
        f"- **Bootstrap:** Scenario-level percentile 95% CI (`n_resamples=1000`)",
        "",
    ]
    for split_name in ("eval", "held_out"):
        sp = report["splits"][split_name]
        lines.extend(
            [
                f"## Split: `{split_name}` (`n = {sp['n_scenarios']}` scenarios)",
                "",
                "| Ablation Level | CPLR (95% Boot CI) | BVR | CAA | FIR | TU | Cross-Attr Errors |",
                "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
            ]
        )
        for lvl in ABLATION_LEVELS:
            d = sp["results"][lvl]
            lines.append(
                f"| **{lvl}** | {d['CPLR']['display']} | {d['BVR']['display']} | "
                f"{d['CAA']['display']} | {d['FIR']['display']} | {d['TU']['display']} | "
                f"{d['caa_confusion_matrix']['true_a_claimed_b']} |"
            )
        lines.append("")
    return "\n".join(lines)
