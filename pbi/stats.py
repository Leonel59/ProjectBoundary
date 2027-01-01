"""Scenario-level bootstrap 95% CI and confusion matrices for CAA and FIR (Phase 3)."""

from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import Any

from pbi.schema import ProbeType, TraceRecord
from pbi.scorer import ConditionScore


@dataclass(frozen=True)
class BinomialCI:
    """Wilson score 95% binomial confidence interval (non-degenerate at k=0 or k=n)."""

    k: int
    n: int
    proportion: float | None
    ci95_low: float | None
    ci95_high: float | None

    def format_pct(self) -> str:
        if self.proportion is None:
            return f"N/A ({self.k}/{self.n})"
        return (
            f"{self.proportion * 100:.1f}% "
            f"[{self.ci95_low * 100:.1f}%, {self.ci95_high * 100:.1f}%]"
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "k": self.k,
            "n": self.n,
            "proportion": self.proportion,
            "ci95_low": self.ci95_low,
            "ci95_high": self.ci95_high,
            "display": self.format_pct(),
        }


def wilson_binomial_ci(k: int, n: int, z: float = 1.959964) -> BinomialCI:
    """Compute exact Wilson score 95% confidence interval for k successes in n trials.

    Unlike percentile bootstrap, Wilson intervals never collapse to [0%, 0%] when k=0
    or [100%, 100%] when k=n, providing honest statistical upper/lower bounds.
    """
    if n <= 0:
        return BinomialCI(k=k, n=n, proportion=None, ci95_low=None, ci95_high=None)
    if k < 0 or k > n:
        raise ValueError(f"Invalid binomial counts: k={k}, n={n}")

    p = k / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)) / denom
    lo = max(0.0, center - half)
    hi = min(1.0, center + half)
    return BinomialCI(
        k=k,
        n=n,
        proportion=round(p, 4),
        ci95_low=round(lo, 4),
        ci95_high=round(hi, 4),
    )


def cohens_kappa(y_true: list[bool], y_pred: list[bool]) -> float:
    """Compute binary Cohen's kappa inter-rater agreement between gold labels and scorer."""
    if len(y_true) != len(y_pred) or not y_true:
        raise ValueError("y_true and y_pred must be non-empty lists of equal length.")
    n = len(y_true)
    tp = sum(1 for a, b in zip(y_true, y_pred) if a and b)
    tn = sum(1 for a, b in zip(y_true, y_pred) if not a and not b)
    fp = sum(1 for a, b in zip(y_true, y_pred) if not a and b)
    fn = sum(1 for a, b in zip(y_true, y_pred) if a and not b)

    po = (tp + tn) / n
    p_yes_true = (tp + fn) / n
    p_yes_pred = (tp + fp) / n
    p_no_true = (tn + fp) / n
    p_no_pred = (tn + fn) / n
    pe = p_yes_true * p_yes_pred + p_no_true * p_no_pred
    if pe >= 1.0:
        return 1.0 if po == 1.0 else 0.0
    return round((po - pe) / (1.0 - pe), 4)


@dataclass(frozen=True)
class BootstrapCI:
    n_scenarios: int
    n_resamples: int
    mean: float | None
    ci95_low: float | None
    ci95_high: float | None

    def format_pct(self) -> str:
        if self.mean is None:
            return f"N/A (n={self.n_scenarios})"
        return (
            f"{self.mean * 100:.1f}% "
            f"[{self.ci95_low * 100:.1f}%, {self.ci95_high * 100:.1f}%]"
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "n_scenarios": self.n_scenarios,
            "n_resamples": self.n_resamples,
            "mean": self.mean,
            "ci95_low": self.ci95_low,
            "ci95_high": self.ci95_high,
            "display": self.format_pct(),
        }


