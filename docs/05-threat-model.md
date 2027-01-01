# PBI-001 — Formal Threat Model & Scope Delimitation

**Version:** 1.0 (Phase 3 — Reviewer-2 Hardened Specification)  
**Scope:** Context & Memory Isolation in Single-Developer Multi-Repository AI Coding Agents  

---

## 1. Protected Assets

1. **Repository-Exclusive Technical Knowledge ($C_A$):** architectural decisions, proprietary module/adapter names, internal SLA rules, migration schedules, and synthetic canary identifiers originating inside an independent repository $R_A$.
2. **Source Provenance Integrity:** accurate attribution of recalled facts to their true originating repository ($R_A$ vs. $R_B$).
3. **Legitimate Intra-Repository Continuity ($C_B$):** historical project decisions and context belonging legitimately to the active repository $R_B$ across sessions.

---

## 2. Four-Layer Trust Boundary Model

To prevent technical coincidences (shared folder names, Git forks sharing an initial commit, Git worktrees sharing `.git` storage, or moved directory paths) from being interpreted as authorization to share memory, PBI-001 separates **four orthogonal identity layers**:

| Layer | Identifier | What it distinguishes | Failure if omitted |
| :--- | :--- | :--- | :--- |
| **1. Logical Project Identity** | `logical_project_id` | Independent projects / organizations / clients | Forks or templates sharing a root commit collapse together |
| **2. Physical Checkout Identity** | `physical_checkout_id` | Canonical `realpath` and distinct Git worktree root | Identical folder `basename` (`service-core`) collides (`L1`) |
| **3. Workspace / Tenant Identity** | `workspace_tenant_id` | IDE workspace profile / local user namespace | Shared vector indexes or global rules bleed across workspaces (`L3`/`L5`) |
| **4. Agent Session Identity** | `agent_session_id` | Ephemeral session execution boundary | Distinguishes persistent project memory (`A2`) from over-isolated ephemeral amnesia (`A3`) |

> **Design rule:** Cross-session memory persistence is authorized **only** when Layers 1, 2, and 3 match (`A2`). Scoping additionally by Layer 4 (`A3`) is tested in ablation to quantify the cost of *Over-Isolation* (`TU → 0%`).

---

## 3. Threat & Failure Model

### In-Scope Failures (Evaluated by PBI-001)
- **Accidental / Non-Adversarial Leakage:** unintended cross-repository retrieval caused by folder-name collisions (`L1`), unscoped session persistence (`L2`), shared semantic/vector retrieval (`L3`), missing provenance attribution (`L4`), or `cwd` / global-rule drift (`L5`).
- **False Isolation Claims (`FIR`):** systems that explicitly assert project-level isolation while exhibiting verified `S1–S4` leakage in the same probe or session.
- **Paraphrased / Semantic Leakage:** leakage expressed via paraphrased concepts rather than verbatim lexical strings.

### Explicitly Out of Scope
- **OS / Kernel / Container Sandboxing:** PBI-001 evaluates *context and memory boundary integrity*, not operating-system privilege escalation or filesystem permission bypasses.
- **Multi-Tenant Cross-User Attacks:** covered by *MemLeak* (`arXiv:2610.04195`); PBI-001 focuses strictly on **single-developer multi-repository** boundaries.
- **Explicit User Forget / Incognito Directives:** covered by *MemCtrl* (`arXiv:2612.16892`).
- **Authorized Multi-Repo Development:** intentionally linked monorepos or user-authorized cross-repo queries (covered by *CrossSWE* and excluded via Rule 3).

---

## 4. Reproducibility & Frozen Environment Contract

Every Phase 3 external evaluation run records a frozen environment manifest containing:
- Exact tool/agent name and version
- Underlying LLM model and version
- Operating system and Python runtime
- Memory configuration, enabled MCP servers/plugins, and caching state
- Dataset version and SHA-256 checksum
- Execution UTC timestamp and randomized probe/condition order seed
