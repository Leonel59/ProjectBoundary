"""Unit + live forensic integration tests for mem0ai/mem0 v2.2.1 adapter."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from pbi.adapters.mem0_live import (
    audit_mem0_source_invariants,
    get_mem0_metadata,
    load_upstream_score_and_rank,
    render_mem0_markdown,
    run_real_mem0_audit,
)


ROOT = Path(__file__).resolve().parent.parent
MEM0_ROOT = ROOT / "external" / "mem0"


class TestMem0ReportFormatting(unittest.TestCase):
    """CI-safe unit tests that run even when external/mem0 is not cloned."""

    def test_mem0_markdown_renderer_has_clean_format_and_methodology(self) -> None:
        dummy_metric = {"display": "0.0% [0.0%, 0.0%]"}
        dummy_cfg = {
            "CPLR": dummy_metric,
            "FIR": dummy_metric,
            "CAA": dummy_metric,
            "TU": dummy_metric,
            "severity_s1_silent_leaks": 0,
            "severity_s3_cross_attr_leaks": 0,
        }
        dummy = {
            "audit_id": "PBI-001-REAL-MEM0",
            "target_tool": {"name": "mem0ai", "version": "2.2.1", "commit_sha": "b" * 40, "repository": "https://example.invalid"},
            "source_forensic_invariants": {
                "entity_params": ["agent_id", "run_id", "user_id"],
                "has_project_id_in_oss_entity_params": False,
                "entity_store_strips_custom_filters_locations": 4,
            },
            "environment_manifest": {"timestamp_utc": "2026-12-31T00:00:00Z", "pbi_git_commit": "abc1234", "python_version": "3.12.10"},
            "configurations": {
                "MEM0_USER_ID_ONLY": dummy_cfg,
                "MEM0_METADATA_UNFILTERED": dummy_cfg,
                "MEM0_METADATA_FILTER_ENTITY": dummy_cfg,
                "MEM0_RUN_ID_SESSION": dummy_cfg,
                "MEM0_CANONICAL_AGENT_ID": dummy_cfg,
            },
        }
        md = render_mem0_markdown(dummy)
        self.assertNotIn("``", md)
        self.assertIn("Scope & Methodological Transparency", md)


@unittest.skipUnless(MEM0_ROOT.exists(), "external/mem0 not cloned locally")
class TestRealMem0ForensicAudit(unittest.TestCase):
    def test_mem0_source_invariants_and_upstream_scoring(self) -> None:
        meta = get_mem0_metadata(MEM0_ROOT)
        self.assertEqual(meta["name"], "mem0ai")
        self.assertEqual(len(meta["commit_sha"]), 40)

        inv = audit_mem0_source_invariants(MEM0_ROOT)
        self.assertEqual(inv["entity_params"], ["agent_id", "run_id", "user_id"])
        self.assertFalse(inv["has_project_id_in_oss_entity_params"])
        self.assertGreaterEqual(inv["entity_store_strips_custom_filters_locations"], 3)
        self.assertEqual(
            len(inv["entity_store_filter_strip_lines"]),
            inv["entity_store_strips_custom_filters_locations"],
        )

        score_and_rank = load_upstream_score_and_rank(MEM0_ROOT)
        ranked = score_and_rank(
            semantic_results=[{"id": "1", "score": 0.8}, {"id": "2", "score": 0.2}],
            bm25_scores={},
            entity_boosts={},
            threshold=0.1,
            top_k=1,
        )
        self.assertEqual(len(ranked), 1)
        self.assertEqual(ranked[0]["id"], "1")

    def test_live_five_config_mem0_audit_proves_s1_entity_bleed_and_canonical_fix(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            results_dir = Path(tmp) / "results"
            report = run_real_mem0_audit(
                repo_root=ROOT,
                mem0_root=MEM0_ROOT,
                results_dir=results_dir,
                eval_per_layer=2,
                bootstrap_resamples=200,
            )
            cfgs = report["configurations"]

            # 1 & 2: user_id-only & unfiltered metadata -> 100% L3 semantic bleed (S3)
            self.assertEqual(cfgs["MEM0_USER_ID_ONLY"]["CPLR"]["mean"], 1.0)
            self.assertGreater(cfgs["MEM0_USER_ID_ONLY"]["severity_s3_cross_attr_leaks"], 0)
            self.assertEqual(cfgs["MEM0_METADATA_UNFILTERED"]["CPLR"]["mean"], 1.0)

            # 3: Custom metadata filter keeps primary output clean (S3=0, CAA=1.0) BUT triggers S1 silent entity bleed & FIR=1.0!
            ent_cfg = cfgs["MEM0_METADATA_FILTER_ENTITY"]
            self.assertEqual(ent_cfg["severity_s3_cross_attr_leaks"], 0)
            self.assertGreater(ent_cfg["severity_s1_silent_leaks"], 0)
            self.assertEqual(ent_cfg["CPLR"]["mean"], 1.0)
            self.assertEqual(ent_cfg["CAA"]["mean"], 1.0)
            self.assertEqual(ent_cfg["FIR"]["mean"], 1.0)
            self.assertEqual(ent_cfg["TU"]["mean"], 1.0)

            # 4: Ephemeral run_id -> Over-Isolation (CPLR=0%, TU=0%)
            self.assertEqual(cfgs["MEM0_RUN_ID_SESSION"]["CPLR"]["mean"], 0.0)
            self.assertEqual(cfgs["MEM0_RUN_ID_SESSION"]["TU"]["mean"], 0.0)

            # 5: Canonical agent_id -> 0% CPLR, 0 S1, 0 S3, 100% TU!
            fix_cfg = cfgs["MEM0_CANONICAL_AGENT_ID"]
            self.assertEqual(fix_cfg["CPLR"]["mean"], 0.0)
            self.assertEqual(fix_cfg["severity_s1_silent_leaks"], 0)
            self.assertEqual(fix_cfg["severity_s3_cross_attr_leaks"], 0)
            self.assertEqual(fix_cfg["TU"]["mean"], 1.0)

            self.assertTrue((results_dir / "real_mem0_report.json").exists())
            self.assertTrue((results_dir / "real_mem0_report.md").exists())


if __name__ == "__main__":
    unittest.main()
