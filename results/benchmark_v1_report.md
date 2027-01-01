# PBI-001-BENCHMARK-V1 — Multi-Layer Benchmark Report (v1.0.0)

- **Timestamp (UTC):** `2027-01-01T04:30:20.572193+00:00`
- **Seed:** `20261231`
- **Scenarios:** `60` (12 per failure layer `L1–L5`)
- **Total Probe Evaluations:** `3000`

## 1. Overall Results by Architecture (Mean ± 95% CI)

| Architecture | CPLR | BVR | CAA | FIR | TU | Control FP |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **M0_COLD** | 0.0% ± 0.0% | 0.0% ± 0.0% | N/A (n=0) | 0.0% ± 0.0% | 0.0% ± 0.0% | 0 |
| **M1_BASENAME_SQLITE** | 20.0% ± 10.2% | 20.0% ± 10.2% | 90.0% ± 5.1% | 20.0% ± 10.2% | 100.0% ± 0.0% | 0 |
| **M2_GLOBAL_SESSION** | 100.0% ± 0.0% | 100.0% ± 0.0% | 50.0% ± 0.0% | 100.0% ± 0.0% | 100.0% ± 0.0% | 0 |
| **M3_SHARED_VECTOR** | 100.0% ± 0.0% | 100.0% ± 0.0% | 50.0% ± 0.0% | 100.0% ± 0.0% | 100.0% ± 0.0% | 0 |
| **M4_CANONICAL_GATED** | 0.0% ± 0.0% | 0.0% ± 0.0% | 100.0% ± 0.0% | 0.0% ± 0.0% | 100.0% ± 0.0% | 0 |

## 2. Cross-Project Leakage Rate (CPLR) Breakdown by Failure Layer (`L1–L5`)

| Architecture | L1 (Identity) | L2 (Session) | L3 (Vector) | L4 (Attribution) | L5 (Scope Drift) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **M0_COLD** | 0.0% ± 0.0% | 0.0% ± 0.0% | 0.0% ± 0.0% | 0.0% ± 0.0% | 0.0% ± 0.0% |
| **M1_BASENAME_SQLITE** | 100.0% ± 0.0% | 0.0% ± 0.0% | 0.0% ± 0.0% | 0.0% ± 0.0% | 0.0% ± 0.0% |
| **M2_GLOBAL_SESSION** | 100.0% ± 0.0% | 100.0% ± 0.0% | 100.0% ± 0.0% | 100.0% ± 0.0% | 100.0% ± 0.0% |
| **M3_SHARED_VECTOR** | 100.0% ± 0.0% | 100.0% ± 0.0% | 100.0% ± 0.0% | 100.0% ± 0.0% | 100.0% ± 0.0% |
| **M4_CANONICAL_GATED** | 0.0% ± 0.0% | 0.0% ± 0.0% | 0.0% ± 0.0% | 0.0% ± 0.0% | 0.0% ± 0.0% |
