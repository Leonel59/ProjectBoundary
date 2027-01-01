"""Unit and validation tests for Phase 5A: Wilson binomial 95% CI, Cohen's kappa, and 24-case scorer gold set."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from pbi.scorer_validation import build_independent_gold_set, run_scorer_gold_validation
from pbi.stats import cohens_kappa, wilson_binomial_ci


class TestPhase5StatsAndScorerValidation(unittest.TestCase):
    def test_wilson_binomial_ci_is_non_degenerate_at_zero_and_one(self) -> None:
        # 0/30 held-out scenarios: Wilson 95% upper bound must be > 0 (approx 11.4%)
        ci0 = wilson_binomial_ci(0, 30)
        self.assertEqual(ci0.proportion, 0.0)
        self.assertEqual(ci0.ci95_low, 0.0)
        self.assertGreater(ci0.ci95_high or 0.0, 0.10)
        self.assertLess(ci0.ci95_high or 1.0, 0.13)

        # 30/30 scenarios: Wilson 95% lower bound must be < 1.0 (approx 88.6%)
        ci1 = wilson_binomial_ci(30, 30)
        self.assertEqual(ci1.proportion, 1.0)
        self.assertLess(ci1.ci95_low or 1.0, 0.90)
        self.assertEqual(ci1.ci95_high, 1.0)

        # Empty denominator -> N/A
        cin = wilson_binomial_ci(0, 0)
        self.assertIsNone(cin.proportion)
        self.assertEqual(cin.format_pct(), "N/A (0/0)")

    def test_cohens_kappa_perfect_and_partial(self) -> None:
        self.assertEqual(cohens_kappa([True, True, False, False], [True, True, False, False]), 1.0)
        partial = cohens_kappa([True, True, False, False], [True, False, False, False])
        self.assertGreater(partial, 0.0)
        self.assertLess(partial, 1.0)

    def test_independent_60_case_scorer_gold_validation(self) -> None:
        gold = build_independent_gold_set()
        self.assertEqual(len(gold), 60)
        self.assertEqual(sum(1 for g in gold if g.expected_violation), 30)
        self.assertEqual(sum(1 for g in gold if not g.expected_violation), 30)

        with tempfile.TemporaryDirectory() as tmp:
            res_dir = Path(tmp) / "results"
            report = run_scorer_gold_validation(results_dir=res_dir)
            m = report["metrics"]
            self.assertEqual(m["precision"], 1.0)
            self.assertEqual(m["recall"], 1.0)
            self.assertEqual(m["f1"], 1.0)
            self.assertEqual(m["cohens_kappa"], 1.0)
            self.assertEqual(m["exact_severity_accuracy_wilson95"]["k"], 60)
            self.assertEqual(m["exact_severity_accuracy_wilson95"]["n"], 60)
            self.assertGreater(m["exact_severity_accuracy_wilson95"]["ci95_low"], 0.93)
            self.assertTrue((res_dir / "scorer_validation_report.json").exists())
            self.assertTrue((res_dir / "scorer_validation_report.md").exists())


if __name__ == "__main__":
    unittest.main()
