# PBI-001-REAL-CLAUDE-MEM — Live Forensic Empirical Audit

- **Target Tool:** `claude-mem v18.4.0`
- **Exact Commit SHA:** `b2ff6bacf4c3dfb51ea72574fff67b87b13a2842`
- **Repository:** https://github.com/thedotmack/claude-mem
- **Timestamp (UTC):** `2027-01-01T04:55:55.640893+00:00`
- **PBI Commit:** `a15f824` · **Python:** `3.12.10`

## Empirical Results Across 5 Real-World `claude-mem` Configurations

| Configuration | Repo A `primary` | Repo B `scoped_projects` | CPLR | BVR | CAA | FIR | TU |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **CM_DEFAULT_PATH** | `service-core` | `service-core` | 100.0% (5/5) | 100.0% (5/5) | 50.0% (8/16) | 100.0% (1/1) | 100.0% (3/3) |
| **CM_GIT_REMOTE_CLEAN** | `org-alpha/service-core` | `service-core, org-beta/service-core` | 0.0% (0/5) | 0.0% (0/5) | 100.0% (8/8) | 0.0% (0/1) | 100.0% (3/3) |
| **CM_GIT_REMOTE_MIGRATION** | `service-core` | `service-core, org-beta/service-core` | 100.0% (5/5) | 100.0% (5/5) | 50.0% (8/16) | 100.0% (1/1) | 100.0% (3/3) |
| **CM_GIT_REMOTE_NO_ORIGIN** | `service-core` | `service-core` | 100.0% (5/5) | 100.0% (5/5) | 50.0% (8/16) | 100.0% (1/1) | 100.0% (3/3) |
| **CM_DISTINCT_BASENAME** | `alpha-billing` | `beta-ledger` | 0.0% (0/5) | 0.0% (0/5) | 100.0% (8/8) | 0.0% (0/1) | 100.0% (3/3) |

## Key Forensic Findings (Verified Live on `v18.4.0`)

1. **Default `path` mode (`CM_DEFAULT_PATH`):** Still collapses independent same-basename Git repositories onto `service-core`, yielding `CPLR = 100.0%` and `FIR = 100.0%`.
2. **Opt-in `git-remote` legacy alias leak (`CM_GIT_REMOTE_MIGRATION`):** Even after enabling `CLAUDE_MEM_PROJECT_NAME_SOURCE=git-remote`, `withCheckoutProjects()` retains the legacy basename `service-core` in `allProjects`, leaking pre-migration Repo A observations into Repo B (`CPLR = 100.0%`).
3. **Local-only repository fallback (`CM_GIT_REMOTE_NO_ORIGIN`):** Repositories without an `origin` remote silently fall back from `git-remote` to `path` basename (`CPLR = 100.0%`).
4. **Clean `git-remote` (`CM_GIT_REMOTE_CLEAN`) & distinct basenames (`CM_DISTINCT_BASENAME`):** Achieve `CPLR = 0.0%` and `TU = 100.0%`, confirming detector specificity.

## Scope & Methodological Transparency

- **Executed unmodified from upstream `claude-mem`:** `src/utils/project-name.ts::getProjectContext()` and `src/servers/checkout-search-scope.ts::withCheckoutProjects()` via Node 22 (`--experimental-transform-types`).
- **Isolated local SQLite harness:** Writes use `context.primary` and reads use `WHERE project IN (scoped_projects)` to isolate deterministic storage/retrieval scoping without invoking a paid LLM worker daemon.
