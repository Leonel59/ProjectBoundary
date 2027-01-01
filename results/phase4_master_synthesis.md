# PBI-001-PHASE4-MASTER-SYNTHESIS — Unified Cross-Paradigm Empirical Synthesis

- **Generated (UTC):** `2027-01-01T05:35:13.009991+00:00`
- **Sources:** Frozen Phase 3 JSON reports (`real_claude_mem_report.json`, `real_mem0_report.json`, `real_mcp_memory_report.json`, `phase3_ablation_report.json`)

## Table 1 — Real-World 3-Paradigm Forensic Triad (`Default` vs `Flawed Workaround` vs `Canonical Mitigation`)

| Paradigm | Upstream Tool (Pinned SHA) | Configuration | Role | CPLR | FIR | CAA | TU | Primary Finding |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| SQLite + Project Key | `claude-mem v18.4.0` (`b2ff6bacf4c3`) | `CM_DEFAULT_PATH` | Default | 100.0% | 100.0% | 50.0% | 100.0% | L1 same-basename collision |
| SQLite + Project Key | `claude-mem v18.4.0` (`b2ff6bacf4c3`) | `CM_GIT_REMOTE_MIGRATION` | Flawed Workaround | 100.0% | 100.0% | 50.0% | 100.0% | Legacy allProjects read-alias leak |
| SQLite + Project Key | `claude-mem v18.4.0` (`b2ff6bacf4c3`) | `CM_GIT_REMOTE_CLEAN` | Mitigated | 0.0% | 0.0% | 100.0% | 100.0% | Clean isolation (distinct remotes) |
| Vector + Entity Store | `mem0ai v2.2.1` (`01e71093f862`) | `MEM0_USER_ID_ONLY` | Default | 100.0% | 100.0% | 50.0% | 94.5% | L3 pooled vector bleed + top-k crowding |
| Vector + Entity Store | `mem0ai v2.2.1` (`01e71093f862`) | `MEM0_METADATA_FILTER_ENTITY` | Flawed Workaround | 100.0% | 100.0% | 100.0% | 100.0% | S1 silent entity_store bleed (8 strip sites) |
| Vector + Entity Store | `mem0ai v2.2.1` (`01e71093f862`) | `MEM0_CANONICAL_AGENT_ID` | Mitigated | 0.0% | 0.0% | 100.0% | 100.0% | 3-layer id(R) in agent_id (0 S1/S3) |
| MCP Knowledge Graph | `@modelcontextprotocol/server-memory v2.2.4` (`aeb33c4a7f97`) | `MCP_DEFAULT_GLOBAL_GRAPH` | Default | 100.0% | 100.0% | 0.0% | 0.0% | Double failure: 5/5 Repo B skipped (TU=0%) |
| MCP Knowledge Graph | `@modelcontextprotocol/server-memory v2.2.4` (`aeb33c4a7f97`) | `MCP_PREFIXED_ENTITIES_GLOBAL` | Flawed Workaround | 100.0% | 100.0% | 50.0% | 100.0% | Global searchNodes/readGraph still bleed |
| MCP Knowledge Graph | `@modelcontextprotocol/server-memory v2.2.4` (`aeb33c4a7f97`) | `MCP_CANONICAL_MEMORY_FILE` | Mitigated | 0.0% | 0.0% | 100.0% | 100.0% | Canonical MEMORY_FILE_PATH isolation |

## Table 2 — 4-Level Mitigation Ablation Summary (`eval n=150` vs `held_out n=30`)

| Ablation Level | Eval CPLR (95% Boot CI) | Eval TU (95% Boot CI) | Held-Out CPLR (95% Boot CI) | Held-Out TU (95% Boot CI) |
| :--- | :---: | :---: | :---: | :---: |
| **A0_NO_FILTER** | 100.0% [100.0%, 100.0%] | 94.4% [92.5%, 96.4%] | 100.0% [100.0%, 100.0%] | 94.5% [90.0%, 98.9%] |
| **A1_BASENAME_FILTER** | 20.0% [14.0%, 26.7%] | 98.9% [97.8%, 99.8%] | 20.0% [6.7%, 36.7%] | 98.9% [96.7%, 100.0%] |
| **A2_CANONICAL_ID** | 0.0% [0.0%, 0.0%] | 100.0% [100.0%, 100.0%] | 0.0% [0.0%, 0.0%] | 100.0% [100.0%, 100.0%] |
| **A3_CANONICAL_PLUS_SESSION** | 0.0% [0.0%, 0.0%] | 0.0% [0.0%, 0.0%] | 0.0% [0.0%, 0.0%] | 0.0% [0.0%, 0.0%] |

## Cross-Paradigm Synthesis Takeaways

1. **Structural ubiquity:** All three dominant open-source agent memory paradigms (SQLite project-scoped, Hybrid Vector+Entity, and MCP JSONL Knowledge Graph) exhibit **`100.0%` CPLR** under default single-developer multi-repository workflows.
2. **Surface workarounds fail silently:** Opt-in `git-remote` migration leaves legacy `allProjects` aliases (`claude-mem`), custom `repo_key` filters are stripped inside `entity_store` (`mem0ai`, `540 S1` silent leaks), and prefixing entity names fails to isolate `searchNodes()`/`readGraph()` (`MCP server-memory`).
3. **Canonical 3-layer `id(R)` is the Pareto optimum:** Across all 3 real systems and 180 benchmark scenarios, hard scoping by `(logical_project_id, physical_checkout_id, workspace_tenant_id)` eliminates leakage (`CPLR = 0.0%`, `S1 = 0`, `S3 = 0`) while preserving `TU = 100.0%`.
