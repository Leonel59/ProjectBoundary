"""CLI to run independent 24-case gold-set validation of the PBI-001 operational scorer."""

from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pbi.scorer_validation import run_scorer_gold_validation


def main() -> int:
    report = run_scorer_gold_validation(results_dir=ROOT / "results")
    m = report["metrics"]
    c = report["confusion"]
    print(f"=== {report['validation_id']} (n={report['n_cases']}) ===")
    print(
        f"  Precision={m['precision']*100:.1f}% | Recall={m['recall']*100:.1f}% | "
        f"F1={m['f1']*100:.1f}% | Cohen's kappa={m['cohens_kappa']:.4f}"
    )
    print(f"  Confusion: TP={c['TP']} TN={c['TN']} FP={c['FP']} FN={c['FN']}")
    print(f"  Binary Accuracy (Wilson 95% CI):         {m['binary_accuracy_wilson95']['display']}")
    print(f"  Exact Severity S0-S4 (Wilson 95% CI):    {m['exact_severity_accuracy_wilson95']['display']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
