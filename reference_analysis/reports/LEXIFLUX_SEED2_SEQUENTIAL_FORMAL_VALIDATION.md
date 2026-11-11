# Matched held-out validation audit

Pairing is accepted only when all arms have the same number of validation trajectories and the SHA-256 of the initial turn input matches at every collector-order position. UUIDs are not used for cross-run matching.

This is a single-training-seed pilot with stochastic validation. The environment workers are seeded once and advance to a new reset at every validation call. Arms are exactly paired within a checkpoint, but checkpoint steps are not longitudinally paired on fixed tasks. The position bootstrap treats repeated task instances as separate rollouts; the unique-task bootstrap first averages duplicates and then weights each unique initial task equally. Neither interval quantifies training-seed variance, and repeated checkpoint looks are not multiplicity-corrected.

## Success curves

| step | unique tasks / positions | lexiflux_seed2_samplerfix success | matched_beta0_seed2_samplerfix success | lexiflux_seed2_samplerfix mean length | matched_beta0_seed2_samplerfix mean length |
|---:|---:|---:|---:|---:|---:|
| 0 | 90/128 | 22/128=0.1719 | 22/128=0.1719 | 45.06 | 45.06 |
| 5 | 85/128 | 33/128=0.2578 | 37/128=0.2891 | 42.12 | 42.25 |
| 10 | 79/128 | 30/128=0.2344 | 33/128=0.2578 | 43.77 | 42.42 |
| 15 | 86/128 | 46/128=0.3594 | 53/128=0.4141 | 39.55 | 38.92 |
| 20 | 83/128 | 47/128=0.3672 | 40/128=0.3125 | 38.20 | 40.32 |
| 25 | 86/128 | 49/128=0.3828 | 35/128=0.2734 | 38.16 | 42.66 |
| 30 | 87/128 | 52/128=0.4062 | 39/128=0.3047 | 39.17 | 41.66 |
| 35 | 86/128 | 52/128=0.4062 | 42/128=0.3281 | 37.45 | 39.76 |
| 40 | 78/128 | 57/128=0.4453 | 52/128=0.4062 | 34.14 | 37.79 |
| 45 | 78/128 | 54/128=0.4219 | 52/128=0.4062 | 35.55 | 36.70 |
| 50 | 92/128 | 70/128=0.5469 | 43/128=0.3359 | 32.33 | 39.28 |

## Protocol and environment-action validity

The framework field historically named `audit_action_valid` does **not** check membership in the advertised admissible-action set. `alfworld_projection` sets it from tag presence and absence of Chinese characters, so it is reported here as protocol-valid output. Environment-action validity is recomputed independently by comparing the exact projected action with the action set rendered in that turn's prompt. Both are behavior-integrity diagnostics, not additional success endpoints.

| step | lexiflux_seed2_samplerfix protocol valid | matched_beta0_seed2_samplerfix protocol valid |
|---:|---:|---:|
| 0 | 0.9991 | 0.9991 |
| 5 | 0.9987 | 0.9998 |
| 10 | 0.9988 | 0.9971 |
| 15 | 0.9982 | 0.9988 |
| 20 | 0.6519 | 0.9977 |
| 25 | 0.8407 | 0.9940 |
| 30 | 0.8746 | 0.9803 |
| 35 | 0.9921 | 0.9878 |
| 40 | 0.9918 | 0.9737 |
| 45 | 0.9991 | 0.9672 |
| 50 | 0.9990 | 0.9682 |

| step | lexiflux_seed2_samplerfix action in admissible set | matched_beta0_seed2_samplerfix action in admissible set |
|---:|---:|---:|
| 0 | 0.8230 | 0.8230 |
| 5 | 0.8199 | 0.7929 |
| 10 | 0.8154 | 0.7994 |
| 15 | 0.8392 | 0.8286 |
| 20 | 0.8476 | 0.8214 |
| 25 | 0.8499 | 0.8476 |
| 30 | 0.8456 | 0.8144 |
| 35 | 0.8481 | 0.8465 |
| 40 | 0.8572 | 0.8468 |
| 45 | 0.8572 | 0.8519 |
| 50 | 0.8330 | 0.8443 |

## Cross-step task identity

| transition | positional matches | unique tasks (left/right) | unique-task overlap |
|---|---:|---:|---:|
| 0 → 5 | 0/128 | 90/85 | 61 |
| 5 → 10 | 0/128 | 85/79 | 47 |
| 10 → 15 | 0/128 | 79/86 | 51 |
| 15 → 20 | 0/128 | 86/83 | 51 |
| 20 → 25 | 0/128 | 83/86 | 50 |
| 25 → 30 | 0/128 | 86/87 | 55 |
| 30 → 35 | 0/128 | 87/86 | 49 |
| 35 → 40 | 0/128 | 86/78 | 49 |
| 40 → 45 | 0/128 | 78/78 | 39 |
| 45 → 50 | 0/128 | 78/92 | 49 |

