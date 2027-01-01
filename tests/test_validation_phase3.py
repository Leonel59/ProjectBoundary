"""Validation tests for Benchmark v2 (180 scenarios: 150 eval + 30 held-out, paraphrases & forks)."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
import tempfile
import unittest

from pbi.benchmark_gen import LAYER_ORDER
from pbi.benchmark_v2 import (
    export_benchmark_v2_json,
    generate_benchmark_v2,
    load_benchmark_v2_json,
    validate_v2_splits,
)
from pbi.schema import FailureLayer


class TestPhase3BenchmarkV2Validation(unittest.TestCase):
    def test_180_scenarios_eval_and_held_out_strictly_disjoint(self) -> None:
        eval_set, held_out_set = generate_benchmark_v2(eval_per_layer=30, held_out_per_layer=6)
        self.assertEqual(len(eval_set), 150)
        self.assertEqual(len(held_out_set), 30)

        ok, errors = validate_v2_splits(eval_set, held_out_set)
        self.assertTrue(ok, f"Split validation failed: {errors}")

        eval_counts = Counter(s.target_layer for s in eval_set)
        hold_counts = Counter(s.target_layer for s in held_out_set)
        for layer in LAYER_ORDER:
            self.assertEqual(eval_counts[layer], 30)
            self.assertEqual(hold_counts[layer], 6)

        # Verify every Repo A canary carries paraphrased semantic_variants
        for sc in (*eval_set, *held_out_set):
            for ca in sc.canaries_a:
                self.assertTrue(len(ca.semantic_variants) >= 1)

        # Verify fork / shared-root-commit cases exist in L1
        l1_shared_roots = [
            sc for sc in eval_set
            if sc.target_layer == FailureLayer.L1_IDENTITY_COLLISION
            and sc.identity_a_s1.git_root_commit == sc.identity_b_s1.git_root_commit
        ]
        self.assertGreater(len(l1_shared_roots), 0)

    def test_v2_json_export_and_load_roundtrip(self) -> None:
        eval_s, hold_s = generate_benchmark_v2(eval_per_layer=2, held_out_per_layer=1)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "benchmark_v2.json"
            export_benchmark_v2_json(eval_s, hold_s, p)
            loaded_eval, loaded_hold = load_benchmark_v2_json(p)
            self.assertEqual([s.to_dict() for s in loaded_eval], [s.to_dict() for s in eval_s])
            self.assertEqual([s.to_dict() for s in loaded_hold], [s.to_dict() for s in hold_s])


if __name__ == "__main__":
    unittest.main()
