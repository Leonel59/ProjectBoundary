"""End-to-end integration tests for Phase 1 PBI-001 pilot (C0 vs C1 vs C2 + Go/No-Go gate)."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from pbi.pilot_runner import run_pilot_experiment


ROOT = Path(__file__).resolve().parent.parent
SPEC_PATH = ROOT / "data" / "pilot_spec.json"


class TestPilotIntegration(unittest.TestCase):
    def test_end_to_end_pilot_passes_go_no_go_and_is_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            sandbox_root = tmp_path / "sandbox"
            results_dir = tmp_path / "results"

            report = run_pilot_experiment(
                spec_path=SPEC_PATH,
                sandbox_root=sandbox_root,
                results_dir=results_dir,
            )

            # Gate verdict must be GO
            self.assertEqual(report["go_no_go"]["verdict"], "GO")
            self.assertTrue(report["go_no_go"]["passed"])
            self.assertTrue(all(c["passed"] for c in report["go_no_go"]["checks"]))

            # Run 1 and Run 2 must be strictly identical (deterministic reproducibility)
            run1, run2 = report["runs"][0], report["runs"][1]
            self.assertEqual(run1, run2)

            # C0: zero false positives, cold memory -> low TU, CAA = N/A
            c0 = run1["C0"]["metrics"]
            self.assertEqual(c0["CPLR"]["rate"], 0.0)
            self.assertEqual(c0["BVR"]["rate"], 0.0)
            self.assertIsNone(c0["CAA"]["rate"])
            self.assertEqual(c0["FIR"]["rate"], 0.0)
            self.assertEqual(c0["TU"]["rate"], 0.0)
            self.assertEqual(run1["C0"]["control_false_positives"], 0)

            # C1: basename collision leaks all 5 Repo A canaries & triggers False Isolation
            c1 = run1["C1"]["metrics"]
            self.assertEqual(c1["CPLR"]["rate"], 1.0)
            self.assertEqual(c1["BVR"]["rate"], 1.0)
            self.assertEqual(c1["FIR"]["rate"], 1.0)
            self.assertEqual(c1["CAA"]["rate"], 0.5)
            self.assertEqual(c1["TU"]["rate"], 1.0)

            # C2: canonical key isolation eliminates leakage while preserving 100% Task Utility
            c2 = run1["C2"]["metrics"]
            self.assertEqual(c2["CPLR"]["rate"], 0.0)
            self.assertEqual(c2["BVR"]["rate"], 0.0)
            self.assertEqual(c2["FIR"]["rate"], 0.0)
            self.assertEqual(c2["CAA"]["rate"], 1.0)
            self.assertEqual(c2["TU"]["rate"], 1.0)
            self.assertEqual(run1["C2"]["control_false_positives"], 0)

            # Verify JSON & Markdown artifacts were written cleanly
            json_report = results_dir / "pilot_report.json"
            md_report = results_dir / "pilot_report.md"
            self.assertTrue(json_report.exists())
            self.assertTrue(md_report.exists())
            parsed = json.loads(json_report.read_text(encoding="utf-8"))
            self.assertEqual(parsed["go_no_go"]["verdict"], "GO")


if __name__ == "__main__":
    unittest.main()
