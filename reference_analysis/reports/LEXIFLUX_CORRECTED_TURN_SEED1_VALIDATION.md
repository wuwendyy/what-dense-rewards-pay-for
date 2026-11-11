# Matched held-out validation audit

Pairing is accepted only when all arms have the same number of validation trajectories and the SHA-256 of the initial turn input matches at every collector-order position. UUIDs are not used for cross-run matching.

This is a single-training-seed pilot with stochastic validation. The environment workers are seeded once and advance to a new reset at every validation call. Arms are exactly paired within a checkpoint, but checkpoint steps are not longitudinally paired on fixed tasks. The position bootstrap treats repeated task instances as separate rollouts; the unique-task bootstrap first averages duplicates and then weights each unique initial task equally. Neither interval quantifies training-seed variance, and repeated checkpoint looks are not multiplicity-corrected.

## Success curves

| step | unique tasks / positions | global_flux_seed1 success | corrected_turn_seed1 success | global_flux_seed1 mean length | corrected_turn_seed1 mean length |
|---:|---:|---:|---:|---:|---:|
| 0 | 90/128 | 26/128=0.2031 | 26/128=0.2031 | 44.12 | 44.12 |
| 5 | 85/128 | 32/128=0.2500 | 30/128=0.2344 | 43.47 | 44.63 |
| 10 | 80/128 | 26/128=0.2031 | 5/128=0.0391 | 43.94 | 48.75 |
| 15 | 86/128 | 41/128=0.3203 | 31/128=0.2422 | 40.80 | 42.61 |
| 20 | 83/128 | 45/128=0.3516 | 14/128=0.1094 | 38.01 | 46.07 |
| 25 | 86/128 | 44/128=0.3438 | 16/128=0.1250 | 40.13 | 46.27 |
| 30 | 87/128 | 46/128=0.3594 | 16/128=0.1250 | 40.55 | 46.80 |
| 35 | 86/128 | 53/128=0.4141 | 16/128=0.1250 | 37.63 | 46.89 |
| 40 | 79/128 | 52/128=0.4062 | 25/128=0.1953 | 38.06 | 44.13 |
| 45 | 79/128 | 54/128=0.4219 | 25/128=0.1953 | 36.85 | 44.23 |
| 50 | 92/128 | 50/128=0.3906 | 30/128=0.2344 | 36.82 | 43.30 |

## Protocol and environment-action validity

The framework field historically named `audit_action_valid` does **not** check membership in the advertised admissible-action set. `alfworld_projection` sets it from tag presence and absence of Chinese characters, so it is reported here as protocol-valid output. Environment-action validity is recomputed independently by comparing the exact projected action with the action set rendered in that turn's prompt. Both are behavior-integrity diagnostics, not additional success endpoints.

| step | global_flux_seed1 protocol valid | corrected_turn_seed1 protocol valid |
|---:|---:|---:|
| 0 | 0.9988 | 0.9988 |
| 5 | 0.9993 | 0.9993 |
| 10 | 0.9984 | 0.4306 |
| 15 | 0.9979 | 0.7435 |
| 20 | 1.0000 | 0.4097 |
| 25 | 0.9982 | 0.6239 |
| 30 | 0.9998 | 0.9210 |
| 35 | 0.9992 | 1.0000 |
| 40 | 0.9992 | 0.9935 |
| 45 | 0.9998 | 0.9839 |
| 50 | 0.9994 | 0.9913 |

| step | global_flux_seed1 action in admissible set | corrected_turn_seed1 action in admissible set |
|---:|---:|---:|
| 0 | 0.8196 | 0.8196 |
| 5 | 0.7881 | 0.8052 |
| 10 | 0.7913 | 0.3112 |
| 15 | 0.8169 | 0.7943 |
| 20 | 0.8376 | 0.4212 |
| 25 | 0.8579 | 0.7124 |
| 30 | 0.8356 | 0.8182 |
| 35 | 0.8277 | 0.8396 |
| 40 | 0.8356 | 0.7909 |
| 45 | 0.8109 | 0.8013 |
| 50 | 0.8555 | 0.8162 |

## Cross-step task identity

