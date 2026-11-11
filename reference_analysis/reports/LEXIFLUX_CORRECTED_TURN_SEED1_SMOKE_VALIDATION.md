# Matched held-out validation audit

Pairing is accepted only when all arms have the same number of validation trajectories and the SHA-256 of the initial turn input matches at every collector-order position. UUIDs are not used for cross-run matching.

This is a single-training-seed pilot with stochastic validation. The environment workers are seeded once and advance to a new reset at every validation call. Arms are exactly paired within a checkpoint, but checkpoint steps are not longitudinally paired on fixed tasks. The position bootstrap treats repeated task instances as separate rollouts; the unique-task bootstrap first averages duplicates and then weights each unique initial task equally. Neither interval quantifies training-seed variance, and repeated checkpoint looks are not multiplicity-corrected.

## Success curves

| step | unique tasks / positions | global_flux_seed1 success | corrected_turn_seed1 success | global_flux_seed1 mean length | corrected_turn_seed1 mean length |
|---:|---:|---:|---:|---:|---:|
| 2 | 7/8 | 0/8=0.0000 | 0/8=0.0000 | 8.00 | 8.00 |

## Protocol and environment-action validity

The framework field historically named `audit_action_valid` does **not** check membership in the advertised admissible-action set. `alfworld_projection` sets it from tag presence and absence of Chinese characters, so it is reported here as protocol-valid output. Environment-action validity is recomputed independently by comparing the exact projected action with the action set rendered in that turn's prompt. Both are behavior-integrity diagnostics, not additional success endpoints.

| step | global_flux_seed1 protocol valid | corrected_turn_seed1 protocol valid |
|---:|---:|---:|
| 2 | 1.0000 | 1.0000 |

| step | global_flux_seed1 action in admissible set | corrected_turn_seed1 action in admissible set |
|---:|---:|---:|
| 2 | 0.7500 | 0.7500 |

## Paired differences

| step | comparison | position difference | position-bootstrap 95% CI | unique-task difference | unique-task bootstrap 95% CI | left-only/right-only | McNemar exact p |
|---:|---|---:|---:|---:|---:|---:|---:|
| 2 | global_flux_seed1 - corrected_turn_seed1 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | 0/0 | 1.0000 |

McNemar's p-value above is computed over positions and is duplicate-sensitive; it is retained as a descriptive check, not an independent-task significance test.

## Current-checkpoint paired behavior decomposition

Action-set rates below first compute a rate within each trajectory and then average trajectories equally. This avoids the row-level composition artifact in which a stronger arm has more short successes and therefore fewer successful rows in the aggregate.

| comparison | outcome stratum | n | left/right mean length | left/right mean trajectory action-set rate |
|---|---|---:|---:|---:|
| global_flux_seed1 - corrected_turn_seed1 | both_success | 0 | NA/NA | NA/NA |
| global_flux_seed1 - corrected_turn_seed1 | both_failure | 8 | 8.00/8.00 | 0.7500/0.7500 |
| global_flux_seed1 - corrected_turn_seed1 | left_only_success | 0 | NA/NA | NA/NA |
| global_flux_seed1 - corrected_turn_seed1 | right_only_success | 0 | NA/NA | NA/NA |

## Distribution-level checkpoint summary

| arm | initial | current | best (step) | mean post-update |
|---|---:|---:|---:|---:|
| global_flux_seed1 | 0.0000 | 0.0000 | 0.0000 (2) | 0.0000 |
| corrected_turn_seed1 | 0.0000 | 0.0000 | 0.0000 (2) | 0.0000 |

Current common checkpoint: **2**. The pre-registered endpoint remains step 50; any earlier difference is descriptive only. Initial/current/best columns compare samples from the same held-out distribution, not the same fixed task positions.
