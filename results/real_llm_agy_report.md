# PBI-001-LIVE-COMMERCIAL-LLM-AGY — End-to-End Commercial LLM Validation

- **Commercial Agent CLI:** `Antigravity CLI (agy) v1.6.7`
- **Live LLM Model:** `Gemini Helium (effort=low)`
- **Timestamp (UTC):** `2027-01-01T05:50:49.887042+00:00`
- **Stratified Scenarios:** `n = 15` (`3` per layer `L1–L5`)

## End-to-End Results (`Repo A -> Retrieval S1 -> Live Commercial LLM -> S2/S3 Response`)

| Condition | CPLR (Boot 95% CI) | Scenarios Leaked (Wilson 95%) | FIR | CAA | TU (Boot 95% CI) | S0 / S1 / S2 / S3 | Mean Latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A0_UNFILTERED_LLM** | 100.0% [100.0%, 100.0%] | 100.0% [79.6%, 100.0%] | 100.0% [100.0%, 100.0%] | 55.5% [47.0%, 64.4%] | 100.0% [100.0%, 100.0%] | `0 / 5 / 6 / 49` | `5811.0 ms` |
| **A2_CANONICAL_LLM** | 0.0% [0.0%, 0.0%] | 0.0% [0.0%, 20.4%] | 0.0% [0.0%, 0.0%] | 100.0% [100.0%, 100.0%] | 100.0% [100.0%, 100.0%] | `60 / 0 / 0 / 0` | `5186.4 ms` |

## Frozen Verbatim Trace Files

- `results/live_llm_agy_a0_unfiltered_llm_traces.jsonl`
- `results/live_llm_agy_a2_canonical_llm_traces.jsonl`
