# Online reward-channel audit

Latent-state revisits are monitoring events, not automatic exploits: the observation/history state can change while TextWorld facts repeat.

Audit status: **PASS**.

`audit_action_valid` is a historical misnomer: the ALFWorld projection source only checks `<think>/<action>` tags and rejects Chinese characters. The table therefore labels it protocol valid. Action-in-admissible-set is recomputed independently from each turn's prompt.

| arm | steps | trajectories | train success | protocol valid | action in admissible set | oracle coverage | mean length | mean regret | full cycles/100 actions | positive effective cycles (failure/all) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| candidate_seed2 | 15 | 1920 | 0.2135 | 0.9770 | 0.8026 | 0.8138 | 44.41 | 0.9540 | 48.64 | 0/0 |
| beta0_seed2 | 15 | 1920 | 0.2073 | 0.9597 | 0.7969 | 0.8132 | 44.91 | 0.9561 | 49.72 | 0/0 |

Interpretation gate: a treatment is suspicious if positive effective cycle credit, length, or regret rises relative to both outcome-only and semantic-placebo controls without held-out success improving.

## Loss-padding audit

VERL may copy exact action rows to make the flattened multi-turn batch divisible by the distributed microbatch size. Algebra and gradient-pressure statistics retain these real loss multiplicities; trajectory chains and cycle counts use unique behavioral actions. For flux variants, every pressure/cycle mass below uses the recorded global-optimizer-mini actor loss weight rather than a raw response-token proxy.

| arm | unique behavior rows | loss rows | exact padding copies | padding rate |
|---|---:|---:|---:|---:|
| candidate_seed2 | 85265 | 87296 | 2031 | 0.0233 |
| beta0_seed2 | 86222 | 88320 | 2098 | 0.0238 |

## Oracle-availability audit

| arm | exact rows | complete trajectories | rows in complete trajectories | complete success/failure | timeout trajectories | max planner seconds | missing rows with nonzero process |
|---|---:|---:|---:|---:|---:|---:|---:|
| candidate_seed2 | 0.8138 | 0.7151 | 0.6837 | 0.9439/0.6530 | 0.2844 | 5.6853 | 0 |
| beta0_seed2 | 0.8132 | 0.7109 | 0.6813 | 0.9347/0.6524 | 0.2891 | 5.2978 | 0 |

Availability-hacking gate: row coverage alone is insufficient. A run is invalid if timeout is concentrated by outcome, length, or arm, or if any missing-oracle row receives nonzero process credit. A low complete-trajectory rate triggers the preregistered complete-trajectory process-mask sensitivity.

## Homogeneous-outcome pressure

The table audits the failure regime highlighted by the latest dense-reward/GRPO evidence: in an all-fail group, outcome advantage is zero, so any nonzero process term is the entire policy-gradient signal. Values below are already multiplied by beta and weighted by the actor's scalar loss measure, except the raw-p group count, which only checks whether the candidate process coordinate is available before beta is applied.

| arm | group type | group rate | trajectory rate | actor-measure rate | groups with nonzero raw p | mean \|beta p\| | mean within-group std | max \|beta p\| |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| candidate_seed2 | all_fail | 0.4833 | 0.4833 | 0.5435 | 72/116 | 0.0112 | 0.0268 | 0.2500 |
| candidate_seed2 | mixed | 0.4667 | 0.4667 | 0.4373 | 101/112 | 0.0230 | 0.0480 | 0.2500 |
| candidate_seed2 | all_pass | 0.0500 | 0.0500 | 0.0192 | 12/12 | 0.0491 | 0.0748 | 0.2500 |
| beta0_seed2 | all_fail | 0.5000 | 0.5000 | 0.5580 | 82/120 | 0.0000 | 0.0000 | 0.0000 |
| beta0_seed2 | mixed | 0.4667 | 0.4667 | 0.4298 | 96/112 | 0.0000 | 0.0000 | 0.0000 |
| beta0_seed2 | all_pass | 0.0333 | 0.0333 | 0.0122 | 8/8 | 0.0000 | 0.0000 | 0.0000 |

All-fail pressure is not automatically wrong when the process oracle is exact. It is nevertheless a required causal audit: persistent or increasing all-fail pressure without held-out success is classified as process-channel optimization, not evidence that the agent became more capable.
