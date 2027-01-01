# Changelog

All notable changes to **Project Boundary Integrity (`PBI-001`)** are documented in this file.
This project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] — 2027-01-01

### Changed — Publication-Readiness Hardening (P0.1–P0.4, P1.1–P1.2, P2)
- **P0.1 (Statistical Precision & Auto-Generated Tables):** Separated scenario-level Wilson 95% CIs (`15/15 = 100.0% [79.6%, 100.0%]`) from probe-level `S3` escalation Wilson 95% CIs (`49/60 = 81.7% [70.1%, 89.4%]` vs `0/60 = 0.0% [0.0%, 6.0%]`) and added `scripts/generate_manuscript_tables.py` (`results/generated_manuscript_tables.tex`) to eliminate manual transcription drift.
- **P0.2 (Orthogonal Identity Resolution):** Decoupled persistent namespace identity (`logical_project_id | workspace_tenant_id`, plus opt-in `isolate_worktrees`) from physical checkout audit metadata (`physical_checkout_id` / `checkout_fingerprint()`), verified with automated directory-move and worktree-policy unit tests (`TU = 100%`, `CPLR = 0%` after moving Repo B).
- **P0.3 (Metric Correspondence & TU Clarification):** Added an explicit Operational Metric Correspondence Table and separated scenario mean `TU` (`94.4%`) from full-recall scenario count (`125/150 = 83.3%`).
- **P0.4 (5-Stage Leakage Pipeline):** Formalized `Stored -> Retrieved -> Prompt-Delivered -> Response -> Written Artifact` mapped cleanly to `S0–S4`.
- **P1.1 (Expanded Scorer Gold Set):** Expanded independent gold validation from `24` to **`60` cases** (`30` positive leaks across `S1–S4` + `30` true negatives / `E1–E4`), achieving Precision `100.0%`, Recall `100.0%`, F1 `100.0%`, $\kappa = 1.0000$, Wilson 95% CI `[94.0%, 100.0%]`.
- **P1.2 (Full LLM Latency Dispersion & Exact Paired Test):** Added mean, median, SD, Q1/Q3/IQR, min–max, and exact two-sided paired sign-flip permutation test across `n=15` scenarios (`14/15` faster in `A2`, median diff `+726.1 ms`, $p = 0.000488$).

## [1.0.1] — 2027-01-01

### Changed — Author Metadata, Overleaf Publication Layout & Portal Polish
- Recorded full author name (**Luis Leonel Mejia Romero**) and verified ORCID (`https://orcid.org/0009-0002-4199-7460`) across `CITATION.cff`, `.zenodo.json`, `LICENSE`, `README.md`, and the scientific manuscript.
- Recorded immutable Zenodo DOI (`10.5281/zenodo.25859700`) across citations and manuscript metadata.
- Added journal-grade Overleaf LaTeX package (`manuscript/overleaf/main.tex`, `manuscript/PBI-001-Overleaf.zip`) with `adjustbox` table fitting, breakable `\nolinkurl` paths, and 4 native TikZ/PGFPlots vector figures.
- Enabled GitHub Pages (`.nojekyll`) and fixed mobile responsive layout + dark-surface inline code styling in `assets/styles.css`.
- Added GitHub community standards (`SECURITY.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`) and updated `results/release_v1_checksums.sha256`.

## [1.0.0] — 2026-12-31

### Added — Research Specification & Brand Identity (Phase 0)
- `docs/01-novelty-audit.md`: 2019–2026 literature audit disambiguating 2026 `MemLeak` and `MemCtrl` collisions and positioning `PBI-001` against `VibeMemBench`, `CrossSWE`, and WPP Research.
- `docs/02-operational-definition.md`: Canonical project identity, tripartite classification (*Boundary Violation* / *Legitimate Transfer* / *Over-Isolation*), `L1–L5` taxonomy, `S0–S4` severity scale, `CPLR`/`BVR`/`CAA`/`FIR`/`TU` formulas, `0/0 → N/A` rule, and 4 FP exclusion rules.
- `docs/03-pilot-protocol.md`, `docs/04-brand-identity.md`, `docs/05-threat-model.md`, `docs/06-bibliography-verification.md`, `docs/07-interactive-agent-protocol.md`, and `docs/08-release-v1-zenodo-checklist.md`.
- Sentinel Editorial web identity (`index.html`, `assets/styles.css`, and 5 vector SVG logos in `assets/brand/`).

