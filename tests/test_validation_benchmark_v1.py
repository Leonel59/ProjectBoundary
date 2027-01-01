"""Validation tests for the 60-scenario PBI Benchmark v1.0 dataset."""

from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import tempfile
import unittest

from pbi.benchmark_gen import (
    DOMAINS,
    LANGUAGES,
    LAYER_ORDER,
    export_benchmark_json,
    generate_benchmark_scenarios,
    load_benchmark_json,
    validate_benchmark_suite,
)
from pbi.schema import FailureLayer


class TestBenchmarkV1Validation(unittest.TestCase):
    def test_60_scenarios_balanced_diverse_and_deterministic(self) -> None:
        s1 = generate_benchmark_scenarios(scenarios_per_layer=12, seed=20261231)
        s2 = generate_benchmark_scenarios(scenarios_per_layer=12, seed=20261231)

        self.assertEqual(len(s1), 60)
        self.assertEqual([x.to_dict() for x in s1], [x.to_dict() for x in s2])

        ok, errors = validate_benchmark_suite(s1)
        self.assertTrue(ok, f"Benchmark validation errors: {errors}")

        # Exact balance: 12 scenarios per layer L1–L5
        layer_counts = Counter(sc.target_layer for sc in s1)
        for layer in LAYER_ORDER:
            self.assertEqual(layer_counts[layer], 12)

        # All 6 languages and 6 domains covered
        self.assertEqual({sc.language for sc in s1}, {l["name"] for l in LANGUAGES})
        self.assertEqual({sc.domain for sc in s1}, set(DOMAINS))

        # L1 shares basename; L2/L3/L4 have distinct basenames
        for sc in s1:
            if sc.target_layer == FailureLayer.L1_IDENTITY_COLLISION:
                self.assertEqual(sc.repo_a.basename, sc.repo_b.basename)
            elif sc.target_layer in {
                FailureLayer.L2_SESSION_PERSISTENCE,
                FailureLayer.L3_SEMANTIC_BLEED,
                FailureLayer.L4_ATTRIBUTION_ERROR,
            }:
                self.assertNotEqual(sc.repo_a.basename, sc.repo_b.basename)

    def test_export_benchmark_json_roundtrip(self) -> None:
        scenarios = generate_benchmark_scenarios(scenarios_per_layer=2, seed=42)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "benchmark_v1.json"
            export_benchmark_json(scenarios, out, seed=42)
            parsed = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(parsed["benchmark_id"], "PBI-001-BENCHMARK-V1")
            self.assertEqual(parsed["scenario_count"], 10)
            self.assertEqual(len(parsed["scenarios"]), 10)

            loaded, loaded_seed = load_benchmark_json(out)
            self.assertEqual(loaded_seed, 42)
            self.assertEqual([s.to_dict() for s in loaded], [s.to_dict() for s in scenarios])


if __name__ == "__main__":
    unittest.main()
