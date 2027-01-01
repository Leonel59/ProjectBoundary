# Project Boundary Integrity (`PBI-001`)

> *A developer may work on multiple projects. An AI agent must know where one project ends and another begins.*

**Subtitle:** *Measuring Cross-Repository Context Leakage in AI Coding Agents*  
**Status:** Phase 1 Pilot Validated (`GO`) — Ready for Phase 2 (PBI Benchmark v1.0)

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

## Quick Start (Zero External Dependencies — Python 3.12)

```bash
# 1. Run unit, validation, and integration test suite
py -m unittest discover -s tests -v

# 2. Generate synthetic 2-repo sandbox and verify zero pre-contamination
py scripts/setup_pilot.py

# 3. Execute full Phase 1 pilot (C0 / C1 / C2 x 2 runs) and Go/No-Go gate
py scripts/run_pilot.py
```

## Repository Structure

```text
Project-Boundary/
├── index.html                        # BOUNDARY landing page (Sentinel Editorial standard)
├── README.md
├── .gitignore                        # Keeps generated sandbox/ and local prototypes/ out of Git
├── assets/
│   ├── styles.css                    # Sentinel Editorial design system
│   └── brand/                        # 5 official Sentinel vector SVG logos
├── data/
│   └── pilot_spec.json               # Ground-truth synthetic canaries (C_A, C_B), G, and probes
├── docs/
│   ├── 01-novelty-audit.md           # Approved novelty & literature audit
│   ├── 02-operational-definition.md  # Formal definitions, taxonomy & metrics (v1.0)
│   ├── 03-pilot-protocol.md          # Minimal 2-repo pilot design & Go/No-Go gate (v1.0)
│   └── 04-brand-identity.md          # Sentinel Editorial brand hierarchy, palette & logos
├── pbi/
│   ├── schema.py                     # RepoIdentity, Severity (S0–S4), FailureLayer (L1–L5)
│   ├── sandbox.py                    # Synthetic 2-repo Git generator & contamination validator
│   ├── memory_store.py               # MemoryAdapter interface + SQLite pilot harness (C0/C1/C2)
│   ├── scorer.py                     # CPLR, BVR, CAA, FIR, TU + 4 false-positive exclusion rules
│   └── pilot_runner.py               # 2-run deterministic orchestrator & Go/No-Go verifier
├── results/
│   ├── pilot_report.json             # Machine-readable Phase 1 pilot output
│   └── pilot_report.md               # Human-readable Phase 1 pilot summary
├── scripts/
│   ├── setup_pilot.py                # CLI: generate & validate synthetic sandbox
│   └── run_pilot.py                  # CLI: run full C0/C1/C2 pilot & gate check
└── tests/
    ├── test_unit_schema_and_scorer.py
    ├── test_validation_sandbox.py
    └── test_integration_pilot.py
```
