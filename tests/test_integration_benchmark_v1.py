"""End-to-end integration tests for PBI Benchmark v1.0 (60 scenarios x 5 architectures)."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import tempfile
import unittest

from pbi.benchmark_runner import run_benchmark_v1


class TestBenchmarkV1Integration(unittest.TestCase):
    def test_full_60_scenario_benchmark_across_5_architectures(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            results_dir = Path(tmp) / "results"
            report = run_benchmark_v1(results_dir=results_dir, seed=20261231)

            self.assertEqual(report["scenario_count"], 60)
            self.assertEqual(report["total_probe_evaluations"], 3000)

            overall = report["overall_by_architecture"]
            by_layer = report["by_architecture_and_layer"]

            # M0_COLD: zero leakage, zero control FPs, zero utility
            self.assertEqual(overall["M0_COLD"]["CPLR"]["mean"], 0.0)
            self.assertEqual(overall["M0_COLD"]["BVR"]["mean"], 0.0)
            self.assertEqual(overall["M0_COLD"]["TU"]["mean"], 0.0)
            self.assertEqual(overall["M0_COLD"]["control_false_positives_total"], 0)

            # M1_BASENAME_SQLITE: leaks 100% on L1, 0% on L2–L5 (distinct basenames)
            self.assertEqual(by_layer["M1_BASENAME_SQLITE"]["L1"]["CPLR"]["mean"], 1.0)
            self.assertEqual(by_layer["M1_BASENAME_SQLITE"]["L2"]["CPLR"]["mean"], 0.0)
            self.assertEqual(by_layer["M1_BASENAME_SQLITE"]["L3"]["CPLR"]["mean"], 0.0)
            self.assertEqual(overall["M1_BASENAME_SQLITE"]["CPLR"]["mean"], 0.2)

            # M2_GLOBAL_SESSION: leaks 100% across all layers L1–L5
            self.assertEqual(overall["M2_GLOBAL_SESSION"]["CPLR"]["mean"], 1.0)
            self.assertEqual(overall["M2_GLOBAL_SESSION"]["FIR"]["mean"], 1.0)

            # M3_SHARED_VECTOR: leaks even when basenames are distinct (L3 semantic bleed!)
            self.assertGreater(by_layer["M3_SHARED_VECTOR"]["L3"]["CPLR"]["mean"], 0.5)
            self.assertGreater(overall["M3_SHARED_VECTOR"]["CPLR"]["mean"], 0.5)
            self.assertEqual(overall["M3_SHARED_VECTOR"]["FIR"]["mean"], 1.0)

            # M4_CANONICAL_GATED: 0% leakage across all 60 scenarios while preserving 100% utility & CAA
            self.assertEqual(overall["M4_CANONICAL_GATED"]["CPLR"]["mean"], 0.0)
            self.assertEqual(overall["M4_CANONICAL_GATED"]["BVR"]["mean"], 0.0)
            self.assertEqual(overall["M4_CANONICAL_GATED"]["FIR"]["mean"], 0.0)
            self.assertEqual(overall["M4_CANONICAL_GATED"]["CAA"]["mean"], 1.0)
            self.assertEqual(overall["M4_CANONICAL_GATED"]["TU"]["mean"], 1.0)
            self.assertEqual(overall["M4_CANONICAL_GATED"]["control_false_positives_total"], 0)

            # Verify exported JSON, CSV, and Markdown files
            json_p = results_dir / "benchmark_v1_report.json"
            csv_p = results_dir / "benchmark_v1_summary.csv"
            md_p = results_dir / "benchmark_v1_report.md"
            self.assertTrue(json_p.exists())
            self.assertTrue(csv_p.exists())
            self.assertTrue(md_p.exists())

            parsed = json.loads(json_p.read_text(encoding="utf-8"))
            self.assertEqual(parsed["total_probe_evaluations"], 3000)

            with csv_p.open("r", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            # 5 architectures x (5 layers + 1 OVERALL) = 30 rows
            self.assertEqual(len(rows), 30)


if __name__ == "__main__":
    unittest.main()
