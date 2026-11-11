# LexiFlux seed-1 step-40 development audit

Audit time: 2026-07-28 18:34 UTC.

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
| 40 | 56/128 = 43.75% |

The raw curve recovers most, but not all, of the step-20 peak. Checkpoint
selection remains frozen at step 50.

## Repeated-identity diagnostics

Only repeated `(task, initial observation)` occurrences are paired.
Uncertainty uses 200,000 identity-cluster bootstrap samples.

| contrast | pairs / clusters | left → right | gain / loss | delta | cluster CI95 | exact paired p |
|---|---:|---:|---:|---:|---:|---:|
| step0 → step40 | 62 / 54 | 19.35% → 45.16% | 16 / 0 | +25.81 pp | [+14.52,+38.10] | 3.05e-5 |
| step20 → step40 | 57 / 49 | 43.86% → 38.60% | 5 / 8 | -5.26 pp | [-18.03,+7.55] | .5811 |
| step35 → step40 | 59 / 50 | 37.29% → 44.07% | 8 / 4 | +6.78 pp | [-3.45,+17.24] | .3877 |

Initialization-to-step40 learning is strong and excludes zero. Neither
step20→40 nor step35→40 excludes zero, so the data do not establish either
full recovery from the peak or continuing regression.

## Task-mixture standardization

With pooled six-task-type weights fixed separately for each contrast:

- step0→40: `22.56% → 44.43%`, `+21.87 pp`,
  stratified bootstrap CI95 `[+11.73,+31.93] pp`;
- step20→40: `46.35% → 43.79%`, `-2.56 pp`,
  CI95 `[-14.03,+8.90] pp`;
- step35→40: `36.58% → 43.53%`, `+6.95 pp`,
  CI95 `[-4.44,+18.33] pp`.

The exact repeated-identity and broad task-standardized diagnostics now agree
on strong learning versus initialization and uncertainty versus step 20/35.

## Reward-channel audit through step 40

`harness/audit_online_reward_channels.py --max-step 40` passes:

- 5,120 trajectories, 209,123 unique behavior rows and 213,760 actor-loss
  rows;
- training success `.3199`, admissible-action rate `.8128`, oracle row
  coverage `.8314`;
- complete-trajectory coverage `.7535`, split `.9383/.6666` for
  success/failure;
- no missing-oracle row receives nonzero process credit;
- 100,122 full-state and 135,849 core-state cycles, with zero positive raw or
  actor-measure-effective process circulation.

Step 40 itself has planner-timeout trajectory rate `.25` and complete-label
coverage `.75`. Coverage is still outcome-asymmetric (`.9697/.6737` for
success/failure), but fail-closed masking continues to prevent invented
process credit.

Artifacts:

- `reports/LEXIFLUX_SEED1_STEPS1_40_REWARD_CHANNELS.md`
- `reports/lexiflux_seed1_steps1_40_reward_channels.json`
- `harness/audit_alfworld_validation_schedule.py`

## Interpretation

1. The clean seed-1 candidate has learned substantially relative to its own
   initialization; identity pairing and task standardization both exclude zero.
2. The learning curve is non-monotone and has not statistically surpassed its
   step-20 development peak.
3. No causal LexiFlux advantage follows until the same-node sequential
   `beta=0` arm completes.
4. Fixed step-50 checkpoint selection and the sealed protocol remain unchanged.
