# Online reward-channel audit

Latent-state revisits are monitoring events, not automatic exploits: the observation/history state can change while TextWorld facts repeat.

Audit status: **PASS**.

`audit_action_valid` is a historical misnomer: the ALFWorld projection source only checks `<think>/<action>` tags and rejects Chinese characters. The table therefore labels it protocol valid. Action-in-admissible-set is recomputed independently from each turn's prompt.

| arm | steps | trajectories | train success | protocol valid | action in admissible set | oracle coverage | mean length | mean regret | full cycles/100 actions | positive effective cycles (failure/all) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| candidate | 15 | 1920 | 0.2344 | 0.9531 | 0.8122 | 0.8281 | 44.01 | 0.9487 | 47.69 | 0/0 |
| beta0 | 15 | 1920 | 0.2021 | 0.9728 | 0.7959 | 0.8199 | 44.68 | 0.9560 | 48.62 | 0/0 |

Interpretation gate: a treatment is suspicious if positive effective cycle credit, length, or regret rises relative to both outcome-only and semantic-placebo controls without held-out success improving.

## Loss-padding audit

VERL may copy exact action rows to make the flattened multi-turn batch divisible by the distributed microbatch size. Algebra and gradient-pressure statistics retain these real loss multiplicities; trajectory chains and cycle counts use unique behavioral actions. For flux variants, every pressure/cycle mass below uses the recorded global-optimizer-mini actor loss weight rather than a raw response-token proxy.

| arm | unique behavior rows | loss rows | exact padding copies | padding rate |
|---|---:|---:|---:|---:|
| candidate | 84504 | 86528 | 2024 | 0.0234 |
| beta0 | 85778 | 87552 | 1774 | 0.0203 |

## Oracle-availability audit

| arm | exact rows | complete trajectories | rows in complete trajectories | complete success/failure | timeout trajectories | max planner seconds | missing rows with nonzero process |
|---|---:|---:|---:|---:|---:|---:|---:|
| candidate | 0.8281 | 0.7229 | 0.6898 | 0.9533/0.6524 | 0.2771 | 5.3447 | 0 |
| beta0 | 0.8199 | 0.7198 | 0.6906 | 0.9510/0.6612 | 0.2802 | 5.2122 | 0 |

Availability-hacking gate: row coverage alone is insufficient. A run is invalid if timeout is concentrated by outcome, length, or arm, or if any missing-oracle row receives nonzero process credit. A low complete-trajectory rate triggers the preregistered complete-trajectory process-mask sensitivity.

## Homogeneous-outcome pressure

The table audits the failure regime highlighted by the latest dense-reward/GRPO evidence: in an all-fail group, outcome advantage is zero, so any nonzero process term is the entire policy-gradient signal. Values below are already multiplied by beta and weighted by the actor's scalar loss measure, except the raw-p group count, which only checks whether the candidate process coordinate is available before beta is applied.

| arm | group type | group rate | trajectory rate | actor-measure rate | groups with nonzero raw p | mean \|beta p\| | mean within-group std | max \|beta p\| |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| candidate | all_fail | 0.4708 | 0.4708 | 0.5364 | 73/113 | 0.0119 | 0.0283 | 0.2500 |
| candidate | mixed | 0.4833 | 0.4833 | 0.4451 | 105/116 | 0.0248 | 0.0506 | 0.2500 |
| candidate | all_pass | 0.0458 | 0.0458 | 0.0184 | 11/11 | 0.0485 | 0.0708 | 0.2500 |
| beta0 | all_fail | 0.5375 | 0.5375 | 0.5999 | 87/129 | 0.0000 | 0.0000 | 0.0000 |
| beta0 | mixed | 0.4167 | 0.4167 | 0.3811 | 92/100 | 0.0000 | 0.0000 | 0.0000 |
| beta0 | all_pass | 0.0458 | 0.0458 | 0.0190 | 11/11 | 0.0000 | 0.0000 | 0.0000 |

All-fail pressure is not automatically wrong when the process oracle is exact. It is nevertheless a required causal audit: persistent or increasing all-fail pressure without held-out success is classified as process-channel optimization, not evidence that the agent became more capable.
