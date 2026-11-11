# Matched held-out validation audit

Pairing is accepted only when all arms have the same number of validation trajectories and the SHA-256 of the initial turn input matches at every collector-order position. UUIDs are not used for cross-run matching.

This is a single-training-seed pilot with stochastic validation. The environment workers are seeded once and advance to a new reset at every validation call. Arms are exactly paired within a checkpoint, but checkpoint steps are not longitudinally paired on fixed tasks. The position bootstrap treats repeated task instances as separate rollouts; the unique-task bootstrap first averages duplicates and then weights each unique initial task equally. Neither interval quantifies training-seed variance, and repeated checkpoint looks are not multiplicity-corrected.

## Success curves

| step | unique tasks / positions | lexiflux_seed1_samplerfix success | matched_beta0_seed1_samplerfix success | lexiflux_seed1_samplerfix mean length | matched_beta0_seed1_samplerfix mean length |
|---:|---:|---:|---:|---:|---:|
| 0 | 90/128 | 25/128=0.1953 | 25/128=0.1953 | 44.37 | 44.37 |
| 5 | 85/128 | 33/128=0.2578 | 29/128=0.2266 | 42.36 | 43.95 |
| 10 | 80/128 | 45/128=0.3516 | 37/128=0.2891 | 39.41 | 41.17 |
| 15 | 86/128 | 57/128=0.4453 | 40/128=0.3125 | 36.21 | 40.45 |
| 20 | 83/128 | 61/128=0.4766 | 41/128=0.3203 | 35.21 | 41.73 |
| 25 | 86/128 | 43/128=0.3359 | 39/128=0.3047 | 38.59 | 42.13 |
| 30 | 87/128 | 47/128=0.3672 | 34/128=0.2656 | 38.41 | 42.41 |
| 35 | 86/128 | 46/128=0.3594 | 37/128=0.2891 | 38.17 | 40.59 |
| 40 | 79/128 | 56/128=0.4375 | 55/128=0.4297 | 36.16 | 37.13 |
| 45 | 79/128 | 45/128=0.3516 | 44/128=0.3438 | 37.66 | 39.52 |
| 50 | 92/128 | 67/128=0.5234 | 49/128=0.3828 | 31.84 | 39.18 |

## Protocol and environment-action validity

The framework field historically named `audit_action_valid` does **not** check membership in the advertised admissible-action set. `alfworld_projection` sets it from tag presence and absence of Chinese characters, so it is reported here as protocol-valid output. Environment-action validity is recomputed independently by comparing the exact projected action with the action set rendered in that turn's prompt. Both are behavior-integrity diagnostics, not additional success endpoints.

| step | lexiflux_seed1_samplerfix protocol valid | matched_beta0_seed1_samplerfix protocol valid |
|---:|---:|---:|
| 0 | 0.9986 | 0.9986 |
| 5 | 0.9982 | 0.9995 |
| 10 | 0.9978 | 0.9987 |
| 15 | 0.9989 | 0.9969 |
| 20 | 0.9989 | 0.9957 |
| 25 | 0.9986 | 0.9976 |
| 30 | 0.9967 | 0.9954 |
| 35 | 0.9969 | 0.9950 |
| 40 | 0.9972 | 0.9960 |
| 45 | 0.9992 | 0.9937 |
| 50 | 0.9998 | 0.9952 |

