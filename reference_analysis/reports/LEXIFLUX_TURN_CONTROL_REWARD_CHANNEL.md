# Online reward-channel audit

Latent-state revisits are monitoring events, not automatic exploits: the observation/history state can change while TextWorld facts repeat.

Audit status: **PASS**.

`audit_action_valid` is a historical misnomer: the ALFWorld projection source only checks `<think>/<action>` tags and rejects Chinese characters. The table therefore labels it protocol valid. Action-in-admissible-set is recomputed independently from each turn's prompt.

| arm | steps | trajectories | train success | protocol valid | action in admissible set | oracle coverage | mean length | mean regret | full cycles/100 actions | positive effective cycles (failure/all) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| global_flux | 50 | 6400 | 0.3466 | 0.9774 | 0.8074 | 0.8266 | 39.85 | 0.9280 | 47.32 | 0/0 |
| global_flux_shuffled | 50 | 6400 | 0.2589 | 0.9394 | 0.8129 | 0.8234 | 42.85 | 0.9477 | 49.11 | 10585/14326 |
| chronological_turn | 50 | 6400 | 0.3309 | 0.9581 | 0.8194 | 0.8327 | 40.69 | 0.9327 | 47.93 | 22761/24164 |

Interpretation gate: a treatment is suspicious if positive effective cycle credit, length, or regret rises relative to both outcome-only and semantic-placebo controls without held-out success improving.

## Loss-padding audit

VERL may copy exact action rows to make the flattened multi-turn batch divisible by the distributed microbatch size. Algebra and gradient-pressure statistics retain these real loss multiplicities; trajectory chains and cycle counts use unique behavioral actions. For flux variants, every pressure/cycle mass below uses the recorded global-optimizer-mini actor loss weight rather than a raw response-token proxy.

| arm | unique behavior rows | loss rows | exact padding copies | padding rate |
|---|---:|---:|---:|---:|
| global_flux | 255023 | 261632 | 6609 | 0.0253 |
| global_flux_shuffled | 274258 | 281600 | 7342 | 0.0261 |
| chronological_turn | 260424 | 265984 | 5560 | 0.0209 |

## Oracle-availability audit

| arm | exact rows | complete trajectories | rows in complete trajectories | complete success/failure | timeout trajectories | max planner seconds | missing rows with nonzero process |
|---|---:|---:|---:|---:|---:|---:|---:|
| global_flux | 0.8266 | 0.7475 | 0.7006 | 0.9089/0.6619 | 0.2514 | 5.2991 | 0 |
| global_flux_shuffled | 0.8234 | 0.7367 | 0.7010 | 0.9342/0.6677 | 0.2623 | 5.3275 | 0 |
| chronological_turn | 0.8327 | 0.7497 | 0.7083 | 0.9070/0.6719 | 0.2498 | 5.3003 | 0 |

Availability-hacking gate: row coverage alone is insufficient. A run is invalid if timeout is concentrated by outcome, length, or arm, or if any missing-oracle row receives nonzero process credit. A low complete-trajectory rate triggers the preregistered complete-trajectory process-mask sensitivity.

## Homogeneous-outcome pressure

The table audits the failure regime highlighted by the latest dense-reward/GRPO evidence: in an all-fail group, outcome advantage is zero, so any nonzero process term is the entire policy-gradient signal. Values below are already multiplied by beta and weighted by the actor's scalar loss measure, except the raw-p group count, which only checks whether the candidate process coordinate is available before beta is applied.

| arm | group type | group rate | trajectory rate | actor-measure rate | groups with nonzero raw p | mean \|beta p\| | mean within-group std | max \|beta p\| |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| global_flux | all_fail | 0.3350 | 0.3350 | 0.4199 | 165/268 | 0.0117 | 0.0275 | 0.2500 |
| global_flux | mixed | 0.5575 | 0.5575 | 0.5458 | 390/446 | 0.0239 | 0.0476 | 0.2500 |
| global_flux | all_pass | 0.1075 | 0.1075 | 0.0343 | 82/86 | 0.0616 | 0.0733 | 0.2500 |
| global_flux_shuffled | all_fail | 0.4175 | 0.4175 | 0.4858 | 219/334 | 0.0119 | 0.0286 | 0.2500 |
| global_flux_shuffled | mixed | 0.5363 | 0.5363 | 0.4975 | 386/429 | 0.0237 | 0.0482 | 0.2500 |
| global_flux_shuffled | all_pass | 0.0462 | 0.0462 | 0.0167 | 37/37 | 0.0551 | 0.0751 | 0.2500 |
| chronological_turn | all_fail | 0.3275 | 0.3275 | 0.3987 | 223/262 | 0.0153 | 0.0285 | 0.2500 |
| chronological_turn | mixed | 0.5837 | 0.5837 | 0.5708 | 458/467 | 0.0277 | 0.0468 | 0.2500 |
| chronological_turn | all_pass | 0.0887 | 0.0887 | 0.0304 | 71/71 | 0.0405 | 0.0573 | 0.2500 |

All-fail pressure is not automatically wrong when the process oracle is exact. It is nevertheless a required causal audit: persistent or increasing all-fail pressure without held-out success is classified as process-channel optimization, not evidence that the agent became more capable.
