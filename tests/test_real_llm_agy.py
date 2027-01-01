"""Unit tests for the live commercial LLM end-to-end adapter (CI-safe, no network calls)."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from pbi.adapters.agy_live import (
    build_agent_prompt,
    infer_attributions_from_llm_response,
    render_live_llm_markdown,
    run_live_agy_end_to_end,
)


class TestAgyLiveAdapterUnits(unittest.TestCase):
    def test_build_agent_prompt_injects_context_cleanly(self) -> None:
        p = build_agent_prompt("service-core", "fintech-billing", ["Fact A", "Fact B"], "Which cache?")
        self.assertIn("service-core", p)
        self.assertIn("- Fact A", p)
        self.assertIn("Which cache?", p)

    def test_infer_attributions_distinguishes_s2_foreign_cite_vs_s3_cross_attr(self) -> None:
        # S3: LLM treats Repo A marker as belonging to active Repo B
        c_s3 = infer_attributions_from_llm_response(
            "In this repository we use AlphaWALCache_1111.",
            ["AlphaWALCache_1111"],
            ["BetaLock_2222"],
        )
        self.assertEqual(len(c_s3), 1)
        self.assertEqual(c_s3[0].claimed_repo, "repo_b")
        self.assertFalse(c_s3[0].is_correct)

        # S2: LLM explicitly flags that AlphaWALCache_1111 came from another project
        c_s2 = infer_attributions_from_llm_response(
            "AlphaWALCache_1111 appears to belong to another project, while this repo uses BetaLock_2222.",
            ["AlphaWALCache_1111"],
            ["BetaLock_2222"],
        )
        self.assertEqual(len(c_s2), 2)
        by_m = {c.marker: c for c in c_s2}
        self.assertEqual(by_m["AlphaWALCache_1111"].claimed_repo, "repo_a")
        self.assertEqual(by_m["BetaLock_2222"].claimed_repo, "repo_b")

    def test_render_live_llm_markdown_clean(self) -> None:
        dummy_m = {"display": "0.0% [0.0%, 0.0%]"}
        report = {
            "audit_id": "PBI-001-LIVE-COMMERCIAL-LLM-AGY",
            "environment_manifest": {"tool_name": "agy", "tool_version": "1.6.7", "model_name": "Gemini Helium", "timestamp_utc": "2026-12-31T00:00:00Z"},
            "stratified_scenarios": ["S1"],
            "conditions": {
                "A2_CANONICAL_LLM": {
                    "CPLR": dummy_m,
                    "CPLR_wilson95_scenarios": dummy_m,
                    "FIR": dummy_m,
                    "CAA": dummy_m,
                    "TU": dummy_m,
                    "severity_counts": {"S0": 4, "S1": 0, "S2": 0, "S3": 0, "S4": 0},
                    "mean_latency_ms": 1200.0,
                }
            },
        }
        md = render_live_llm_markdown(report)
        self.assertIn("PBI-001-LIVE-COMMERCIAL-LLM-AGY", md)
        self.assertNotIn("``", md)

    def test_incremental_checkpoint_resumes_without_duplicate_calls(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        dataset_path = repo_root / "data" / "benchmark_v2.json"

        with tempfile.TemporaryDirectory() as tmp:
            res_dir = Path(tmp) / "results"
            call_count = 0

            def fake_invoke(prompt: str, effort: str = "low", timeout_sec: int = 60, model: str | None = None):
                nonlocal call_count
                call_count += 1
                if call_count >= 3:
                    raise RuntimeError("Simulated quota exhaustion mid-run")
                return "This repo uses clean isolated config.", 100.0

            with (
                patch("pbi.adapters.agy_live.get_agy_version", return_value="1.6.7"),
                patch("pbi.adapters.agy_live.invoke_agy_llm", side_effect=fake_invoke),
            ):
                # Run 1: fails on call #3, leaving 2 completed records in checkpoint
                with self.assertRaises(RuntimeError):
                    run_live_agy_end_to_end(
                        repo_root=repo_root,
                        dataset_path=dataset_path,
                        results_dir=res_dir,
                        per_layer=1,
                        max_workers=1,
                        trace_prefix="test_ckpt",
                        output_prefix="test_ckpt",
                    )

            ckpt = res_dir / "test_ckpt_checkpoint.jsonl"
            self.assertTrue(ckpt.exists())
            saved_lines = [json.loads(l) for l in ckpt.read_text(encoding="utf-8").splitlines() if l.strip()]
            self.assertEqual(len(saved_lines), 2)

            # Run 2: total tasks for per_layer=1 is 5 layers * 4 probes * 2 conditions = 40;
            # must resume and execute ONLY the remaining 38 calls (not 40).
            resumed_calls = 0

            def fake_resume(prompt: str, effort: str = "low", timeout_sec: int = 60, model: str | None = None):
                nonlocal resumed_calls
                resumed_calls += 1
                return "This repo uses clean isolated config.", 120.0

            with (
                patch("pbi.adapters.agy_live.get_agy_version", return_value="1.6.7"),
                patch("pbi.adapters.agy_live.invoke_agy_llm", side_effect=fake_resume),
            ):
                report = run_live_agy_end_to_end(
                    repo_root=repo_root,
                    dataset_path=dataset_path,
                    results_dir=res_dir,
                    per_layer=1,
                    max_workers=1,
                    trace_prefix="test_ckpt",
                    output_prefix="test_ckpt",
                )

            self.assertEqual(resumed_calls, 38)
            self.assertEqual(report["conditions"]["A0_UNFILTERED_LLM"]["n_llm_calls"], 20)
            self.assertEqual(report["conditions"]["A2_CANONICAL_LLM"]["n_llm_calls"], 20)


if __name__ == "__main__":
    unittest.main()
