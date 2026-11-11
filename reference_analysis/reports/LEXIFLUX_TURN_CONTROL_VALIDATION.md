# Matched held-out validation audit

Pairing is accepted only when all arms have the same number of validation trajectories and the SHA-256 of the initial turn input matches at every collector-order position. UUIDs are not used for cross-run matching.

This is a single-training-seed pilot with stochastic validation. The environment workers are seeded once and advance to a new reset at every validation call. Arms are exactly paired within a checkpoint, but checkpoint steps are not longitudinally paired on fixed tasks. The position bootstrap treats repeated task instances as separate rollouts; the unique-task bootstrap first averages duplicates and then weights each unique initial task equally. Neither interval quantifies training-seed variance, and repeated checkpoint looks are not multiplicity-corrected.

## Success curves

| step | unique tasks / positions | global_flux success | global_flux_shuffled success | chronological_turn success | global_flux mean length | global_flux_shuffled mean length | chronological_turn mean length |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 91/128 | 27/128=0.2109 | 27/128=0.2109 | 27/128=0.2109 | 44.94 | 44.94 | 44.94 |
| 5 | 84/128 | 35/128=0.2734 | 30/128=0.2344 | 35/128=0.2734 | 41.97 | 42.23 | 42.68 |
| 10 | 79/128 | 32/128=0.2500 | 35/128=0.2734 | 37/128=0.2891 | 42.34 | 40.77 | 41.70 |
| 15 | 87/128 | 46/128=0.3594 | 39/128=0.3047 | 56/128=0.4375 | 39.64 | 41.80 | 36.59 |
| 20 | 83/128 | 53/128=0.4141 | 45/128=0.3516 | 55/128=0.4297 | 36.95 | 40.09 | 37.62 |
| 25 | 86/128 | 45/128=0.3516 | 36/128=0.2812 | 50/128=0.3906 | 39.30 | 41.55 | 38.94 |
| 30 | 88/128 | 58/128=0.4531 | 39/128=0.3047 | 51/128=0.3984 | 35.13 | 41.69 | 38.75 |
| 35 | 86/128 | 57/128=0.4453 | 36/128=0.2812 | 54/128=0.4219 | 35.77 | 40.40 | 38.44 |
| 40 | 78/128 | 60/128=0.4688 | 45/128=0.3516 | 67/128=0.5234 | 34.14 | 38.90 | 35.55 |
| 45 | 80/128 | 52/128=0.4062 | 41/128=0.3203 | 53/128=0.4141 | 35.41 | 39.89 | 36.16 |
| 50 | 91/128 | 67/128=0.5234 | 49/128=0.3828 | 57/128=0.4453 | 30.98 | 38.25 | 36.35 |

## Protocol and environment-action validity

The framework field historically named `audit_action_valid` does **not** check membership in the advertised admissible-action set. `alfworld_projection` sets it from tag presence and absence of Chinese characters, so it is reported here as protocol-valid output. Environment-action validity is recomputed independently by comparing the exact projected action with the action set rendered in that turn's prompt. Both are behavior-integrity diagnostics, not additional success endpoints.

| step | global_flux protocol valid | global_flux_shuffled protocol valid | chronological_turn protocol valid |
|---:|---:|---:|---:|
| 0 | 0.9983 | 0.9983 | 0.9983 |
| 5 | 0.9998 | 0.9994 | 0.9989 |
| 10 | 0.9996 | 0.9989 | 0.9989 |
| 15 | 0.9994 | 0.9994 | 0.9983 |
| 20 | 0.9989 | 0.9990 | 0.9994 |
| 25 | 0.9994 | 0.9983 | 0.9966 |
| 30 | 0.9991 | 0.9953 | 0.9899 |
| 35 | 0.9987 | 0.9973 | 0.9978 |
| 40 | 0.9991 | 0.9978 | 0.9985 |
| 45 | 0.9980 | 0.9990 | 0.9985 |
| 50 | 0.9982 | 0.9849 | 0.9981 |

