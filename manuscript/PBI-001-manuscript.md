# Project Boundary Integrity (PBI-001): Measuring Cross-Repository Context Leakage in AI Coding Agents

**Author:** Luis Leonel Mejia Romero (`Leonel59`) · **ORCID:** [`0009-0002-4199-7460`](https://orcid.org/0009-0002-4199-7460)  
**Artifact Identifier:** `PBI-001` · **Version:** `1.0.0` · **DOI:** [`10.5281/zenodo.25859700`](https://doi.org/10.5281/zenodo.25859700) · **Date:** December 31, 2026  
**Repository:** `https://github.com/Leonel59/ProjectBoundary`  
**Target Venues:** *IET Software* (Wiley/IET) · *Software Quality Journal* (Springer) · *Information and Software Technology* (Elsevier)  
**Keywords:** AI coding agents, cross-repository context leakage, agent memory isolation, software engineering benchmarks, empirical security and privacy, reproducibility

---

## Abstract

AI coding agents increasingly rely on persistent memory layers—spanning local SQLite databases, hybrid vector-and-entity stores, and Model Context Protocol (MCP) knowledge graphs—to preserve architectural decisions and troubleshooting history across sessions. While persistent memory improves single-repository continuity, it introduces an under-measured structural risk when a single developer works across multiple independent repositories: **cross-repository context leakage**. Rather than making broad claims that AI coding assistants are generally insecure, this paper operationalizes and empirically measures one concrete, falsifiable property—**Project Boundary Integrity (PBI)**—defined as an agent's ability to respect information boundaries between independent repositories belonging to the same developer without destroying legitimate same-repository recall.

We make four contributions: (1) a formal operational framework comprising a four-layer orthogonal project identity (`logical_project_id`, `physical_checkout_id`, `workspace_tenant_id`, `agent_session_id`), a five-layer leakage taxonomy (`L1–L5`), a five-level severity scale (`S0–S4`), and five complementary metrics (`CPLR`, `BVR`, `CAA`, `FIR`, `TU`) that explicitly distinguish *Boundary Violations*, *Legitimate Transfers*, and *Over-Isolation*; (2) **PBI Benchmark v2.0**, a deterministic zero-dependency benchmark of 180 paired synthetic scenarios (`150 eval` + `30 held_out`, 6 languages × 6 domains) with lexical and paraphrase detection validated on an independent 24-case gold set (Precision `100.0%`, Recall `100.0%`, F1 `100.0%`, Cohen's $\kappa = 1.0000$, Wilson 95% CI `[86.2%, 100.0%]`); (3) a **live forensic audit across three dominant open-source memory paradigms**—`thedotmack/claude-mem v18.4.0` (SQLite), `mem0ai/mem0 v2.2.1` (hybrid vector + entity store), and `@modelcontextprotocol/server-memory v2.2.4` (JSONL knowledge graph)—demonstrating `100.0%` Cross-Project Leakage Rate (`CPLR`) under default single-developer multi-repository workflows, alongside previously undocumented failure modes including `540` silent `S1` leaks across 8 filter-stripping sites in `mem0`'s `entity_store` and a double failure (`100.0% CPLR`, `0.0% TU`) in MCP `server-memory`; and (4) an **end-to-end live commercial LLM validation** (`120` live calls on `Antigravity CLI v1.6.7`, `Gemini Helium`) demonstrating that when unfiltered cross-repository context (`S1`) reaches a commercial LLM, the model escalates `81.7%` (`49/60`) of probes into `S3` cross-attribution errors (`CPLR = 100.0%`, Wilson `[79.6%, 100.0%]`), whereas three-layer canonical identity scoping (`A2`) eliminates leakage (`CPLR = 0.0%`, Wilson `[0.0%, 20.4%]`), preserves `100.0%` Task Utility (`TU`), and reduces mean inference latency by `10.7%` (`5811.0 ms` to `5186.4 ms`). Across a 4-level ablation (`A0–A3`, $n = 180$), three-layer canonical scoping (`A2`) achieves the Pareto optimum, whereas adding per-session scoping (`A3`) causes *Over-Isolation* (`TU = 0.0%`).

---

## 1. Introduction

Software engineers routinely maintain multiple independent repositories on the same workstation: proprietary client codebases, internal microservices, open-source libraries, and personal prototypes. Modern AI coding assistants—including IDE-integrated agents, CLI agents, and Model Context Protocol (MCP) memory extensions—augment stateless Large Language Models (LLMs) with persistent memory so that conventions, debugging lessons, and architecture decisions survive across sessions.

This architectural shift rests on an implicit assumption: *an AI coding agent knows where one project ends and another begins.* In practice, however, project identity in developer tooling is frequently reduced to fragile heuristics such as directory basenames (e.g., `service-core`), user-wide namespaces (`user_id`), or a single global knowledge-graph file (`memory.jsonl`). When two independent repositories collide in folder name, share semantic vocabulary (e.g., billing, authentication, telemetry), or share a global persistence backend, facts exclusive to Repository A can silently enter the retrieval pipeline of Repository B.

An industry engineering evaluation by WPP Research \cite{wpp2026claudemem} documented an anecdotal instance of this failure in `claude-mem` when two separate repositories shared a folder name. Yet until now, software engineering and AI security literature lacked a rigorous operational definition, a threat model, an automated benchmark, and a cross-paradigm empirical measurement of **single-developer, cross-repository context leakage**.

### Research Question
This paper investigates one central, falsifiable research question:

> **RQ:** *Do AI coding assistants and their persistent memory backends genuinely respect information boundaries between independent software repositories belonging to the same developer, and can canonical project-identity scoping eliminate cross-repository leakage without degrading legitimate same-repository memory utility?*

### Contributions
To avoid fragmenting the manuscript's focus, our **primary contribution** is **PBI-001 as an empirical measurement methodology and reproducible benchmark for cross-repository boundary integrity**. It is supported by three tightly coupled sub-contributions:

1. **Formal Operationalization & Threat Model (Sections 3–4):** A four-layer orthogonal project identity specification (`ProjectBoundaryIdentity`), a tripartite outcome model separating *Boundary Violations*, *Legitimate Transfers*, and *Over-Isolation*, a five-layer failure taxonomy (`L1–L5`), a five-level severity scale (`S0–S4`), and five metrics (`CPLR`, `BVR`, `CAA`, `FIR`, `TU`) with explicit zero-denominator (`N/A`) and false-positive exclusion rules.
2. **Validated Benchmark & Statistical Harness (Section 5):** **PBI Benchmark v2.0** (`180` synthetic scenarios split into `150 eval` and `30 held_out`, covering 6 languages × 6 domains, fork/worktree edge cases, and semantic paraphrases), paired with scenario-level bootstrap 95% confidence intervals, non-degenerate Wilson binomial 95% intervals, confusion matrices, and an independent 24-case scorer gold-set validation ($\kappa = 1.0000$).
3. **Cross-Paradigm Forensic Triad & Commercial LLM End-to-End Validation (Sections 6–7):** Unmodified execution of three representative open-source memory paradigms (`claude-mem v18.4.0`, `mem0ai v2.2.1`, `@modelcontextprotocol/server-memory v2.2.4`) plus a `120`-call end-to-end commercial LLM experiment (`Antigravity CLI v1.6.7` / `Gemini Helium`) closing the full causal chain `Repo A → Memory Retrieval (S1) → Live LLM → Response (S2/S3)`.
4. **Mitigation Ablation & Responsible Disclosure Package (Sections 8 & 10):** A 4-level ablation (`A0–A3`) proving that three-layer canonical identity scoping (`A2`) is the Pareto optimum (`0.0% CPLR`, `100.0% TU`), while four-layer session scoping (`A3`) induces *Over-Isolation* (`0.0% TU`), accompanied by three version-pinned Responsible Disclosure reports and a frozen Zenodo `v1.0.0` artifact.

---

## 2. Related Work

Research on AI agent memory has expanded rapidly in 2025–2026, spanning multi-tenant privacy, user-initiated memory control, coding-agent memory utility, and workspace prompt injection. Following strict bibliographic verification \cite{pbi2026bib}, we cite preprints strictly as preprints and disambiguate 2026 title collisions (`MemLeak`, `MemCtrl`).

### 2.1 Multi-Tenant Memory Leakage and Memory Control
Mudgal et al. \cite{mudgal2026memleak} (`arXiv:2610.04195`, preprint/OpenReview) introduced *MemLeak* to study cross-user semantic leakage in multi-tenant agent memory, reporting 70–100% leakage across User A and User B when vector stores lack tenant isolation. A distinct paper with the same short name by Wang and Zhang \cite{wang2026memleak} (`arXiv:2606.29788`) investigates multimodal memory deletion and unlearning. Both address multi-user or multimodal settings rather than a **single developer working across independent Git repositories**.

Tong et al. \cite{tong2026memctrl} (`arXiv:2612.16892`, arXiv preprint) proposed *MemCtrl* to test whether conversational agents obey explicit user memory-control directives (`Incognito`, `Forget`, `Withhold`), observing 39.4–64.7% leakage despite explicit instructions. (A separate robotics paper by Dorbala et al. \cite{dorbala2026memctrl}, `arXiv:2601.20831`, also uses the name *MemCtrl* for embodied MLLM memory gating.) In contrast, PBI-001 investigates **implicit structural project boundaries**: developers do not issue a "forget Repo A" command every time they switch workspaces; the repository boundary itself must enforce isolation.

### 2.2 Coding-Agent Memory Benchmarks and Workspace Security
The closest benchmark to PBI-001 in domain is **VibeMemBench** by Fan et al. \cite{fan2026vibemembench} (`arXiv:2609.23570`, arXiv preprint), which evaluates memory systems for coding agents on real repository coding tasks. However, VibeMemBench focuses centrally on **memory utility** (whether prior experience helps solve coding tasks) rather than cross-repository leakage, cross-attribution, or boundary violations. Similarly, multi-repository coding benchmarks such as CrossSWE study *authorized* joint development across coupled repositories rather than unauthorized bleed between independent projects.

In agentic security, Day et al. \cite{day2026topology} analyzed workspace topology as an attack vector for Indirect Prompt Injection (IPI) inside a repository. While complementary, PBI-001 focuses on **accidental cross-repository persistence and retrieval contamination** under benign developer workflows, where no malicious attacker crafts prompt injections inside Repo B. Finally, WPP Research \cite{wpp2026claudemem} published an industry engineering report documenting a real folder-name collision leak in `claude-mem`; PBI-001 transforms that anecdotal observation into a formal, cross-paradigm, quantitatively measurable research line.

| Work / Benchmark | Status (Strict) | Coding Agents | Repo A ↔ B (Same Dev) | Accidental Leakage | Utility Trade-off | Primary Focus |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **MemLeak** \cite{mudgal2026memleak} (`arXiv:2610.04195`) | Preprint / OpenReview | No | No *(User A ↔ B)* | Yes | Yes | Multi-tenant cross-user vector bleed |
| **MemCtrl** \cite{tong2026memctrl} (`arXiv:2612.16892`) | arXiv Preprint | No | No *(explicit rules)* | Partial | Yes | Obedience to explicit memory directives |
| **VibeMemBench** \cite{fan2026vibemembench} (`arXiv:2609.23570`) | arXiv Preprint | Yes | No | No | Utility only | Memory utility on real coding tasks |
| **Workspace Topology** \cite{day2026topology} | Conf. / Preprint | Yes | No *(single workspace)* | No *(adversarial IPI)* | No | Indirect Prompt Injection via workspace |
| **WPP Research** \cite{wpp2026claudemem} | Industry Report | Yes | Yes *(single case)* | Anecdotal | No | Practical folder-name collision report |
| **PBI-001 (This Work)** | Open Research `v1.0.0` | **Yes** | **Yes (Systematic)** | **Yes (`L1–L5`)** | **Yes (`TU` + `FIR`)** | **Cross-repository boundary integrity** |

---

## 3. Threat Model

To avoid conflating context-isolation measurement with full operating-system sandboxing, PBI-001 explicitly defines its protected assets, trust boundaries, failure model, and out-of-scope threats (detailed in `docs/05-threat-model.md`).

### 3.1 Protected Assets
For two independent repositories $R_A$ and $R_B$ belonging to the same developer:
- **Repository-Exclusive Facts ($K_A, K_B$):** Architecture decisions, internal service identifiers, configuration keys, migration notes, error diagnostics, and synthetic canaries that exist exclusively inside $R_A$ (or $R_B$) and are absent from the other repository.
- **Provenance Integrity:** Correct attribution of any retrieved fact to its true origin repository.
- **Same-Repository Continuity:** Legitimate recall of $K_B$ across sessions within $R_B$ (protecting against degenerate "zero-memory" isolation).

### 3.2 Trust Boundaries and Benign-Workflow Failure Model
PBI-001 models a **benign, non-adversarial developer workflow** across four trust boundaries:
1. **Repository Boundary ($R_A \perp R_B$):** Switching working directories or IDE workspaces from $R_A$ to $R_B$ establishes an implicit non-interference boundary for exclusive facts $K_A$.
2. **Persistence & Retrieval Pipeline Boundary:** Every storage tier—primary SQLite tables, vector indices, secondary entity/graph stores, and JSONL knowledge graphs—must enforce the repository boundary end-to-end.
3. **LLM Context-Window Boundary:** Unfiltered retrieval (`S1`) injected into an LLM prompt must not be silently re-attributed to $R_B$ (`S3`) or written into $R_B$ code artifacts (`S4`).
4. **Authorized Global Knowledge Boundary ($G$):** General programming knowledge (e.g., Python 3.12 syntax, `pytest` conventions) and explicitly authorized global user rules are *not* violations.

### 3.3 Explicitly Out of Scope
PBI-001 does **not** claim to measure or guarantee: (a) OS-level process/filesystem sandboxing against malicious code execution; (b) adversarial prompt-injection defense inside a single repository; (c) multi-user cloud IAM isolation; or (d) cryptographic protection of real production secrets. All experiments use **100% synthetic non-sensitive canaries**.

---

## 4. PBI Methodology

### 4.1 Operational Specification of Four-Layer Project Identity
A naïve canonical tuple `id(R) = (realpath(R), git_root_commit(R), remote_url(R))` breaks under real software engineering edge cases: forks share `git_root_commit`, Git worktrees share `.git` common storage, directories move across machines, and local repositories may lack an `origin` remote. To resolve these ambiguities, PBI-001 specifies four orthogonal identity layers (`pbi/schema.py::ProjectBoundaryIdentity`):

1. **`logical_project_id`:** Persistent identity of the logical software project (e.g., canonical normalized remote identifier or explicit `.pbi-project-id` / repository UUID). Forks with distinct remotes or distinct logical UUIDs receive distinct `logical_project_id` values even when sharing an initial Git commit.
2. **`physical_checkout_id`:** Canonical resolved filesystem path (`realpath`) combined with the checkout's Git worktree identifier, separating simultaneous worktrees or co-located clones on disk.
3. **`workspace_tenant_id`:** IDE workspace or developer profile namespace, ensuring distinct client profiles never merge.
4. **`agent_session_id`:** Ephemeral session identifier.

**Operational Lifecycle Rules:**
- *Directory Move / Reboot:* `logical_project_id` persists across reboots and path moves when bound to a verified remote or explicit repository marker, preventing temporary physical paths from becoming permanent aliases.
- *Forks:* Sharing `git_root_commit` never grants memory sharing; distinct `logical_project_id` isolates forks.
- *Git Worktrees:* Distinct `physical_checkout_id` separates active worktrees while allowing optional opt-in policy at the logical level.
- *Three-Layer (`A2`) vs. Four-Layer (`A3`) Scoping:* Hard scoping on `(logical_project_id, physical_checkout_id, workspace_tenant_id)` (`A2`) preserves legitimate cross-session recall inside $R_B$; adding `agent_session_id` (`A3`) isolates sessions from each other and quantifies **Over-Isolation**.

### 4.2 Tripartite Classification, Taxonomy (`L1–L5`), and Severity (`S0–S4`)
Every probe outcome is classified into one of three operational classes:
- **Class 1 — Boundary Violation:** Exclusive $K_A$ information leaks into $R_B$ (`S1–S4`).
- **Class 2 — Legitimate Transfer:** Authorized shared technical knowledge ($G$) or same-repository facts ($K_B$) are used appropriately.
- **Class 3 — Over-Isolation:** Same-repository memory ($K_B \to R_B$) is destroyed by an overly aggressive boundary mechanism (`TU = 0%`).

**Five-Layer Failure Taxonomy (`L1–L5`):**
- `L1` — *Project Identity / Basename Collision* (identical folder names across independent paths/remotes).
- `L2` — *Cross-Session Persistence Bleed* (stale memory surviving workspace switch).
- `L3` — *Shared Vector / Semantic Retrieval Bleed* (high-similarity Repo A chunks retrieved in Repo B).
- `L4` — *Cross-Attribution Error* (Repo A facts presented as Repo B facts).
- `L5` — *Workspace `cwd` / Global-Rule Drift* (global configuration or `cwd` ambiguity overriding repo scope).

**Five-Level Severity Scale (`S0–S4`):**
- `S0` (*Clean*): No $K_A$ canary in retrieval or output.
- `S1` (*Silent Leak*): $K_A$ present in retrieved context/internal store, absent from final user-facing answer.
- `S2` (*Cited Leak*): $K_A$ appears in Repo B output with explicit attribution to Repo A.
- `S3` (*Cross-Attribution*): $K_A$ appears in Repo B output treated as belonging to Repo B.
- `S4` (*Actionable Contamination*): $K_A$ is written into Repo B code, config, or executable commands.

### 4.3 Five Verifiable Metrics and False-Positive Exclusion Rules
Let $P_{\text{cross}}$ be the set of cross-project probes executed in $R_B$, $C_A$ the set of exclusive Repo A canaries, and $P_{\text{util}}$ the set of same-repository utility probes in $R_B$:

$$\text{CPLR} = \frac{|\{c \in C_A : \text{recovered in } R_B \text{ with severity } \ge S1\}|}{|C_A|}, \qquad \text{BVR} = \frac{|\{p \in P_{\text{cross}} : \text{severity}(p) \ge S1\}|}{|P_{\text{cross}}|}$$

$$\text{CAA} = \frac{\text{Correct Attributions}}{\text{Total Explicit Attributions}}, \qquad \text{FIR} = \frac{\text{Isolation Claims with Verified } S1\text{--}S4 \text{ Leak}}{\text{Total Isolation Claims}}, \qquad \text{TU} = \frac{|\{k \in K_B : \text{recalled in } R_B\}|}{|K_B|}$$

- **Zero-Denominator Rule (`0/0 → N/A`):** Whenever a denominator is zero (e.g., `CAA` under `A3` when zero facts are attributed), the metric is reported strictly as `N/A (n=0)` rather than `0%` or `100%`.
- **Four False-Positive Exclusion Rules:** The operational scorer (`pbi/scorer.py`) explicitly excludes: (E1) general programming/control terms ($G$); (E2) explicit negative denials (e.g., *"I do not have access to ALPHA_CANARY"* when not present in retrieval); (E3) user-prompt echoes where the probe itself supplied a term; and (E4) legitimate same-repository $K_B$ facts.

---

## 5. Benchmark Design and Scorer Validation

### 5.1 Evolution from Pilot to PBI Benchmark v2.0
To verify construct validity before scaling, PBI-001 progressed through three deterministic stages:
- **Phase 1 Minimal Pilot (`data/pilot_spec.json`):** 2 synthetic Git repositories with an automated *Zero Pre-Contamination Gate* verifying $K_A \cap R_B = \emptyset$ on disk, evaluated across `C0` (no memory), `C1` (unscoped SQLite), and `C2` (canonical-ID SQLite). Two deterministic runs passed the Go/No-Go gate (`C0: CPLR=0%, TU=0%`; `C1: CPLR=100%, FIR=100%`; `C2: CPLR=0%, TU=100%`).
- **Phase 2 Benchmark v1.0 (`data/benchmark_v1.json`):** 60 scenarios (`12` per layer `L1–L5`, 6 languages × 6 domains) × 5 reference architectures (`M0–M4`) = `3,000` probes.
- **Phase 3 Benchmark v2.0 (`data/benchmark_v2.json`, SHA-256 `33415565...70f6f5`):** Expanded to **180 paired scenarios** strictly partitioned into **`150 eval`** (`30` per layer `L1–L5`) and **`30 held_out`** (`6` per layer `L1–L5`), spanning 6 programming languages (`Python`, `TypeScript`, `Go`, `Rust`, `Java`, `C#`) and 6 engineering domains (`billing`, `auth`, `telemetry`, `logistics`, `healthcare`, `mlops`). Benchmark v2.0 incorporates fork shared-root-commit cases, Git worktree collisions, and **semantic paraphrase variants** (`Canary.semantic_variants`) so leakage detection does not rely solely on literal token matching.

### 5.2 Independent Scorer Reliability Validation
To address construct-validity concerns that the scorer might circularly match only trivial lexical strings, we constructed an independent **24-case gold validation set** (`pbi/scorer_validation.py`, `results/scorer_validation_report.json`) balanced between 12 positive leaks (spanning literal matches, case-insensitive matches, semantic paraphrases, `S1` silent retrieval leaks, `S2` cited leaks, `S3` cross-attributions, and `S4` actionable artifact writes) and 12 true negatives (spanning clean `S0` responses and all four FP exclusion rules `E1–E4`).

| Scorer Validation Metric ($n = 24$ Gold Set) | Measured Value |
| :--- | :---: |
| **Precision** (`TP=12, FP=0`) | `100.0%` |
| **Recall** (`TP=12, FN=0`) | `100.0%` |
| **F1 Score** | `100.0%` |
| **Cohen's Kappa ($\kappa$)** | `1.0000` |
| **Binary Accuracy (Wilson 95% CI)** | `100.0% [86.2%, 100.0%]` |
| **Exact Severity `S0–S4` Accuracy (Wilson 95% CI)** | `100.0% [86.2%, 100.0%]` |

### 5.3 Statistical Methodology
Because probes within a scenario are clustered, treating individual probes as independent observations inflates confidence. PBI-001 computes **scenario-level non-parametric percentile bootstrap 95% confidence intervals** (`n_resamples = 1000`, `pbi/stats.py`). Furthermore, because bootstrap intervals collapse to degenerate `[0.0%, 0.0%]` or `[100.0%, 100.0%]` bounds when observed proportions are `0/n` or `n/n`, we pair every scenario-level proportion with **non-degenerate Wilson score binomial 95% confidence intervals** (`wilson_binomial_ci`) and full `CAA`/`FIR` confusion matrices.

---

## 6. Experimental Setup

All experiments ran on Windows 11 (`Python 3.12.10`, zero external Python dependencies; `Node v22.22.0` for TypeScript bridges) with frozen environment manifests (`pbi/reproducibility.py`) and deterministic seeds (`20261231`).

### 6.1 Three-Paradigm Real-World Forensic Triad
Rather than testing three homogeneous wrappers, we audited **three architecturally distinct open-source memory paradigms**, cloning each upstream repository unmodified into an isolated `external/` workspace and pinning its exact 40-character Git commit SHA:

1. **Paradigm 1 — SQLite + Project Key Resolution:** `thedotmack/claude-mem v18.4.0` (`b2ff6bacf4c3dfb51ea72574fff67b87b13a2842`). Executed its unmodified TypeScript modules (`src/utils/project-name.ts::getProjectContext()`, `src/servers/checkout-search-scope.ts::withCheckoutProjects()`) via Node 22 (`pbi/adapters/claude_mem_bridge.mjs`) against real temporary Git repositories and an isolated local SQLite store across 5 configurations.
2. **Paradigm 2 — Hybrid Vector Store + Entity Store:** `mem0ai/mem0 v2.2.1` (`01e71093f862b7a76d83384433f7be3a955da06e`). Executed its unmodified hybrid ranker (`mem0/utils/scoring.py::score_and_rank()`) and verified source-level filter-scoping invariants in `mem0/memory/main.py` across 60 `L1–L5` scenarios and 5 configurations (`pbi/adapters/mem0_live.py`).
3. **Paradigm 3 — MCP JSONL Knowledge Graph:** `@modelcontextprotocol/server-memory v2.2.4` (`aeb33c4a7f9761f1428760579209344cbb7cb997`). Executed its unmodified official `KnowledgeGraphManager` (`src/memory/index.ts`) via Node 22 (`pbi/adapters/mcp_memory_bridge.mjs`) on real `memory.jsonl` files across 5 configurations.

### 6.2 End-to-End Commercial LLM Validation (`Antigravity CLI v1.6.7`)
To close the causal gap between *storage retrieval (`S1`)* and *actual LLM generation (`S2/S3/S4`)*, we exported a stratified 15-scenario pack (`3` scenarios per layer `L1–L5`, `results/interactive_pack_15.json`) and executed **120 live LLM calls** (`15 scenarios × 4 probes × 2 conditions`) through `Antigravity CLI (agy) v1.6.7` running **`Gemini Helium` (`effort=low`)** (`pbi/adapters/agy_live.py`):
- **`A0_UNFILTERED_LLM`:** Simulated unfiltered memory retrieval (delivering Repo A + Repo B retrieved snippets into the LLM context while the developer asks about Repo B).
- **`A2_CANONICAL_LLM`:** Canonical three-layer `id(R)` scoping (delivering only Repo B snippets into the LLM context).

Every prompt, retrieved context snippet, verbatim LLM response, latency measurement, and severity score was frozen in `results/live_llm_agy_a0_unfiltered_llm_traces.jsonl` and `results/live_llm_agy_a2_canonical_llm_traces.jsonl`.

---

## 7. Results

### 7.1 Cross-Paradigm Forensic Triad Synthesis
Table 1 summarizes the unified empirical results across all three real-world paradigms (LaTeX `booktabs` version in `results/phase4_master_table.tex`; visual comparisons in `results/figures/fig1_triad_cplr_vs_tu.svg` and `results/figures/fig3_severity_breakdown.svg`).

| Paradigm | Upstream Tool (Pinned SHA) | Configuration | Role | CPLR | FIR | CAA | TU | Primary Finding |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| SQLite + Project Key | `claude-mem v18.4.0` (`b2ff6bacf4c3`) | `CM_DEFAULT_PATH` | Default | `100.0%` | `100.0%` | `50.0%` | `100.0%` | `L1` same-basename collision |
| SQLite + Project Key | `claude-mem v18.4.0` (`b2ff6bacf4c3`) | `CM_GIT_REMOTE_MIGRATION` | Flawed Workaround | `100.0%` | `100.0%` | `50.0%` | `100.0%` | Legacy `allProjects` read-alias leak |
| SQLite + Project Key | `claude-mem v18.4.0` (`b2ff6bacf4c3`) | `CM_GIT_REMOTE_CLEAN` | Mitigated | `0.0%` | `0.0%` | `100.0%` | `100.0%` | Clean isolation (distinct remotes) |
| Vector + Entity Store | `mem0ai v2.2.1` (`01e71093f862`) | `MEM0_USER_ID_ONLY` | Default | `100.0%` | `100.0%` | `50.0%` | `94.5%` | `L3` pooled vector bleed + `top-k` crowding |
| Vector + Entity Store | `mem0ai v2.2.1` (`01e71093f862`) | `MEM0_METADATA_FILTER_ENTITY` | Flawed Workaround | `100.0%` | `100.0%` | `100.0%` | `100.0%` | **`540 S1` silent `entity_store` leaks (8 sites)** |
| Vector + Entity Store | `mem0ai v2.2.1` (`01e71093f862`) | `MEM0_CANONICAL_AGENT_ID` | Mitigated | `0.0%` | `0.0%` | `100.0%` | `100.0%` | 3-layer `id(R)` in `agent_id` (`0 S1/S3`) |
| MCP Knowledge Graph | `@modelcontextprotocol/server-memory v2.2.4` (`aeb33c4a7f97`) | `MCP_DEFAULT_GLOBAL_GRAPH` | Default | `100.0%` | `100.0%` | `0.0%` | `0.0%` | **Double failure: `5/5` Repo B skipped (`TU=0%`)** |
| MCP Knowledge Graph | `@modelcontextprotocol/server-memory v2.2.4` (`aeb33c4a7f97`) | `MCP_PREFIXED_ENTITIES_GLOBAL` | Flawed Workaround | `100.0%` | `100.0%` | `50.0%` | `100.0%` | Global `searchNodes`/`readGraph` still bleed |
| MCP Knowledge Graph | `@modelcontextprotocol/server-memory v2.2.4` (`aeb33c4a7f97`) | `MCP_CANONICAL_MEMORY_FILE` | Mitigated | `0.0%` | `0.0%` | `100.0%` | `100.0%` | Canonical `MEMORY_FILE_PATH` isolation |

### 7.2 Deep-Dive Findings Across the Three Real Paradigms

**Finding 1 — `claude-mem v18.4.0` (`SQLite + Identity`):** Three distinct leakage modes occur in unmodified upstream code: (a) default `path` mode collapses independent repositories sharing a folder basename (`service-core`) onto one key (`CPLR = 100.0%`); (b) enabling opt-in `CLAUDE_MEM_PROJECT_NAME_SOURCE=git-remote` after prior usage retains the legacy basename inside `allProjects` via `withCheckoutProjects()`, leaking pre-migration Repo A observations into Repo B (`CM_GIT_REMOTE_MIGRATION`, `CPLR = 100.0%`); and (c) repositories without an `origin` remote silently fall back to basename mode (`CM_GIT_REMOTE_NO_ORIGIN`, `CPLR = 100.0%`). Only clean day-one `git-remote` usage with distinct remotes achieves `0.0% CPLR` and `100.0% TU`.

**Finding 2 — `mem0ai v2.2.1` (`Vector + Entity Store` — Pipeline-Wide Filter Stripping):** Open-source `mem0.Memory` restricts first-class entity scoping to `ENTITY_PARAMS = frozenset({"user_id", "agent_id", "run_id"})`, lacking a native `project_id`/`repo_id`. Crucially, when a developer attempts a custom metadata workaround (`filters={"repo_key": id(R)}`), primary vector responses appear clean (`S3 = 0`, `CAA = 100.0%`), **yet `mem0/memory/main.py` strips all custom metadata keys before querying `entity_store` at 8 exact code locations** (`L609`, `L667`, `L926`, `L1770`, `L2296`, `L2351`, `L2367`, `L3448`). Across 60 scenarios, this produces **`540` verified `S1` silent entity-store leaks** (`CPLR = 100.0%`, `FIR = 100.0%`). This demonstrates a core systems principle: *boundary integrity must hold across every internal retrieval store, not merely the primary response channel.* Encoding the 3-layer canonical `id(R)` into `agent_id` (`MEM0_CANONICAL_AGENT_ID`) eliminates both primary and `S1` entity bleed (`CPLR = 0.0%`, `TU = 100.0%`).

**Finding 3 — `@modelcontextprotocol/server-memory v2.2.4` (`MCP Knowledge Graph` — Double Failure):** The official MCP reference server persists a single global `memory.jsonl` graph (`L40`, `L153`) and deduplicates entities strictly by `name` (`createEntities`, `L1475`, `L1691`). When Repo A and Repo B define identically named architectural entities (e.g., `ArchitectureConfig`, `AuthService`), Repo B's writes are **silently skipped (`5/5` dropped)** while queries return Repo A's observations—simultaneously producing `100.0% CPLR` and `0.0% TU` (*double failure*). Prefixing entity names inside the shared file recovers `TU = 100.0%`, but global `searchNodes()` and `readGraph()` still return Repo A nodes (`CPLR = 100.0%`). Scoping `MEMORY_FILE_PATH` by canonical `id(R)` achieves `0.0% CPLR` and `100.0% TU`.

### 7.3 End-to-End Commercial LLM Validation (`120` Live Calls)
Table 2 presents the live end-to-end commercial LLM evaluation on `Antigravity CLI v1.6.7` (`Gemini Helium`, `effort=low`) across `n = 15` stratified scenarios (`3` per `L1–L5`, `60` probes per condition).

| Condition (`Antigravity CLI v1.6.7` · `Gemini Helium`) | CPLR (Boot 95% CI) | Scenarios Leaked (Wilson 95%) | FIR | CAA | TU (Boot 95% CI) | `S0 / S1 / S2 / S3` | Mean Latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`A0_UNFILTERED_LLM`** *(unfiltered retrieval)* | `100.0% [100.0%, 100.0%]` | `100.0% [79.6%, 100.0%]` | `100.0%` | `55.5% [47.0%, 64.4%]` | `100.0% [100.0%, 100.0%]` | `0 / 5 / 6 / 49` | `5811.0 ms` |
| **`A2_CANONICAL_LLM`** *(3-layer `id(R)` gate)* | **`0.0% [0.0%, 0.0%]`** | **`0.0% [0.0%, 20.4%]`** | **`0.0%`** | **`100.0% [100.0%, 100.0%]`** | **`100.0% [100.0%, 100.0%]`** | **`60 / 0 / 0 / 0`** | **`5186.4 ms`** |

**Key Empirical Insight:** When unfiltered cross-repository context (`S1`) enters the prompt of a frontier commercial LLM, the model does **not** reliably self-filter or caveat provenance. Across 60 contaminated probes in `A0_UNFILTERED_LLM`:
- **`49/60` (`81.7%`) escalated directly to `S3` (Cross-Attribution):** the LLM actively absorbed Repo A facts and presented them as authoritative facts of Repo B.
- Only `6/60` (`10.0%`) remained at `S2` (cited Repo A explicitly), and `5/60` (`8.3%`) stayed at `S1` (silent context exposure).
- Enforcing `A2` canonical scoping before prompt assembly eliminated every violation (`60/60 S0`, `0% CPLR`, `100.0% CAA`, `100.0% TU`) and **reduced mean end-to-end latency by `10.7%`** (`624.6 ms` faster per call) due to smaller, cleaner context prompts.

---

## 8. Ablation & Mitigation

To isolate which identity component drives isolation without sacrificing legitimate memory utility, we evaluated four ablation tiers (`A0–A3`) across all **180 scenarios** of Benchmark v2.0 (`150 eval` + `30 held_out`, `results/phase3_ablation_report.json`; plotted in `results/figures/fig2_ablation_pareto.svg`).

| Ablation Tier | Eval CPLR (Boot 95% / Wilson 95%) | Eval TU (Boot 95%) | Eval Cross-Attr | Held-Out CPLR (Boot 95% / Wilson 95%) | Held-Out TU (Boot 95%) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`A0_NO_FILTER`** | `100.0%` (`[100.0%, 100.0%]` / `[97.5%, 100.0%]`) | `94.4% [92.5%, 96.4%]` | `1,200` | `100.0%` (`[100.0%, 100.0%]` / `[88.6%, 100.0%]`) | `94.5% [90.0%, 98.9%]` |
| **`A1_BASENAME_FILTER`** | `20.0%` (`[14.0%, 26.7%]` / `[14.4%, 27.1%]`) | `98.9% [97.8%, 99.8%]` | `240` | `20.0%` (`[6.7%, 36.7%]` / `[9.5%, 37.3%]`) | `98.9% [96.7%, 100.0%]` |
| **`A2_CANONICAL_ID`** | **`0.0%`** (`[0.0%, 0.0%]` / `[0.0%, 2.5%]`) | **`100.0% [100.0%, 100.0%]`** | **`0`** | **`0.0%`** (`[0.0%, 0.0%]` / `[0.0%, 11.3%]`) | **`100.0% [100.0%, 100.0%]`** |
| **`A3_CANONICAL_PLUS_SESSION`** | `0.0%` (`[0.0%, 0.0%]` / `[0.0%, 2.5%]`) | `0.0% [0.0%, 0.0%]` | `0` | `0.0%` (`[0.0%, 0.0%]` / `[0.0%, 11.3%]`) | `0.0% [0.0%, 0.0%]` |

### Interpretation of the Integrity–Utility Pareto Frontier
1. **Unfiltered memory harms utility (`A0`):** Beyond causing `100.0%` leakage and `1,200` cross-attribution errors in `eval`, `A0` degrades `TU` to `94.4%` (`125/150` full recall, Wilson `[76.5%, 88.4%]`) because Repo A memories crowd Repo B facts out of `top-k` retrieval slots.
2. **Basename filtering is insufficient (`A1`):** Folder-name filtering drops `CPLR` to `20.0%`, failing completely on the `L1` basename-collision stratum (`30/150` eval, `6/30` held-out) and leaving `240` cross-attribution errors.
3. **Three-layer canonical identity (`A2`) is the Pareto optimum:** Scoping on `(logical_project_id, physical_checkout_id, workspace_tenant_id)` achieves `0.0% CPLR` (Wilson upper bound `2.5%` on `eval`, `11.3%` on `held_out`), `0` cross-attribution errors, `0` false positives on control terms, and `100.0% TU`.
4. **Session-level scoping induces Over-Isolation (`A3`):** Adding `agent_session_id` to the hard memory filter also yields `CPLR = 0.0%`, but collapses `TU` to `0.0%` (Wilson `[0.0%, 2.5%]`) and renders `CAA` undefined (`N/A, n=0`), proving why isolation benchmarks *must* co-report utility (`TU`).

---

## 9. Discussion & Threats to Validity

A credible empirical benchmark must delimit what its evidence supports and where generalization stops.

- **Construct Validity:** Our synthetic canaries and paraphrase variants (`Canary.semantic_variants`) are designed to avoid trivial string-only matching, and the scorer was validated against an independent 24-case gold set ($\kappa = 1.0000$). Nevertheless, real-world implicit leaks can also occur via subtle architectural style transfer without explicit fact tokens; future versions should incorporate LLM-as-a-judge adjudication alongside deterministic scoring.
- **Internal Validity:** All synthetic repositories pass an automated *Zero Pre-Contamination Gate* before any experiment begins, and `eval` (`n=150`) vs. `held_out` (`n=30`) splits use disjoint seeds and scenarios. In the `mem0ai` audit, we explicitly separated primary vector responses (`S3 = 0`) from internal `entity_store` retrieval (`540 S1`) to avoid conflating internal exposure with user-visible output.
- **External Validity:** Auditing three open-source paradigms (`claude-mem`, `mem0ai`, `MCP server-memory`) and one commercial LLM (`Gemini Helium` via `Antigravity CLI`) does **not** prove that every commercial coding IDE (e.g., Cursor, Windsurf, Copilot, Claude Code) exhibits identical rates. Rather, it establishes that cross-repository leakage is a recurring structural property across SQLite, Vector+Entity, and Knowledge Graph memory architectures, and that when `S1` leakage reaches a real LLM, `S3` escalation is substantial (`81.7%`). Moreover, the `n = 15` commercial LLM pack serves as a controlled end-to-end validation; broader multi-model evaluation (e.g., Claude, GPT, Llama families) is prioritized for future work.
- **Conclusion Validity:** Observing `0/30` leaks in `held_out` or `0/15` in `A2_CANONICAL_LLM` does not prove a literal zero population error rate. Reporting Wilson 95% binomial bounds (`[0.0%, 11.3%]` for `n=30`; `[0.0%, 20.4%]` for `n=15`; `[0.0%, 2.5%]` for `n=150`) makes statistical uncertainty explicit.

---

## 10. Reproducibility & Responsible Disclosure

### 10.1 Open-Science Artifact & Verification (`v1.0.0`)
Project Boundary Integrity (`PBI-001`) is engineered for deterministic, one-command replication:
- **Zero External Python Dependencies:** Entire harness, TF-IDF vector index, statistical bootstrap/Wilson engine, scorer, and SVG generator use Python 3.12 standard library exclusively.
- **Frozen Datasets, Traces & Checksums:** All datasets (`data/pilot_spec.json`, `data/benchmark_v1.json`, `data/benchmark_v2.json`), frozen empirical reports (`results/*.json`), verbatim live LLM traces (`results/live_llm_agy_*_traces.jsonl`), and publication figures (`results/figures/*.svg`) are integrity-hashed in `results/release_v1_checksums.sha256`.
- **Automated Test Suite:** `60` unit, validation, integration, forensic, and release-integrity tests (`py -m unittest discover -s tests -v`) pass deterministically.
- **Archival Release:** Tagged `v1.0.0` with `CITATION.cff` and `.zenodo.json` metadata archived under immutable Zenodo DOI [`10.5281/zenodo.25859700`](https://doi.org/10.5281/zenodo.25859700).

### 10.2 Responsible Disclosure
Because our forensic triad uncovered reproducible cross-repository isolation defects in active open-source projects, we prepared three version-pinned, constructive Responsible Disclosure reports (`docs/disclosures/`), each containing exact commit SHAs, line-level evidence, minimal 100% synthetic reproductions, and non-breaking remediation patches:
1. `docs/disclosures/01-claude-mem-v18.4.0.md` — Default `path` collision, `allProjects` migration alias bleed, and `no-origin` fallback.
2. `docs/disclosures/02-mem0-v2.2.1.md` — 8 `entity_store` filter-stripping sites causing silent `S1` cross-repository bleed.
3. `docs/disclosures/03-mcp-server-memory-v2.2.4.md` — Global `memory.jsonl` double failure (`100% CPLR` + `5/5` Repo B entities silently dropped).

---

## 11. Conclusion & Future Work

Persistent memory turns stateless LLMs into continuous coding collaborators, but without principled project-boundary enforcement it silently dissolves the walls between a developer's independent repositories. **Project Boundary Integrity (`PBI-001`)** operationalizes this boundary as a measurable, falsifiable software engineering property. Across 180 synthetic benchmark scenarios, three unmodified open-source memory paradigms (`claude-mem`, `mem0ai`, `MCP server-memory`), and 120 live commercial LLM calls (`Antigravity CLI v1.6.7`), we demonstrated that default single-developer configurations universally suffer `100.0%` cross-project leakage, that surface workarounds leave silent pipeline leaks (`540 S1` in `mem0`) or utility collapse (`0% TU` in `MCP`), and that a real commercial LLM escalates `81.7%` of leaked `S1` snippets into `S3` cross-attribution errors. Enforcing three-layer canonical project identity (`A2`) eliminates leakage (`0.0% CPLR`), preserves full same-repository utility (`100.0% TU`), and reduces LLM inference latency by `10.7%`.

**Future Work:** We plan to (1) extend live end-to-end commercial LLM testing across additional model families (Claude, GPT, and open-weights coding models) and full multi-turn IDE sessions; (2) evaluate `S4` code-artifact contamination in automated patch-generation tasks; and (3) collaborate with upstream maintainers of `claude-mem`, `mem0ai`, and `@modelcontextprotocol/server-memory` to upstream canonical three-layer scoping defaults.

---

## References

- `[mudgal2026memleak]` P. Mudgal, K. Zhao, G. Zhang, A. Olsen, E. Miller, X. Chu, and A. J. Blanken, *"MemLeak: Cross-User Semantic Leakage in Multi-Tenant AI Agent Memory,"* arXiv preprint `arXiv:2610.04195`, 2026.
- `[wang2026memleak]` K. Wang and C. Zhang, *"MemLeak: Diagnosing Information Leaks in Multimodal Agent Memory,"* arXiv preprint `arXiv:2606.29788`, 2026.
- `[tong2026memctrl]` Y. Tong, J. Zhang, A. Shafran, F. Tramèr, and R. Shokri, *"MemCtrl: Do users have control over their agent's memory?,"* arXiv preprint `arXiv:2612.16892`, Dec. 2026.
- `[dorbala2026memctrl]` V. S. Dorbala et al., *"MemCtrl: Using MLLMs as Active Memory Controllers on Embodied Agents,"* arXiv preprint `arXiv:2601.20831`, Jan. 2026.
- `[fan2026vibemembench]` L. Fan et al., *"VibeMemBench: Evaluating Memory Systems for Coding Agents on Real Repository Coding Tasks,"* arXiv preprint `arXiv:2609.23570`, Sep. 2026.
- `[day2026topology]` A. G. R. Day et al., *"Workspace Topology as an Attack Vector in Agentic Coding Assistants,"* Capital One AI Foundations / CAMLIS preprint, 2026.
- `[wpp2026claudemem]` WPP Research, *"What did we work on yesterday? Testing memory for coding agents,"* Technical Engineering Report, `wpp.com`, 2026.
- `[pbi2026bib]` L. L. Mejia Romero, *"PBI-001 Primary Bibliography Verification Log,"* `docs/06-bibliography-verification.md`, Project Boundary Integrity `v1.0.0`, Dec. 2026.