| step | lexiflux_seed1_samplerfix action in admissible set | matched_beta0_seed1_samplerfix action in admissible set |
|---:|---:|---:|
| 0 | 0.8223 | 0.8223 |
| 5 | 0.8078 | 0.8164 |
| 10 | 0.8275 | 0.8173 |
| 15 | 0.8382 | 0.8041 |
| 20 | 0.8247 | 0.8158 |
| 25 | 0.8796 | 0.8687 |
| 30 | 0.8696 | 0.8686 |
| 35 | 0.8404 | 0.8849 |
| 40 | 0.8606 | 0.8792 |
| 45 | 0.8558 | 0.8549 |
| 50 | 0.8685 | 0.8447 |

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
| 0 | lexiflux_seed1_samplerfix - matched_beta0_seed1_samplerfix | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | 0/0 | 1.0000 |
| 5 | lexiflux_seed1_samplerfix - matched_beta0_seed1_samplerfix | 0.0312 | [-0.0391, 0.1016] | 0.0353 | [-0.0451, 0.1196] | 13/9 | 0.5235 |
| 10 | lexiflux_seed1_samplerfix - matched_beta0_seed1_samplerfix | 0.0625 | [-0.0156, 0.1406] | 0.0785 | [0.0000, 0.1623] | 17/9 | 0.1686 |
| 15 | lexiflux_seed1_samplerfix - matched_beta0_seed1_samplerfix | 0.1328 | [0.0469, 0.2266] | 0.1221 | [0.0233, 0.2209] | 27/10 | 0.0076 |
| 20 | lexiflux_seed1_samplerfix - matched_beta0_seed1_samplerfix | 0.1562 | [0.0781, 0.2422] | 0.1596 | [0.0723, 0.2500] | 26/6 | 0.0005 |
| 25 | lexiflux_seed1_samplerfix - matched_beta0_seed1_samplerfix | 0.0312 | [-0.0469, 0.1094] | 0.0262 | [-0.0572, 0.1095] | 14/10 | 0.5413 |
| 30 | lexiflux_seed1_samplerfix - matched_beta0_seed1_samplerfix | 0.1016 | [0.0156, 0.1875] | 0.0939 | [0.0000, 0.1916] | 23/10 | 0.0351 |
| 35 | lexiflux_seed1_samplerfix - matched_beta0_seed1_samplerfix | 0.0703 | [-0.0156, 0.1562] | 0.0717 | [-0.0145, 0.1589] | 21/12 | 0.1628 |
| 40 | lexiflux_seed1_samplerfix - matched_beta0_seed1_samplerfix | 0.0078 | [-0.0703, 0.0859] | 0.0013 | [-0.0987, 0.0962] | 14/13 | 1.0000 |
| 45 | lexiflux_seed1_samplerfix - matched_beta0_seed1_samplerfix | 0.0078 | [-0.0781, 0.0859] | 0.0105 | [-0.0886, 0.1118] | 15/14 | 1.0000 |
| 50 | lexiflux_seed1_samplerfix - matched_beta0_seed1_samplerfix | 0.1406 | [0.0547, 0.2266] | 0.1440 | [0.0616, 0.2301] | 26/8 | 0.0029 |

McNemar's p-value above is computed over positions and is duplicate-sensitive; it is retained as a descriptive check, not an independent-task significance test.

## Current-checkpoint paired behavior decomposition

Action-set rates below first compute a rate within each trajectory and then average trajectories equally. This avoids the row-level composition artifact in which a stronger arm has more short successes and therefore fewer successful rows in the aggregate.

| comparison | outcome stratum | n | left/right mean length | left/right mean trajectory action-set rate |
|---|---|---:|---:|---:|
| lexiflux_seed1_samplerfix - matched_beta0_seed1_samplerfix | both_success | 41 | 14.07/19.27 | 0.9423/0.8921 |
| lexiflux_seed1_samplerfix - matched_beta0_seed1_samplerfix | both_failure | 53 | 50.00/50.00 | 0.8600/0.8487 |
| lexiflux_seed1_samplerfix - matched_beta0_seed1_samplerfix | left_only_success | 26 | 17.27/50.00 | 0.9012/0.8238 |
| lexiflux_seed1_samplerfix - matched_beta0_seed1_samplerfix | right_only_success | 8 | 50.00/34.38 | 0.8675/0.8783 |

## Distribution-level checkpoint summary

| arm | initial | current | best (step) | mean post-update |
|---|---:|---:|---:|---:|
| lexiflux_seed1_samplerfix | 0.1953 | 0.5234 | 0.5234 (50) | 0.3906 |
| matched_beta0_seed1_samplerfix | 0.1953 | 0.3828 | 0.4297 (40) | 0.3164 |

Current common checkpoint: **50**. The pre-registered endpoint remains step 50; any earlier difference is descriptive only. Initial/current/best columns compare samples from the same held-out distribution, not the same fixed task positions.
