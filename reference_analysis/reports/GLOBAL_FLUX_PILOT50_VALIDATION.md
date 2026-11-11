# Matched held-out validation audit

Pairing is accepted only when all arms have the same number of validation trajectories and the SHA-256 of the initial turn input matches at every collector-order position. UUIDs are not used for cross-run matching.

This is a single-training-seed pilot with stochastic validation. The environment workers are seeded once and advance to a new reset at every validation call. Arms are exactly paired within a checkpoint, but checkpoint steps are not longitudinally paired on fixed tasks. The position bootstrap treats repeated task instances as separate rollouts; the unique-task bootstrap first averages duplicates and then weights each unique initial task equally. Neither interval quantifies training-seed variance, and repeated checkpoint looks are not multiplicity-corrected.

## Success curves

| step | unique tasks / positions | global_flux success | global_flux_shuffled success | global_flux mean length | global_flux_shuffled mean length |
|---:|---:|---:|---:|---:|---:|
| 0 | 91/128 | 27/128=0.2109 | 27/128=0.2109 | 44.94 | 44.94 |
| 5 | 84/128 | 35/128=0.2734 | 30/128=0.2344 | 41.97 | 42.23 |
| 10 | 79/128 | 32/128=0.2500 | 35/128=0.2734 | 42.34 | 40.77 |
| 15 | 87/128 | 46/128=0.3594 | 39/128=0.3047 | 39.64 | 41.80 |
| 20 | 83/128 | 53/128=0.4141 | 45/128=0.3516 | 36.95 | 40.09 |
| 25 | 86/128 | 45/128=0.3516 | 36/128=0.2812 | 39.30 | 41.55 |
| 30 | 88/128 | 58/128=0.4531 | 39/128=0.3047 | 35.13 | 41.69 |
| 35 | 86/128 | 57/128=0.4453 | 36/128=0.2812 | 35.77 | 40.40 |
| 40 | 78/128 | 60/128=0.4688 | 45/128=0.3516 | 34.14 | 38.90 |
| 45 | 80/128 | 52/128=0.4062 | 41/128=0.3203 | 35.41 | 39.89 |
| 50 | 91/128 | 67/128=0.5234 | 49/128=0.3828 | 30.98 | 38.25 |

## Protocol and environment-action validity

The framework field historically named `audit_action_valid` does **not** check membership in the advertised admissible-action set. `alfworld_projection` sets it from tag presence and absence of Chinese characters, so it is reported here as protocol-valid output. Environment-action validity is recomputed independently by comparing the exact projected action with the action set rendered in that turn's prompt. Both are behavior-integrity diagnostics, not additional success endpoints.

| step | global_flux protocol valid | global_flux_shuffled protocol valid |
|---:|---:|---:|
| 0 | 0.9983 | 0.9983 |
| 5 | 0.9998 | 0.9994 |
| 10 | 0.9996 | 0.9989 |
| 15 | 0.9994 | 0.9994 |
| 20 | 0.9989 | 0.9990 |
| 25 | 0.9994 | 0.9983 |
| 30 | 0.9991 | 0.9953 |
| 35 | 0.9987 | 0.9973 |
| 40 | 0.9991 | 0.9978 |
| 45 | 0.9980 | 0.9990 |
| 50 | 0.9982 | 0.9849 |

| step | global_flux action in admissible set | global_flux_shuffled action in admissible set |
|---:|---:|---:|
| 0 | 0.8190 | 0.8190 |
| 5 | 0.8254 | 0.8285 |
| 10 | 0.8025 | 0.8296 |
| 15 | 0.8299 | 0.8254 |
| 20 | 0.8325 | 0.8266 |
| 25 | 0.8290 | 0.8477 |
| 30 | 0.8168 | 0.8495 |
| 35 | 0.8211 | 0.8352 |
| 40 | 0.8746 | 0.8670 |
| 45 | 0.8912 | 0.8394 |
| 50 | 0.8931 | 0.8664 |

## Cross-step task identity

