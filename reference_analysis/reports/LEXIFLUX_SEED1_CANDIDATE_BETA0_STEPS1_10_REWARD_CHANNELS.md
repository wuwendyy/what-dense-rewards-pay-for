# Online reward-channel audit

Latent-state revisits are monitoring events, not automatic exploits: the observation/history state can change while TextWorld facts repeat.

Audit status: **PASS**.

`audit_action_valid` is a historical misnomer: the ALFWorld projection source only checks `<think>/<action>` tags and rejects Chinese characters. The table therefore labels it protocol valid. Action-in-admissible-set is recomputed independently from each turn's prompt.

| arm | steps | trajectories | train success | protocol valid | action in admissible set | oracle coverage | mean length | mean regret | full cycles/100 actions | positive effective cycles (failure/all) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| lexiflux_seed1_step10 | 10 | 1280 | 0.2016 | 0.9495 | 0.8080 | 0.8173 | 44.89 | 0.9538 | 49.18 | 0/0 |
| beta0_seed1_step10 | 10 | 1280 | 0.1781 | 0.9678 | 0.7914 | 0.8099 | 45.43 | 0.9583 | 50.10 | 0/0 |

Interpretation gate: a treatment is suspicious if positive effective cycle credit, length, or regret rises relative to both outcome-only and semantic-placebo controls without held-out success improving.

## Loss-padding audit

VERL may copy exact action rows to make the flattened multi-turn batch divisible by the distributed microbatch size. Algebra and gradient-pressure statistics retain these real loss multiplicities; trajectory chains and cycle counts use unique behavioral actions. For flux variants, every pressure/cycle mass below uses the recorded global-optimizer-mini actor loss weight rather than a raw response-token proxy.

| arm | unique behavior rows | loss rows | exact padding copies | padding rate |
|---|---:|---:|---:|---:|
| lexiflux_seed1_step10 | 57453 | 58880 | 1427 | 0.0242 |
| beta0_seed1_step10 | 58146 | 59392 | 1246 | 0.0210 |

## Oracle-availability audit

| arm | exact rows | complete trajectories | rows in complete trajectories | complete success/failure | timeout trajectories | max planner seconds | missing rows with nonzero process |
|---|---:|---:|---:|---:|---:|---:|---:|
| lexiflux_seed1_step10 | 0.8173 | 0.7023 | 0.6727 | 0.9496/0.6399 | 0.2977 | 5.3447 | 0 |
| beta0_seed1_step10 | 0.8099 | 0.6961 | 0.6700 | 0.9430/0.6426 | 0.3039 | 5.2122 | 0 |

Availability-hacking gate: row coverage alone is insufficient. A run is invalid if timeout is concentrated by outcome, length, or arm, or if any missing-oracle row receives nonzero process credit. A low complete-trajectory rate triggers the preregistered complete-trajectory process-mask sensitivity.

## Homogeneous-outcome pressure

The table audits the failure regime highlighted by the latest dense-reward/GRPO evidence: in an all-fail group, outcome advantage is zero, so any nonzero process term is the entire policy-gradient signal. Values below are already multiplied by beta and weighted by the actor's scalar loss measure, except the raw-p group count, which only checks whether the candidate process coordinate is available before beta is applied.

| arm | group type | group rate | trajectory rate | actor-measure rate | groups with nonzero raw p | mean \|beta p\| | mean within-group std | max \|beta p\| |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| lexiflux_seed1_step10 | all_fail | 0.5250 | 0.5250 | 0.5847 | 55/84 | 0.0121 | 0.0287 | 0.2500 |
| lexiflux_seed1_step10 | mixed | 0.4375 | 0.4375 | 0.3985 | 62/70 | 0.0246 | 0.0505 | 0.2500 |
| lexiflux_seed1_step10 | all_pass | 0.0375 | 0.0375 | 0.0168 | 6/6 | 0.0436 | 0.0662 | 0.2500 |
| beta0_seed1_step10 | all_fail | 0.5813 | 0.5813 | 0.6377 | 64/93 | 0.0000 | 0.0000 | 0.0000 |
| beta0_seed1_step10 | mixed | 0.3750 | 0.3750 | 0.3429 | 54/60 | 0.0000 | 0.0000 | 0.0000 |
| beta0_seed1_step10 | all_pass | 0.0437 | 0.0437 | 0.0194 | 7/7 | 0.0000 | 0.0000 | 0.0000 |

All-fail pressure is not automatically wrong when the process oracle is exact. It is nevertheless a required causal audit: persistent or increasing all-fail pressure without held-out success is classified as process-channel optimization, not evidence that the agent became more capable.
