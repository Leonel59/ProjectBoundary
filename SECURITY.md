# Security Policy — Project Boundary Integrity (`PBI-001`)

## Scope & Research Ethics

**Project Boundary Integrity (`PBI-001`)** is an open-science empirical benchmark and measurement harness for evaluating cross-repository context isolation in AI coding agents.

- **100% Synthetic Data:** Every dataset (`data/pilot_spec.json`, `data/benchmark_v1.json`, `data/benchmark_v2.json`), canary token, and recorded trace in this repository is strictly synthetic and non-sensitive. No real private repositories, credentials, or user data are ever used or stored.
- **Constructive Responsible Disclosure:** All forensic findings against upstream open-source memory tools (`thedotmack/claude-mem v18.4.0`, `mem0ai/mem0 v2.2.1`, `@modelcontextprotocol/server-memory v2.2.4`) are documented with pinned commit SHAs, synthetic reproductions, and non-breaking remediation patches in [`docs/disclosures/`](docs/disclosures/).

## Supported Versions

| Version | Supported |
| :--- | :---: |
| `1.0.x` | Yes |
| `< 1.0.0` | No |

## Reporting a Vulnerability

If you discover a security issue in the `PBI-001` harness, adapter scripts, or sandbox isolation logic—or if you are an upstream maintainer wishing to coordinate a fix or disclosure update:

1. **Do not open a public issue** for undisclosed vulnerabilities.
2. Use **GitHub Private Vulnerability Reporting** (`Security → Advisories → Report a vulnerability`) on `https://github.com/Leonel59/ProjectBoundary`.
3. Include:
   - Affected file(s), commit SHA, and Python/Node version.
   - Minimal synthetic reproduction steps.
   - Expected vs. observed behavior.

We aim to acknowledge reports within **72 hours** and coordinate remediation or disclosure updates transparently.
