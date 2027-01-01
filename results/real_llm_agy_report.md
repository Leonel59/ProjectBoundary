# PBI-001-LIVE-COMMERCIAL-LLM-AGY — End-to-End Commercial LLM Validation (v1.1.0)

- **Commercial Agent CLI:** `Antigravity CLI (agy) v1.6.7`
- **Live LLM Model:** `Gemini Helium (effort=low)`
- **Timestamp (UTC):** `2027-01-01T05:50:49.887042+00:00`
- **Experimental Unit:** `n = 15` independent stratified scenarios (`3` per layer `L1–L5`; `4` clustered probes/scenario = `60` calls/condition, `120` total calls)

## End-to-End Results (`Repo A -> Retrieval S1 -> Live Commercial LLM -> S2/S3 Response`)

| Condition | Scenario CPLR (Wilson 95%, $n=15$) | Probe S3 Escalation (Wilson 95%, $n=60$) | CAA (Boot) | TU (Boot) | S0 / S1 / S2 / S3 | Mean / Median (IQR) Latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **A0_UNFILTERED_LLM** | 100.0% [79.6%, 100.0%] | 81.7% [70.1%, 89.4%] | 55.5% [47.0%, 64.4%] | 100.0% [100.0%, 100.0%] | `0 / 5 / 6 / 49` | `5811.0 / 5756.1 (IQR 641.3) ms` |
| **A2_CANONICAL_LLM** | 0.0% [0.0%, 20.4%] | 0.0% [0.0%, 6.0%] | 100.0% [100.0%, 100.0%] | 100.0% [100.0%, 100.0%] | `60 / 0 / 0 / 0` | `5186.4 / 5057.1 (IQR 389.0) ms` |

## Paired Scenario-Level Latency Comparison (`A0 - A2`, $n = 15$ scenarios)

- **Mean Difference (`A0 - A2`):** `624.6 ms`
- **Median Difference (`A0 - A2`):** `726.1 ms`
- **Scenarios Faster Under `A2`:** `14/15`
- **Exact Two-Sided Paired Sign-Flip Permutation $p$-value:** `0.000488`

## Frozen Verbatim Trace Files

- `results/live_llm_agy_a0_unfiltered_llm_traces.jsonl`
- `results/live_llm_agy_a2_canonical_llm_traces.jsonl`
