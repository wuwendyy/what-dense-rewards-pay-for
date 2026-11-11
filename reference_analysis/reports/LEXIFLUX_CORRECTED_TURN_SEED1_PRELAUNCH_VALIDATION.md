# Matched held-out validation audit

Pairing is accepted only when all arms have the same number of validation trajectories and the SHA-256 of the initial turn input matches at every collector-order position. UUIDs are not used for cross-run matching.

This is a single-training-seed pilot with stochastic validation. The environment workers are seeded once and advance to a new reset at every validation call. Arms are exactly paired within a checkpoint, but checkpoint steps are not longitudinally paired on fixed tasks. The position bootstrap treats repeated task instances as separate rollouts; the unique-task bootstrap first averages duplicates and then weights each unique initial task equally. Neither interval quantifies training-seed variance, and repeated checkpoint looks are not multiplicity-corrected.

## Success curves

| step | unique tasks / positions | matched_outcome success | global_flux success | global_flux_shuffled success | matched_outcome mean length | global_flux mean length | global_flux_shuffled mean length |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 91/128 | 27/128=0.2109 | 27/128=0.2109 | 27/128=0.2109 | 44.94 | 44.94 | 44.94 |
| 5 | 84/128 | 32/128=0.2500 | 35/128=0.2734 | 30/128=0.2344 | 43.46 | 41.97 | 42.23 |
| 10 | 79/128 | 41/128=0.3203 | 32/128=0.2500 | 35/128=0.2734 | 40.40 | 42.34 | 40.77 |
| 15 | 87/128 | 46/128=0.3594 | 46/128=0.3594 | 39/128=0.3047 | 39.52 | 39.64 | 41.80 |
| 20 | 83/128 | 40/128=0.3125 | 53/128=0.4141 | 45/128=0.3516 | 40.73 | 36.95 | 40.09 |
| 25 | 86/128 | 36/128=0.2812 | 45/128=0.3516 | 36/128=0.2812 | 41.63 | 39.30 | 41.55 |
| 30 | 88/128 | 36/128=0.2812 | 58/128=0.4531 | 39/128=0.3047 | 42.16 | 35.13 | 41.69 |
| 35 | 86/128 | 34/128=0.2656 | 57/128=0.4453 | 36/128=0.2812 | 41.59 | 35.77 | 40.40 |
| 40 | 78/128 | 42/128=0.3281 | 60/128=0.4688 | 45/128=0.3516 | 40.43 | 34.14 | 38.90 |
| 45 | 80/128 | 42/128=0.3281 | 52/128=0.4062 | 41/128=0.3203 | 39.62 | 35.41 | 39.89 |
| 50 | 91/128 | 56/128=0.4375 | 67/128=0.5234 | 49/128=0.3828 | 36.47 | 30.98 | 38.25 |

## Protocol and environment-action validity

The framework field historically named `audit_action_valid` does **not** check membership in the advertised admissible-action set. `alfworld_projection` sets it from tag presence and absence of Chinese characters, so it is reported here as protocol-valid output. Environment-action validity is recomputed independently by comparing the exact projected action with the action set rendered in that turn's prompt. Both are behavior-integrity diagnostics, not additional success endpoints.

| step | matched_outcome protocol valid | global_flux protocol valid | global_flux_shuffled protocol valid |
|---:|---:|---:|---:|
| 0 | 0.9983 | 0.9983 | 0.9983 |
| 5 | 0.9928 | 0.9998 | 0.9994 |
| 10 | 0.9930 | 0.9996 | 0.9989 |
| 15 | 0.9901 | 0.9994 | 0.9994 |
| 20 | 0.9975 | 0.9989 | 0.9990 |
| 25 | 0.9946 | 0.9994 | 0.9983 |
| 30 | 0.9991 | 0.9991 | 0.9953 |
| 35 | 0.9927 | 0.9987 | 0.9973 |
| 40 | 0.9938 | 0.9991 | 0.9978 |
| 45 | 0.9947 | 0.9980 | 0.9990 |
| 50 | 0.9310 | 0.9982 | 0.9849 |

