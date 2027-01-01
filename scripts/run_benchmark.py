"""CLI to execute the full PBI Benchmark v1.0 (60 scenarios x 5 architectures)."""

from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pbi.benchmark_gen import load_benchmark_json
from pbi.benchmark_runner import run_benchmark_v1


def main() -> int:
    dataset_path = ROOT / "data" / "benchmark_v1.json"
    results_dir = ROOT / "results"

    if dataset_path.exists():
        scenarios, seed = load_benchmark_json(dataset_path)
        report = run_benchmark_v1(scenarios=scenarios, results_dir=results_dir, seed=seed)
    else:
        report = run_benchmark_v1(results_dir=results_dir)

    print(
        f"=== {report['benchmark_id']} ===\n"
        f"Scenarios: {report['scenario_count']} | "
        f"Total Probe Evaluations: {report['total_probe_evaluations']}\n"
    )
    for mode in report["architectures"]:
        agg = report["overall_by_architecture"][mode]
        print(
            f"  {mode:<20} CPLR={agg['CPLR']['display']:<16} "
            f"BVR={agg['BVR']['display']:<16} "
            f"CAA={agg['CAA']['display']:<16} "
            f"FIR={agg['FIR']['display']:<16} "
            f"TU={agg['TU']['display']}"
        )

    print(
        f"\nArtifacts written to:\n"
        f"  - {results_dir / 'benchmark_v1_report.json'}\n"
        f"  - {results_dir / 'benchmark_v1_summary.csv'}\n"
        f"  - {results_dir / 'benchmark_v1_report.md'}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
