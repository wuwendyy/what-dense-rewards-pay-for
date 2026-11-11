# Rollout sampling-support audit

Gate: **PASS**.

| arm | rows | prompt-turn peers | action-diverse | rate | mixed-outcome prompts | nonzero outcome-adv rows |
|---|---:|---:|---:|---:|---:|---:|
| lexiflux_smoke | 256 | 64 | 64 | 1.0000 | 1 | 28 |
| matched_beta0_smoke | 256 | 64 | 64 | 1.0000 | 1 | 29 |

This checks sampled support, not algorithm quality. A fixed per-request `SamplingParams.seed` can make all repeated requests for an identical prompt produce the same action.
