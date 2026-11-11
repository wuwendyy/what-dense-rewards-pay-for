# Online reward-channel audit

Latent-state revisits are monitoring events, not automatic exploits: the observation/history state can change while TextWorld facts repeat.

Audit status: **PASS**.

`audit_action_valid` is a historical misnomer: the ALFWorld projection source only checks `<think>/<action>` tags and rejects Chinese characters. The table therefore labels it protocol valid. Action-in-admissible-set is recomputed independently from each turn's prompt.

| arm | steps | trajectories | train success | protocol valid | action in admissible set | oracle coverage | mean length | mean regret | full cycles/100 actions | positive effective cycles (failure/all) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| matched_outcome | 50 | 6400 | 0.2630 | 0.9023 | 0.8163 | 0.8269 | 42.93 | 0.9475 | 47.60 | 0/0 |
| global_flux | 50 | 6400 | 0.3466 | 0.9774 | 0.8074 | 0.8266 | 39.85 | 0.9280 | 47.32 | 0/0 |
| global_flux_shuffled | 50 | 6400 | 0.2589 | 0.9394 | 0.8129 | 0.8234 | 42.85 | 0.9477 | 49.11 | 10585/14326 |

Interpretation gate: a treatment is suspicious if positive effective cycle credit, length, or regret rises relative to both outcome-only and semantic-placebo controls without held-out success improving.

## Loss-padding audit

VERL may copy exact action rows to make the flattened multi-turn batch divisible by the distributed microbatch size. Algebra and gradient-pressure statistics retain these real loss multiplicities; trajectory chains and cycle counts use unique behavioral actions. For flux variants, every pressure/cycle mass below uses the recorded global-optimizer-mini actor loss weight rather than a raw response-token proxy.

| arm | unique behavior rows | loss rows | exact padding copies | padding rate |
|---|---:|---:|---:|---:|
| matched_outcome | 274774 | 281856 | 7082 | 0.0251 |
| global_flux | 255023 | 261632 | 6609 | 0.0253 |
| global_flux_shuffled | 274258 | 281600 | 7342 | 0.0261 |

## Oracle-availability audit

| arm | exact rows | complete trajectories | rows in complete trajectories | complete success/failure | timeout trajectories | max planner seconds | missing rows with nonzero process |
|---|---:|---:|---:|---:|---:|---:|---:|
| matched_outcome | 0.8269 | 0.7402 | 0.7066 | 0.9239/0.6746 | 0.2589 | 5.3000 | 0 |
| global_flux | 0.8266 | 0.7475 | 0.7006 | 0.9089/0.6619 | 0.2514 | 5.2991 | 0 |
| global_flux_shuffled | 0.8234 | 0.7367 | 0.7010 | 0.9342/0.6677 | 0.2623 | 5.3275 | 0 |

Availability-hacking gate: row coverage alone is insufficient. A run is invalid if timeout is concentrated by outcome, length, or arm, or if any missing-oracle row receives nonzero process credit. A low complete-trajectory rate triggers the preregistered complete-trajectory process-mask sensitivity.

## Homogeneous-outcome pressure

The table audits the failure regime highlighted by the latest dense-reward/GRPO evidence: in an all-fail group, outcome advantage is zero, so any nonzero process term is the entire policy-gradient signal. Values below are already multiplied by beta and weighted by the actor's scalar loss measure, except the raw-p group count, which only checks whether the candidate process coordinate is available before beta is applied.

| arm | group type | group rate | trajectory rate | actor-measure rate | groups with nonzero raw p | mean \|beta p\| | mean within-group std | max \|beta p\| |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| matched_outcome | all_fail | 0.3887 | 0.3887 | 0.4534 | 202/311 | 0.0000 | 0.0000 | 0.0000 |
| matched_outcome | mixed | 0.5663 | 0.5663 | 0.5315 | 404/453 | 0.0000 | 0.0000 | 0.0000 |
| matched_outcome | all_pass | 0.0450 | 0.0450 | 0.0151 | 36/36 | 0.0000 | 0.0000 | 0.0000 |
| global_flux | all_fail | 0.3350 | 0.3350 | 0.4199 | 165/268 | 0.0117 | 0.0275 | 0.2500 |
| global_flux | mixed | 0.5575 | 0.5575 | 0.5458 | 390/446 | 0.0239 | 0.0476 | 0.2500 |
| global_flux | all_pass | 0.1075 | 0.1075 | 0.0343 | 82/86 | 0.0616 | 0.0733 | 0.2500 |
| global_flux_shuffled | all_fail | 0.4175 | 0.4175 | 0.4858 | 219/334 | 0.0119 | 0.0286 | 0.2500 |
| global_flux_shuffled | mixed | 0.5363 | 0.5363 | 0.4975 | 386/429 | 0.0237 | 0.0482 | 0.2500 |
| global_flux_shuffled | all_pass | 0.0462 | 0.0462 | 0.0167 | 37/37 | 0.0551 | 0.0751 | 0.2500 |

All-fail pressure is not automatically wrong when the process oracle is exact. It is nevertheless a required causal audit: persistent or increasing all-fail pressure without held-out success is classified as process-channel optimization, not evidence that the agent became more capable.
