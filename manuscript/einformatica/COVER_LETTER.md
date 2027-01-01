# Cover Letter — *e-Informatica Software Engineering Journal*

**Date:** January 1, 2027  
**To:** Editorial Board, *e-Informatica Software Engineering Journal*  
**From:** Luis Leonel Mejia Romero (Independent Researcher, Honduras) — ORCID: [0009-0002-4199-7460](https://orcid.org/0009-0002-4199-7460) · Email: `luisleonel596@gmail.com`  
**Manuscript Title:** *Project Boundary Integrity (PBI-001): Measuring Cross-Repository Context Leakage in AI Coding Agents*  
**Submission Type:** Original Research Paper (Empirical Software Engineering / AI Coding Tools)  
**Replication Package & Code:** [DOI: 10.5281/zenodo.25881468](https://doi.org/10.5281/zenodo.25881468) (v1.2.3) · [GitHub: Leonel59/ProjectBoundary](https://github.com/Leonel59/ProjectBoundary)

---

Dear Editors,

I am pleased to submit the original research manuscript titled **"Project Boundary Integrity (PBI-001): Measuring Cross-Repository Context Leakage in AI Coding Agents"** for consideration in *e-Informatica Software Engineering Journal*.

### Alignment with the Journal's Scope
This manuscript directly contributes to **core Software Engineering and AI tool engineering** rather than applying AI to an unrelated domain. Specifically, it formalizes, measures, and mitigates **cross-repository context isolation failures** in persistent memory subsystems used by AI coding agents (SQLite observation logs, hybrid vector–entity stores, and Model Context Protocol knowledge graphs) when a single developer switches between independent repositories on the same workstation.

### Closest State of the Art and Differential Contribution
Recent studies have examined adjacent aspects of LLM and agent memory:
- **VibeMemBench** (Fan et al., 2026) evaluates memory *utility* on real repository coding tasks, but does not measure cross-repository leakage or provenance attribution errors.
- **CrossSWE** (Chen et al., 2026) benchmarks *authorized* joint development across coupled repositories, whereas PBI-001 measures *unauthorized* bleed between independent projects.
- **MemLeak** (Mudgal et al., 2026) studies *cross-user* leakage in multi-tenant cloud services, and **MemCtrl** (Tong et al., 2026) tests obedience to explicit *forget* commands, rather than implicit single-developer project switching.
- **Workspace Topology** (Day et al., 2026) examines malicious indirect prompt injection rather than accidental architectural boundary collapse.

Our differential contributions are:
1. A **single-developer cross-repository threat model**, five-stage leakage pipeline (`S0–S4`, distinguishing internal store exposure `S1a` from prompt delivery `S1b`), and five operational metrics (`CPLR`, `BVR`, `CAA`, `FIR`, `TU`) that jointly penalize *Over-Isolation* alongside leakage.
2. **Code-level forensic audits** of three unmodified, commit-pinned open-source memory backends (`claude-mem v18.4.0`, `mem0ai v2.2.1`, and `@modelcontextprotocol/server-memory v2.2.4`), uncovering distinct architectural failure modes (legacy `allProjects` aliasing, 8 `entity_store` filter-stripping sites yielding 540 silent `S1a` events, and silent 5/5 entity drops causing 0.0% `TU`).
3. **Multi-model, cross-family live commercial LLM validation** (`360` live calls across three models and two providers under controlled context injection) demonstrating that unfiltered context triggers severe `S3` cross-attribution errors even in stronger models, and that orthogonal logical-plus-tenant canonical scoping (`A2`) reduces observed leakage to 0% while preserving 100.0% utility and lowering paired median latency.
4. A **fully reproducible, zero-dependency Python 3.12 artifact** (`72/72` automated tests, `29` SHA-256 checksums, auto-generated LaTeX tables) permanently archived on Zenodo.

### Declarations
- This manuscript is original, has not been published previously, and is **not** under consideration by any other journal.
- All experimental data are **100% synthetic and non-sensitive**; no private source code, credentials, or personal data were used.
- The author declares no competing financial or personal interests.
- Generative AI assistance used during manuscript editing and software verification is transparently declared in the manuscript's *Declaration of generative AI* section per journal policy.
- **Responsible Disclosures Transmitted (January 1, 2027):** All three audited upstream maintainers were formally notified prior to submission: `thedotmack/claude-mem` (`#8978`), `mem0ai/mem0` (`GHSA-x9c5-4rgm-rc2v`, private advisory), and `modelcontextprotocol/servers` (`@modelcontextprotocol/server-memory`, `GHSA-7j9g-xpgg-m4xv`, private advisory).

Thank you for considering this submission. I look forward to your feedback and to the peer-review process.

Sincerely,

**Luis Leonel Mejia Romero**  
Independent Researcher, Honduras  
ORCID: [0009-0002-4199-7460](https://orcid.org/0009-0002-4199-7460)  
Email: `luisleonel596@gmail.com`
