"""Phase 5B — Tests for the 11-section scientific manuscript, BibTeX, Zenodo metadata, and v1.0.0 release checksums."""

from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def _load_verify_release_module():
    script_path = REPO_ROOT / "scripts" / "verify_release_v1.py"
    spec = importlib.util.spec_from_file_location("verify_release_v1", script_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


verify_release_v1 = _load_verify_release_module()


class TestPhase5ReleaseAndManuscript(unittest.TestCase):
    def test_manuscript_contains_all_11_sections_and_key_findings(self) -> None:
        ms_path = REPO_ROOT / "manuscript" / "PBI-001-manuscript.md"
        self.assertTrue(ms_path.exists())
        text = ms_path.read_text(encoding="utf-8")
        for heading in verify_release_v1.REQUIRED_MANUSCRIPT_SECTIONS:
            self.assertIn(heading, text, f"Missing heading: {heading}")
        # Key verified empirical numbers must be present
        for needle in ("540", "81.7%", "5186.4 ms", "1.0000", "20.4%", "11.3%", "2.5%"):
            self.assertIn(needle, text, f"Missing verified metric {needle} in manuscript")

    def test_bibtex_is_preprint_honest(self) -> None:
        bib_path = REPO_ROOT / "manuscript" / "references.bib"
        self.assertTrue(bib_path.exists())
        bib = bib_path.read_text(encoding="utf-8")
        for key in (
            "mudgal2026memleak",
            "wang2026memleak",
            "tong2026memctrl",
            "dorbala2026memctrl",
            "fan2026vibemembench",
            "day2026topology",
            "wpp2026claudemem",
            "leonel2026pbi",
        ):
            self.assertIn(key, bib)
        # Ensure arXiv preprints are not falsely upgraded to @inproceedings
        self.assertNotIn("@inproceedings{tong2026memctrl", bib)
        self.assertNotIn("@inproceedings{fan2026vibemembench", bib)

    def test_zenodo_and_release_metadata_valid(self) -> None:
        for req in ("LICENSE", "CHANGELOG.md", ".zenodo.json", "CITATION.cff", "docs/08-release-v1-zenodo-checklist.md"):
            self.assertTrue((REPO_ROOT / req).exists(), f"Missing release file: {req}")
        zenodo = json.loads((REPO_ROOT / ".zenodo.json").read_text(encoding="utf-8"))
        self.assertIn(zenodo["version"], ("1.0.0", "1.0.1"))
        self.assertEqual(zenodo["license"], "MIT")
        self.assertTrue(len(zenodo["creators"]) >= 1)
        self.assertEqual(zenodo["creators"][0].get("orcid"), "0009-0002-4199-7460")

    def test_frozen_checksums_and_release_integrity_pass(self) -> None:
        errors = verify_release_v1.verify_checksums() + verify_release_v1.verify_release_integrity()
        self.assertEqual(errors, [], f"Release integrity errors: {errors}")


if __name__ == "__main__":
    unittest.main()