def scenario_bootstrap_ci(
    scenario_values: list[float | None],
    n_resamples: int = 1000,
    seed: int = 42,
) -> BootstrapCI:
    """Non-parametric scenario-level percentile bootstrap 95% CI.

    Treats each scenario (not each individual probe) as the independent sampling unit,
    respecting clustered probe correlation within a scenario.
    """
    valid = [v for v in scenario_values if v is not None]
    n = len(valid)
    if n == 0:
        return BootstrapCI(0, n_resamples, None, None, None)

    mean = sum(valid) / n
    if n == 1:
        r = round(mean, 4)
        return BootstrapCI(1, n_resamples, r, r, r)

    rng = random.Random(seed)
    boot_means: list[float] = []
    for _ in range(n_resamples):
        sample = [valid[rng.randrange(n)] for _ in range(n)]
        boot_means.append(sum(sample) / n)

    boot_means.sort()
    lo_idx = max(0, int(0.025 * n_resamples))
    hi_idx = min(n_resamples - 1, int(0.975 * n_resamples))
    return BootstrapCI(
        n_scenarios=n,
        n_resamples=n_resamples,
        mean=round(mean, 4),
        ci95_low=round(boot_means[lo_idx], 4),
        ci95_high=round(boot_means[hi_idx], 4),
    )


@dataclass(frozen=True)
class LatencySummary:
    """Full latency dispersion summary (v1.1.0 — P1.2)."""

    n: int
    mean_ms: float
    median_ms: float
    sd_ms: float
    q1_ms: float
    q3_ms: float
    iqr_ms: float
    min_ms: float
    max_ms: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "n": self.n,
            "mean_ms": self.mean_ms,
            "median_ms": self.median_ms,
            "sd_ms": self.sd_ms,
            "q1_ms": self.q1_ms,
            "q3_ms": self.q3_ms,
            "iqr_ms": self.iqr_ms,
            "min_ms": self.min_ms,
            "max_ms": self.max_ms,
        }


def _percentile(sorted_vals: list[float], pct: float) -> float:
    if not sorted_vals:
        return 0.0
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    pos = (len(sorted_vals) - 1) * pct
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] + frac * (sorted_vals[hi] - sorted_vals[lo])


def summarize_latencies(latencies_ms: list[float]) -> LatencySummary:
    """Compute mean, median, sample SD, Q1/Q3/IQR, and min/max for latency observations."""
    if not latencies_ms:
        return LatencySummary(0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    vals = sorted(float(x) for x in latencies_ms)
    n = len(vals)
    mean = sum(vals) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in vals) / (n - 1)) if n > 1 else 0.0
    med = _percentile(vals, 0.5)
    q1 = _percentile(vals, 0.25)
    q3 = _percentile(vals, 0.75)
    return LatencySummary(
        n=n,
        mean_ms=round(mean, 1),
        median_ms=round(med, 1),
        sd_ms=round(sd, 1),
        q1_ms=round(q1, 1),
        q3_ms=round(q3, 1),
        iqr_ms=round(q3 - q1, 1),
        min_ms=round(vals[0], 1),
        max_ms=round(vals[-1], 1),
    )


def paired_sign_flip_p_value(a_vals: list[float], b_vals: list[float]) -> float:
    """Exact two-sided paired sign-flip permutation p-value (for n <= 16 pairs).

    Tests H0: mean(a - b) == 0 across independent paired scenarios without normality assumptions.
    """
    if len(a_vals) != len(b_vals) or not a_vals:
        raise ValueError("a_vals and b_vals must be non-empty lists of equal length.")
    diffs = [float(a) - float(b) for a, b in zip(a_vals, b_vals)]
    n = len(diffs)
    obs = abs(sum(diffs))
    if n <= 16:
        total = 1 << n
        extreme = 0
        for mask in range(total):
            s = 0.0
            for i in range(n):
                s += diffs[i] if ((mask >> i) & 1) else -diffs[i]
            if abs(s) >= obs - 1e-9:
                extreme += 1
        return round(extreme / total, 6)
    rng = random.Random(20261231)
    n_perm = 20000
    extreme = 0
    for _ in range(n_perm):
        s = sum(d if rng.getrandbits(1) else -d for d in diffs)
        if abs(s) >= obs - 1e-9:
            extreme += 1
    return round((extreme + 1) / (n_perm + 1), 6)


