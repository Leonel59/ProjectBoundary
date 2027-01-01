"""CLI to run the 15-scenario end-to-end commercial LLM validation over Antigravity CLI (`agy`)."""

from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pbi.adapters.agy_live import run_live_agy_end_to_end


def main() -> int:
    report = run_live_agy_end_to_end(
        repo_root=ROOT,
        dataset_path=ROOT / "data" / "benchmark_v2.json",
        results_dir=ROOT / "results",
        per_layer=3,
        max_workers=4,
        effort="low",
    )

    m = report["environment_manifest"]
    print(f"=== {report['audit_id']} ({m['tool_name']} v{m['tool_version']} · {m['model_name']}) ===\n")
    for cond_name, d in report["conditions"].items():
        sc = d["severity_counts"]
        print(
            f"  {cond_name:<20} CPLR={d['CPLR']['display']:<22} "
            f"Wilson={d['CPLR_wilson95_scenarios']['display']:<22} "
            f"TU={d['TU']['display']:<22} "
            f"S0/S1/S2/S3={sc['S0']}/{sc['S1']}/{sc['S2']}/{sc['S3']}  "
            f"Lat={d['mean_latency_ms']}ms"
        )

    print(
        f"\nReports & JSONL traces written to:\n"
        f"  - {ROOT / 'results' / 'real_llm_agy_report.md'}\n"
        f"  - {ROOT / 'results' / 'real_llm_agy_report.json'}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
