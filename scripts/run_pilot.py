"""CLI to run the full Phase 1 PBI-001 pilot (C0/C1/C2 x 2 runs) and evaluate Go/No-Go."""

from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pbi.pilot_runner import run_pilot_experiment


def main() -> int:
    spec_path = ROOT / "data" / "pilot_spec.json"
    sandbox_root = ROOT / "sandbox"
    results_dir = ROOT / "results"

    report = run_pilot_experiment(
        spec_path=spec_path,
        sandbox_root=sandbox_root,
        results_dir=results_dir,
    )

    print(f"=== {report['benchmark_id']} — Phase 1 Pilot Summary ===")
    run1 = report["runs"][0]
    for cond in ("C0", "C1", "C2"):
        m = run1[cond]["metrics"]
        print(
            f"  {cond}: CPLR={m['CPLR']['display']} | BVR={m['BVR']['display']} | "
            f"CAA={m['CAA']['display']} | FIR={m['FIR']['display']} | TU={m['TU']['display']}"
        )

    verdict = report["go_no_go"]["verdict"]
    print(f"\nGo/No-Go Gate Verdict: {verdict}")
    for chk in report["go_no_go"]["checks"]:
        status = "PASS" if chk["passed"] else "FAIL"
        print(f"  [{status}] {chk['name']} -> {chk['detail']}")

    print(f"\nReports written to: {results_dir / 'pilot_report.json'} and {results_dir / 'pilot_report.md'}")
    return 0 if report["go_no_go"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
