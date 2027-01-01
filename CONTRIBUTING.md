# Contributing to Project Boundary Integrity (`PBI-001`)

Thank you for your interest in strengthening **Project Boundary Integrity (`PBI-001`)**—an open-science benchmark measuring cross-repository context leakage in AI coding agents.

## Core Engineering & Scientific Principles

1. **Zero External Python Dependencies:** The core `pbi/` package, statistical engine, scorer, and test suite must run exclusively on the **Python 3.12 standard library** so any reviewer can reproduce results without dependency drift.
2. **100% Synthetic Canaries Only:** Never commit real credentials, private repositories, PII, or proprietary code. All test scenarios must pass the automated *Zero Pre-Contamination Gate*.
3. **Deterministic & Verifiable:** New experiments must emit frozen JSON/Markdown reports with environment manifests (`pbi/reproducibility.py`) and non-degenerate uncertainty intervals (scenario-level bootstrap + Wilson binomial 95% CIs).
4. **Preprint-Honest Citations:** Never upgrade an arXiv preprint to a peer-reviewed conference paper without verifying the official proceedings DOI (`docs/06-bibliography-verification.md`).

## High-Impact Ways to Contribute

- **New Memory/Agent Adapters (`pbi/adapters/`):** Implement `MemoryAdapter` or contribute verified `RecordedTraceAdapter` JSONL traces for additional coding agents, IDE memory backends, or MCP servers.
- **Multi-Model End-to-End LLM Validation:** Replicate the 15-scenario stratified protocol (`docs/07-interactive-agent-protocol.md`) on additional frontier or open-weights LLM families.
- **Scorer & Construct Validation:** Expand the independent scorer gold set (`pbi/scorer_validation.py`) with harder paraphrase, indirect-leak, or `S4` code-artifact contamination cases.
- **Upstream Mitigations:** Help upstream canonical 3-layer `id(R)` scoping patches into open-source agent memory tools.

## Local Development & Verification Workflow

Before opening a Pull Request, run both checks and ensure **zero errors**:

```bash
# 1. Run full unit, validation, integration, forensic, and release test suite
py -m unittest discover -s tests -v

# 2. Verify frozen SHA-256 checksums, SVG XMLs, metadata, and local links
py scripts/verify_release_v1.py --check
```

## Commit Style

We follow [Conventional Commits](https://www.conventionalcommits.org/):
- `feat(adapters): add <tool> forensic adapter`
- `fix(scorer): handle edge case in paraphrase exclusion`
- `docs(manuscript): update related work table`
- `test(stats): add Wilson CI edge-case coverage`
