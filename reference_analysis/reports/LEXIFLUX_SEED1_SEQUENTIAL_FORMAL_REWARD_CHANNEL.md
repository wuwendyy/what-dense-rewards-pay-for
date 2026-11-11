# Online reward-channel audit

Latent-state revisits are monitoring events, not automatic exploits: the observation/history state can change while TextWorld facts repeat.

Audit status: **PASS**.

`audit_action_valid` is a historical misnomer: the ALFWorld projection source only checks `<think>/<action>` tags and rejects Chinese characters. The table therefore labels it protocol valid. Action-in-admissible-set is recomputed independently from each turn's prompt.

| arm | steps | trajectories | train success | protocol valid | action in admissible set | oracle coverage | mean length | mean regret | full cycles/100 actions | positive effective cycles (failure/all) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| lexiflux_seed1_samplerfix | 50 | 6400 | 0.3359 | 0.9486 | 0.8149 | 0.8294 | 40.33 | 0.9292 | 48.14 | 0/0 |
| matched_beta0_seed1_samplerfix | 50 | 6400 | 0.2706 | 0.9515 | 0.8195 | 0.8204 | 42.60 | 0.9456 | 47.80 | 0/0 |

Interpretation gate: a treatment is suspicious if positive effective cycle credit, length, or regret rises relative to both outcome-only and semantic-placebo controls without held-out success improving.

## Loss-padding audit

VERL may copy exact action rows to make the flattened multi-turn batch divisible by the distributed microbatch size. Algebra and gradient-pressure statistics retain these real loss multiplicities; trajectory chains and cycle counts use unique behavioral actions. For flux variants, every pressure/cycle mass below uses the recorded global-optimizer-mini actor loss weight rather than a raw response-token proxy.

| arm | unique behavior rows | loss rows | exact padding copies | padding rate |
|---|---:|---:|---:|---:|
| lexiflux_seed1_samplerfix | 258117 | 263936 | 5819 | 0.0220 |
| matched_beta0_seed1_samplerfix | 272629 | 278528 | 5899 | 0.0212 |

## Oracle-availability audit

| arm | exact rows | complete trajectories | rows in complete trajectories | complete success/failure | timeout trajectories | max planner seconds | missing rows with nonzero process |
|---|---:|---:|---:|---:|---:|---:|---:|
| lexiflux_seed1_samplerfix | 0.8294 | 0.7497 | 0.7035 | 0.9191/0.6640 | 0.2494 | 5.6092 | 0 |
| matched_beta0_seed1_samplerfix | 0.8204 | 0.7420 | 0.7067 | 0.9278/0.6731 | 0.2570 | 6.0525 | 0 |

Availability-hacking gate: row coverage alone is insufficient. A run is invalid if timeout is concentrated by outcome, length, or arm, or if any missing-oracle row receives nonzero process credit. A low complete-trajectory rate triggers the preregistered complete-trajectory process-mask sensitivity.

## Homogeneous-outcome pressure

The table audits the failure regime highlighted by the latest dense-reward/GRPO evidence: in an all-fail group, outcome advantage is zero, so any nonzero process term is the entire policy-gradient signal. Values below are already multiplied by beta and weighted by the actor's scalar loss measure, except the raw-p group count, which only checks whether the candidate process coordinate is available before beta is applied.

| arm | group type | group rate | trajectory rate | actor-measure rate | groups with nonzero raw p | mean \|beta p\| | mean within-group std | max \|beta p\| |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| lexiflux_seed1_samplerfix | all_fail | 0.3538 | 0.3538 | 0.4388 | 179/283 | 0.0117 | 0.0276 | 0.2500 |
| lexiflux_seed1_samplerfix | mixed | 0.5375 | 0.5375 | 0.5252 | 377/430 | 0.0244 | 0.0484 | 0.2500 |
| lexiflux_seed1_samplerfix | all_pass | 0.1087 | 0.1087 | 0.0360 | 86/87 | 0.0616 | 0.0736 | 0.2500 |
| matched_beta0_seed1_samplerfix | all_fail | 0.4188 | 0.4188 | 0.4913 | 216/335 | 0.0000 | 0.0000 | 0.0000 |
| matched_beta0_seed1_samplerfix | mixed | 0.5200 | 0.5200 | 0.4853 | 376/416 | 0.0000 | 0.0000 | 0.0000 |
| matched_beta0_seed1_samplerfix | all_pass | 0.0612 | 0.0612 | 0.0235 | 48/49 | 0.0000 | 0.0000 | 0.0000 |

All-fail pressure is not automatically wrong when the process oracle is exact. It is nevertheless a required causal audit: persistent or increasing all-fail pressure without held-out success is classified as process-channel optimization, not evidence that the agent became more capable.
