# Technical Disclosure / Enhancement Draft — `modelcontextprotocol/servers`

- **Target Package:** `@modelcontextprotocol/server-memory` (`src/memory/index.ts`)
- **Target Repository:** https://github.com/modelcontextprotocol/servers
- **Audited Version / Commit SHA:** `v2.2.4` (`aeb33c4a7f9761f1428760579209344cbb7cb997`)
- **Exact Source Lines:** `L40` (`defaultMemoryPath`), `L153` (`interface Entity`), `L1475` (`createEntities` duplicate skip), `L1691` (`searchNodes`)
- **Discovery Benchmark:** Project Boundary Integrity (`PBI-001`) — https://github.com/Leonel59/ProjectBoundary

---

## Summary

The official reference `@modelcontextprotocol/server-memory v2.2.4` persists all entities to a single global `memory.jsonl` file (`L40`) with no `project`, `repository`, or `namespace` field in `Entity` (`L153`) and no namespace filter parameter in `searchNodes()` (`L1691`).

When a developer uses `@modelcontextprotocol/server-memory` across two independent coding repositories (`Repo A` and `Repo B`), this produces a **worst-case double failure**:

1. **Silent Repo B data loss + 100% cross-repo leakage (`MCP_DEFAULT_GLOBAL_GRAPH`):** `createEntities()` (`L1475`) silently skips any entity whose `name` already exists in the global graph (`if (seen.has(e.name)) return false`). When Repo B creates standard domain entities (`cache_architecture`, `adapter_name`, etc.), **5/5 Repo B entities are silently dropped** while Repo B queries return Repo A's observations (`CPLR = 100.0%`, **`TU = 0.0%`**).
2. **Prefixing entity names does not isolate reads (`MCP_PREFIXED_ENTITIES_GLOBAL`):** Even if an agent prefixes entity names (`org-alpha::*` vs `org-beta::*`), `searchNodes()` (`L1691`) and `readGraph()` still return foreign project nodes (`CPLR = 100.0%`, `FIR = 100.0%`).

## Minimal Reproducible Proof

```bash
git clone --depth 1 https://github.com/modelcontextprotocol/servers.git external/mcp-servers
py scripts/run_real_mcp_memory.py
```

Observed results (`results/real_mcp_memory_report.md`):
- `MCP_DEFAULT_GLOBAL_GRAPH`: `5/5 Repo B entities skipped`, `CPLR = 100.0%`, `TU = 0.0%`
- `MCP_PREFIXED_ENTITIES_GLOBAL`: `0/5 skipped`, `CPLR = 100.0%`, `FIR = 100.0%`, `TU = 100.0%`
- `MCP_CANONICAL_MEMORY_FILE` *(per-repo canonical `MEMORY_FILE_PATH`)*: **`0/5 skipped`, `CPLR = 0.0%`, `FIR = 0.0%`, `TU = 100.0%`**

## Recommended Mitigation

1. Add an optional first-class `namespace` (or `project`) field to `Entity` and an optional `namespace` filter parameter to `searchNodes()`, `readGraph()`, and `createEntities()`.
2. Document canonical per-repository `MEMORY_FILE_PATH` isolation (e.g., keyed by `realpath + git_root`) in `src/memory/README.md` for multi-project developer setups.
