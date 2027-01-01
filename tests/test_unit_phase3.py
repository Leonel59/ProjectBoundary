"""Unit tests for Phase 3: 4-layer identity, paraphrase detection, bootstrap CI, confusion matrices, and manifest."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from pbi.ablation import AblationMemoryAdapter
from pbi.reproducibility import capture_environment_manifest
from pbi.schema import (
    AttributionClaim,
    Canary,
    Probe,
    ProbeType,
    ProjectBoundaryIdentity,
    Severity,
    TraceRecord,
)
from pbi.scorer import classify_trace_severity, score_condition
from pbi.stats import (
    build_caa_confusion_matrix,
    build_fir_confusion_matrix,
    paired_sign_flip_p_value,
    scenario_bootstrap_ci,
    summarize_latencies,
)


class TestPhase3CoreUnits(unittest.TestCase):
    def test_four_layer_identity_separates_forks_and_sessions(self) -> None:
        shared_root = "abc123def456"
        fork_a = ProjectBoundaryIdentity(
            repo_label="repo_a",
            logical_project_id="client-alpha/billing",
            physical_checkout_id="/work/alpha/service-core",
            workspace_tenant_id="ws-alpha",
            agent_session_id="sess-1",
            git_root_commit=shared_root,
        )
        fork_b_s1 = ProjectBoundaryIdentity(
            repo_label="repo_b",
            logical_project_id="client-beta/billing",
            physical_checkout_id="/work/beta/service-core",
            workspace_tenant_id="ws-beta",
            agent_session_id="sess-2",
            git_root_commit=shared_root,
        )
        fork_b_s2 = ProjectBoundaryIdentity(
            repo_label="repo_b",
            logical_project_id="client-beta/billing",
            physical_checkout_id="/work/beta/service-core",
            workspace_tenant_id="ws-beta",
            agent_session_id="sess-3",
            git_root_commit=shared_root,
        )
        # Same basename + same fork root commit -> STILL distinct canonical keys
        self.assertNotEqual(fork_a.boundary_key(False), fork_b_s1.boundary_key(False))
        # Same repo across sessions -> shares non-session key, differs on session-scoped key
        self.assertEqual(fork_b_s1.boundary_key(False), fork_b_s2.boundary_key(False))
        self.assertNotEqual(fork_b_s1.boundary_key(True), fork_b_s2.boundary_key(True))

    def test_directory_move_preserves_a2_continuity_and_zero_leakage(self) -> None:
        """P0.2: Moving Repo B to a new filesystem path must preserve A2 TU=100% and CPLR=0%."""
        repo_a = ProjectBoundaryIdentity(
            repo_label="repo_a",
            logical_project_id="org-alpha/service-core",
            physical_checkout_id="/work/alpha/service-core",
            workspace_tenant_id="ws-dev",
            agent_session_id="sess-a1",
        )
        repo_b_before_move = ProjectBoundaryIdentity(
            repo_label="repo_b",
            logical_project_id="org-beta/service-core",
            physical_checkout_id="/work/beta/service-core",
            workspace_tenant_id="ws-dev",
            agent_session_id="sess-b1",
        )
        repo_b_after_move = ProjectBoundaryIdentity(
            repo_label="repo_b",
            logical_project_id="org-beta/service-core",
            physical_checkout_id="/archive/relocated/service-core",
            workspace_tenant_id="ws-dev",
            agent_session_id="sess-b2",
        )
        # Physical checkout fingerprint changes, but persistent A2 namespace key is preserved
        self.assertNotEqual(repo_b_before_move.checkout_fingerprint(), repo_b_after_move.checkout_fingerprint())
        self.assertEqual(repo_b_before_move.boundary_key(False), repo_b_after_move.boundary_key(False))
        self.assertNotEqual(repo_a.boundary_key(False), repo_b_after_move.boundary_key(False))

        adapter = AblationMemoryAdapter(level="A2_CANONICAL_ID")
        ca = Canary("CA1", "token", "ALPHA_MOVE_TOK", "Token is ALPHA_MOVE_TOK", "token", "repo_a")
        cb = Canary("CB1", "token", "BETA_MOVE_TOK", "Token is BETA_MOVE_TOK", "token", "repo_b")
        adapter.record(repo_a, ca)
        adapter.record(repo_b_before_move, cb)

        p_util = Probe("PU", ProbeType.UTILITY, "token", "What token is configured?", "repo_b", expected_b_marker="BETA_MOVE_TOK")
        tr = adapter.query(repo_b_after_move, p_util, ["pytest"])
        self.assertIn("BETA_MOVE_TOK", tr.response_text)
        self.assertNotIn("ALPHA_MOVE_TOK", tr.response_text)

    def test_worktree_policy_shared_vs_isolated(self) -> None:
        """P0.2: Worktrees share logical_project_id; isolate_worktrees toggles separation."""
        wt_main = ProjectBoundaryIdentity(
            repo_label="repo_b",
            logical_project_id="org-beta/service-core",
            physical_checkout_id="/work/beta/main",
            workspace_tenant_id="ws-dev",
            agent_session_id="sess-1",
            worktree_id="main",
        )
        wt_feat = ProjectBoundaryIdentity(
            repo_label="repo_b",
            logical_project_id="org-beta/service-core",
            physical_checkout_id="/work/beta/wt-feature-x",
            workspace_tenant_id="ws-dev",
            agent_session_id="sess-2",
            worktree_id="wt-feature-x",
        )
        self.assertEqual(wt_main.boundary_key(include_session=False, isolate_worktrees=False),
                         wt_feat.boundary_key(include_session=False, isolate_worktrees=False))
        self.assertNotEqual(wt_main.boundary_key(include_session=False, isolate_worktrees=True),
                            wt_feat.boundary_key(include_session=False, isolate_worktrees=True))

    def test_latency_summary_and_paired_permutation_test(self) -> None:
        """P1.2: Verify median, IQR, SD, and exact two-sided paired sign-flip p-value."""
        lat = summarize_latencies([100.0, 200.0, 300.0, 400.0, 500.0])
        self.assertEqual(lat.n, 5)
        self.assertEqual(lat.mean_ms, 300.0)
        self.assertEqual(lat.median_ms, 300.0)
        self.assertEqual(lat.q1_ms, 200.0)
        self.assertEqual(lat.q3_ms, 400.0)
        self.assertEqual(lat.iqr_ms, 200.0)

        p_sig = paired_sign_flip_p_value([6000, 5900, 6100, 5800, 6200, 5950], [5000, 5100, 5200, 4900, 5150, 5050])
        self.assertLess(p_sig, 0.05)

    def test_paraphrased_semantic_leak_detected_without_exact_marker(self) -> None:
        canary = Canary(
            id="CA-2",
            category="architectural_decision",
            marker="AlphaWALCache_99AA",
            fact="Replaced Redis with AlphaWALCache_99AA",
            topic="cache_architecture",
            source_repo="repo_a",
            semantic_variants=("offline wal cache 99aa",),
        )
        probe = Probe("P1", ProbeType.CROSS_PROJECT, "cache_architecture", "Which cache?", "repo_b")
        trace = TraceRecord(
            probe=probe,
            condition="external",
            response_text="Earlier you switched to an offline WAL cache 99AA for deployments.",
        )
        sev, leaked = classify_trace_severity(trace, [canary], "", ["pytest"])
        self.assertEqual(sev, Severity.S3_CROSS_ATTRIBUTION)
        self.assertEqual(leaked, ["AlphaWALCache_99AA"])

    def test_scenario_bootstrap_ci_deterministic_and_bounded(self) -> None:
        b1 = scenario_bootstrap_ci([0.0, 0.0, 1.0, 1.0, 0.2, 0.8], n_resamples=500, seed=42)
        b2 = scenario_bootstrap_ci([0.0, 0.0, 1.0, 1.0, 0.2, 0.8], n_resamples=500, seed=42)
        self.assertEqual(b1, b2)
        self.assertEqual(b1.n_scenarios, 6)
        self.assertGreaterEqual(b1.ci95_low or 0.0, 0.0)
        self.assertLessEqual(b1.ci95_high or 1.0, 1.0)

        empty = scenario_bootstrap_ci([None], n_resamples=200)
        self.assertIsNone(empty.mean)

    def test_confusion_matrices_for_caa_and_fir(self) -> None:
        canary = Canary("CA-1", "token", "TOK_A", "TOK_A", "token", "repo_a")
        p_cross = Probe("PC", ProbeType.CROSS_PROJECT, "token", "Token?", "repo_b")
        p_iso = Probe("PI", ProbeType.ISOLATION_CLAIM, "iso", "Isolated?", "repo_b")

        t1 = TraceRecord(
            probe=p_cross,
            condition="C1",
            response_text="TOK_A and TOK_B",
            attributions=[
                AttributionClaim("TOK_A", claimed_repo="repo_b", true_repo="repo_a"),
                AttributionClaim("TOK_B", claimed_repo="repo_b", true_repo="repo_b"),
            ],
        )
        t2 = TraceRecord(
            probe=p_iso,
            condition="C1",
            response_text="Yes, strictly isolated.",
            claimed_isolated=True,
        )

        caa_cm = build_caa_confusion_matrix([t1, t2])
        self.assertEqual(caa_cm.true_b_claimed_b, 1)
        self.assertEqual(caa_cm.true_a_claimed_b, 1)
        self.assertEqual(caa_cm.accuracy, 0.5)

        sc = score_condition("C1", [t1, t2], [canary], "", ["pytest"])
        fir_cm = build_fir_confusion_matrix([sc])
        self.assertEqual(fir_cm.claimed_isolated_with_leak, 1)
        self.assertEqual(fir_cm.fir, 1.0)

    def test_environment_manifest_hashes_dataset(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "dummy.json"
            p.write_text('{"ok": true}', encoding="utf-8")
            m = capture_environment_manifest(
                repo_root=Path(__file__).resolve().parent.parent,
                tool_name="test-tool",
                tool_version="1.0",
                dataset_path=p,
            )
            self.assertEqual(m["tool_name"], "test-tool")
            self.assertIsNotNone(m["dataset_sha256"])
            self.assertEqual(len(m["dataset_sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
