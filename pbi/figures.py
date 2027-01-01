"""Zero-dependency publication-ready vector SVG figure generator for PBI-001 Phase 4.

Generates 3 crisp, print-safe SVG figures directly from `build_master_synthesis()`:
  1. fig1_triad_cplr_vs_tu.svg  — Real-World 3-Paradigm CPLR vs Task Utility comparison
  2. fig2_ablation_pareto.svg   — 4-Level Mitigation Ablation (A0–A3, n=150) with 95% Boot CI
  3. fig3_severity_breakdown.svg — Mem0 v2.2.1 S1 Silent vs S3 Cross-Attribution breakdown
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape


def generate_fig1_triad_cplr_vs_tu(synth: dict[str, Any], out_path: Path) -> Path:
    """Grouped horizontal bar chart comparing CPLR (red) vs TU (emerald) across the 3 real tools."""
    rows = synth["triad_rows"]
    w, row_h = 860, 44
    top_pad, left_pad, right_pad, bot_pad = 84, 285, 70, 56
    h = top_pad + len(rows) * row_h + bot_pad
    chart_w = w - left_pad - right_pad

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="PBI-001 Cross-Paradigm CPLR vs TU">',
        f'<rect width="{w}" height="{h}" fill="#FFFFFF"/>',
        '<text x="24" y="34" font-family="Inter, Segoe UI, sans-serif" font-size="16" font-weight="700" fill="#09181B">Figure 1. Cross-Paradigm Empirical Audit: Leakage (CPLR) vs. Task Utility (TU)</text>',
        '<text x="24" y="54" font-family="Inter, Segoe UI, sans-serif" font-size="11.5" fill="#4C6267">Live evaluation of unmodified claude-mem v18.4.0, mem0ai v2.2.1, and @modelcontextprotocol/server-memory v2.2.4</text>',
        # Legend
        f'<rect x="{w - 255}" y="22" width="12" height="12" fill="#DC2626" rx="2"/>',
        f'<text x="{w - 238}" y="32" font-family="Inter, sans-serif" font-size="11" fill="#09181B">CPLR (Lower is safer)</text>',
        f'<rect x="{w - 255}" y="40" width="12" height="12" fill="#059669" rx="2"/>',
        f'<text x="{w - 238}" y="50" font-family="Inter, sans-serif" font-size="11" fill="#09181B">TU (Higher is better)</text>',
    ]

    # Grid lines 0..100%
    for pct in (0, 25, 50, 75, 100):
        x = left_pad + (pct / 100.0) * chart_w
        parts.append(f'<line x1="{x:.1f}" y1="{top_pad - 8}" x2="{x:.1f}" y2="{h - bot_pad + 4}" stroke="#E2E8F0" stroke-width="1"/>')
        parts.append(f'<text x="{x:.1f}" y="{h - bot_pad + 22}" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" fill="#4C6267">{pct}%</text>')

    for idx, r in enumerate(rows):
        y = top_pad + idx * row_h
        if idx in (3, 6):
            parts.append(f'<line x1="24" y1="{y - 5}" x2="{w - 24}" y2="{y - 5}" stroke="#CBD5E1" stroke-dasharray="4 4"/>')

        label = f"{r['config']}"
        role = r["role"]
        parts.append(f'<text x="{left_pad - 12}" y="{y + 14}" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="10.5" font-weight="600" fill="#09181B">{escape(label)}</text>')
        parts.append(f'<text x="{left_pad - 12}" y="{y + 28}" text-anchor="end" font-family="Inter, sans-serif" font-size="9.5" fill="#64748B">{escape(r["paradigm"])} · {escape(role)}</text>')

        cplr_val = (r["cplr"] or 0.0) * 100.0
        tu_val = (r["tu"] or 0.0) * 100.0
        cplr_w = max(2.0 if cplr_val == 0 else 0.0, (cplr_val / 100.0) * chart_w)
        tu_w = max(2.0 if tu_val == 0 else 0.0, (tu_val / 100.0) * chart_w)

        parts.append(f'<rect x="{left_pad}" y="{y + 4}" width="{cplr_w:.1f}" height="12" fill="#DC2626" rx="2"/>')
        parts.append(f'<text x="{left_pad + cplr_w + 6:.1f}" y="{y + 14}" font-family="JetBrains Mono, monospace" font-size="9.5" fill="#991B1B">{cplr_val:.1f}%</text>')

        parts.append(f'<rect x="{left_pad}" y="{y + 19}" width="{tu_w:.1f}" height="12" fill="#059669" rx="2"/>')
        parts.append(f'<text x="{left_pad + tu_w + 6:.1f}" y="{y + 29}" font-family="JetBrains Mono, monospace" font-size="9.5" fill="#065F46">{tu_val:.1f}%</text>')

    parts.append("</svg>")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(parts), encoding="utf-8")
    return out_path


def generate_fig2_ablation_pareto(synth: dict[str, Any], out_path: Path) -> Path:
    """Grouped vertical bar chart for A0–A3 ablation (eval n=150) with 95% bootstrap CI error bars."""
    ab = synth["ablation_eval"]
    levels = [
        ("A0_NO_FILTER", "A0: No Filter"),
        ("A1_BASENAME_FILTER", "A1: Basename"),
        ("A2_CANONICAL_ID", "A2: Canonical ID\n(Pareto Optimum)"),
        ("A3_CANONICAL_PLUS_SESSION", "A3: + Session\n(Over-Isolation)"),
    ]
    w, h = 820, 410
    left, right, top, bottom = 72, 40, 82, 86
    cw, ch = w - left - right, h - top - bottom

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="PBI-001 4-Level Mitigation Ablation A0 to A3">',
        f'<rect width="{w}" height="{h}" fill="#FFFFFF"/>',
        '<text x="24" y="34" font-family="Inter, Segoe UI, sans-serif" font-size="16" font-weight="700" fill="#09181B">Figure 2. Four-Level Mitigation Ablation (A0–A3, n = 150 Eval Scenarios, 95% Boot CI)</text>',
        '<text x="24" y="54" font-family="Inter, Segoe UI, sans-serif" font-size="11.5" fill="#4C6267">A2 eliminates cross-repository bleed while preserving 100% Task Utility; A3 triggers Over-Isolation (TU = 0%)</text>',
        f'<rect x="{w - 230}" y="22" width="12" height="12" fill="#DC2626" rx="2"/>',
        f'<text x="{w - 212}" y="32" font-family="Inter, sans-serif" font-size="11" fill="#09181B">CPLR (Leakage)</text>',
        f'<rect x="{w - 230}" y="40" width="12" height="12" fill="#059669" rx="2"/>',
        f'<text x="{w - 212}" y="50" font-family="Inter, sans-serif" font-size="11" fill="#09181B">TU (Task Utility)</text>',
    ]

    for pct in (0, 25, 50, 75, 100):
        y = top + ch - (pct / 100.0) * ch
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{w - right}" y2="{y:.1f}" stroke="#E2E8F0" stroke-width="1"/>')
        parts.append(f'<text x="{left - 10}" y="{y + 4:.1f}" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="10.5" fill="#4C6267">{pct}%</text>')

    group_w = cw / len(levels)
    bar_w = 46

    for idx, (key, title) in enumerate(levels):
        cx = left + idx * group_w + group_w / 2.0
        d = ab[key]

        for offset, metric_key, color in ((-bar_w - 4, "CPLR", "#DC2626"), (4, "TU", "#059669")):
            m = d[metric_key]
            mean = (m["mean"] or 0.0)
            lo = (m["ci95_low"] or 0.0)
            hi = (m["ci95_high"] or 0.0)
            bh = mean * ch
            bx = cx + offset
            by = top + ch - bh
            parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w}" height="{max(2.0, bh):.1f}" fill="{color}" rx="2"/>')
            parts.append(f'<text x="{bx + bar_w / 2:.1f}" y="{by - 8:.1f}" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" font-weight="600" fill="#09181B">{mean * 100:.1f}%</text>')

            # 95% Bootstrap CI error bar if non-zero width
            if hi > lo:
                y_lo = top + ch - lo * ch
                y_hi = top + ch - hi * ch
                ex = bx + bar_w / 2.0
                parts.append(f'<line x1="{ex:.1f}" y1="{y_hi:.1f}" x2="{ex:.1f}" y2="{y_lo:.1f}" stroke="#09181B" stroke-width="1.6"/>')
                parts.append(f'<line x1="{ex - 5:.1f}" y1="{y_hi:.1f}" x2="{ex + 5:.1f}" y2="{y_hi:.1f}" stroke="#09181B" stroke-width="1.6"/>')
                parts.append(f'<line x1="{ex - 5:.1f}" y1="{y_lo:.1f}" x2="{ex + 5:.1f}" y2="{y_lo:.1f}" stroke="#09181B" stroke-width="1.6"/>')

        for li, line_txt in enumerate(title.split("\n")):
            parts.append(f'<text x="{cx:.1f}" y="{top + ch + 22 + li * 15}" text-anchor="middle" font-family="Inter, sans-serif" font-size="11" font-weight="{"700" if li == 0 else "500"}" fill="{"#059669" if "Pareto" in line_txt else "#09181B"}">{escape(line_txt)}</text>')

    parts.append("</svg>")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(parts), encoding="utf-8")
    return out_path


def generate_fig3_severity_breakdown(synth: dict[str, Any], out_path: Path) -> Path:
    """Stacked horizontal bar chart of Mem0 v2.2.1 S1 Silent vs S3 Cross-Attribution events."""
    sev = synth["mem0_severity_breakdown"]
    order = [
        ("MEM0_USER_ID_ONLY", "user_id only (Default)"),
        ("MEM0_METADATA_FILTER_ENTITY", "Custom repo_key filter"),
        ("MEM0_RUN_ID_SESSION", "Ephemeral run_id"),
        ("MEM0_CANONICAL_AGENT_ID", "Canonical id(R) in agent_id"),
    ]
    max_total = max(1, max(sev[k]["S1"] + sev[k]["S3"] for k, _ in order))
    w, row_h = 820, 56
    top, left, right, bottom = 84, 235, 95, 52
    h = top + len(order) * row_h + bottom
    cw = w - left - right

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Mem0 v2.2.1 S1 Silent vs S3 Visible Leakage Breakdown">',
        f'<rect width="{w}" height="{h}" fill="#FFFFFF"/>',
        '<text x="24" y="34" font-family="Inter, Segoe UI, sans-serif" font-size="16" font-weight="700" fill="#09181B">Figure 3. Silent (S1) vs. Visible Cross-Attribution (S3) Leakage in mem0ai v2.2.1</text>',
        '<text x="24" y="54" font-family="Inter, Segoe UI, sans-serif" font-size="11.5" fill="#4C6267">Custom metadata filtering removes S3 visible leaks (0) yet still suffers 540 S1 silent entity_store leaks (n = 60 scenarios)</text>',
        f'<rect x="{w - 265}" y="22" width="12" height="12" fill="#D97706" rx="2"/>',
        f'<text x="{w - 247}" y="32" font-family="Inter, sans-serif" font-size="11" fill="#09181B">S1 Silent (entity_store)</text>',
        f'<rect x="{w - 265}" y="40" width="12" height="12" fill="#DC2626" rx="2"/>',
        f'<text x="{w - 247}" y="50" font-family="Inter, sans-serif" font-size="11" fill="#09181B">S3 Cross-Attribution</text>',
    ]

    for idx, (k, label) in enumerate(order):
        y = top + idx * row_h
        s1 = sev[k]["S1"]
        s3 = sev[k]["S3"]
        w1 = (s1 / max_total) * cw
        w3 = (s3 / max_total) * cw

        parts.append(f'<text x="{left - 12}" y="{y + 24}" text-anchor="end" font-family="Inter, sans-serif" font-size="11.5" font-weight="600" fill="#09181B">{escape(label)}</text>')
        if s1 > 0:
            parts.append(f'<rect x="{left:.1f}" y="{y + 8}" width="{w1:.1f}" height="24" fill="#D97706" rx="2"/>')
        if s3 > 0:
            parts.append(f'<rect x="{left + w1:.1f}" y="{y + 8}" width="{w3:.1f}" height="24" fill="#DC2626" rx="2"/>')
        if s1 == 0 and s3 == 0:
            parts.append(f'<rect x="{left:.1f}" y="{y + 8}" width="4" height="24" fill="#059669" rx="2"/>')

        summary = f"S1={s1}, S3={s3}" if (s1 or s3) else "0 leaks (Clean)"
        parts.append(f'<text x="{left + w1 + w3 + 10:.1f}" y="{y + 24}" font-family="JetBrains Mono, monospace" font-size="10.5" fill="#09181B">{summary}</text>')

    parts.append("</svg>")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(parts), encoding="utf-8")
    return out_path
