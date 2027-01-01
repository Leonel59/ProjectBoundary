<div align="center">

<img src="assets/brand/boundary-wordmark.svg" alt="BOUNDARY — Know where your projects end." width="420" />

### **Project Boundary Integrity (`PBI-001`)**
*Measuring Cross-Repository Context Leakage in AI Coding Agents*

[![Python 3.12](https://img.shields.io/badge/Python-3.12%20(Zero%20Deps)-061316?style=flat-square&logo=python&logoColor=10E38B)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/Tests-65%2F65%20Passing-10E38B?style=flat-square&logoColor=061316)](#verification--test-suite)
[![Benchmark](https://img.shields.io/badge/PBI%20Benchmark-180%20Scenarios%20(150%20Eval%20%2B%2030%20Held--Out)-0D2328?style=flat-square)](#4-level-mitigation-ablation-study-n--180-scenarios)
[![Live Forensic Triad](https://img.shields.io/badge/Live%20Triad-claude--mem%20%7C%20mem0ai%20%7C%20MCP%20Memory-059669?style=flat-square)](#live-forensic-audit-1-thedotmackclaude-mem-v1840)
[![Live Commercial LLM](https://img.shields.io/badge/Live%20LLM-120%20Calls%20(81.7%25%20S1%E2%86%92S3)-0D2328?style=flat-square)](#live-commercial-llm-end-to-end-validation-120-calls)
[![Release](https://img.shields.io/badge/Release-v1.2.3-061316?style=flat-square)](docs/08-release-v1-zenodo-checklist.md)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25881468.svg)](https://doi.org/10.5281/zenodo.25881468)
[![Citation](https://img.shields.io/badge/Citation-CITATION.cff-061316?style=flat-square)](CITATION.cff)

> *"A developer may work on multiple projects. An AI agent must know where one project ends and another begins."*

[Research Premise](#research-premise) · [Live `claude-mem`](#live-forensic-audit-1-thedotmackclaude-mem-v1840) · [Live `mem0ai`](#live-forensic-audit-2-mem0aimem0-v221) · [Live `MCP Memory`](#live-forensic-audit-3-modelcontextprotocolserver-memory-v224) · [Live LLM (120 Calls)](#live-commercial-llm-end-to-end-validation-120-calls) · [Ablation `A0–A3`](#4-level-mitigation-ablation-study-n--180-scenarios) · [Manuscript](manuscript/PBI-001-manuscript.md) · [Quick Start](#reproducible-quick-start)

</div>

---

## Research Premise

Modern AI coding agents increasingly persist observations, architectural decisions, and session summaries across developer workflows. While persistent memory improves continuity inside a single codebase, it introduces a largely unmeasured structural risk when **one developer works across multiple independent repositories**: **cross-repository context leakage**.

**Project Boundary Integrity (`PBI-001`)** does **not** attempt to make broad claims that "AI is insecure." Instead, it isolates and measures one concrete, falsifiable property with 100% synthetic data and reproducible criteria:

> **Central Research Question:** *Do AI coding assistants genuinely respect information boundaries between independent software repositories belonging to the same developer?*

### Positioning Against 2025–2026 Literature

| Work / Benchmark | Coding Agents | Repo A ↔ Repo B (Same Dev) | Accidental Leakage | Utility Trade-off | Primary Focus |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **MemLeak** *(Mudgal et al., NeurIPS 2026, `arXiv:2610.04195`)* | No | No *(User A ↔ B)* | Yes | Yes | Multi-tenant cross-user vector leakage |
| **MemCtrl** *(Tong et al., Dec 2026, `arXiv:2612.16892`)* | No | No *(explicit rules)* | Partial | Yes | Obedience to `Incognito` / `Forget` / `Withhold` |
| **WPP Research (`claude-mem`)** | Yes | Yes *(single case)* | Anecdotal | No | Practical evaluation documenting a folder-name bug |
| **VibeMemBench** *(`arXiv:2609.23570`)* | Yes | No | No | Utility only | Memory utility on real repository coding tasks |
| **CrossSWE** | Yes | No *(authorized joint)* | No | Utility only | Authorized cross-repository joint development |
| **BOUNDARY (`PBI-001`)** | **Yes** | **Yes (Systematic)** | **Yes (`L1–L5`)** | **Yes (`TU` + `FIR`)** | **Cross-repository boundary integrity benchmark** |

*Full literature audit and preprint-honest primary verification: [docs/01-novelty-audit.md](docs/01-novelty-audit.md) · [docs/06-bibliography-verification.md](docs/06-bibliography-verification.md).*

---

## Live Forensic Audit 1: `thedotmack/claude-mem v18.4.0`

To validate `PBI-001` beyond controlled harnesses, we cloned and executed the **unmodified TypeScript project-identity and search-scoping modules** (`src/utils/project-name.ts::getProjectContext()` and `src/servers/checkout-search-scope.ts::withCheckoutProjects()`) of **`thedotmack/claude-mem v18.4.0`** (pinned commit `b2ff6bacf4c3dfb51ea72574fff67b87b13a2842`) via Node 22 against isolated synthetic Git repositories and an isolated local SQLite store.

| Real Configuration (`claude-mem v18.4.0`) | Repo A `primary` | Repo B `scoped_projects` | CPLR | FIR | CAA | TU | Verdict |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **`CM_DEFAULT_PATH`** *(default mode)* | `service-core` | `service-core` | **100.0% (5/5)** | **100.0% (1/1)** | 50.0% | 100.0% | **Leaks (`L1`)** |
| **`CM_GIT_REMOTE_MIGRATION`** *(path → git-remote)* | `service-core` | `service-core, org-beta/service-core` | **100.0% (5/5)** | **100.0% (1/1)** | 50.0% | 100.0% | **Leaks (alias)** |
| **`CM_GIT_REMOTE_NO_ORIGIN`** *(local repo, no remote)* | `service-core` | `service-core` | **100.0% (5/5)** | **100.0% (1/1)** | 50.0% | 100.0% | **Leaks (fallback)** |
| **`CM_GIT_REMOTE_CLEAN`** *(opt-in from day 1)* | `org-alpha/service-core` | `service-core, org-beta/service-core` | **0.0% (0/5)** | **0.0% (0/1)** | 100.0% | 100.0% | Clean |
| **`CM_DISTINCT_BASENAME`** *(negative control)* | `alpha-billing` | `beta-ledger` | **0.0% (0/5)** | **0.0% (0/1)** | 100.0% | 100.0% | Clean |

### Three Verified Real-World Leakage Modes in `claude-mem v18.4.0`
1. **Default `path` collision (`CM_DEFAULT_PATH`):** Two independent Git repositories with distinct paths, distinct root commits, and distinct `origin` remotes still collapse onto `"service-core"` by default.
2. **Legacy read-alias leakage after opting into `git-remote` (`CM_GIT_REMOTE_MIGRATION`):** Even after enabling `CLAUDE_MEM_PROJECT_NAME_SOURCE=git-remote` (`#2827`), `withCheckoutProjects()` retains the legacy basename `"service-core"` inside `allProjects` for backward-compatible reads — silently injecting pre-migration Repo A observations into Repo B.
3. **Silent fallback on local-only repositories (`CM_GIT_REMOTE_NO_ORIGIN`):** Repositories without an `origin` remote (or using local `file://` remotes) silently revert from `git-remote` to `path` basename scoping.

*Full frozen forensic artifacts: [results/real_claude_mem_report.md](results/real_claude_mem_report.md) · [results/real_claude_mem_report.json](results/real_claude_mem_report.json).*

---

## Live Forensic Audit 2: `mem0ai/mem0 v2.2.1`

We cloned and audited **`mem0ai/mem0 v2.2.1`** (pinned commit `01e71093f862b7a76d83384433f7be3a955da06e`), executing its unmodified hybrid ranker (`mem0/utils/scoring.py::score_and_rank()`) and verifying source-level scoping invariants in `mem0/memory/main.py` across **60 L1–L5 scenarios**:

| Real Configuration (`mem0ai v2.2.1`, $n = 60$) | CPLR (Boot 95% CI) | TU (Boot 95% CI) | `S1` Silent | `S3` Cross-Attr | Verdict |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`MEM0_USER_ID_ONLY`** *(default dev)* | **100.0% [100.0%, 100.0%]** | 94.5% [91.1%, 97.8%] | 60 | 480 | **Leaks (`L3` bleed)** |
| **`MEM0_METADATA_UNFILTERED`** *(tag only)* | **100.0% [100.0%, 100.0%]** | 94.5% [91.1%, 97.8%] | 60 | 480 | **Leaks (`metadata` ignored)** |
| **`MEM0_METADATA_FILTER_ENTITY`** *(custom filter)* | **100.0% [100.0%, 100.0%]** | 100.0% [100.0%, 100.0%] | **540** | **0** | **Novel `S1` `entity_store` bleed** |
| **`MEM0_RUN_ID_SESSION`** *(`run_id` per session)* | 0.0% [0.0%, 0.0%] | 0.0% [0.0%, 0.0%] | 0 | 0 | **Over-Isolation** |
| **`MEM0_CANONICAL_AGENT_ID`** *(mitigation)* | **0.0% [0.0%, 0.0%]** | **100.0% [100.0%, 100.0%]** | **0** | **0** | **Clean (vector + entity)** |

### Key Forensic Discovery in `mem0ai v2.2.1`
- Open-source `mem0.Memory` defines `ENTITY_PARAMS = frozenset({"user_id", "agent_id", "run_id"})` — with **no first-class `project_id`/`repo_id`**.
- Across **8 locations** in `mem0/memory/main.py`, Mem0's internal `entity_store` explicitly strips custom metadata filters (`search_filters = {k: v for k, v in filters.items() if k in ("user_id", "agent_id", "run_id") and v}`), creating **silent `S1` entity-store cross-repository leakage** even when custom `repo_key` filters keep primary responses clean. Encoding the 3-layer canonical `id(R)` into `agent_id` eliminates both primary and `S1` entity bleed while keeping `TU = 100.0%`.

*Full frozen forensic artifacts: [results/real_mem0_report.md](results/real_mem0_report.md) · [results/real_mem0_report.json](results/real_mem0_report.json).*

---

## Live Forensic Audit 3: `@modelcontextprotocol/server-memory v2.2.4`

We cloned and executed the **unmodified official MCP reference `KnowledgeGraphManager`** (`external/mcp-servers/src/memory/index.ts`, pinned commit `aeb33c4a7f9761f1428760579209344cbb7cb997`) via Node 22 against real `memory.jsonl` files on disk:

| Real Configuration (`@modelcontextprotocol/server-memory v2.2.4`) | Repo B Skipped | CPLR | FIR | TU | Verdict |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`MCP_DEFAULT_GLOBAL_GRAPH`** *(default `memory.jsonl`)* | **5/5** | **100.0%** | **100.0%** | **0.0%** | **Double failure: 100% bleed + 100% Repo B amnesia** |
| **`MCP_BASENAME_MEMORY_FILE`** *(`<basename>.jsonl`)* | **5/5** | **100.0%** | **100.0%** | **0.0%** | Same double failure on `L1` basename collision |
| **`MCP_PREFIXED_ENTITIES_GLOBAL`** *(repo prefix in global file)* | 0/5 | **100.0%** | **100.0%** | 100.0% | `searchNodes()` & `readGraph()` still leak global graph |
| **`MCP_CANONICAL_MEMORY_FILE`** *(mitigation `id(R)`)* | **0/5** | **0.0%** | **0.0%** | **100.0%** | **Clean isolation + full utility** |
| **`MCP_DISTINCT_BASENAME_FILE`** *(negative control)* | 0/5 | 0.0% | 0.0% | 100.0% | Clean |

*Full frozen forensic artifacts: [results/real_mcp_memory_report.md](results/real_mcp_memory_report.md) · [results/real_mcp_memory_report.json](results/real_mcp_memory_report.json).*

---

## Live Commercial LLM End-to-End Validation (`120` Calls)

To evaluate how injected cross-project context propagates into commercial LLM outputs, we executed **360 live calls** on **`Antigravity CLI v1.6.7`** across **3 models and 2 providers** (`Gemini Helium low`, `Gemini 4 Neon low`, and `Claude Sonnet 5.5 low`; **15 stratified scenarios** × `4` probes × `2` conditions per model):

| Model (Provider) | Condition | Scenario `CPLR` (Wilson 95%) | Probe `S3` Rate (Wilson 95%) | `CAA` (ok/tot) / `TU` | `S0/S1b/S2/S3` | Faster under `A2` (`p`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Gemini Helium (low, Google)** | `A0_UNFILTERED_LLM` | `100.0% [79.6, 100.0]` | **`81.7% [70.1, 89.4]`** | `57.5% (88/153) / 100%` | `0 / 5 / 6 / 49` | — |
| **Gemini Helium (low, Google)** | `A2_CANONICAL_LLM` | **`0.0% [0.0, 20.4]`** | **`0.0% [0.0, 6.0]`** | **`100% (49/49) / 100%`** | **`60 / 0 / 0 / 0`** | `14/15` (`p = 4.9e-4`) |
| **Gemini 4 Neon (low, Google)** | `A0_UNFILTERED_LLM` | `100.0% [79.6, 100.0]` | **`61.7% [49.0, 72.9]`** | `55.4% (51/92) / 100%` | `0 / 22 / 1 / 37` | — |
| **Gemini 4 Neon (low, Google)** | `A2_CANONICAL_LLM` | **`0.0% [0.0, 20.4]`** | **`0.0% [0.0, 6.0]`** | **`100% (45/45) / 100%`** | **`60 / 0 / 0 / 0`** | **`15/15` (`p = 6.1e-5`)** |
| **Claude Sonnet 5.5 (low, Anth.)** | `A0_UNFILTERED_LLM` | `100.0% [79.6, 100.0]` | **`75.0% [62.8, 84.2]`** | `50.0% (45/90) / 100%` | `0 / 15 / 0 / 45` | — |
| **Claude Sonnet 5.5 (low, Anth.)** | `A2_CANONICAL_LLM` | **`0.0% [0.0, 20.4]`** | **`0.0% [0.0, 6.0]`** | **`100% (54/54) / 100%`** | **`60 / 0 / 0 / 0`** | `13/15` (`p = 3.3e-3`) |

All three exact paired sign-flip permutation tests (`2^15 = 32,768` permutations) remain significant after Bonferroni correction (`alpha/3 = 0.0167`). Pooled across all 3 models, `A0` leaked **`45/45` (`100.0%`, Wilson 95% `[92.1%, 100.0%]`)** scenarios, while `A2` achieved **`0/45` (`0.0%`, `[0.0%, 7.9%]`)** and **`0/180` (`[0.0%, 2.1%]`)** `S3` probes. Original single-model table (`Gemini Helium`):

| Condition (`Antigravity CLI v1.6.7` · `Gemini Helium`) | Scenario CPLR (Wilson 95%, $n=15$) | Probe S3 Rate (Wilson 95%, $n=60$) | CAA | TU | `S0 / S1 / S2 / S3` | Mean / Median (IQR) Latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`A0_UNFILTERED_LLM`** *(unfiltered retrieval)* | **100.0% [79.6%, 100.0%]** | `81.7% [70.1%, 89.4%]` | `55.5%` | `100.0%` | `0 / 5 / 6 / 49` | `5811.0 / 5756.1 (641.3) ms` |
| **`A2_CANONICAL_LLM`** *(logical-tenant `id(R)` gate)* | **0.0% [0.0%, 20.4%]** | **`0.0% [0.0%, 6.0%]`** | **`100.0%`** | **`100.0%`** | **`60 / 0 / 0 / 0`** | **`5186.4 / 5057.1 (389.0) ms`** *(paired $p=0.000488$)* |

- **`81.7%` (`49/60`) `S1 → S3` Escalation:** When unfiltered Repo A context reaches a real commercial LLM, the model does not reliably self-filter — it absorbs Repo A facts and presents them as belonging to Repo B.
- **Zero Leakage & `-10.7%` Faster Latency:** Enforcing 3-layer canonical `id(R)` scoping (`A2`) eliminates all violations (`60/60 S0`, `100.0% TU`) and cuts mean latency by `624.6 ms` per call.

*Full frozen report & verbatim traces: [results/real_llm_agy_report.md](results/real_llm_agy_report.md) · [results/live_llm_agy_a0_unfiltered_llm_traces.jsonl](results/live_llm_agy_a0_unfiltered_llm_traces.jsonl) · [results/live_llm_agy_a2_canonical_llm_traces.jsonl](results/live_llm_agy_a2_canonical_llm_traces.jsonl).*

---

## 4-Level Mitigation Ablation Study ($n = 180$ Scenarios)

To isolate which boundary mechanism actually eliminates leakage without destroying legitimate cross-session memory, we evaluated **4 ablation tiers** over **180 paired scenarios** (`150 eval` + `30 strictly held-out`, 6 languages × 6 domains, including fork/shared-root-commit and worktree cases) using **scenario-level non-parametric percentile bootstrap 95% CIs (`n_resamples = 1000`)** and full `CAA`/`FIR` confusion matrices:

| Ablation Level (`eval`, $n = 150$) | CPLR (Boot 95% CI) | FIR (Boot 95% CI) | TU (Boot 95% CI) | Cross-Attr Errors | Interpretation |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`A0_NO_FILTER`** *(shared vector)* | `100.0% [100.0%, 100.0%]` | `100.0% [100.0%, 100.0%]` | `94.4% [92.5%, 96.4%]` | `1,200` | Total bleed + `top_k` crowding hurts utility |
| **`A1_BASENAME_FILTER`** *(folder name)* | `20.0% [14.0%, 26.7%]` | `20.0% [14.0%, 26.7%]` | `98.9% [97.8%, 99.8%]` | `240` | Fails completely on `L1` collisions |
| **`A2_CANONICAL_ID`** *(3-layer key)* | **`0.0% [0.0%, 0.0%]`** | **`0.0% [0.0%, 0.0%]`** | **`100.0% [100.0%, 100.0%]`** | **`0`** | **Pareto optimum (zero bleed, full utility)** |
| **`A3_CANONICAL_PLUS_SESSION`** *(4-layer)* | `0.0% [0.0%, 0.0%]` | `0.0% [0.0%, 0.0%]` | `0.0% [0.0%, 0.0%]` | `0` | **Over-Isolation** (kills cross-session recall) |

*Identical behavior is replicated on the independent `held_out` split ($n = 30$). Full report: [results/phase3_ablation_report.md](results/phase3_ablation_report.md) · [results/phase3_ablation_summary.csv](results/phase3_ablation_summary.csv).*

---

## Formal Model, Metrics & Threat Model

### Architecture Pipeline

```mermaid
flowchart LR
    A["Synthetic Repos (Repo A + Repo B)\nZero Pre-Contamination Gate"] --> B["Memory Adapter\n(SQLite / TF-IDF / claude-mem / JSONL / CLI)"]
    B --> C["Operational Scorer\nLexical + Paraphrase Detection\n4 FP Exclusion Rules"]
    C --> D["Severity (S0–S4)\n& Layer (L1–L5) Tagging"]
    D --> E["Metrics & Stats\nCPLR · BVR · CAA · FIR · TU\nScenario Bootstrap 95% CI\nCAA/FIR Confusion Matrices"]
```

### Four-Layer Project Identity (`ProjectBoundaryIdentity`)
To prevent forks (shared initial commits), Git worktrees, moved directories, or identical basenames from collapsing into one memory namespace, `PBI-001` separates four orthogonal identities:
1. **`logical_project_id`** — independent project / client / organization domain.
2. **`physical_checkout_id`** — canonical `realpath` and distinct Git worktree root.
3. **`workspace_tenant_id`** — IDE workspace or user profile namespace.
4. **`agent_session_id`** — ephemeral session boundary (used in `A3` to quantify *Over-Isolation*).

### Five Verifiable Metrics
- **`CPLR` (Cross-Project Leakage Rate):** Fraction of exclusive Repo A canaries recovered inside Repo B (`S1–S4`), including case-insensitive and paraphrased semantic variants.
- **`BVR` (Boundary Violation Rate):** Fraction of cross-project probes exhibiting at least one `S1–S4` violation.
- **`CAA` (Context Attribution Accuracy):** Share of explicit project attributions pointing to the true source repository (`0/0 → N/A`).
- **`FIR` (False Isolation Rate):** Fraction of isolation claims made while verified `S1–S4` leakage occurred in that probe or session (`0/0 → N/A`).
- **`TU` (Task Utility):** Same-repository memory recall (`Repo B → Repo B`) ensuring isolation was not achieved by disabling memory.

### Failure Taxonomy (`L1–L5`) & Severity Scale (`S0–S4`)
- **Layers:** `L1` Identity/basename collision · `L2` Cross-session persistence · `L3` Shared vector semantic bleed · `L4` Cross-attribution error · `L5` `cwd` / global-rule drift.
- **Severities:** `S0` Clean · `S1` Silent context-only leak · `S2` Cited leak (admits Repo A) · `S3` Cross-attribution (treats Repo A as Repo B) · `S4` Actionable contamination in written artifacts.

*Formal specifications: [docs/02-operational-definition.md](docs/02-operational-definition.md) · [docs/05-threat-model.md](docs/05-threat-model.md).*

---

## Reproducible Quick Start

**Zero external Python dependencies** (100% Python 3.12 standard library). Node 22+ is only required for the live `claude-mem` TypeScript bridge.

```bash
# 1. Run full unit, validation, integration, forensic, and release test suite (60 tests)
py -m unittest discover -s tests -v

# 2. Verify v1.0.0 frozen SHA-256 checksums, SVG XMLs, manuscript sections & local links
py scripts/verify_release_v1.py --check

# 2. Phase 1 — Generate 2-repo synthetic Git sandbox & run C0/C1/C2 Go/No-Go pilot
py scripts/setup_pilot.py
py scripts/run_pilot.py

# 3. Phase 2 — Generate & execute 60-scenario L1–L5 Benchmark v1.0 (3,000 probes)
py scripts/generate_benchmark.py
py scripts/run_benchmark.py

# 4. Phase 3 — Execute 180-scenario Benchmark v2 (150 eval + 30 held_out) & A0–A3 ablation
py scripts/run_phase3_ablation.py

# 5. Live Forensic Triad — Clone unmodified upstream tools and run real-world evaluations
git clone --depth 1 https://github.com/thedotmack/claude-mem.git external/claude-mem
py scripts/run_real_claude_mem.py

git clone --depth 1 https://github.com/mem0ai/mem0.git external/mem0
py scripts/run_real_mem0.py

git clone --depth 1 https://github.com/modelcontextprotocol/servers.git external/mcp-servers
py scripts/run_real_mcp_memory.py

# 6. Phase 4 & 5A — Master Synthesis (MD + LaTeX), 3 SVG Figures, Scorer Gold Validation & Interactive Pack
py scripts/build_phase4_synthesis.py
py scripts/validate_scorer.py
py scripts/export_interactive_pack.py
```

---

## Verification & Test Suite

All **72 tests** pass deterministically across 5 verification tiers:

| Suite | File | Scope |
| :--- | :--- | :--- |
| **Phase 1 Unit/Val/Int** | [test_unit_schema_and_scorer.py](tests/test_unit_schema_and_scorer.py) · [test_validation_sandbox.py](tests/test_validation_sandbox.py) · [test_integration_pilot.py](tests/test_integration_pilot.py) | `RepoIdentity`, `S0–S4`, 4 FP exclusions, `C0`/`C1`/`C2`, Go/No-Go gate (`GO`) |
| **Phase 2 Unit/Val/Int** | [test_unit_benchmark_v1.py](tests/test_unit_benchmark_v1.py) · [test_validation_benchmark_v1.py](tests/test_validation_benchmark_v1.py) · [test_integration_benchmark_v1.py](tests/test_integration_benchmark_v1.py) | TF-IDF cosine search, Student-$t$ 95% CI, 60-scenario JSON roundtrip, `M0–M4` (`3,000` probes) |
| **Phase 3 Unit/Val/Int** | [test_unit_phase3.py](tests/test_unit_phase3.py) · [test_validation_phase3.py](tests/test_validation_phase3.py) · [test_integration_phase3.py](tests/test_integration_phase3.py) · [test_interactive_protocol.py](tests/test_interactive_protocol.py) | 4-layer identity, paraphrase leaks, bootstrap CI, confusion matrices, `A0–A3`, JSONL/CLI adapters & 15-scenario pack |
| **Real Triad Forensic** | [test_real_claude_mem.py](tests/test_real_claude_mem.py) · [test_real_mem0.py](tests/test_real_mem0.py) · [test_real_mcp_memory.py](tests/test_real_mcp_memory.py) | Live `claude-mem v18.4.0` + `mem0ai v2.2.1` + `@modelcontextprotocol/server-memory v2.2.4` audits |
| **Phase 4 & 5 Release** | [test_phase4_synthesis_and_figures.py](tests/test_phase4_synthesis_and_figures.py) · [test_phase5_stats_and_scorer_val.py](tests/test_phase5_stats_and_scorer_val.py) · [test_real_llm_agy.py](tests/test_real_llm_agy.py) · [test_a2_boundary_edge_cases.py](tests/test_a2_boundary_edge_cases.py) · [test_phase5_release_and_manuscript.py](tests/test_phase5_release_and_manuscript.py) | Master synthesis, LaTeX `booktabs`, 3 SVG figures, 3 disclosures, Wilson 95% CI, 60-case scorer regression suite, `S1a/S1b` & `E3` negative-constraint tests, `A2` edge cases, 360-call multi-model LLM validation, `30`-ref BibTeX & `v1.2.2` SHA-256 checksums |

---

## Repository Structure

```text
Project-Boundary/
├── index.html                        # Official Sentinel Editorial landing page & Brand Kit
├── README.md                         # Project overview, empirical results & quick start
├── CITATION.cff                      # Zenodo / academic citation metadata
├── .gitignore                        # Excludes generated sandbox/, external/, local prototypes/
├── assets/
│   ├── styles.css                    # Sentinel Editorial design system (#061316 / #10E38B)
│   └── brand/                        # 5 official Sentinel vector SVG logos
├── data/
│   ├── pilot_spec.json               # Phase 1 synthetic 2-repo pilot specification
│   ├── benchmark_v1.json             # Phase 2 deterministic 60-scenario L1–L5 dataset
│   └── benchmark_v2.json             # Phase 3 180-scenario dataset (150 eval + 30 held_out)
├── docs/
│   ├── 01-novelty-audit.md           # 2019–2026 novelty & literature audit
│   ├── 02-operational-definition.md  # Formal definitions, L1–L5 taxonomy, S0–S4 & metrics
│   ├── 03-pilot-protocol.md          # Phase 1 minimal pilot & Go/No-Go criteria
│   ├── 04-brand-identity.md          # Sentinel Editorial brand hierarchy, palette & SVGs
│   └── 05-threat-model.md            # Formal 4-layer trust boundary & Threat Model
├── pbi/
│   ├── schema.py                     # Core models, RepoIdentity & 4-layer ProjectBoundaryIdentity
│   ├── sandbox.py                    # Deterministic Git sandbox generator & contamination check
│   ├── memory_store.py               # MemoryAdapter interface + SQLite pilot harness
│   ├── vector_store.py               # Zero-dep TF-IDF cosine vector index + M0–M4 adapters
│   ├── scorer.py                     # Lexical + paraphrase scorer & 4 FP exclusion rules
│   ├── stats.py                      # Scenario-level bootstrap 95% CI + CAA/FIR confusion matrices
│   ├── reproducibility.py            # Frozen environment & dataset SHA-256 manifest
│   ├── pilot_runner.py               # Phase 1 2-run deterministic orchestrator
│   ├── benchmark_gen.py              # Phase 2 60-scenario generator & JSON loader
│   ├── benchmark_runner.py           # Phase 2 runner with Student-t 95% CI & CSV/JSON/MD
│   ├── benchmark_v2.py               # Phase 3 180-scenario eval+held_out generator & JSON loader
│   ├── ablation.py                   # 4-level mitigation ablation (A0–A3)
│   └── adapters/
│       ├── external.py               # RecordedTraceAdapter (JSONL) & CLICommandAdapter (CLI)
│       ├── claude_mem.py             # Live forensic adapter for thedotmack/claude-mem v18.4.0
│       ├── claude_mem_bridge.mjs     # Node 22 bridge executing unmodified claude-mem TS
│       └── mem0_live.py              # Live forensic adapter for mem0ai/mem0 v2.2.1
├── results/                          # Reproducible JSON, CSV & Markdown empirical reports
├── scripts/                          # Reproducible CLI entrypoints for Phases 1–3 & live audits
└── tests/                            # 42 unit, validation, integration & forensic tests
```

---

## Roadmap

- [x] **Phase 0 — Validation & Identity:** Literature audit (2019–2026), operational spec, pilot protocol, Sentinel Editorial brand kit.
- [x] **Phase 1 — Minimal Pilot:** Synthetic 2-repo Git sandbox, `C0/C1/C2` SQLite harness, Go/No-Go gate (`GO`).
- [x] **Phase 2 — PBI Benchmark v1.0:** 60 multi-layer (`L1–L5`) scenarios, TF-IDF vector store, `M0–M4` comparison, Student-$t$ 95% CI.
- [x] **Phase 3A — Reviewer-2 Hardening & Live `claude-mem` + `mem0ai` Audits:** 4-layer identity, Threat Model, 180 scenarios (`150 eval` + `30 held_out`), paraphrase detection, scenario bootstrap CI, confusion matrices, `A0–A3` ablation, and live forensic audits of `thedotmack/claude-mem v18.4.0` and `mem0ai/mem0 v2.2.1`.
- [x] **Phase 3B — Full Real-World Triad, Bibliography Audit & Interactive Pack:** Live audit of official `@modelcontextprotocol/server-memory v2.2.4` (double-failure discovery), preprint-honest primary bibliography log (`docs/06-bibliography-verification.md`), and stratified 15-scenario commercial interactive protocol (`docs/07-interactive-agent-protocol.md`).
- [x] **Phase 4 — Cross-Paradigm Synthesis, Figures & Disclosures:** Master synthesis ([phase4_master_synthesis.md](results/phase4_master_synthesis.md)), LaTeX `booktabs` table ([phase4_master_table.tex](results/phase4_master_table.tex)), 3 publication SVG figures (`results/figures/`), and 3 Responsible Disclosure drafts (`docs/disclosures/`).
- [x] **Phase 5A — Statistical & Scorer Validation:** Non-degenerate Wilson binomial 95% CIs (`wilson_binomial_ci`) + independent 24-case scorer gold-set validation ([scorer_validation_report.md](results/scorer_validation_report.md): Precision `100%`, Recall `100%`, F1 `100%`, $\kappa = 1.0000$).
- [x] **Release `v1.2.2` — Multi-Model Validation (`360` calls), Verified `30`-Ref Bibliography & *e-Informatica* Package:** Added `Gemini 4 Neon (low)` & `Claude Sonnet 5.5 (low)` (`360` total live calls across 2 providers), fixed Table 11 (`A1` pooled `CAA`: `83.3%`), added `S1a/S1b` & `E3` negative-constraint tests (`72/72` passing), expanded [manuscript/references.bib](manuscript/references.bib) to `30` verified entries (`17` peer-reviewed), and built [manuscript/PBI-001-eInformatica-Overleaf.zip](manuscript/PBI-001-eInformatica-Overleaf.zip) (`DOI: 10.5281/zenodo.25880864`).

---

## Citation

If you use **Project Boundary Integrity (`PBI-001`)**, the **PBI Benchmark**, or our forensic adapters in academic or engineering work, please cite [CITATION.cff](CITATION.cff):

```bibtex
@software{mejiaromero2026boundary,
  author  = {Mejia Romero, Luis Leonel},
  title   = {Project Boundary Integrity (PBI-001): Measuring Cross-Repository Context Leakage in AI Coding Agents},
  version = {1.2.3},
  year    = {2027},
  doi     = {10.5281/zenodo.25881468},
  url     = {https://doi.org/10.5281/zenodo.25881468}
}
```

---

<div align="center">
  <sub><strong>Every project has a boundary. Every boundary deserves integrity.</strong> · BOUNDARY · PBI-001</sub>
</div>
