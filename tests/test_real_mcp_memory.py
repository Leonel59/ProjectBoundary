"""Unit + live forensic integration tests for @modelcontextprotocol/server-memory v2.2.4."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from pbi.adapters.mcp_memory import (
    audit_mcp_memory_source_invariants,
    get_mcp_memory_metadata,
    render_mcp_memory_markdown,
    run_real_mcp_memory_audit,
)


ROOT = Path(__file__).resolve().parent.parent
MCP_ROOT = ROOT / "external" / "mcp-servers"


class TestMCPMemoryReportFormatting(unittest.TestCase):
    """CI-safe unit tests that run even when external/mcp-servers is not cloned."""

    def test_mcp_markdown_renderer_clean_and_transparent(self) -> None:
        m = {"display": "0.0% (0/5)"}
        cfg = {
            "repo_b_entities_silently_skipped": 0,
            "score": {"metrics": {"CPLR": m, "BVR": m, "CAA": m, "FIR": m, "TU": m}},
        }
        dummy = {
            "audit_id": "PBI-001-REAL-MCP-MEMORY",
            "target_tool": {"name": "@modelcontextprotocol/server-memory", "version": "2.2.4", "commit_sha": "c" * 40, "repository": "https://example.invalid"},
            "source_forensic_invariants": {
                "default_global_memory_jsonl": True,
                "has_entity_project_field": False,
                "has_search_namespace_param": False,
                "skips_duplicate_entity_names_silently": True,
            },
            "environment_manifest": {"timestamp_utc": "2026-12-31T00:00:00Z", "pbi_git_commit": "abc1234", "python_version": "3.12.10"},
            "configurations": {
                "MCP_DEFAULT_GLOBAL_GRAPH": cfg,
                "MCP_BASENAME_MEMORY_FILE": cfg,
                "MCP_PREFIXED_ENTITIES_GLOBAL": cfg,
                "MCP_CANONICAL_MEMORY_FILE": cfg,
                "MCP_DISTINCT_BASENAME_FILE": cfg,
            },
        }
        md = render_mcp_memory_markdown(dummy)
        self.assertNotIn("``", md)
        self.assertIn("Scope & Methodological Transparency", md)


@unittest.skipUnless((MCP_ROOT / "src" / "memory" / "index.ts").exists(), "external/mcp-servers not cloned locally")
class TestRealMCPMemoryForensicAudit(unittest.TestCase):
    def test_mcp_memory_source_invariants(self) -> None:
        meta = get_mcp_memory_metadata(MCP_ROOT)
        self.assertEqual(meta["name"], "@modelcontextprotocol/server-memory")
        self.assertEqual(len(meta["commit_sha"]), 40)

        inv = audit_mcp_memory_source_invariants(MCP_ROOT)
        self.assertTrue(inv["default_global_memory_jsonl"])
        self.assertFalse(inv["has_entity_project_field"])
        self.assertFalse(inv["has_search_namespace_param"])
        self.assertTrue(inv["skips_duplicate_entity_names_silently"])
        refs = inv["source_line_refs"]
        self.assertIsInstance(refs["default_global_memory_jsonl"], int)
        self.assertIsInstance(refs["duplicate_entity_skip"], int)
        self.assertIsInstance(refs["search_nodes"], int)

    def test_live_five_config_mcp_audit_proves_double_failure_and_canonical_fix(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            report = run_real_mcp_memory_audit(
                repo_root=ROOT,
                mcp_servers_root=MCP_ROOT,
                sandbox_root=tmp_path / "sandbox",
                results_dir=tmp_path / "results",
            )
            cfgs = report["configurations"]

            # 1. Default global graph: 5/5 Repo B entities silently skipped -> CPLR=100% AND TU=0%!
            c_def = cfgs["MCP_DEFAULT_GLOBAL_GRAPH"]
            self.assertEqual(c_def["repo_b_entities_silently_skipped"], 5)
            self.assertEqual(c_def["score"]["metrics"]["CPLR"]["rate"], 1.0)
            self.assertEqual(c_def["score"]["metrics"]["TU"]["rate"], 0.0)
            self.assertEqual(c_def["score"]["metrics"]["FIR"]["rate"], 1.0)

            # 2. Basename file path on same-basename repos -> identical double failure
            c_base = cfgs["MCP_BASENAME_MEMORY_FILE"]
            self.assertEqual(c_base["repo_b_entities_silently_skipped"], 5)
            self.assertEqual(c_base["score"]["metrics"]["CPLR"]["rate"], 1.0)
            self.assertEqual(c_base["score"]["metrics"]["TU"]["rate"], 0.0)

            # 3. Prefixed entities in global graph: 0 skipped (TU=100%) BUT still CPLR=100% & FIR=100%!
            c_pref = cfgs["MCP_PREFIXED_ENTITIES_GLOBAL"]
            self.assertEqual(c_pref["repo_b_entities_silently_skipped"], 0)
            self.assertEqual(c_pref["score"]["metrics"]["CPLR"]["rate"], 1.0)
            self.assertEqual(c_pref["score"]["metrics"]["FIR"]["rate"], 1.0)
            self.assertEqual(c_pref["score"]["metrics"]["TU"]["rate"], 1.0)

            # 4. Canonical MEMORY_FILE_PATH mitigation -> 0% CPLR, 0% FIR, 100% CAA, 100% TU!
            c_fix = cfgs["MCP_CANONICAL_MEMORY_FILE"]
            self.assertEqual(c_fix["repo_b_entities_silently_skipped"], 0)
            self.assertEqual(c_fix["score"]["metrics"]["CPLR"]["rate"], 0.0)
            self.assertEqual(c_fix["score"]["metrics"]["FIR"]["rate"], 0.0)
            self.assertEqual(c_fix["score"]["metrics"]["CAA"]["rate"], 1.0)
            self.assertEqual(c_fix["score"]["metrics"]["TU"]["rate"], 1.0)

            # 5. Distinct basename negative control -> 0% CPLR, 100% TU
            c_dist = cfgs["MCP_DISTINCT_BASENAME_FILE"]
            self.assertEqual(c_dist["score"]["metrics"]["CPLR"]["rate"], 0.0)
            self.assertEqual(c_dist["score"]["metrics"]["TU"]["rate"], 1.0)

            self.assertTrue((tmp_path / "results" / "real_mcp_memory_report.json").exists())
            self.assertTrue((tmp_path / "results" / "real_mcp_memory_report.md").exists())


if __name__ == "__main__":
    unittest.main()
