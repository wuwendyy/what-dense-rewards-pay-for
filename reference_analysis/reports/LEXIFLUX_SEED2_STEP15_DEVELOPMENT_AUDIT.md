# LexiFlux seed-2 step-15 development audit

Audit time: 2026-07-28 18:38 UTC.

## Scope and evaluation discipline

This is a checkpoint-specific deterministic `valid_seen` development schedule.
It is not the sealed endpoint and is not used for checkpoint selection.  The
preregistered endpoint remains update 50.  Cross-checkpoint raw rates are not
automatically paired because the environment workers advance to different
gamefiles.  The audit therefore reports repeated gamefile occurrences and a
six-task-type standardization in addition to the raw rate.

## Outcome evidence

The raw curve is:

| update | successes / 128 | success rate |
|---:|---:|---:|
| 0 | 22 / 128 | 17.19% |
| 5 | 33 / 128 | 25.78% |
| 10 | 30 / 128 | 23.44% |
| 15 | 37 / 128 | 28.91% |

For update 0 to 15 there are 62 repeated gamefile occurrences in 57 identity
clusters.  Their success rate changes from `20.97%` to `35.48%`: 12
fail-to-pass and 3 pass-to-fail transitions, a paired delta of `+14.52 pp`.
The identity-cluster bootstrap 95% interval is `[+2.99,+26.98] pp`; the exact
paired binary p-value is `.0352`.

Standardizing the two checkpoints to their pooled six-task-type mixture changes
the rate from `19.84%` to `34.13%`, a delta of `+14.29 pp`; the stratified
bootstrap 95% interval is `[+4.18,+24.32] pp`.

This is positive replication of seed-1's learning-from-initialization result:
both identity matching and task-type standardization exclude zero.  It is not
yet evidence that LexiFlux beats matched outcome-only GRPO because the seed-2
`beta=0` arm has not started.

The shorter contrasts are less stable.  Update 5 to 15 is exactly `0 pp` on 60
repeated occurrences, with cluster interval `[-10.34,+10.34] pp`; its
task-standardized delta is `+7.74 pp`, interval `[-3.08,+18.52] pp`.  Update 10
to 15 is `+9.43 pp` on 53 repeated occurrences, cluster interval
`[-1.96,+21.15] pp`, exact paired p `.2266`; task standardization is
`+13.34 pp`, interval `[+3.10,+23.53] pp`.  The coarser standardization cannot
override the gamefile-matched uncertainty, so no monotonic-learning claim is
made.

## Reward-channel and integrity evidence

The cumulative update 1--15 reward audit passes:

- 1,920 trajectories, 85,265 unique behavior rows, and 87,296 loss rows;
- training success `21.35%`, action-in-admissible-set rate `80.26%`;
- exact-or-goal oracle row coverage `81.38%`;
- complete-label trajectory rate `71.51%`, split `94.39% / 65.30%` for
  success/failure trajectories;
- zero missing-oracle rows with nonzero process credit;
- 41,475 full-state and 56,216 core-state cycles, with zero positive raw or
  effective process circulation.

The success/failure completeness asymmetry remains a mechanism warning, but the
fail-closed mask prevents missing labels from receiving process credit.  The
cycle audit finds no evidence that the policy is farming positive potential
reward by revisiting latent states.

## Decision

Continue the frozen update-50 candidate.  Then run the matched `beta=0` arm
sequentially on the same worker.  Do not promote a development checkpoint and
do not make a causal superiority claim until the matched arm is complete.

Machine-readable reward audit:
`reports/lexiflux_seed2_steps1_15_reward_channels.json`.

