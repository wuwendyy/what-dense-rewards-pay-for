# LexiFlux seed-2 step-35 development audit

Status: **the independent seed still supports learning from initialization;
the recent step-25-to-35 increment is unresolved and the matched beta=0 and
sealed endpoint comparisons remain pending.**

## Development outcome

| checkpoint | successes | rate |
|---|---:|---:|
| step 0 | 22/128 | 17.19% |
| step 25 | 49/128 | 38.28% |
| step 35 | 52/128 | 40.62% |

These raw values use an advancing deterministic development schedule and are
not directly paired.

## Repeated-gamefile inference

Step 0 versus step 35 has 69 repeated occurrences in 59 identity clusters:

- matched success `12/69=17.39% -> 32/69=46.38%`;
- 22 failure-to-success and 2 success-to-failure pairs;
- paired delta `+28.99 pp`;
- identity-cluster bootstrap CI95 `[+14.93,+42.86] pp`;
- exact two-sided McNemar p-value `3.588e-5`.

Step 25 versus step 35 has 67 repeated occurrences in 54 identity clusters:

- matched success `25/67=37.31% -> 23/67=34.33%`;
- 5 failure-to-success and 7 success-to-failure pairs;
- paired delta `-2.99 pp`;
- identity-cluster bootstrap CI95 `[-12.50,+6.15] pp`;
- exact two-sided McNemar p-value `.7744`.

The fixed endpoint was not chosen from this development curve. The evidence
supports learning from initialization, but not monotonic improvement after
step 25.

## Task-mixture standardization

Using the pooled six-task mixture:

- step 0 to step 35: `17.62% -> 41.10%`, delta `+23.48 pp`,
  stratified bootstrap CI95 `[+13.16,+33.61] pp`;
- step 25 to step 35: `38.84% -> 40.07%`, delta `+1.23 pp`,
  stratified bootstrap CI95 `[-10.19,+12.69] pp`.

Thus the initialization-to-step-35 gain is not an artifact of the coarse task
mixture. The recent interval remains statistically unresolved under both
identity matching and task standardization.

## Reward-channel integrity through step 35

The audit passed over all 35 updates:

- 4,480 trajectories, 188,334 unique behavior rows, 192,768 loss rows;
- online success `.2824`, admissible-action rate `.8136`;
- oracle row coverage `.8185`, complete-trajectory rate `.7382`;
- complete success/failure trajectory rates `.9273/.6638`;
- zero missing-oracle rows with nonzero process credit;
- 90,212 full-state and 123,045 core-state cycles;
- zero positive raw/effective process circulation, including separate
  failure-trajectory and success-trajectory cycle checks.

At step 35 alone, oracle row coverage was `.7299`, complete-trajectory rate
`.6563`, and planner-timeout trajectory rate `.3438`. Fail-closed labeling
still prevented unsupported process credit, but time-varying supervision
coverage remains a mechanism warning.

This is development evidence only. It does not establish that LexiFlux is
better than outcome-only GRPO; that claim requires the same-seed matched
beta=0 arm and the one-time sealed endpoint.

Artifacts:

- `reports/lexiflux_seed2_step0_35_development_pair.json`
- `reports/lexiflux_seed2_step25_35_development_pair.json`
- `reports/LEXIFLUX_SEED2_STEPS1_35_REWARD_CHANNELS.md`
- `reports/lexiflux_seed2_steps1_35_reward_channels.json`