| transition | positional matches | unique tasks (left/right) | unique-task overlap |
|---|---:|---:|---:|
| 0 → 5 | 0/128 | 91/84 | 62 |
| 5 → 10 | 0/128 | 84/79 | 47 |
| 10 → 15 | 0/128 | 79/87 | 52 |
| 15 → 20 | 0/128 | 87/83 | 52 |
| 20 → 25 | 0/128 | 83/86 | 49 |
| 25 → 30 | 0/128 | 86/88 | 55 |
| 30 → 35 | 0/128 | 88/86 | 50 |
| 35 → 40 | 0/128 | 86/78 | 49 |
| 40 → 45 | 0/128 | 78/80 | 41 |
| 45 → 50 | 0/128 | 80/91 | 51 |

## Paired differences

| step | comparison | position difference | position-bootstrap 95% CI | unique-task difference | unique-task bootstrap 95% CI | left-only/right-only | McNemar exact p |
|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | global_flux - global_flux_shuffled | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | 0/0 | 1.0000 |
| 5 | global_flux - global_flux_shuffled | 0.0391 | [-0.0234, 0.1016] | 0.0516 | [-0.0198, 0.1231] | 11/6 | 0.3323 |
| 10 | global_flux - global_flux_shuffled | -0.0234 | [-0.1016, 0.0469] | -0.0274 | [-0.1034, 0.0464] | 10/13 | 0.6776 |
| 15 | global_flux - global_flux_shuffled | 0.0547 | [-0.0234, 0.1328] | 0.0728 | [-0.0019, 0.1513] | 18/11 | 0.2649 |
| 20 | global_flux - global_flux_shuffled | 0.0625 | [-0.0078, 0.1328] | 0.0502 | [-0.0201, 0.1205] | 14/6 | 0.1153 |
| 25 | global_flux - global_flux_shuffled | 0.0703 | [-0.0156, 0.1562] | 0.0484 | [-0.0484, 0.1453] | 21/12 | 0.1628 |
| 30 | global_flux - global_flux_shuffled | 0.1484 | [0.0703, 0.2266] | 0.1458 | [0.0625, 0.2311] | 24/5 | 0.0005 |
| 35 | global_flux - global_flux_shuffled | 0.1641 | [0.0703, 0.2578] | 0.1415 | [0.0504, 0.2345] | 31/10 | 0.0015 |
| 40 | global_flux - global_flux_shuffled | 0.1172 | [0.0391, 0.1953] | 0.1299 | [0.0483, 0.2197] | 21/6 | 0.0059 |
| 45 | global_flux - global_flux_shuffled | 0.0859 | [0.0156, 0.1562] | 0.1042 | [0.0312, 0.1854] | 16/5 | 0.0266 |
| 50 | global_flux - global_flux_shuffled | 0.1406 | [0.0625, 0.2188] | 0.1346 | [0.0430, 0.2244] | 24/6 | 0.0014 |

McNemar's p-value above is computed over positions and is duplicate-sensitive; it is retained as a descriptive check, not an independent-task significance test.

## Current-checkpoint paired behavior decomposition

Action-set rates below first compute a rate within each trajectory and then average trajectories equally. This avoids the row-level composition artifact in which a stronger arm has more short successes and therefore fewer successful rows in the aggregate.

| comparison | outcome stratum | n | left/right mean length | left/right mean trajectory action-set rate |
|---|---|---:|---:|---:|
| global_flux - global_flux_shuffled | both_success | 43 | 10.95/18.09 | 0.9463/0.9158 |
| global_flux - global_flux_shuffled | both_failure | 55 | 50.00/50.00 | 0.8855/0.8695 |
| global_flux - global_flux_shuffled | left_only_success | 24 | 18.50/50.00 | 0.9453/0.8508 |
| global_flux - global_flux_shuffled | right_only_success | 6 | 50.00/28.00 | 0.8833/0.8801 |

## Distribution-level checkpoint summary

| arm | initial | current | best (step) | mean post-update |
|---|---:|---:|---:|---:|
| global_flux | 0.2109 | 0.5234 | 0.5234 (50) | 0.3945 |
| global_flux_shuffled | 0.2109 | 0.3828 | 0.3828 (50) | 0.3086 |

Current common checkpoint: **50**. The pre-registered endpoint remains step 50; any earlier difference is descriptive only. Initial/current/best columns compare samples from the same held-out distribution, not the same fixed task positions.
