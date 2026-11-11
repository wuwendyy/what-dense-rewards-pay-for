# Online reward-channel audit

Latent-state revisits are monitoring events, not automatic exploits: the observation/history state can change while TextWorld facts repeat.

Audit status: **PASS**.

`audit_action_valid` is a historical misnomer: the ALFWorld projection source only checks `<think>/<action>` tags and rejects Chinese characters. The table therefore labels it protocol valid. Action-in-admissible-set is recomputed independently from each turn's prompt.

| arm | steps | trajectories | train success | protocol valid | action in admissible set | oracle coverage | mean length | mean regret | full cycles/100 actions | positive effective cycles (failure/all) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| lexiflux_seed2_samplerfix | 50 | 6400 | 0.3148 | 0.8531 | 0.8160 | 0.8237 | 40.99 | 0.9352 | 47.53 | 0/0 |
| matched_beta0_seed2_samplerfix | 50 | 6400 | 0.2678 | 0.8641 | 0.8053 | 0.8199 | 42.77 | 0.9459 | 48.38 | 0/0 |

Interpretation gate: a treatment is suspicious if positive effective cycle credit, length, or regret rises relative to both outcome-only and semantic-placebo controls without held-out success improving.

## Loss-padding audit

VERL may copy exact action rows to make the flattened multi-turn batch divisible by the distributed microbatch size. Algebra and gradient-pressure statistics retain these real loss multiplicities; trajectory chains and cycle counts use unique behavioral actions. For flux variants, every pressure/cycle mass below uses the recorded global-optimizer-mini actor loss weight rather than a raw response-token proxy.

| arm | unique behavior rows | loss rows | exact padding copies | padding rate |
|---|---:|---:|---:|---:|
| lexiflux_seed2_samplerfix | 262361 | 269056 | 6695 | 0.0249 |
| matched_beta0_seed2_samplerfix | 273714 | 281088 | 7374 | 0.0262 |

## Oracle-availability audit

| arm | exact rows | complete trajectories | rows in complete trajectories | complete success/failure | timeout trajectories | max planner seconds | missing rows with nonzero process |
|---|---:|---:|---:|---:|---:|---:|---:|
| lexiflux_seed2_samplerfix | 0.8237 | 0.7411 | 0.6994 | 0.9062/0.6652 | 0.2577 | 5.6853 | 0 |
| matched_beta0_seed2_samplerfix | 0.8199 | 0.7361 | 0.7018 | 0.9137/0.6711 | 0.2627 | 6.2318 | 0 |

Availability-hacking gate: row coverage alone is insufficient. A run is invalid if timeout is concentrated by outcome, length, or arm, or if any missing-oracle row receives nonzero process credit. A low complete-trajectory rate triggers the preregistered complete-trajectory process-mask sensitivity.

## Homogeneous-outcome pressure

The table audits the failure regime highlighted by the latest dense-reward/GRPO evidence: in an all-fail group, outcome advantage is zero, so any nonzero process term is the entire policy-gradient signal. Values below are already multiplied by beta and weighted by the actor's scalar loss measure, except the raw-p group count, which only checks whether the candidate process coordinate is available before beta is applied.

| arm | group type | group rate | trajectory rate | actor-measure rate | groups with nonzero raw p | mean \|beta p\| | mean within-group std | max \|beta p\| |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| lexiflux_seed2_samplerfix | all_fail | 0.3575 | 0.3575 | 0.4365 | 179/286 | 0.0112 | 0.0264 | 0.2500 |
| lexiflux_seed2_samplerfix | mixed | 0.5537 | 0.5537 | 0.5323 | 388/443 | 0.0230 | 0.0460 | 0.2500 |
| lexiflux_seed2_samplerfix | all_pass | 0.0887 | 0.0887 | 0.0312 | 70/71 | 0.0551 | 0.0702 | 0.2500 |
| matched_beta0_seed2_samplerfix | all_fail | 0.3887 | 0.3887 | 0.4557 | 210/311 | 0.0000 | 0.0000 | 0.0000 |
| matched_beta0_seed2_samplerfix | mixed | 0.5575 | 0.5575 | 0.5241 | 388/446 | 0.0000 | 0.0000 | 0.0000 |
| matched_beta0_seed2_samplerfix | all_pass | 0.0537 | 0.0537 | 0.0202 | 42/43 | 0.0000 | 0.0000 | 0.0000 |

All-fail pressure is not automatically wrong when the process oracle is exact. It is nevertheless a required causal audit: persistent or increasing all-fail pressure without held-out success is classified as process-channel optimization, not evidence that the agent became more capable.
