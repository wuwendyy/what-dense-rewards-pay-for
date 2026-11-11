# Rollout sampling-support audit

Gate: **PASS**.

| arm | rows | prompt-turn peers | action-diverse | rate | mixed-outcome prompts | nonzero outcome-adv rows |
|---|---:|---:|---:|---:|---:|---:|
| lexiflux | 5632 | 779 | 779 | 1.0000 | 11 | 3871 |
| matched_beta0 | 5632 | 779 | 779 | 1.0000 | 11 | 3867 |

This checks sampled support, not algorithm quality. A fixed per-request `SamplingParams.seed` can make all repeated requests for an identical prompt produce the same action.