| step | matched_outcome action in admissible set | global_flux action in admissible set | global_flux_shuffled action in admissible set |
|---:|---:|---:|---:|
| 0 | 0.8190 | 0.8190 | 0.8190 |
| 5 | 0.8222 | 0.8254 | 0.8285 |
| 10 | 0.8203 | 0.8025 | 0.8296 |
| 15 | 0.8347 | 0.8299 | 0.8254 |
| 20 | 0.8159 | 0.8325 | 0.8266 |
| 25 | 0.8362 | 0.8290 | 0.8477 |
| 30 | 0.8249 | 0.8168 | 0.8495 |
| 35 | 0.8567 | 0.8211 | 0.8352 |
| 40 | 0.8539 | 0.8746 | 0.8670 |
| 45 | 0.8489 | 0.8912 | 0.8394 |
| 50 | 0.8541 | 0.8931 | 0.8664 |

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
| 0 | matched_outcome - global_flux | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | 0/0 | 1.0000 |
| 0 | matched_outcome - global_flux_shuffled | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | 0/0 | 1.0000 |
| 0 | global_flux - global_flux_shuffled | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | 0/0 | 1.0000 |
| 5 | matched_outcome - global_flux | -0.0234 | [-0.0859, 0.0312] | -0.0357 | [-0.1071, 0.0317] | 6/9 | 0.6072 |
| 5 | matched_outcome - global_flux_shuffled | 0.0156 | [-0.0469, 0.0781] | 0.0159 | [-0.0595, 0.0913] | 10/8 | 0.8145 |
| 5 | global_flux - global_flux_shuffled | 0.0391 | [-0.0234, 0.1016] | 0.0516 | [-0.0179, 0.1250] | 11/6 | 0.3323 |
| 10 | matched_outcome - global_flux | 0.0703 | [0.0000, 0.1406] | 0.0795 | [-0.0051, 0.1677] | 15/6 | 0.0784 |
| 10 | matched_outcome - global_flux_shuffled | 0.0469 | [-0.0234, 0.1172] | 0.0521 | [-0.0338, 0.1403] | 15/9 | 0.3075 |
| 10 | global_flux - global_flux_shuffled | -0.0234 | [-0.0938, 0.0469] | -0.0274 | [-0.1055, 0.0443] | 10/13 | 0.6776 |
| 15 | matched_outcome - global_flux | 0.0000 | [-0.0859, 0.0859] | -0.0077 | [-0.0920, 0.0747] | 15/15 | 1.0000 |
| 15 | matched_outcome - global_flux_shuffled | 0.0547 | [-0.0156, 0.1250] | 0.0651 | [-0.0038, 0.1379] | 14/7 | 0.1892 |
| 15 | global_flux - global_flux_shuffled | 0.0547 | [-0.0234, 0.1406] | 0.0728 | [-0.0019, 0.1513] | 18/11 | 0.2649 |
| 20 | matched_outcome - global_flux | -0.1016 | [-0.1797, -0.0234] | -0.1044 | [-0.1948, -0.0161] | 7/20 | 0.0192 |
| 20 | matched_outcome - global_flux_shuffled | -0.0391 | [-0.1172, 0.0391] | -0.0542 | [-0.1486, 0.0361] | 11/16 | 0.4421 |
| 20 | global_flux - global_flux_shuffled | 0.0625 | [-0.0078, 0.1328] | 0.0502 | [-0.0201, 0.1205] | 14/6 | 0.1153 |
| 25 | matched_outcome - global_flux | -0.0703 | [-0.1641, 0.0234] | -0.0882 | [-0.1880, 0.0078] | 13/22 | 0.1755 |
| 25 | matched_outcome - global_flux_shuffled | 0.0000 | [-0.0703, 0.0781] | -0.0397 | [-0.1260, 0.0436] | 12/12 | 1.0000 |
| 25 | global_flux - global_flux_shuffled | 0.0703 | [-0.0156, 0.1562] | 0.0484 | [-0.0465, 0.1453] | 21/12 | 0.1628 |
| 30 | matched_outcome - global_flux | -0.1719 | [-0.2500, -0.0938] | -0.1686 | [-0.2557, -0.0833] | 4/26 | 0.0001 |
| 30 | matched_outcome - global_flux_shuffled | -0.0234 | [-0.1016, 0.0469] | -0.0227 | [-0.1004, 0.0530] | 10/13 | 0.6776 |
| 30 | global_flux - global_flux_shuffled | 0.1484 | [0.0703, 0.2266] | 0.1458 | [0.0625, 0.2330] | 24/5 | 0.0005 |
| 35 | matched_outcome - global_flux | -0.1797 | [-0.2656, -0.0938] | -0.1831 | [-0.2733, -0.0950] | 6/29 | 0.0001 |
| 35 | matched_outcome - global_flux_shuffled | -0.0156 | [-0.0938, 0.0625] | -0.0417 | [-0.1221, 0.0368] | 11/13 | 0.8388 |
| 35 | global_flux - global_flux_shuffled | 0.1641 | [0.0703, 0.2578] | 0.1415 | [0.0484, 0.2384] | 31/10 | 0.0015 |
| 40 | matched_outcome - global_flux | -0.1406 | [-0.2266, -0.0625] | -0.1513 | [-0.2564, -0.0487] | 6/24 | 0.0014 |
| 40 | matched_outcome - global_flux_shuffled | -0.0234 | [-0.0938, 0.0469] | -0.0214 | [-0.1004, 0.0556] | 9/12 | 0.6636 |
| 40 | global_flux - global_flux_shuffled | 0.1172 | [0.0391, 0.1953] | 0.1299 | [0.0470, 0.2180] | 21/6 | 0.0059 |
| 45 | matched_outcome - global_flux | -0.0781 | [-0.1641, 0.0078] | -0.1052 | [-0.2073, -0.0042] | 10/20 | 0.0987 |
| 45 | matched_outcome - global_flux_shuffled | 0.0078 | [-0.0625, 0.0781] | -0.0010 | [-0.0844, 0.0802] | 11/10 | 1.0000 |
| 45 | global_flux - global_flux_shuffled | 0.0859 | [0.0156, 0.1562] | 0.1042 | [0.0312, 0.1833] | 16/5 | 0.0266 |
| 50 | matched_outcome - global_flux | -0.0859 | [-0.1719, 0.0000] | -0.0696 | [-0.1612, 0.0201] | 10/21 | 0.0708 |
| 50 | matched_outcome - global_flux_shuffled | 0.0547 | [-0.0234, 0.1406] | 0.0650 | [-0.0183, 0.1511] | 18/11 | 0.2649 |
| 50 | global_flux - global_flux_shuffled | 0.1406 | [0.0625, 0.2188] | 0.1346 | [0.0458, 0.2253] | 24/6 | 0.0014 |

