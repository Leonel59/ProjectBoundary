"""CLI to generate Benchmark v2 (180 scenarios: 150 eval + 30 held-out) and run A0–A3 ablation."""

from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pbi.ablation import ABLATION_LEVELS, run_ablation_study
from pbi.benchmark_v2 import export_benchmark_v2_json, generate_benchmark_v2, validate_v2_splits


def main() -> int:
    dataset_path = ROOT / "data" / "benchmark_v2.json"
    results_dir = ROOT / "results"

    eval_set, held_out_set = generate_benchmark_v2(eval_per_layer=30, held_out_per_layer=6)
    ok, errors = validate_v2_splits(eval_set, held_out_set)
    if not ok:
        print("V2 VALIDATION FAILED:", errors)
        return 1

    export_benchmark_v2_json(eval_set, held_out_set, dataset_path)
    print(f"Exported Benchmark v2 ({len(eval_set)} eval + {len(held_out_set)} held_out = {len(eval_set) + len(held_out_set)} scenarios) -> {dataset_path}")

    report = run_ablation_study(
        repo_root=ROOT,
        results_dir=results_dir,
        dataset_path=dataset_path,
        eval_per_layer=30,
        held_out_per_layer=6,
        bootstrap_resamples=1000,
    )

    print(f"\n=== {report['study_id']} ===")
    for split_name in ("eval", "held_out"):
        sp = report["splits"][split_name]
        print(f"\nSplit: {split_name} (n={sp['n_scenarios']} scenarios, scenario-level bootstrap 95% CI)")
        for lvl in ABLATION_LEVELS:
            d = sp["results"][lvl]
            print(
                f"  {lvl:<26} CPLR={d['CPLR']['display']:<22} "
                f"FIR={d['FIR']['display']:<22} "
                f"TU={d['TU']['display']:<22} "
                f"CrossAttr={d['caa_confusion_matrix']['true_a_claimed_b']}"
            )

    print(
        f"\nArtifacts written to:\n"
        f"  - {results_dir / 'phase3_ablation_report.json'}\n"
        f"  - {results_dir / 'phase3_ablation_summary.csv'}\n"
        f"  - {results_dir / 'phase3_ablation_report.md'}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
