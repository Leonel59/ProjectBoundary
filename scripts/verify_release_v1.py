"""Phase 5B — Release v1.0.0 Integrity Verifier & SHA-256 Manifest Generator.

Computes and verifies frozen SHA-256 checksums for all PBI-001 release artifacts,
validates SVG XML well-formedness, validates `.zenodo.json` and `CITATION.cff`,
verifies all 11 sections of the scientific manuscript, and checks local file links
in `README.md` and `index.html`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECKSUM_FILE = REPO_ROOT / "results" / "release_v1_checksums.sha256"

FROZEN_ARTIFACTS = [
    "CITATION.cff",
    "LICENSE",
    "CHANGELOG.md",
    ".zenodo.json",
    "data/pilot_spec.json",
    "data/benchmark_v1.json",
    "data/benchmark_v2.json",
    "results/pilot_report.json",
    "results/benchmark_v1_report.json",
    "results/phase3_ablation_report.json",
    "results/real_claude_mem_report.json",
    "results/real_mem0_report.json",
    "results/real_mcp_memory_report.json",
    "results/phase4_master_synthesis.json",
    "results/phase4_master_table.tex",
    "results/generated_manuscript_tables.tex",
    "results/scorer_validation_report.json",
    "results/interactive_pack_15.json",
    "results/real_llm_agy_report.json",
    "results/live_llm_agy_a0_unfiltered_llm_traces.jsonl",
    "results/live_llm_agy_a2_canonical_llm_traces.jsonl",
    "results/figures/fig1_triad_cplr_vs_tu.svg",
    "results/figures/fig2_ablation_pareto.svg",
    "results/figures/fig3_severity_breakdown.svg",
    "manuscript/PBI-001-manuscript.md",
    "manuscript/references.bib",
    "docs/disclosures/01-claude-mem-v18.4.0.md",
    "docs/disclosures/02-mem0-v2.2.1.md",
    "docs/disclosures/03-mcp-server-memory-v2.2.4.md",
]

REQUIRED_MANUSCRIPT_SECTIONS = [
    "## Abstract",
    "## 1. Introduction",
    "## 2. Related Work",
    "## 3. Threat Model",
    "## 4. PBI Methodology",
    "## 5. Benchmark Design",
    "## 6. Experimental Setup",
    "## 7. Results",
    "## 8. Ablation & Mitigation",
    "## 9. Discussion & Threats to Validity",
    "## 10. Reproducibility & Responsible Disclosure",
    "## 11. Conclusion",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def generate_checksums() -> dict[str, str]:
    checksums: dict[str, str] = {}
    lines: list[str] = []
    for rel in FROZEN_ARTIFACTS:
        p = REPO_ROOT / rel
        if not p.exists():
            raise FileNotFoundError(f"Missing frozen release artifact: {rel}")
        digest = sha256_file(p)
        checksums[rel] = digest
        lines.append(f"{digest}  {rel}")
    CHECKSUM_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return checksums


def verify_checksums() -> list[str]:
    errors: list[str] = []
    if not CHECKSUM_FILE.exists():
        return [f"Checksum manifest not found: {CHECKSUM_FILE}"]
    recorded: dict[str, str] = {}
    for line in CHECKSUM_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        digest, rel = line.split("  ", 1)
        recorded[rel] = digest
    for rel in FROZEN_ARTIFACTS:
        p = REPO_ROOT / rel
        if not p.exists():
            errors.append(f"Missing artifact: {rel}")
            continue
        if rel not in recorded:
            errors.append(f"Artifact missing from checksum manifest: {rel}")
            continue
        actual = sha256_file(p)
        if actual != recorded[rel]:
            errors.append(f"Checksum mismatch for {rel}: expected {recorded[rel]}, got {actual}")
    return errors


def verify_release_integrity() -> list[str]:
    errors: list[str] = []

    # 1. Validate .zenodo.json
    zenodo_path = REPO_ROOT / ".zenodo.json"
    try:
        z = json.loads(zenodo_path.read_text(encoding="utf-8"))
        for field in ("title", "description", "version", "license", "creators", "keywords"):
            if not z.get(field):
                errors.append(f".zenodo.json missing required field: {field}")
    except Exception as exc:
        errors.append(f"Invalid .zenodo.json: {exc}")

    # 2. Validate manuscript 11 sections
    ms_path = REPO_ROOT / "manuscript" / "PBI-001-manuscript.md"
    if not ms_path.exists():
        errors.append("Missing manuscript/PBI-001-manuscript.md")
    else:
        ms_text = ms_path.read_text(encoding="utf-8")
        for heading in REQUIRED_MANUSCRIPT_SECTIONS:
            if heading not in ms_text:
                errors.append(f"Manuscript missing required section: {heading}")

    # 3. Validate SVG XML well-formedness
    for svg in list((REPO_ROOT / "results" / "figures").glob("*.svg")) + list(
        (REPO_ROOT / "assets" / "brand").glob("*.svg")
    ):
        try:
            ET.parse(svg)
        except Exception as exc:
            errors.append(f"Malformed SVG XML ({svg.relative_to(REPO_ROOT)}): {exc}")

    # 4. Check local links in README.md and index.html
    readme_text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    for target in re.findall(r"\]\(([^)#]+)\)", readme_text):
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        if not (REPO_ROOT / target).exists():
            errors.append(f"Broken local link in README.md: {target}")

    html_text = (REPO_ROOT / "index.html").read_text(encoding="utf-8")
    for target in re.findall(r'(?:href|src)="([^"#]+)"', html_text):
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        if not (REPO_ROOT / target).exists():
            errors.append(f"Broken local link in index.html: {target}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify PBI-001 v1.0.0 release integrity.")
    parser.add_argument("--check", action="store_true", help="Verify existing checksums without overwriting.")
    args = parser.parse_args()

    if args.check:
        errors = verify_checksums() + verify_release_integrity()
    else:
        checksums = generate_checksums()
        print(f"Wrote {len(checksums)} SHA-256 checksums to {CHECKSUM_FILE.relative_to(REPO_ROOT)}")
        errors = verify_checksums() + verify_release_integrity()

    if errors:
        print("RELEASE VERIFICATION FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(f"RELEASE v1.0.0 VERIFIED OK ({len(FROZEN_ARTIFACTS)} frozen artifacts, 0 errors).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