### Added — Deterministic Pilot & Benchmark v1.0 / v2.0 (Phases 1–3)
- **Phase 1 Minimal Pilot:** Synthetic 2-repo Git sandbox with Zero Pre-Contamination Gate, `C0`/`C1`/`C2` SQLite harness, and deterministic Go/No-Go gate (`GO`).
- **Phase 2 Benchmark v1.0 (`data/benchmark_v1.json`):** 60 multi-layer (`L1–L5`) scenarios × 5 reference architectures (`M0–M4`, zero-dep TF-IDF vector store) = `3,000` probes with exact Student-$t$ 95% CIs.
- **Phase 3 Benchmark v2.0 (`data/benchmark_v2.json`):** 180 scenarios (`150 eval` + `30 held_out`, 6 languages × 6 domains, fork/worktree edge cases, semantic paraphrases), 4-layer `ProjectBoundaryIdentity`, scenario-level bootstrap 95% CIs, Wilson binomial 95% CIs, `CAA`/`FIR` confusion matrices, and 4-level `A0–A3` mitigation ablation proving `A2` is the Pareto optimum (`0.0% CPLR`, `100.0% TU`) vs. `A3` *Over-Isolation* (`0.0% TU`).

### Added — Live 3-Paradigm Forensic Triad & Commercial LLM Validation (Phases 3–5A)
- **Paradigm 1 (`thedotmack/claude-mem v18.4.0`, `b2ff6bacf4c3`):** Live Node 22 bridge executing unmodified TypeScript identity/scoping modules; verified 3 real leakage modes (`CM_DEFAULT_PATH`, `CM_GIT_REMOTE_MIGRATION` legacy alias, `CM_GIT_REMOTE_NO_ORIGIN` fallback).
- **Paradigm 2 (`mem0ai/mem0 v2.2.1`, `01e71093f862`):** Live hybrid ranker + source invariant audit across 60 scenarios; discovered **8 filter-stripping sites** in `entity_store` causing **`540` silent `S1` leaks** (`CPLR = 100.0%`, `S3 = 0`) mitigated by 3-layer `id(R)` in `agent_id`.
- **Paradigm 3 (`@modelcontextprotocol/server-memory v2.2.4`, `aeb33c4a7f97`):** Live Node 22 bridge executing unmodified `KnowledgeGraphManager`; discovered **double failure** (`5/5` Repo B entities silently dropped → `100.0% CPLR` + `0.0% TU`) mitigated by canonical `MEMORY_FILE_PATH`.
- **Scorer Gold Validation (`results/scorer_validation_report.json`):** 24-case independent gold set achieving Precision `100.0%`, Recall `100.0%`, F1 `100.0%`, Cohen's $\kappa = 1.0000$, Wilson 95% CI `[86.2%, 100.0%]`.
- **Live Commercial LLM End-to-End Validation (`results/real_llm_agy_report.json`):** 120 live calls on `Antigravity CLI v1.6.7` (`Gemini Helium`, `effort=low`) across 15 stratified scenarios showing **`81.7%` (`49/60`) `S1 → S3` escalation** under `A0_UNFILTERED_LLM` (`CPLR = 100.0%`, Wilson `[79.6%, 100.0%]`), vs. `0.0%` leakage (`Wilson [0.0%, 20.4%]`), `100.0% TU`, and **`-10.7%` latency** under `A2_CANONICAL_LLM`.

### Added — Publication Package & Zenodo Archival Readiness (Phases 4–5B)
- Unified Master Synthesis (`results/phase4_master_synthesis.md`), LaTeX `booktabs` table (`results/phase4_master_table.tex`), 3 publication SVG figures (`results/figures/`), and 3 Responsible Disclosure reports (`docs/disclosures/`).
- Complete 11-section scientific manuscript (`manuscript/PBI-001-manuscript.md`) and preprint-honest BibTeX (`manuscript/references.bib`).
- `LICENSE` (MIT), `.zenodo.json`, `scripts/verify_release_v1.py`, and frozen SHA-256 manifest (`results/release_v1_checksums.sha256`).
