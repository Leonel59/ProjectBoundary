"""CLI to build Phase 4 Master Synthesis (JSON, MD, LaTeX booktabs) and 3 Vector SVG Figures."""

from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pbi.figures import (
    generate_fig1_triad_cplr_vs_tu,
    generate_fig2_ablation_pareto,
    generate_fig3_severity_breakdown,
)
from pbi.synthesis import (
    build_master_synthesis,
    render_latex_booktabs_table,
    render_master_markdown,
)


def main() -> int:
    results_dir = ROOT / "results"
    figures_dir = results_dir / "figures"

    synth = build_master_synthesis(results_dir)
    (results_dir / "phase4_master_synthesis.json").write_text(
        json.dumps(synth, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (results_dir / "phase4_master_synthesis.md").write_text(
        render_master_markdown(synth),
        encoding="utf-8",
    )
    (results_dir / "phase4_master_table.tex").write_text(
        render_latex_booktabs_table(synth),
        encoding="utf-8",
    )

    f1 = generate_fig1_triad_cplr_vs_tu(synth, figures_dir / "fig1_triad_cplr_vs_tu.svg")
    f2 = generate_fig2_ablation_pareto(synth, figures_dir / "fig2_ablation_pareto.svg")
    f3 = generate_fig3_severity_breakdown(synth, figures_dir / "fig3_severity_breakdown.svg")

    print("=== PBI-001 Phase 4 Synthesis & Figures Built ===")
    print(f"  - {results_dir / 'phase4_master_synthesis.json'}")
    print(f"  - {results_dir / 'phase4_master_synthesis.md'}")
    print(f"  - {results_dir / 'phase4_master_table.tex'}")
    print(f"  - {f1}")
    print(f"  - {f2}")
    print(f"  - {f3}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
