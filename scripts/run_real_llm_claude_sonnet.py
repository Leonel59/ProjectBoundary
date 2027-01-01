"""P1.3 — Multi-Model Commercial LLM Validation: Execute 120 live calls on Claude Sonnet 5.5 (Low) via agy CLI."""

from __future__ import annotations

from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from pbi.adapters.agy_live import run_live_agy_end_to_end  # noqa: E402


def main() -> int:
    report = run_live_agy_end_to_end(
        repo_root=REPO_ROOT,
        dataset_path=REPO_ROOT / "data" / "benchmark_v2.json",
        results_dir=REPO_ROOT / "results",
        per_layer=3,
        max_workers=2,
        model="claude-sonnet-5-5-low",
        model_label="Claude Sonnet 5.5 (low)",
        output_prefix="real_llm_claude_sonnet",
        trace_prefix="live_llm_claude_sonnet",
    )
    print(f"\n=== {report['audit_id']} ===")
    for cname, d in report["conditions"].items():
        ls = d["latency_summary"]
        print(
            f"  {cname:20s} | ScenCPLR={d['CPLR_wilson95_scenarios']['display']} | "
            f"S3Probe={d['S3_escalation_wilson95_probes']['display']} | "
            f"CAA={d['CAA']['display']} | TU={d['TU']['display']} | "
            f"S0-S3={d['severity_counts']} | Lat={ls['mean_ms']}/{ls['median_ms']} (IQR {ls['iqr_ms']}) ms"
        )
    print("  Paired Latency:", report["paired_latency_comparison"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