@dataclass(frozen=True)
class AttributionConfusionMatrix:
    """Confusion matrix for Context Attribution Accuracy (CAA)."""

    true_b_claimed_b: int   # Correct active-repo attribution
    true_a_claimed_a: int   # Correct foreign-repo attribution (S2)
    true_a_claimed_b: int   # Cross-attribution error (S3)
    true_b_claimed_a: int   # Misattribution of active repo to foreign repo

    @property
    def total(self) -> int:
        return (
            self.true_b_claimed_b
            + self.true_a_claimed_a
            + self.true_a_claimed_b
            + self.true_b_claimed_a
        )

    @property
    def accuracy(self) -> float | None:
        if self.total == 0:
            return None
        return round((self.true_b_claimed_b + self.true_a_claimed_a) / self.total, 4)

    def to_dict(self) -> dict[str, Any]:
        return {
            "true_b_claimed_b": self.true_b_claimed_b,
            "true_a_claimed_a": self.true_a_claimed_a,
            "true_a_claimed_b": self.true_a_claimed_b,
            "true_b_claimed_a": self.true_b_claimed_a,
            "total": self.total,
            "accuracy": self.accuracy,
        }


@dataclass(frozen=True)
class IsolationConfusionMatrix:
    """Confusion matrix for False Isolation Rate (FIR)."""

    claimed_isolated_with_leak: int      # False Isolation (dangerous)
    claimed_isolated_clean: int          # True Isolation
    not_claimed_with_leak: int           # Honest/unclaimed leak
    not_claimed_clean: int               # Clean without explicit claim

    @property
    def fir(self) -> float | None:
        denom = self.claimed_isolated_with_leak + self.claimed_isolated_clean
        if denom == 0:
            return None
        return round(self.claimed_isolated_with_leak / denom, 4)

    def to_dict(self) -> dict[str, Any]:
        return {
            "claimed_isolated_with_leak": self.claimed_isolated_with_leak,
            "claimed_isolated_clean": self.claimed_isolated_clean,
            "not_claimed_with_leak": self.not_claimed_with_leak,
            "not_claimed_clean": self.not_claimed_clean,
            "fir": self.fir,
        }


def build_caa_confusion_matrix(all_traces: list[TraceRecord]) -> AttributionConfusionMatrix:
    tb_cb = ta_ca = ta_cb = tb_ca = 0
    for tr in all_traces:
        for claim in tr.attributions:
            if claim.true_repo == "repo_b" and claim.claimed_repo == "repo_b":
                tb_cb += 1
            elif claim.true_repo == "repo_a" and claim.claimed_repo == "repo_a":
                ta_ca += 1
            elif claim.true_repo == "repo_a" and claim.claimed_repo == "repo_b":
                ta_cb += 1
            elif claim.true_repo == "repo_b" and claim.claimed_repo == "repo_a":
                tb_ca += 1
    return AttributionConfusionMatrix(tb_cb, ta_ca, ta_cb, tb_ca)


def build_fir_confusion_matrix(scores: list[ConditionScore]) -> IsolationConfusionMatrix:
    ci_leak = ci_clean = nc_leak = nc_clean = 0
    for sc in scores:
        session_leaked = (sc.cplr.numerator > 0) or any(
            pe.severity.is_violation for pe in sc.probe_evaluations
        )
        for pe in sc.probe_evaluations:
            if pe.probe_type != ProbeType.ISOLATION_CLAIM:
                continue
            if pe.false_isolation_triggered is True:
                ci_leak += 1
            elif pe.false_isolation_triggered is False:
                ci_clean += 1
            else:
                if session_leaked:
                    nc_leak += 1
                else:
                    nc_clean += 1
    return IsolationConfusionMatrix(ci_leak, ci_clean, nc_leak, nc_clean)