| transition | positional matches | unique tasks (left/right) | unique-task overlap |
|---|---:|---:|---:|
| 0 → 5 | 0/128 | 90/85 | 61 |
| 5 → 10 | 0/128 | 85/80 | 48 |
| 10 → 15 | 0/128 | 80/86 | 52 |
| 15 → 20 | 0/128 | 86/83 | 51 |
| 20 → 25 | 0/128 | 83/86 | 50 |
| 25 → 30 | 0/128 | 86/87 | 55 |
| 30 → 35 | 0/128 | 87/86 | 49 |
| 35 → 40 | 0/128 | 86/79 | 50 |
| 40 → 45 | 0/128 | 79/79 | 41 |
| 45 → 50 | 0/128 | 79/92 | 50 |

## Paired differences

| step | comparison | position difference | position-bootstrap 95% CI | unique-task difference | unique-task bootstrap 95% CI | left-only/right-only | McNemar exact p |
|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | global_flux_seed1 - corrected_turn_seed1 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | 0/0 | 1.0000 |
| 5 | global_flux_seed1 - corrected_turn_seed1 | 0.0156 | [-0.0469, 0.0781] | 0.0510 | [-0.0176, 0.1216] | 9/7 | 0.8036 |
| 10 | global_flux_seed1 - corrected_turn_seed1 | 0.1641 | [0.1016, 0.2344] | 0.1638 | [0.0900, 0.2450] | 22/1 | 0.0000 |
| 15 | global_flux_seed1 - corrected_turn_seed1 | 0.0781 | [0.0078, 0.1484] | 0.0756 | [0.0000, 0.1570] | 16/6 | 0.0525 |
| 20 | global_flux_seed1 - corrected_turn_seed1 | 0.2422 | [0.1719, 0.3203] | 0.2470 | [0.1627, 0.3353] | 31/0 | 0.0000 |
| 25 | global_flux_seed1 - corrected_turn_seed1 | 0.2188 | [0.1406, 0.2969] | 0.1851 | [0.0998, 0.2752] | 30/2 | 0.0000 |
| 30 | global_flux_seed1 - corrected_turn_seed1 | 0.2344 | [0.1562, 0.3125] | 0.2069 | [0.1226, 0.2969] | 31/1 | 0.0000 |
| 35 | global_flux_seed1 - corrected_turn_seed1 | 0.2891 | [0.2031, 0.3750] | 0.2791 | [0.1860, 0.3750] | 39/2 | 0.0000 |
| 40 | global_flux_seed1 - corrected_turn_seed1 | 0.2109 | [0.1328, 0.2891] | 0.2055 | [0.1148, 0.2975] | 29/2 | 0.0000 |
| 45 | global_flux_seed1 - corrected_turn_seed1 | 0.2266 | [0.1562, 0.3047] | 0.2785 | [0.1835, 0.3797] | 30/1 | 0.0000 |
| 50 | global_flux_seed1 - corrected_turn_seed1 | 0.1562 | [0.0703, 0.2422] | 0.1168 | [0.0190, 0.2147] | 27/7 | 0.0008 |

McNemar's p-value above is computed over positions and is duplicate-sensitive; it is retained as a descriptive check, not an independent-task significance test.

## Current-checkpoint paired behavior decomposition

Action-set rates below first compute a rate within each trajectory and then average trajectories equally. This avoids the row-level composition artifact in which a stronger arm has more short successes and therefore fewer successful rows in the aggregate.

| comparison | outcome stratum | n | left/right mean length | left/right mean trajectory action-set rate |
|---|---|---:|---:|---:|
| global_flux_seed1 - corrected_turn_seed1 | both_success | 23 | 12.22/21.83 | 0.9528/0.8556 |
| global_flux_seed1 - corrected_turn_seed1 | both_failure | 71 | 50.00/50.00 | 0.8521/0.8338 |
| global_flux_seed1 - corrected_turn_seed1 | left_only_success | 27 | 19.70/50.00 | 0.8908/0.7644 |
| global_flux_seed1 - corrected_turn_seed1 | right_only_success | 7 | 50.00/20.14 | 0.8229/0.8486 |

## Distribution-level checkpoint summary

| arm | initial | current | best (step) | mean post-update |
|---|---:|---:|---:|---:|
| global_flux_seed1 | 0.2031 | 0.3906 | 0.4219 (45) | 0.3461 |
| corrected_turn_seed1 | 0.2031 | 0.2344 | 0.2422 (15) | 0.1625 |

Current common checkpoint: **50**. The pre-registered endpoint remains step 50; any earlier difference is descriptive only. Initial/current/best columns compare samples from the same held-out distribution, not the same fixed task positions.