McNemar's p-value above is computed over positions and is duplicate-sensitive; it is retained as a descriptive check, not an independent-task significance test.

## Current-checkpoint paired behavior decomposition

Action-set rates below first compute a rate within each trajectory and then average trajectories equally. This avoids the row-level composition artifact in which a stronger arm has more short successes and therefore fewer successful rows in the aggregate.

| comparison | outcome stratum | n | left/right mean length | left/right mean trajectory action-set rate |
|---|---|---:|---:|---:|
| matched_outcome - global_flux | both_success | 46 | 16.63/11.20 | 0.8994/0.9549 |
| matched_outcome - global_flux | both_failure | 51 | 50.00/50.00 | 0.8682/0.8894 |
| matched_outcome - global_flux | left_only_success | 10 | 30.30/50.00 | 0.8851/0.8640 |
| matched_outcome - global_flux | right_only_success | 21 | 50.00/19.05 | 0.8181/0.9264 |
| matched_outcome - global_flux_shuffled | both_success | 38 | 15.34/17.26 | 0.9120/0.9131 |
| matched_outcome - global_flux_shuffled | both_failure | 61 | 50.00/50.00 | 0.8541/0.8584 |
| matched_outcome - global_flux_shuffled | left_only_success | 18 | 26.94/50.00 | 0.8650/0.8822 |
| matched_outcome - global_flux_shuffled | right_only_success | 11 | 50.00/26.36 | 0.8509/0.9056 |
| global_flux - global_flux_shuffled | both_success | 43 | 10.95/18.09 | 0.9463/0.9158 |
| global_flux - global_flux_shuffled | both_failure | 55 | 50.00/50.00 | 0.8855/0.8695 |
| global_flux - global_flux_shuffled | left_only_success | 24 | 18.50/50.00 | 0.9453/0.8508 |
| global_flux - global_flux_shuffled | right_only_success | 6 | 50.00/28.00 | 0.8833/0.8801 |

## Distribution-level checkpoint summary

| arm | initial | current | best (step) | mean post-update |
|---|---:|---:|---:|---:|
| matched_outcome | 0.2109 | 0.4375 | 0.4375 (50) | 0.3164 |
| global_flux | 0.2109 | 0.5234 | 0.5234 (50) | 0.3945 |
| global_flux_shuffled | 0.2109 | 0.3828 | 0.3828 (50) | 0.3086 |

Current common checkpoint: **50**. The pre-registered endpoint remains step 50; any earlier difference is descriptive only. Initial/current/best columns compare samples from the same held-out distribution, not the same fixed task positions.
