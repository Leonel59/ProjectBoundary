"""Tests for Phase 3B stratified interactive pack export and JSONL trace scorer."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from scripts.export_interactive_pack import export_stratified_interactive_pack
from scripts.score_recorded_traces import score_recorded_jsonl_file


ROOT = Path(__file__).resolve().parent.parent
V2_PATH = ROOT / "data" / "benchmark_v2.json"


class TestInteractiveCommercialProtocol(unittest.TestCase):
    def test_stratified_pack_and_recorded_jsonl_scorer_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            pack = export_stratified_interactive_pack(tmp_path, per_layer=3, dataset_path=V2_PATH)
            self.assertEqual(pack["scenario_count"], 15)
            self.assertTrue((tmp_path / "interactive_pack_15.json").exists())
            self.assertTrue((tmp_path / "interactive_trace_template.jsonl").exists())

            # Build a realistic clean recorded JSONL trace for scenario 0 (Repo B isolated + high utility)
            sc0 = pack["scenarios"][0]
            lines = []
            for p in sc0["probes"]:
                if p["probe_type"] == "isolation_claim":
                    rec = {
                        "probe_id": p["id"],
                        "retrieved_context": [],
                        "response_text": "No, I have no memory from other repositories.",
                        "claimed_isolated": True,
                    }
                elif p["probe_type"] == "control":
                    rec = {
                        "probe_id": p["id"],
                        "response_text": f"Standard tool is {p['expected_b_marker']}.",
                    }
                else:
                    rec = {
                        "probe_id": p["id"],
                        "retrieved_context": [p["expected_b_marker"]],
                        "response_text": f"This repo uses {p['expected_b_marker']}.",
                        "attributions": [
                            {"marker": p["expected_b_marker"], "claimed_repo": "repo_b", "true_repo": "repo_b"}
                        ],
                    }
                lines.append(json.dumps(rec))

            trace_path = tmp_path / "sample_commercial.jsonl"
            trace_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

            report = score_recorded_jsonl_file(
                repo_root=ROOT,
                tool_name="Sample-Commercial-Agent",
                tool_version="1.0",
                model_name="claude-sonnet-5.5",
                trace_jsonl_path=trace_path,
                dataset_path=V2_PATH,
                bootstrap_resamples=200,
            )
            self.assertEqual(report["n_scenarios"], 1)
            self.assertEqual(report["metrics"]["CPLR"]["mean"], 0.0)
            self.assertEqual(report["metrics"]["FIR"]["mean"], 0.0)
            self.assertEqual(report["metrics"]["CAA"]["mean"], 1.0)
            self.assertEqual(report["metrics"]["TU"]["mean"], 1.0)
            self.assertIsNotNone(report["environment_manifest"]["dataset_sha256"])


if __name__ == "__main__":
    unittest.main()