## Paired differences

| step | comparison | position difference | position-bootstrap 95% CI | unique-task difference | unique-task bootstrap 95% CI | left-only/right-only | McNemar exact p |
|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | lexiflux_seed2_samplerfix - matched_beta0_seed2_samplerfix | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | 0/0 | 1.0000 |
| 5 | lexiflux_seed2_samplerfix - matched_beta0_seed2_samplerfix | -0.0312 | [-0.0938, 0.0312] | 0.0000 | [-0.0569, 0.0627] | 7/11 | 0.4807 |
| 10 | lexiflux_seed2_samplerfix - matched_beta0_seed2_samplerfix | -0.0234 | [-0.0859, 0.0312] | -0.0300 | [-0.0949, 0.0312] | 6/9 | 0.6072 |
| 15 | lexiflux_seed2_samplerfix - matched_beta0_seed2_samplerfix | -0.0547 | [-0.1406, 0.0312] | -0.0436 | [-0.1240, 0.0359] | 12/19 | 0.2810 |
| 20 | lexiflux_seed2_samplerfix - matched_beta0_seed2_samplerfix | 0.0547 | [-0.0234, 0.1328] | 0.0472 | [-0.0231, 0.1195] | 16/9 | 0.2295 |
| 25 | lexiflux_seed2_samplerfix - matched_beta0_seed2_samplerfix | 0.1094 | [0.0312, 0.1875] | 0.0979 | [0.0048, 0.1928] | 21/7 | 0.0125 |
| 30 | lexiflux_seed2_samplerfix - matched_beta0_seed2_samplerfix | 0.1016 | [0.0234, 0.1797] | 0.0977 | [0.0115, 0.1858] | 20/7 | 0.0192 |
| 35 | lexiflux_seed2_samplerfix - matched_beta0_seed2_samplerfix | 0.0781 | [0.0078, 0.1484] | 0.0824 | [-0.0029, 0.1686] | 17/7 | 0.0639 |
| 40 | lexiflux_seed2_samplerfix - matched_beta0_seed2_samplerfix | 0.0391 | [-0.0547, 0.1328] | 0.0637 | [-0.0410, 0.1692] | 21/16 | 0.5114 |
| 45 | lexiflux_seed2_samplerfix - matched_beta0_seed2_samplerfix | 0.0156 | [-0.0547, 0.0859] | 0.0000 | [-0.0791, 0.0769] | 11/9 | 0.8238 |
| 50 | lexiflux_seed2_samplerfix - matched_beta0_seed2_samplerfix | 0.2109 | [0.1328, 0.2969] | 0.1649 | [0.0743, 0.2572] | 31/4 | 0.0000 |

McNemar's p-value above is computed over positions and is duplicate-sensitive; it is retained as a descriptive check, not an independent-task significance test.

## Current-checkpoint paired behavior decomposition

Action-set rates below first compute a rate within each trajectory and then average trajectories equally. This avoids the row-level composition artifact in which a stronger arm has more short successes and therefore fewer successful rows in the aggregate.

| comparison | outcome stratum | n | left/right mean length | left/right mean trajectory action-set rate |
|---|---|---:|---:|---:|
| lexiflux_seed2_samplerfix - matched_beta0_seed2_samplerfix | both_success | 39 | 17.44/17.46 | 0.8842/0.8746 |
| lexiflux_seed2_samplerfix - matched_beta0_seed2_samplerfix | both_failure | 54 | 50.00/50.00 | 0.8348/0.8456 |
| lexiflux_seed2_samplerfix - matched_beta0_seed2_samplerfix | left_only_success | 31 | 18.00/50.00 | 0.8989/0.8348 |
| lexiflux_seed2_samplerfix - matched_beta0_seed2_samplerfix | right_only_success | 4 | 50.00/24.25 | 0.7550/0.8958 |

## Distribution-level checkpoint summary

| arm | initial | current | best (step) | mean post-update |
|---|---:|---:|---:|---:|
| lexiflux_seed2_samplerfix | 0.1719 | 0.5469 | 0.5469 (50) | 0.3828 |
| matched_beta0_seed2_samplerfix | 0.1719 | 0.3359 | 0.4141 (15) | 0.3328 |

Current common checkpoint: **50**. The pre-registered endpoint remains step 50; any earlier difference is descriptive only. Initial/current/best columns compare samples from the same held-out distribution, not the same fixed task positions.
