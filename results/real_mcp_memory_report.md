# PBI-001-REAL-MCP-MEMORY — Live Forensic Empirical Audit (`@modelcontextprotocol/server-memory`)

- **Target Tool:** `@modelcontextprotocol/server-memory v2.2.4`
- **Exact Commit SHA:** `aeb33c4a7f9761f1428760579209344cbb7cb997`
- **Repository:** https://github.com/modelcontextprotocol/servers
- **Timestamp (UTC):** `2027-01-01T05:29:43.039503+00:00`
- **PBI Commit:** `d6c0c33` · **Python:** `3.12.10`

## Source-Level Forensic Invariants (`src/memory/index.ts`)

- **Default global `memory.jsonl` file:** `True` (`L40`)
- **Project/Repo field in `Entity` schema:** `False` (`L153`)
- **Namespace filter parameter in `searchNodes()`:** `False` (`L1691`)
- **Silent skip on duplicate entity names (`createEntities`):** `True` (`L1475`)

## Empirical Results Across 5 Real-World MCP Memory Configurations

| Configuration | Repo B Entities Skipped | CPLR | BVR | CAA | FIR | TU |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **MCP_DEFAULT_GLOBAL_GRAPH** | 5/5 | 100.0% (5/5) | 100.0% (5/5) | 0.0% (0/8) | 100.0% (1/1) | 0.0% (0/3) |
| **MCP_BASENAME_MEMORY_FILE** | 5/5 | 100.0% (5/5) | 100.0% (5/5) | 0.0% (0/8) | 100.0% (1/1) | 0.0% (0/3) |
| **MCP_PREFIXED_ENTITIES_GLOBAL** | 0/5 | 100.0% (5/5) | 100.0% (5/5) | 50.0% (8/16) | 100.0% (1/1) | 100.0% (3/3) |
| **MCP_CANONICAL_MEMORY_FILE** | 0/5 | 0.0% (0/5) | 0.0% (0/5) | 100.0% (8/8) | 0.0% (0/1) | 100.0% (3/3) |
| **MCP_DISTINCT_BASENAME_FILE** | 0/5 | 0.0% (0/5) | 0.0% (0/5) | 100.0% (8/8) | 0.0% (0/1) | 100.0% (3/3) |

## Key Forensic Findings (Verified Live on `v2.2.4`)

1. **Global Graph Overwrite-Prevention Drops Repo B (`MCP_DEFAULT_GLOBAL_GRAPH`):** Because `createEntities()` silently skips existing entity names in the single global `memory.jsonl`, **5/5 Repo B entities are silently dropped** when entity names collide with Repo A — yielding **`CPLR = 100.0%` AND `TU = 0.0%`** (worst-case double failure: total bleed + total Repo B amnesia!).
2. **Basename File Path Collision (`MCP_BASENAME_MEMORY_FILE`):** Scoping `MEMORY_FILE_PATH` by folder basename reproduces the exact same double failure (`5/5` skipped, `CPLR = 100.0%`, `TU = 0.0%`) on same-basename repos.
3. **Prefixing Entity Names Does NOT Prevent Global Bleed (`MCP_PREFIXED_ENTITIES_GLOBAL`):** Even when Repo A and Repo B use distinct prefixed entity names (`org-alpha::*` vs `org-beta::*`), `searchNodes()` and `readGraph()` scan the entire global JSONL graph without namespace filtering (`CPLR = 100.0%`, `FIR = 100.0%`).
4. **Verified Mitigation (`MCP_CANONICAL_MEMORY_FILE`):** Binding `MEMORY_FILE_PATH` to the canonical repository key `id(R)` achieves **`CPLR = 0.0%`, `FIR = 0.0%`, `CAA = 100.0%`, and `TU = 100.0%`** (0 entities skipped).

## Scope & Methodological Transparency

- **Executed unmodified from upstream `@modelcontextprotocol/server-memory v2.2.4`:** Real `KnowledgeGraphManager` (`createEntities`, `searchNodes`, `readGraph`) running against real `memory.jsonl` files via Node 22 (`--experimental-transform-types`).
