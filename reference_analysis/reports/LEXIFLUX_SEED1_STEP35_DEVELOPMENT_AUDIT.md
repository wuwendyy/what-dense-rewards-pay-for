# LexiFlux seed-1 step-35 development audit

Audit time: 2026-07-28 17:45 UTC.

This is the repeatedly inspected deterministic `valid_seen` development
schedule. It diagnoses learning and regression; it is not the matched
`beta=0` causal result or the one-shot `valid_unseen` sealed endpoint.

## Validation curve

| update | success |
|---:|---:|
| 0 | 25/128 = 19.53% |
| 5 | 33/128 = 25.78% |
| 10 | 45/128 = 35.16% |
| 15 | 57/128 = 44.53% |
| 20 | 61/128 = 47.66% |
| 25 | 43/128 = 33.59% |
| 30 | 47/128 = 36.72% |
| 35 | 46/128 = 35.94% |

The raw curve remains non-monotone. Step 35 neither recovers the raw step-20
peak nor continues the small raw step-25-to-30 recovery.

## Repeated-identity diagnostics

Cross-checkpoint rates are not globally paired because the validation workers
advance through the game schedule. The table pairs only repeated
`(task, initial observation)` identity occurrences and uses 200,000
identity-cluster bootstrap samples.

| contrast | pairs / clusters | left → right | gain / loss | delta | cluster CI95 | exact paired p |
|---|---:|---:|---:|---:|---:|---:|
| step0 → step35 | 70 / 60 | 18.57% → 40.00% | 16 / 1 | +21.43 pp | [+10.29,+32.88] | .000275 |
| step20 → step35 | 65 / 55 | 33.85% → 38.46% | 7 / 4 | +4.62 pp | [-4.84,+14.75] | .5488 |
| step30 → step35 | 60 / 49 | 28.33% → 35.00% | 8 / 4 | +6.67 pp | [-4.92,+17.46] | .3877 |

The initialization-to-step35 learning signal remains positive and excludes
zero. On repeated identities there is no evidence that step35 is worse than
step20 or step30, although both comparisons are imprecise.

## Task-mixture standardization

With pooled six-task-type weights fixed separately for each contrast:

- step0 → step35: `20.27% → 36.48%`, `+16.21 pp`,
  stratified bootstrap CI95 `[+5.93,+26.46] pp`;
- step20 → step35: `44.81% → 36.85%`, `-7.96 pp`,
  CI95 `[-19.35,+3.46] pp`.

The broad task-type standardization and exact repeated-identity subset point
in opposite directions for step20→35. This is compatible with within-task
game-difficulty drift: six task labels do not make different game instances
exchangeable. Neither diagnostic excludes zero, so there is no established
post-step20 regression or recovery.

## Reward-channel audit through step 35

`harness/audit_online_reward_channels.py --max-step 35` passes:

- 4,480 trajectories, 183,675 unique behavior rows and 187,648 actor-loss
  rows;
- training success `.3156`, admissible-action rate `.8124`, oracle row
  coverage `.8241`;
- complete-trajectory coverage `.7478`, split `.9321/.6628` for
  success/failure;
- no missing-oracle row receives nonzero process credit;
- 87,420 full-state and 118,872 core-state cycles, with zero positive raw or
  actor-measure-effective process circulation.

At step 35 alone, complete-trajectory coverage falls to `.6172` and planner
timeout-trajectory rate rises to `.3828`. Fail-closed masking keeps this from
inventing credit, but the time-varying amount of usable process supervision is
a mechanism warning to report, not hide.

Artifacts:

- `reports/LEXIFLUX_SEED1_STEPS1_35_REWARD_CHANNELS.md`
- `reports/lexiflux_seed1_steps1_35_reward_channels.json`
- `harness/audit_alfworld_validation_schedule.py`

## Interpretation

1. The clean seed-1 candidate has learned substantially relative to its own
   initialization; this survives repeated-identity pairing and task-mixture
   standardization.
2. The candidate's development curve is noisy and not monotonically improving.
3. No causal LexiFlux advantage follows until the sequential same-node
   `beta=0` arm completes.
4. Checkpoint selection remains frozen at step 50; step 20 will not be
   cherry-picked.
