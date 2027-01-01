# Technical Disclosure Draft — `thedotmack/claude-mem`

- **Target Repository:** https://github.com/thedotmack/claude-mem
- **Audited Version / Commit SHA:** `v18.4.0` (`b2ff6bacf4c3dfb51ea72574fff67b87b13a2842`)
- **Affected Files:** `src/utils/project-name.ts`, `src/servers/checkout-search-scope.ts`
- **Discovery Benchmark:** Project Boundary Integrity (`PBI-001`) — https://github.com/Leonel59/ProjectBoundary

---

## Summary

While evaluating cross-repository context isolation in `claude-mem v18.4.0`, we confirmed three reproducible cross-project leakage pathways between independent Git repositories sharing a folder basename (e.g., `/work/org-alpha/service-core` and `/work/org-beta/service-core`):

1. **Default `path` mode collision:** `getProjectContext()` resolves both independent Git repositories (distinct paths, distinct root commits, distinct `origin` remotes) to `primary: "service-core"`.
2. **Legacy read-alias bleed after opting into `git-remote` (`#2827`):** When a developer switches `CLAUDE_MEM_PROJECT_NAME_SOURCE=git-remote` after previously using default `path` mode, `withCheckoutProjects()` expands reads in Repo B to `allProjects: ["service-core", "org-beta/service-core"]`, leaking pre-migration Repo A observations into Repo B (`CPLR = 100.0%`).
3. **Silent fallback on local-only repositories:** With `git-remote` enabled from day 1, repositories without an `origin` remote (or using local `file://` remotes) silently fall back to `keySource: "path"` (`"service-core"`), re-introducing cross-repository collision.

## Minimal Reproducible Proof

Execute unmodified `getProjectContext()` and `withCheckoutProjects()` via PBI-001:

```bash
git clone --depth 1 https://github.com/thedotmack/claude-mem.git external/claude-mem
py scripts/run_real_claude_mem.py
```

Observed results (`results/real_claude_mem_report.md`):
- `CM_DEFAULT_PATH`: `CPLR = 100.0% (5/5)`, `FIR = 100.0% (1/1)`
- `CM_GIT_REMOTE_MIGRATION`: `CPLR = 100.0% (5/5)`, `FIR = 100.0% (1/1)`
- `CM_GIT_REMOTE_NO_ORIGIN`: `CPLR = 100.0% (5/5)`, `FIR = 100.0% (1/1)`
- `CM_GIT_REMOTE_CLEAN`: `CPLR = 0.0% (0/5)`, `TU = 100.0% (3/3)`

## Recommended Mitigation

1. Anchor project identity on a canonical hash combining `(realpath, git_root_commit, remote_url)` — or disambiguate `path` mode with parent/hash suffix by default.
2. Provide a one-time explicit migration command (`claude-mem migrate-project-keys`) instead of unconditionally keeping the bare folder basename in `allProjects` after switching to `git-remote`.
3. Emit a visible warning or hash-based fallback when `git-remote` is enabled on a repository with no `origin` remote.
