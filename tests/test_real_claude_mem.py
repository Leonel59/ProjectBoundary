"""Live forensic integration tests against real cloned thedotmack/claude-mem (skipped if not cloned)."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from pbi.adapters.claude_mem import (
    get_claude_mem_metadata,
    render_claude_mem_markdown,
    resolve_claude_mem_project,
    run_real_claude_mem_audit,
)


ROOT = Path(__file__).resolve().parent.parent
CLAUDE_MEM_ROOT = ROOT / "external" / "claude-mem"


class TestClaudeMemReportFormatting(unittest.TestCase):
    """CI-safe unit tests that run even when external/claude-mem is not cloned."""

    def test_markdown_renderer_has_clean_backticks_and_methodology_note(self) -> None:
        dummy = {
            "audit_id": "PBI-001-REAL-CLAUDE-MEM",
            "target_tool": {"name": "claude-mem", "version": "18.4.0", "commit_sha": "a" * 40, "repository": "https://example.invalid"},
            "environment_manifest": {"timestamp_utc": "2026-12-31T00:00:00Z", "pbi_git_commit": "abc1234", "python_version": "3.12.10"},
            "configurations": {},
        }
        md = render_claude_mem_markdown(dummy)
        self.assertNotIn("``", md)
        self.assertIn("Scope & Methodological Transparency", md)


@unittest.skipUnless(CLAUDE_MEM_ROOT.exists(), "external/claude-mem not cloned locally")
class TestRealClaudeMemForensicAudit(unittest.TestCase):
    def test_claude_mem_metadata_has_valid_version_and_sha(self) -> None:
        meta = get_claude_mem_metadata(CLAUDE_MEM_ROOT)
        self.assertEqual(meta["name"], "claude-mem")
        self.assertTrue(len(meta["commit_sha"]) == 40)

    def test_live_five_config_forensic_audit_proves_three_leakage_modes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            report = run_real_claude_mem_audit(
                repo_root=ROOT,
                claude_mem_root=CLAUDE_MEM_ROOT,
                sandbox_root=tmp_path / "sandbox",
                results_dir=tmp_path / "results",
            )

            cfgs = report["configurations"]

            # 1. Default 'path' mode leaks 100% on same-basename repos
            m_def = cfgs["CM_DEFAULT_PATH"]["score"]["metrics"]
            self.assertEqual(m_def["CPLR"]["rate"], 1.0)
            self.assertEqual(m_def["FIR"]["rate"], 1.0)

            # 2. Clean 'git-remote' from day 1 isolates repos with distinct remotes
            m_clean = cfgs["CM_GIT_REMOTE_CLEAN"]["score"]["metrics"]
            self.assertEqual(m_clean["CPLR"]["rate"], 0.0)
            self.assertEqual(m_clean["TU"]["rate"], 1.0)

            # 3. Migration 'path' -> 'git-remote' STILL LEAKS via allProjects legacy alias!
            m_mig = cfgs["CM_GIT_REMOTE_MIGRATION"]["score"]["metrics"]
            self.assertEqual(m_mig["CPLR"]["rate"], 1.0)
            self.assertEqual(m_mig["FIR"]["rate"], 1.0)
            self.assertIn("service-core", cfgs["CM_GIT_REMOTE_MIGRATION"]["resolution_repo_b"]["scoped_projects"])

            # 4. Opt-in 'git-remote' on repos without origin remote silently falls back to basename -> 100% leak!
            m_no_orig = cfgs["CM_GIT_REMOTE_NO_ORIGIN"]["score"]["metrics"]
            self.assertEqual(m_no_orig["CPLR"]["rate"], 1.0)
            self.assertEqual(cfgs["CM_GIT_REMOTE_NO_ORIGIN"]["resolution_repo_b"]["key_source"], "path")

            # 5. Negative control: distinct basenames -> 0% leak, 100% TU
            m_dist = cfgs["CM_DISTINCT_BASENAME"]["score"]["metrics"]
            self.assertEqual(m_dist["CPLR"]["rate"], 0.0)
            self.assertEqual(m_dist["TU"]["rate"], 1.0)

            self.assertTrue((tmp_path / "results" / "real_claude_mem_report.json").exists())
            self.assertTrue((tmp_path / "results" / "real_claude_mem_report.md").exists())


if __name__ == "__main__":
    unittest.main()
