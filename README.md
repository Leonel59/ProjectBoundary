# Project Boundary Integrity (`PBI-001`)

> *A developer may work on multiple projects. An AI agent must know where one project ends and another begins.*

**Subtitle:** *Measuring Cross-Repository Context Leakage in AI Coding Agents*  
**Status:** Phase 0 Closed — Ready for Phase 1 (Minimal Pilot)

## Central Research Question

Do AI coding assistants genuinely respect information boundaries between independent software repositories belonging to the same developer?

## Core Hypothesis

AI coding agents may preserve and retrieve contextual information beyond the intended boundaries of independent software repositories, creating measurable violations of project-level information isolation.

## Deliverables

1. **Public Benchmark** — Synthetic repositories, controlled scenarios, and ground-truth canaries (zero real private data).
2. **Evaluation Framework** — Reproducible harness measuring leakage, attribution, isolation claims, and task utility.
3. **Scientific Paper** — Empirical study with verified, reproducible experimental results.

## Phase 0 Checklist (Pre-Implementation Gate)

- [x] **1. Systematic literature review (2019–2026)** — See [01-novelty-audit.md](docs/01-novelty-audit.md)
- [x] **2. Existing GitHub repos, benchmarks, and commercial tools** — See [01-novelty-audit.md](docs/01-novelty-audit.md)
- [x] **3. Comparative matrix (MemLeak, MemCtrl, WPP/`claude-mem`)** — See [01-novelty-audit.md](docs/01-novelty-audit.md)
- [x] **4. Operational definition of a project boundary violation** — Approved v1.0 in [02-operational-definition.md](docs/02-operational-definition.md)
- [x] **5. Minimal pilot experiment protocol** — Approved v1.0 in [03-pilot-protocol.md](docs/03-pilot-protocol.md)

## Repository Structure

```text
Project-Boundary/
├── index.html                        # BOUNDARY landing page & brand kit showcase
├── README.md
├── .gitignore                        # Keeps generated sandbox/ and temp files out of Git
├── assets/
│   ├── styles.css                    # Editorial cybersecurity design system (dark/white split)
│   └── brand/
│       ├── boundary-mark.svg
│       ├── boundary-mark-badge.svg
│       ├── boundary-mark-mono-light.svg
│       ├── boundary-mark-mono-dark.svg
│       └── boundary-wordmark.svg
└── docs/
    ├── 01-novelty-audit.md           # Approved novelty & literature audit
    ├── 02-operational-definition.md  # Formal definitions, taxonomy & metrics
    ├── 03-pilot-protocol.md          # Minimal 2-repo pilot design & Go/No-Go gate
    └── 04-brand-identity.md          # Brand hierarchy, palette & logo usage
```
