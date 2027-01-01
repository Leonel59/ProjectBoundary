# PBI-001 — Release `v1.0.0` & Zenodo DOI Checklist

**Artifact:** Project Boundary Integrity (`PBI-001`)  
**Target Tag:** `v1.0.0`  
**Repository:** `https://github.com/Leonel59/ProjectBoundary`

---

## 1. Pre-Tag Automated Integrity Verification

Run both verification commands locally before creating the Git tag:

```bash
# 1. Recompute & verify frozen SHA-256 checksums, SVG XMLs, JSON metadata, manuscript sections, and local links
py scripts/verify_release_v1.py

# 2. Run the complete unit, validation, integration, forensic, and release test suite
py -m unittest discover -s tests -v
```

Confirm:
- Zero untracked local-only directories (`prototypes/`, `sandbox/`, `external/`) appear in `git status`.
- `results/release_v1_checksums.sha256` is up to date and passes `--check`.

---

## 2. Git Commit, Annotated Tag & Push (`v1.0.0`)

```bash
git status
git add .
git commit -m "release(v1.0.0): complete 11-section manuscript, live 120-call LLM validation, and Zenodo archival package"
git tag -a v1.0.0 -m "Project Boundary Integrity (PBI-001) v1.0.0 — Reproducible Benchmark, Forensic Triad & Manuscript"
git push origin main
git push origin v1.0.0
```

---

## 3. Minting the Immutable Zenodo DOI

1. Sign in to [Zenodo](https://zenodo.org/) using your GitHub account.
2. Navigate to **GitHub → Repositories** (`https://zenodo.org/account/settings/github/`).
3. Toggle **ON** the switch for `Leonel59/ProjectBoundary` *before* publishing the GitHub Release.
4. On GitHub, open **Releases → Draft a new release**:
   - Choose existing tag **`v1.0.0`**.
   - Release title: `Project Boundary Integrity (PBI-001) v1.0.0`.
   - Paste the `1.0.0` summary from `CHANGELOG.md`.
   - Click **Publish release**.
5. Zenodo automatically reads `.zenodo.json`, archives the `v1.0.0` tarball, and mints an immutable DOI (e.g., `10.5281/zenodo.<record_id>`).
6. Record the minted DOI in `CITATION.cff` (`doi: "10.5281/zenodo.<record_id>"`), `README.md`, and `manuscript/PBI-001-manuscript.md` prior to journal submission.

---

## 4. Submitting the Three Responsible Disclosures

After `v1.0.0` is live (so upstream maintainers can inspect the exact reproducible scripts and frozen evidence):
1. **`thedotmack/claude-mem v18.4.0`** — File `docs/disclosures/01-claude-mem-v18.4.0.md` as a GitHub Issue / Security Advisory.
2. **`mem0ai/mem0 v2.2.1`** — File `docs/disclosures/02-mem0-v2.2.1.md` (highlighting the 8 `entity_store` filter-stripping lines).
3. **`modelcontextprotocol/servers` (`@modelcontextprotocol/server-memory v2.2.4`)** — File `docs/disclosures/03-mcp-server-memory-v2.2.4.md` (highlighting the global `memory.jsonl` double failure).

Log each issue URL, date, and maintainer response in Section 10.2 of `manuscript/PBI-001-manuscript.md`.
