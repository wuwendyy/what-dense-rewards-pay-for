# LexiFlux seed-1 fixed step-50 development audit

Status: **strong learning-from-initialization evidence; no claim of
superiority to outcome-only GRPO until the matched beta=0 arm completes.**

The endpoint is the predeclared update 50, not the best observed development
checkpoint. The run exited `rc=0`, wrote all eight actor shards, and its exact
evidence audit passed before the same-node beta=0 arm was launched.

## Fixed-endpoint outcome

The checkpoint-specific development files each contain 128 trajectories:

| checkpoint | successes | rate |
|---|---:|---:|
| step 0 | 25/128 | 19.53% |
| step 45 | 45/128 | 35.16% |
| step 50 | 67/128 | 52.34% |

The raw step-0 to step-50 difference is `+32.81 pp`. Because the deterministic
development schedule advances to different game instances and task mixtures,
the raw difference alone is not treated as paired evidence.

## Repeated-gamefile inference

For step 0 versus step 50, multiset matching yields 67 repeated gamefile
occurrences in 60 identity clusters:

- matched success: `15/67=22.39% -> 38/67=56.72%`;
- 23 failure-to-success and 0 success-to-failure pairs;
- paired delta `+34.33 pp`;
- identity-cluster bootstrap CI95 `[+23.19,+46.27] pp`;
- exact two-sided McNemar p-value `2.384e-7`.

For step 45 versus step 50, 55 repeated occurrences in 50 clusters give:

- matched success `16/55=29.09% -> 26/55=47.27%`;
- 10 failure-to-success and 0 success-to-failure pairs;
- paired delta `+18.18 pp`;
- identity-cluster bootstrap CI95 `[+8.77,+28.85] pp`;
- exact two-sided McNemar p-value `.001953`.

Thus the fixed endpoint is not a post-hoc recovery story based only on raw
task difficulty: both repeated-identity comparisons exclude zero.

## Task-mixture standardization

Standardizing over the six pooled ALFWorld task types gives:

- step 0 to step 50: `19.78% -> 53.71%`, delta `+33.93 pp`,
  stratified bootstrap CI95 `[+22.84,+44.79] pp`;
- step 45 to step 50: `35.00% -> 51.87%`, delta `+16.87 pp`,
  stratified bootstrap CI95 `[+4.86,+28.65] pp`.

Using the step-50 task mixture as the target gives nearly the same conclusions:
`+32.32 pp` and `+17.51 pp`, respectively, with both intervals above zero.

## Reward-channel integrity through step 50

The cumulative online audit passed and covers:

- 50 updates, 6,400 trajectories, 258,117 unique behavior rows, and 263,936
  actor-loss rows;
- online success `.3359`, admissible-action rate `.8149`;
- oracle row coverage `.8294`, complete-trajectory rate `.7497`;
- complete success/failure trajectory rates `.9191/.6640`;
- zero missing-oracle rows with nonzero process credit;
- 124,256 full-state and 167,747 core-state cycles;
- zero positive raw/effective process circulation in every cycle class.

This excludes the measured loop-farming and missing-label reward-hacking
mechanisms. It does not prove that all-fail process pressure is useful: 35.38%
of prompt groups were all-fail, so the matched beta=0 and sealed unseen
comparisons remain mandatory.

Artifacts:

- `reports/lexiflux_seed1_step0_50_development_pair.json`
- `reports/lexiflux_seed1_step45_50_development_pair.json`
- `reports/LEXIFLUX_SEED1_STEPS1_50_REWARD_CHANNELS.md`
- `reports/lexiflux_seed1_steps1_50_reward_channels.json`