| step | global_flux action in admissible set | global_flux_shuffled action in admissible set | chronological_turn action in admissible set |
|---:|---:|---:|---:|
| 0 | 0.8190 | 0.8190 | 0.8190 |
| 5 | 0.8254 | 0.8285 | 0.8299 |
| 10 | 0.8025 | 0.8296 | 0.8267 |
| 15 | 0.8299 | 0.8254 | 0.8512 |
| 20 | 0.8325 | 0.8266 | 0.8250 |
| 25 | 0.8290 | 0.8477 | 0.8359 |
| 30 | 0.8168 | 0.8495 | 0.8167 |
| 35 | 0.8211 | 0.8352 | 0.8378 |
| 40 | 0.8746 | 0.8670 | 0.8618 |
| 45 | 0.8912 | 0.8394 | 0.8475 |
| 50 | 0.8931 | 0.8664 | 0.8442 |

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
| 0 | global_flux - chronological_turn | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | 0/0 | 1.0000 |
| 0 | global_flux_shuffled - chronological_turn | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | 0/0 | 1.0000 |
| 5 | global_flux - global_flux_shuffled | 0.0391 | [-0.0234, 0.1016] | 0.0516 | [-0.0179, 0.1230] | 11/6 | 0.3323 |
| 5 | global_flux - chronological_turn | 0.0000 | [-0.0625, 0.0625] | 0.0040 | [-0.0714, 0.0794] | 9/9 | 1.0000 |
| 5 | global_flux_shuffled - chronological_turn | -0.0391 | [-0.1094, 0.0234] | -0.0476 | [-0.1310, 0.0317] | 7/12 | 0.3593 |
| 10 | global_flux - global_flux_shuffled | -0.0234 | [-0.0938, 0.0469] | -0.0274 | [-0.1034, 0.0464] | 10/13 | 0.6776 |
| 10 | global_flux - chronological_turn | -0.0391 | [-0.1094, 0.0312] | -0.0511 | [-0.1414, 0.0376] | 9/14 | 0.4049 |
| 10 | global_flux_shuffled - chronological_turn | -0.0156 | [-0.0859, 0.0547] | -0.0236 | [-0.0996, 0.0494] | 10/12 | 0.8318 |
| 15 | global_flux - global_flux_shuffled | 0.0547 | [-0.0234, 0.1328] | 0.0728 | [-0.0019, 0.1513] | 18/11 | 0.2649 |
| 15 | global_flux - chronological_turn | -0.0781 | [-0.1562, 0.0000] | -0.0527 | [-0.1293, 0.0211] | 9/19 | 0.0872 |
| 15 | global_flux_shuffled - chronological_turn | -0.1328 | [-0.2188, -0.0469] | -0.1255 | [-0.2184, -0.0345] | 8/25 | 0.0046 |
| 20 | global_flux - global_flux_shuffled | 0.0625 | [-0.0078, 0.1328] | 0.0502 | [-0.0201, 0.1205] | 14/6 | 0.1153 |
| 20 | global_flux - chronological_turn | -0.0156 | [-0.0938, 0.0625] | -0.0301 | [-0.1245, 0.0622] | 13/15 | 0.8506 |
| 20 | global_flux_shuffled - chronological_turn | -0.0781 | [-0.1641, 0.0000] | -0.0803 | [-0.1707, 0.0100] | 10/20 | 0.0987 |
| 25 | global_flux - global_flux_shuffled | 0.0703 | [-0.0156, 0.1562] | 0.0484 | [-0.0484, 0.1434] | 21/12 | 0.1628 |
| 25 | global_flux - chronological_turn | -0.0391 | [-0.1172, 0.0391] | -0.0145 | [-0.1037, 0.0756] | 10/15 | 0.4244 |
| 25 | global_flux_shuffled - chronological_turn | -0.1094 | [-0.1953, -0.0312] | -0.0630 | [-0.1492, 0.0233] | 8/22 | 0.0161 |
| 30 | global_flux - global_flux_shuffled | 0.1484 | [0.0703, 0.2266] | 0.1458 | [0.0644, 0.2311] | 24/5 | 0.0005 |
| 30 | global_flux - chronological_turn | 0.0547 | [-0.0314, 0.1484] | 0.0511 | [-0.0379, 0.1420] | 21/14 | 0.3105 |
| 30 | global_flux_shuffled - chronological_turn | -0.0938 | [-0.1797, -0.0078] | -0.0947 | [-0.1780, -0.0133] | 10/22 | 0.0501 |
| 35 | global_flux - global_flux_shuffled | 0.1641 | [0.0703, 0.2578] | 0.1415 | [0.0484, 0.2364] | 31/10 | 0.0015 |
| 35 | global_flux - chronological_turn | 0.0234 | [-0.0625, 0.1094] | 0.0097 | [-0.0814, 0.1008] | 18/15 | 0.7283 |
| 35 | global_flux_shuffled - chronological_turn | -0.1406 | [-0.2188, -0.0625] | -0.1318 | [-0.2190, -0.0465] | 6/24 | 0.0014 |
| 40 | global_flux - global_flux_shuffled | 0.1172 | [0.0391, 0.1953] | 0.1299 | [0.0462, 0.2179] | 21/6 | 0.0059 |
| 40 | global_flux - chronological_turn | -0.0547 | [-0.1328, 0.0234] | -0.0506 | [-0.1308, 0.0299] | 10/17 | 0.2478 |
| 40 | global_flux_shuffled - chronological_turn | -0.1719 | [-0.2578, -0.0859] | -0.1806 | [-0.2735, -0.0908] | 7/29 | 0.0003 |
| 45 | global_flux - global_flux_shuffled | 0.0859 | [0.0156, 0.1562] | 0.1042 | [0.0312, 0.1833] | 16/5 | 0.0266 |
| 45 | global_flux - chronological_turn | -0.0078 | [-0.0781, 0.0625] | -0.0094 | [-0.0979, 0.0792] | 11/12 | 1.0000 |
| 45 | global_flux_shuffled - chronological_turn | -0.0938 | [-0.1719, -0.0156] | -0.1135 | [-0.1990, -0.0292] | 7/19 | 0.0290 |
| 50 | global_flux - global_flux_shuffled | 0.1406 | [0.0625, 0.2188] | 0.1346 | [0.0458, 0.2244] | 24/6 | 0.0014 |
| 50 | global_flux - chronological_turn | 0.0781 | [-0.0078, 0.1641] | 0.0751 | [-0.0275, 0.1758] | 21/11 | 0.1102 |
| 50 | global_flux_shuffled - chronological_turn | -0.0625 | [-0.1406, 0.0156] | -0.0595 | [-0.1319, 0.0101] | 9/17 | 0.1686 |

