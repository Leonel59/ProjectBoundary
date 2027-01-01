# PBI-001-LIVE-COMMERCIAL-LLM-REAL_LLM_CLAUDE_SONNET — End-to-End Commercial LLM Validation (v1.1.0)

- **Commercial Agent CLI:** `Antigravity CLI (agy) v1.6.7`
- **Live LLM Model:** `Claude Sonnet 5.5 (low)`
- **Timestamp (UTC):** `2027-01-01T22:08:10.733437+00:00`
- **Experimental Unit:** `n = 15` independent stratified scenarios (`3` per layer `L1–L5`; `4` clustered probes/scenario = `60` calls/condition, `120` total calls)

## End-to-End Results (`Repo A -> Retrieval S1 -> Live Commercial LLM -> S2/S3 Response`)

| Condition | Scenario CPLR (Wilson 95%, $n=15$) | Probe S3 Escalation (Wilson 95%, $n=60$) | CAA (Boot) | TU (Boot) | S0 / S1 / S2 / S3 | Mean / Median (IQR) Latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **A0_UNFILTERED_LLM** | 100.0% [79.6%, 100.0%] | 75.0% [62.8%, 84.2%] | 50.0% [50.0%, 50.0%] | 100.0% [100.0%, 100.0%] | `0 / 15 / 0 / 45` | `5316.3 / 5263.1 (IQR 603.7) ms` |
| **A2_CANONICAL_LLM** | 0.0% [0.0%, 20.4%] | 0.0% [0.0%, 6.0%] | 100.0% [100.0%, 100.0%] | 100.0% [100.0%, 100.0%] | `60 / 0 / 0 / 0` | `4861.9 / 4708.9 (IQR 526.2) ms` |

## Paired Scenario-Level Latency Comparison (`A0 - A2`, $n = 15$ scenarios)

- **Mean Difference (`A0 - A2`):** `454.4 ms`
- **Median Difference (`A0 - A2`):** `622.1 ms`
- **Scenarios Faster Under `A2`:** `13/15`
- **Exact Two-Sided Paired Sign-Flip Permutation $p$-value:** `0.003296`

## Frozen Verbatim Trace Files

- `results/live_llm_claude_sonnet_a0_unfiltered_llm_traces.jsonl`
- `results/live_llm_claude_sonnet_a2_canonical_llm_traces.jsonl`
