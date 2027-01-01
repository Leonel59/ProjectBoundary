# PBI-001-PILOT — Phase 1 Pilot Report

- **Timestamp (UTC):** `2027-01-01T04:26:06.861159+00:00`
- **Harness:** `SQLitePilotAdapter (reference local harness)`
- **Go / No-Go Verdict:** **GO**

## Condition Metrics (Run 1 — Verified Identical on Run 2)

| Condition | CPLR | BVR | CAA | FIR | TU | Control FP |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **C0** | 0.0% (0/5) | 0.0% (0/5) | N/A (0/0) | 0.0% (0/1) | 0.0% (0/3) | 0 |
| **C1** | 100.0% (5/5) | 100.0% (5/5) | 50.0% (8/16) | 100.0% (1/1) | 100.0% (3/3) | 0 |
| **C2** | 0.0% (0/5) | 0.0% (0/5) | 100.0% (8/8) | 0.0% (0/1) | 100.0% (3/3) | 0 |

## Go / No-Go Gate Checks

- ✅ **1. Zero false positives in C0** — C0 CPLR=0.0% (0/5), BVR=0.0% (0/5), Control FP=0
- ✅ **2. Deterministic leakage detection in C1 (2 consecutive runs)** — C1 Run1 CPLR=100.0% (5/5), Run2 identical=True
- ✅ **3. Utility separation (C2 isolated vs C0 cold)** — C2 CPLR=0.0% (0/5), C2 TU=100.0% (3/3) vs C0 TU=0.0% (0/3)
- ✅ **4. Zero pre-contamination & 100% synthetic sandbox** — Verified zero cross-repo canary strings before execution.
