# LexiFlux seed-1 step-45 development audit

Status: **learning from initialization remains supported; no monotonic-growth,
baseline-superiority, or sealed-evaluation claim.**

## Frozen-schedule outcome

The checkpoint-specific deterministic development files each contain 128
trajectories:

| checkpoint | successes | rate |
|---|---:|---:|
| step 0 | 25/128 | 19.53% |
| step 40 | 56/128 | 43.75% |
| step 45 | 45/128 | 35.16% |

The raw step-40 to step-45 change is `-8.59 pp`, but these checkpoints advance
to different game instances and task mixtures. It is not a paired estimate.

## Repeated-gamefile inference

For step 0 versus step 45, multiset matching yields 65 repeated gamefile
occurrences in 53 identity clusters:

- matched success: `12/65=18.46% -> 24/65=36.92%`;
- 14 failure-to-success and 2 success-to-failure pairs;
- paired delta `+18.46 pp`;
- identity-cluster bootstrap CI95 `[+7.35,+30.00] pp`;
- exact paired binary p-value `.0041809`.

For step 40 versus step 45, 50 repeated occurrences in 41 clusters give:

- matched success `17/50=34.00% -> 16/50=32.00%`;
- 4 failure-to-success and 5 success-to-failure pairs;
- paired delta `-2.00 pp`;
- identity-cluster bootstrap CI95 `[-12.50,+8.33] pp`;
- exact paired binary p-value `1.0`.

Thus step 45 still excludes zero improvement from initialization, while the
apparent decline from step 40 is unresolved.

## Task-mixture standardization

Standardizing over the six pooled ALFWorld task types gives:

- step 0 to step 45: `22.49% -> 35.16%`, delta `+12.67 pp`,
  stratified bootstrap CI95 `[+2.79,+22.44] pp`;
- step 40 to step 45: `44.22% -> 35.23%`, delta `-8.99 pp`,
  stratified bootstrap CI95 `[-19.97,+1.97] pp`.

The second interval again warns about regression but does not exclude zero.
Checkpoint selection remains the preregistered step 50; step 20 or step 40
must not be selected post hoc.

## Reward-channel integrity through step 45

The cumulative online audit covers 45 updates:

- 5,760 trajectories, 233,490 unique behavior rows, and 238,848 actor-loss
  rows;
- online success `.3311`, admissible-action rate `.8142`;
- oracle row coverage `.8357`, complete-trajectory rate `.7562`;
- complete success/failure trajectory rates `.9303/.6701`;
- zero missing-oracle rows with nonzero process credit;
- 112,107 full-state and 151,703 core-state cycles;
- zero positive raw/effective process circulation in every cycle class.

This is mechanism and reward-integrity evidence. It does not show that the
process term is causally better than outcome-only GRPO.

Artifacts:

- `runs/agentic_alfworld_exactregret_progress_flux_global_complete_b025_q3i_full_n1018186_seed1_samplerfix_sequential_matched_pilot50_0728/validation/45_0000.jsonl`
- `reports/LEXIFLUX_SEED1_STEPS1_45_REWARD_CHANNELS.md`
- `reports/lexiflux_seed1_steps1_45_reward_channels.json`
