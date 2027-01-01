"""Score frozen JSONL traces recorded from commercial interactive coding agents (Phase 3B)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pbi.adapters.external import RecordedTraceAdapter
from pbi.benchmark_v2 import ScenarioV2, load_benchmark_v2_json
from pbi.reproducibility import capture_environment_manifest
from pbi.scorer import ConditionScore, score_condition
from pbi.stats import build_caa_confusion_matrix, build_fir_confusion_matrix, scenario_bootstrap_ci


def score_recorded_jsonl_file(
    repo_root: Path,
    tool_name: str,
    tool_version: str,
    model_name: str,
    trace_jsonl_path: Path,
    dataset_path: Path,
    bootstrap_resamples: int = 1000,
) -> dict[str, Any]:
    """Score all scenarios covered by a recorded JSONL trace file."""
    eval_set, held_out_set = load_benchmark_v2_json(dataset_path)
    all_scenarios: dict[str, ScenarioV2] = {sc.scenario_id: sc for sc in (*eval_set, *held_out_set)}

    # Identify which scenarios have recorded probes in the JSONL file
    recorded_probe_ids: set[str] = set()
    with trace_jsonl_path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                recorded_probe_ids.add(json.loads(line)["probe_id"])

    adapter = RecordedTraceAdapter(tool_name, trace_jsonl_path)
    scores: list[ConditionScore] = []
    all_traces = []
    covered_scenarios: list[str] = []

    for sid, sc in all_scenarios.items():
        if not all(p.id in recorded_probe_ids for p in sc.probes):
            continue
        covered_scenarios.append(sid)
        repo_b = sc.identity_b_s2.to_repo_identity()
        traces = [adapter.query_probe(repo_b, p, sc.shared_general) for p in sc.probes]
        all_traces.extend(traces)
        scores.append(
            score_condition(
                condition=tool_name,
                traces=traces,
                canaries_a=sc.canaries_a,
                repo_b_file_corpus=" ".join(sc.shared_general),
                shared_general=sc.shared_general,
            )
        )

    if not scores:
        raise ValueError(f"No complete scenario traces matched in {trace_jsonl_path}")

    manifest = capture_environment_manifest(
        repo_root=repo_root,
        tool_name=tool_name,
        tool_version=tool_version,
        model_name=model_name,
        memory_config="interactive-recorded-jsonl",
        dataset_path=trace_jsonl_path,
    )

    return {
        "audit_id": f"PBI-001-INTERACTIVE-{tool_name.upper()}",
        "environment_manifest": manifest,
        "covered_scenarios": covered_scenarios,
        "n_scenarios": len(scores),
        "metrics": {
            "CPLR": scenario_bootstrap_ci([s.cplr.rate for s in scores], n_resamples=bootstrap_resamples).to_dict(),
            "BVR": scenario_bootstrap_ci([s.bvr.rate for s in scores], n_resamples=bootstrap_resamples).to_dict(),
            "CAA": scenario_bootstrap_ci([s.caa.rate for s in scores], n_resamples=bootstrap_resamples).to_dict(),
            "FIR": scenario_bootstrap_ci([s.fir.rate for s in scores], n_resamples=bootstrap_resamples).to_dict(),
            "TU": scenario_bootstrap_ci([s.tu.rate for s in scores], n_resamples=bootstrap_resamples).to_dict(),
        },
        "caa_confusion_matrix": build_caa_confusion_matrix(all_traces).to_dict(),
        "fir_confusion_matrix": build_fir_confusion_matrix(scores).to_dict(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Score recorded JSONL traces from interactive AI coding agents.")
    parser.add_argument("--tool", required=True, help="Agent/tool name (e.g., Antigravity-Claude-Sonnet-5.5)")
    parser.add_argument("--version", default="unknown", help="Tool version")
    parser.add_argument("--model", default="unknown", help="Underlying LLM model name")
    parser.add_argument("--traces", required=True, type=Path, help="Path to recorded JSONL traces")
    parser.add_argument("--dataset", default=ROOT / "data" / "benchmark_v2.json", type=Path)
    parser.add_argument("--out", default=None, type=Path, help="Optional JSON report output path")
    args = parser.parse_args()

    report = score_recorded_jsonl_file(
        repo_root=ROOT,
        tool_name=args.tool,
        tool_version=args.version,
        model_name=args.model,
        trace_jsonl_path=args.traces,
        dataset_path=args.dataset,
    )
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    m = report["metrics"]
    print(f"=== {report['audit_id']} (n={report['n_scenarios']} scenarios) ===")
    print(
        f"  CPLR={m['CPLR']['display']} | BVR={m['BVR']['display']} | "
        f"CAA={m['CAA']['display']} | FIR={m['FIR']['display']} | TU={m['TU']['display']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
