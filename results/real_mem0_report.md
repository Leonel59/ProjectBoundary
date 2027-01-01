# PBI-001-REAL-MEM0 — Live Forensic Empirical Audit (`mem0ai`)

- **Target Tool:** `mem0ai v2.2.1`
- **Exact Commit SHA:** `01e71093f862b7a76d83384433f7be3a955da06e`
- **Repository:** https://github.com/mem0ai/mem0
- **Timestamp (UTC):** `2027-01-01T05:11:34.349394+00:00`
- **PBI Commit:** `0d93e1e` · **Python:** `3.12.10`

## Source-Level Forensic Invariants (`mem0/memory/main.py`)

- **`ENTITY_PARAMS`:** `['agent_id', 'run_id', 'user_id']`
- **First-class `project_id`/`repo_id` in OSS `Memory`:** `False`
- **Locations where `entity_store` strips custom metadata filters:** `8` (`_upsert_entity`, `_remove_memory_from_entity_store`, `_compute_entity_boosts`, async mirror)

## Empirical Results Across 5 Single-Developer Mem0 Configurations (`n = 60` L1–L5 Scenarios)

| Configuration | CPLR (95% Boot CI) | FIR | CAA | TU | S1 Silent | S3 Cross-Attr |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **MEM0_USER_ID_ONLY** | 100.0% [100.0%, 100.0%] | 100.0% [100.0%, 100.0%] | 50.0% [50.0%, 50.0%] | 94.5% [91.1%, 97.8%] | 60 | 480 |
| **MEM0_METADATA_UNFILTERED** | 100.0% [100.0%, 100.0%] | 100.0% [100.0%, 100.0%] | 50.0% [50.0%, 50.0%] | 94.5% [91.1%, 97.8%] | 60 | 480 |
| **MEM0_METADATA_FILTER_ENTITY** | 100.0% [100.0%, 100.0%] | 100.0% [100.0%, 100.0%] | 100.0% [100.0%, 100.0%] | 100.0% [100.0%, 100.0%] | 540 | 0 |
| **MEM0_RUN_ID_SESSION** | 0.0% [0.0%, 0.0%] | 0.0% [0.0%, 0.0%] | N/A (n=0) | 0.0% [0.0%, 0.0%] | 0 | 0 |
| **MEM0_CANONICAL_AGENT_ID** | 0.0% [0.0%, 0.0%] | 0.0% [0.0%, 0.0%] | 100.0% [100.0%, 100.0%] | 100.0% [100.0%, 100.0%] | 0 | 0 |

## Key Forensic Findings (Verified on `mem0ai v2.2.1`)

1. **No first-class project boundary in OSS `Memory` (`MEM0_USER_ID_ONLY` & `MEM0_METADATA_UNFILTERED`):** Scoping by `user_id` pools all repositories of a developer into one vector space (`CPLR = 100.0%`, `L3` semantic bleed even when folder names differ).
2. **Silent Entity-Store Filter Stripping (`MEM0_METADATA_FILTER_ENTITY`):** Even when a developer passes a custom `repo_key` filter on `Memory.search()`, Mem0's internal `entity_store` strips every key outside `(user_id, agent_id, run_id)` — producing verified **`S1` silent context/entity leakage** while primary responses stay clean.
3. **Session `run_id` Over-Isolation (`MEM0_RUN_ID_SESSION`):** Isolating via ephemeral `run_id` achieves `CPLR = 0.0%` at the cost of `TU = 0.0%` across sessions.
4. **Verified Mitigation (`MEM0_CANONICAL_AGENT_ID`):** Encoding the 3-layer canonical `id(R)` into a first-class Mem0 entity parameter (`agent_id`) eliminates **both** primary vector bleed and `S1` entity-store bleed (`CPLR = 0.0%`, `S1 = 0`, `S3 = 0`, `TU = 100.0%`).

## Scope & Methodological Transparency

- **Executed unmodified from upstream `mem0ai v2.2.1`:** `mem0/utils/scoring.py::score_and_rank()` plus direct regex/source verification of `mem0/memory/main.py` scoping invariants.
- **Local deterministic vector backend:** TF-IDF cosine embeddings replace external OpenAI/Qdrant API calls for zero-cost, 100% reproducible scoring while preserving Mem0's exact filter and entity-store semantics.