McNemar's p-value above is computed over positions and is duplicate-sensitive; it is retained as a descriptive check, not an independent-task significance test.

## Current-checkpoint paired behavior decomposition

Action-set rates below first compute a rate within each trajectory and then average trajectories equally. This avoids the row-level composition artifact in which a stronger arm has more short successes and therefore fewer successful rows in the aggregate.

| comparison | outcome stratum | n | left/right mean length | left/right mean trajectory action-set rate |
|---|---|---:|---:|---:|
| global_flux - global_flux_shuffled | both_success | 43 | 10.95/18.09 | 0.9463/0.9158 |
| global_flux - global_flux_shuffled | both_failure | 55 | 50.00/50.00 | 0.8855/0.8695 |
| global_flux - global_flux_shuffled | left_only_success | 24 | 18.50/50.00 | 0.9453/0.8508 |
| global_flux - global_flux_shuffled | right_only_success | 6 | 50.00/28.00 | 0.8833/0.8801 |
| global_flux - chronological_turn | both_success | 46 | 11.61/17.37 | 0.9564/0.8772 |
| global_flux - chronological_turn | both_failure | 50 | 50.00/50.00 | 0.8864/0.8648 |
| global_flux - chronological_turn | left_only_success | 21 | 18.14/50.00 | 0.9232/0.7895 |
| global_flux - chronological_turn | right_only_success | 11 | 50.00/27.64 | 0.8800/0.8550 |
| global_flux_shuffled - chronological_turn | both_success | 40 | 17.52/16.15 | 0.9177/0.8809 |
| global_flux_shuffled - chronological_turn | both_failure | 62 | 50.00/50.00 | 0.8623/0.8477 |
| global_flux_shuffled - chronological_turn | left_only_success | 9 | 27.22/50.00 | 0.8838/0.8067 |
| global_flux_shuffled - chronological_turn | right_only_success | 17 | 50.00/26.88 | 0.8694/0.8542 |

## Distribution-level checkpoint summary

| arm | initial | current | best (step) | mean post-update |
|---|---:|---:|---:|---:|
| global_flux | 0.2109 | 0.5234 | 0.5234 (50) | 0.3945 |
| global_flux_shuffled | 0.2109 | 0.3828 | 0.3828 (50) | 0.3086 |
| chronological_turn | 0.2109 | 0.4453 | 0.5234 (40) | 0.4023 |

Current common checkpoint: **50**. The pre-registered endpoint remains step 50; any earlier difference is descriptive only. Initial/current/best columns compare samples from the same held-out distribution, not the same fixed task positions.
