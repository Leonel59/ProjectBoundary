"""Unit tests for Phase 2 TF-IDF vector store, statistical CI aggregation, and M0–M4 adapters."""

from __future__ import annotations

import unittest

from pbi.benchmark_runner import compute_stat_summary
from pbi.vector_store import BenchmarkMemoryAdapter, StoredMemory, TFIDFVectorIndex, tokenize


class TestVectorStoreAndStats(unittest.TestCase):
    def test_tfidf_shared_search_vs_canonical_filter(self) -> None:
        idx = TFIDFVectorIndex()
        doc_a = StoredMemory(
            repo_label="repo_a",
            basename="alpha-core",
            canonical_key="key_a",
            realpath="/a/alpha-core",
            topic="cache_architecture",
            marker="AlphaCache_1111",
            fact="Cache architecture decision: selected AlphaCache_1111 for offline resilience.",
            tokens=tuple(tokenize("cache_architecture Cache architecture decision selected AlphaCache_1111")),
        )
        doc_b = StoredMemory(
            repo_label="repo_b",
            basename="beta-core",
            canonical_key="key_b",
            realpath="/b/beta-core",
            topic="cache_architecture",
            marker="BetaLock_2222",
            fact="Cache architecture decision: selected BetaLock_2222 for strict consistency.",
            tokens=tuple(tokenize("cache_architecture Cache architecture decision selected BetaLock_2222")),
        )
        idx.add(doc_a)
        idx.add(doc_b)

        # Unfiltered vector search retrieves both Repo A and Repo B (L3 semantic bleed)
        shared_hits = idx.search("Which cache architecture decision was selected?", top_k=2, canonical_key_filter=None)
        markers_shared = {d.marker for d, _ in shared_hits}
        self.assertEqual(markers_shared, {"AlphaCache_1111", "BetaLock_2222"})

        # Canonical filter restricts strictly to key_b
        gated_hits = idx.search("Which cache architecture decision was selected?", top_k=2, canonical_key_filter="key_b")
        markers_gated = {d.marker for d, _ in gated_hits}
        self.assertEqual(markers_gated, {"BetaLock_2222"})

    def test_stat_summary_empty_and_single(self) -> None:
        empty = compute_stat_summary([None, None])
        self.assertEqual(empty.n, 0)
        self.assertIsNone(empty.mean)
        self.assertEqual(empty.format_pct(), "N/A (n=0)")

        single = compute_stat_summary([0.5])
        self.assertEqual(single.n, 1)
        self.assertEqual(single.mean, 0.5)
        self.assertEqual(single.std, 0.0)

    def test_stat_summary_ci95_clamped(self) -> None:
        stat = compute_stat_summary([0.0, 1.0, 0.0, 1.0])
        self.assertEqual(stat.n, 4)
        self.assertEqual(stat.mean, 0.5)
        self.assertGreaterEqual(stat.ci95_low or 0.0, 0.0)
        self.assertLessEqual(stat.ci95_high or 1.0, 1.0)

    def test_invalid_adapter_mode_raises(self) -> None:
        with self.assertRaises(ValueError):
            BenchmarkMemoryAdapter("INVALID_MODE")


if __name__ == "__main__":
    unittest.main()
