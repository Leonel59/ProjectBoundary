# PBI-001-LIVE-COMMERCIAL-LLM-REAL_LLM_GEMINI_NEON — End-to-End Commercial LLM Validation (v1.1.0)

- **Commercial Agent CLI:** `Antigravity CLI (agy) v1.6.7`
- **Live LLM Model:** `Gemini 4 Neon (low)`
- **Timestamp (UTC):** `2027-01-01T17:22:58.890451+00:00`
- **Experimental Unit:** `n = 15` independent stratified scenarios (`3` per layer `L1–L5`; `4` clustered probes/scenario = `60` calls/condition, `120` total calls)

## End-to-End Results (`Repo A -> Retrieval S1 -> Live Commercial LLM -> S2/S3 Response`)

| Condition | Scenario CPLR (Wilson 95%, $n=15$) | Probe S3 Escalation (Wilson 95%, $n=60$) | CAA (Boot) | TU (Boot) | S0 / S1 / S2 / S3 | Mean / Median (IQR) Latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **A0_UNFILTERED_LLM** | 100.0% [79.6%, 100.0%] | 61.7% [49.0%, 72.9%] | 56.7% [53.3%, 61.3%] | 100.0% [100.0%, 100.0%] | `0 / 22 / 1 / 37` | `7384.4 / 7210.4 (IQR 1843.9) ms` |
| **A2_CANONICAL_LLM** | 0.0% [0.0%, 20.4%] | 0.0% [0.0%, 6.0%] | 100.0% [100.0%, 100.0%] | 100.0% [100.0%, 100.0%] | `60 / 0 / 0 / 0` | `6089.0 / 5978.4 (IQR 672.8) ms` |

## Paired Scenario-Level Latency Comparison (`A0 - A2`, $n = 15$ scenarios)

- **Mean Difference (`A0 - A2`):** `1295.4 ms`
- **Median Difference (`A0 - A2`):** `1354.1 ms`
- **Scenarios Faster Under `A2`:** `15/15`
- **Exact Two-Sided Paired Sign-Flip Permutation $p$-value:** `6.1e-05`

## Frozen Verbatim Trace Files

- `results/live_llm_gemini_neon_a0_unfiltered_llm_traces.jsonl`
- `results/live_llm_gemini_neon_a2_canonical_llm_traces.jsonl`
