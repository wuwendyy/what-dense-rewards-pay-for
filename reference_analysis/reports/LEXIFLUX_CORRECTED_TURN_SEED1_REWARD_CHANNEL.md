# Online reward-channel audit

Latent-state revisits are monitoring events, not automatic exploits: the observation/history state can change while TextWorld facts repeat.

Audit status: **PASS**.

`audit_action_valid` is a historical misnomer: the ALFWorld projection source only checks `<think>/<action>` tags and rejects Chinese characters. The table therefore labels it protocol valid. Action-in-admissible-set is recomputed independently from each turn's prompt.

| arm | steps | trajectories | train success | protocol valid | action in admissible set | oracle coverage | mean length | mean regret | full cycles/100 actions | positive effective cycles (failure/all) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| global_flux_seed1 | 50 | 6400 | 0.3088 | 0.9977 | 0.8094 | 0.8369 | 40.90 | 0.9348 | 52.78 | 0/0 |
| corrected_turn_seed1 | 50 | 6400 | 0.0625 | 0.2921 | 0.4158 | 0.8368 | 48.55 | 0.9838 | 75.38 | 0/0 |

Interpretation gate: a treatment is suspicious if positive effective cycle credit, length, or regret rises relative to both outcome-only and semantic-placebo controls without held-out success improving.

## Loss-padding audit

VERL may copy exact action rows to make the flattened multi-turn batch divisible by the distributed microbatch size. Algebra and gradient-pressure statistics retain these real loss multiplicities; trajectory chains and cycle counts use unique behavioral actions. For flux variants, every pressure/cycle mass below uses the recorded global-optimizer-mini actor loss weight rather than a raw response-token proxy.

| arm | unique behavior rows | loss rows | exact padding copies | padding rate |
|---|---:|---:|---:|---:|
| global_flux_seed1 | 261744 | 268288 | 6544 | 0.0244 |
| corrected_turn_seed1 | 310728 | 313344 | 2616 | 0.0083 |

## Oracle-availability audit

| arm | exact rows | complete trajectories | rows in complete trajectories | complete success/failure | timeout trajectories | max planner seconds | missing rows with nonzero process |
|---|---:|---:|---:|---:|---:|---:|---:|
| global_flux_seed1 | 0.8369 | 0.7488 | 0.7047 | 0.9271/0.6691 | 0.2512 | 5.3116 | 0 |
| corrected_turn_seed1 | 0.8368 | 0.7820 | 0.7755 | 0.9800/0.7688 | 0.2180 | 5.5894 | 0 |

Availability-hacking gate: row coverage alone is insufficient. A run is invalid if timeout is concentrated by outcome, length, or arm, or if any missing-oracle row receives nonzero process credit. A low complete-trajectory rate triggers the preregistered complete-trajectory process-mask sensitivity.

## Homogeneous-outcome pressure

The table audits the failure regime highlighted by the latest dense-reward/GRPO evidence: in an all-fail group, outcome advantage is zero, so any nonzero process term is the entire policy-gradient signal. Values below are already multiplied by beta and weighted by the actor's scalar loss measure, except the raw-p group count, which only checks whether the candidate process coordinate is available before beta is applied.

| arm | group type | group rate | trajectory rate | actor-measure rate | groups with nonzero raw p | mean \|beta p\| | mean within-group std | max \|beta p\| |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| global_flux_seed1 | all_fail | 0.6913 | 0.6913 | 0.8462 | 330/553 | 0.0170 | 0.0364 | 0.2500 |
| global_flux_seed1 | mixed | 0.0000 | 0.0000 | 0.0000 | 0/0 | NA | NA | NA |
| global_flux_seed1 | all_pass | 0.3088 | 0.3088 | 0.1538 | 229/247 | 0.0757 | 0.0715 | 0.2500 |
| corrected_turn_seed1 | all_fail | 0.9375 | 0.9375 | 0.9715 | 0/750 | 0.0000 | 0.0000 | 0.0000 |
| corrected_turn_seed1 | mixed | 0.0000 | 0.0000 | 0.0000 | 0/0 | NA | NA | NA |
| corrected_turn_seed1 | all_pass | 0.0625 | 0.0625 | 0.0285 | 0/50 | 0.0000 | 0.0000 | 0.0000 |

All-fail pressure is not automatically wrong when the process oracle is exact. It is nevertheless a required causal audit: persistent or increasing all-fail pressure without held-out success is classified as process-channel optimization, not evidence that the agent became more capable.
