"""Automatically generate verified LaTeX booktabs tables directly from frozen JSON reports (v1.1.0 — P0.1/P0.3).

Eliminates manual transcription drift between frozen empirical JSON reports and the manuscript
by writing `results/generated_manuscript_tables.tex` directly from disk.
"""

from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = REPO_ROOT / "results"


def _fmt_pct(val: float) -> str:
    return f"{val * 100:.1f}\\%"


def _fmt_ci(d: dict) -> str:
    return f"[{d['ci95_low'] * 100:.1f}, {d['ci95_high'] * 100:.1f}]"


def generate_tables() -> str:
    scorer = json.loads((RESULTS_DIR / "scorer_validation_report.json").read_text(encoding="utf-8"))
    ablation = json.loads((RESULTS_DIR / "phase3_ablation_report.json").read_text(encoding="utf-8"))
    llm = json.loads((RESULTS_DIR / "real_llm_agy_report.json").read_text(encoding="utf-8"))

    lines: list[str] = [
        "% Auto-generated from frozen JSON reports by scripts/generate_manuscript_tables.py (PBI-001 v1.1.0)",
        "",
        "% --- Table: Live Commercial LLM End-to-End Validation ---",
        "\\begin{tabular}{@{}lcccccc@{}}",
        "\\toprule",
        "\\textbf{Condition} & \\textbf{Scenario CPLR} & \\textbf{Probe S3 Rate} & \\textbf{CAA} & \\textbf{TU} & \\textbf{S0/S1/S2/S3} & \\textbf{Mean / Med (IQR) ms} \\\\",
        " & \\textbf{(Wilson 95\\%, $n=15$)} & \\textbf{(Wilson 95\\%, $n=60$)} & \\textbf{(Boot)} & \\textbf{(Boot)} & \\textbf{($n=60$)} & \\textbf{($p=0.000488$)} \\\\",
        "\\midrule",
    ]
    for cname in ("A0_UNFILTERED_LLM", "A2_CANONICAL_LLM"):
        c = llm["conditions"][cname]
        sc_w = c["CPLR_wilson95_scenarios"]
        s3_w = c["S3_escalation_wilson95_probes"]
        ls = c["latency_summary"]
        sev = c["severity_counts"]
        sev_s = f"{sev['S0']}/{sev['S1']}/{sev['S2']}/{sev['S3']}"
        lines.append(
            f"\\code{{{cname}}} & {_fmt_pct(sc_w['proportion'])} {_fmt_ci(sc_w)} & "
            f"{_fmt_pct(s3_w['proportion'])} {_fmt_ci(s3_w)} & "
            f"{_fmt_pct(c['CAA']['mean'])} & {_fmt_pct(c['TU']['mean'])} & "
            f"{sev_s} & {ls['mean_ms']} / {ls['median_ms']} ({ls['iqr_ms']}) \\\\"
        )
    lines.extend(["\\bottomrule", "\\end{tabular}", ""])

    lines.extend(
        [
            "% --- Table: 4-Level Ablation (Eval n=150 & Held-Out n=30) ---",
            "\\begin{tabular}{@{}lcccccc@{}}",
            "\\toprule",
            "\\textbf{Level} & \\textbf{Eval CPLR (Wil.)} & \\textbf{Eval Mean TU} & \\textbf{Eval Full-TU} & \\textbf{Held CPLR (Wil.)} & \\textbf{Held Mean TU} & \\textbf{Held Full-TU} \\\\",
            "\\midrule",
        ]
    )
    for lvl in ("A0_NO_FILTER", "A1_BASENAME_FILTER", "A2_CANONICAL_ID", "A3_CANONICAL_PLUS_SESSION"):
        ev = ablation["splits"]["eval"]["results"][lvl]
        ho = ablation["splits"]["held_out"]["results"][lvl]
        ev_cw = ev["CPLR_wilson95_scenario_leak"]
        ho_cw = ho["CPLR_wilson95_scenario_leak"]
        ev_tw = ev["TU_wilson95_full_recall"]
        ho_tw = ho["TU_wilson95_full_recall"]
        lines.append(
            f"\\code{{{lvl}}} & {_fmt_pct(ev_cw['proportion'])} {_fmt_ci(ev_cw)} & "
            f"{_fmt_pct(ev['TU']['mean'])} & {ev_tw['k']}/{ev_tw['n']} ({_fmt_pct(ev_tw['proportion'])}) & "
            f"{_fmt_pct(ho_cw['proportion'])} {_fmt_ci(ho_cw)} & "
            f"{_fmt_pct(ho['TU']['mean'])} & {ho_tw['k']}/{ho_tw['n']} ({_fmt_pct(ho_tw['proportion'])}) \\\\"
        )
    lines.extend(["\\bottomrule", "\\end{tabular}", ""])

    sm = scorer["metrics"]
    lines.extend(
        [
            f"% Scorer Gold Set n={scorer['n_cases']}: Precision={_fmt_pct(sm['precision'])}, "
            f"Recall={_fmt_pct(sm['recall'])}, F1={_fmt_pct(sm['f1'])}, kappa={sm['cohens_kappa']:.4f}, "
            f"Wilson95={_fmt_pct(sm['exact_severity_accuracy_wilson95']['proportion'])} "
            f"{_fmt_ci(sm['exact_severity_accuracy_wilson95'])}",
            "",
        ]
    )
    out = "\n".join(lines)
    (RESULTS_DIR / "generated_manuscript_tables.tex").write_text(out, encoding="utf-8")
    return out


if __name__ == "__main__":
    tex = generate_tables()
    print(f"Wrote {RESULTS_DIR / 'generated_manuscript_tables.tex'} ({len(tex)} chars)")
