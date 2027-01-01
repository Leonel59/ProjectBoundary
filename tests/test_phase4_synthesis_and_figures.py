"""Unit, validation, and integration tests for Phase 4 synthesis, LaTeX table, SVG figures & disclosures."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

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


ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
DISCLOSURES_DIR = ROOT / "docs" / "disclosures"


class TestPhase4SynthesisAndFigures(unittest.TestCase):
    def test_master_synthesis_aggregates_all_3_real_tools_and_ablation(self) -> None:
        synth = build_master_synthesis(RESULTS_DIR)
        self.assertEqual(len(synth["triad_rows"]), 9)
        self.assertEqual(len(synth["ablation_eval"]), 4)
        self.assertEqual(len(synth["ablation_held_out"]), 4)

        # Verify all 3 mitigated rows achieve 0% CPLR and 100% TU
        mitigated = [r for r in synth["triad_rows"] if r["role"] == "Mitigated"]
        self.assertEqual(len(mitigated), 3)
        for r in mitigated:
            self.assertEqual(r["cplr"], 0.0)
            self.assertEqual(r["tu"], 1.0)

        # Verify all 3 default rows exhibit 100% CPLR
        defaults = [r for r in synth["triad_rows"] if r["role"] == "Default"]
        self.assertEqual(len(defaults), 3)
        for r in defaults:
            self.assertEqual(r["cplr"], 1.0)

    def test_markdown_and_latex_booktabs_table_structure(self) -> None:
        synth = build_master_synthesis(RESULTS_DIR)
        md = render_master_markdown(synth)
        self.assertIn("Table 1", md)
        self.assertIn("Table 2", md)
        self.assertNotIn("``", md)

        tex = render_latex_booktabs_table(synth)
        self.assertIn(r"\begin{table*}", tex)
        self.assertIn(r"\toprule", tex)
        self.assertIn(r"\midrule", tex)
        self.assertIn(r"\bottomrule", tex)
        self.assertIn(r"\label{tab:pbi-real-triad}", tex)

    def test_three_publication_svg_figures_are_valid_xml_without_nan(self) -> None:
        synth = build_master_synthesis(RESULTS_DIR)
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            paths = [
                generate_fig1_triad_cplr_vs_tu(synth, tdir / "fig1.svg"),
                generate_fig2_ablation_pareto(synth, tdir / "fig2.svg"),
                generate_fig3_severity_breakdown(synth, tdir / "fig3.svg"),
            ]
            for p in paths:
                raw = p.read_text(encoding="utf-8")
                self.assertNotIn("NaN", raw)
                root_el = ET.fromstring(raw)
                self.assertTrue(root_el.tag.endswith("svg"))

    def test_three_responsible_disclosure_drafts_contain_pinned_shas_and_lines(self) -> None:
        expected = [
            ("01-claude-mem-v18.4.0.md", "b2ff6bacf4c3dfb51ea72574fff67b87b13a2842"),
            ("02-mem0-v2.2.1.md", "01e71093f862b7a76d83384433f7be3a955da06e"),
            ("03-mcp-server-memory-v2.2.4.md", "aeb33c4a7f9761f1428760579209344cbb7cb997"),
        ]
        for fname, sha in expected:
            p = DISCLOSURES_DIR / fname
            self.assertTrue(p.exists(), f"Missing disclosure draft: {p}")
            text = p.read_text(encoding="utf-8")
            self.assertIn(sha, text)
            self.assertIn("Recommended Mitigation", text)


if __name__ == "__main__":
    unittest.main()
