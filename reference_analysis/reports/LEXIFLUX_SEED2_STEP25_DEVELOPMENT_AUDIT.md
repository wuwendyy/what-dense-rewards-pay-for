# LexiFlux seed-2 step-25 development audit

Status: **independent-seed learning from initialization is supported; the
fixed endpoint and matched beta=0 comparison remain pending.**

## Development outcome

| checkpoint | successes | rate |
|---|---:|---:|
| step 0 | 22/128 | 17.19% |
| step 15 | 46/128 | 35.94% |
| step 20 | 47/128 | 36.72% |
| step 25 | 49/128 | 38.28% |

These raw values use an advancing deterministic development schedule and are
not directly paired.

## Repeated-gamefile inference

Step 0 versus step 25 has 62 repeated occurrences in 55 identity clusters:

- matched success `8/62=12.90% -> 23/62=37.10%`;
- 16 failure-to-success and 1 success-to-failure pairs;
- paired delta `+24.19 pp`;
- identity-cluster bootstrap CI95 `[+12.70,+36.67] pp`;
- exact two-sided McNemar p-value `.0002747`.

Step 15 versus step 25 has 57 repeated occurrences in 50 clusters:

- 10 gains and 0 losses, paired delta `+17.54 pp`;
- cluster CI95 `[+8.47,+28.30] pp`;
- exact two-sided McNemar p-value `.001953`.

Step 20 versus step 25 has 56 repeated occurrences:

- 7 gains and 1 loss, paired delta `+10.71 pp`;
- cluster CI95 `[+1.72,+20.75] pp`;
- exact two-sided McNemar p-value `.07031`.

The last comparison is not called resolved because the exact discordant-pair
test does not reject zero at `.05`, despite the cluster-bootstrap interval.

## Task-mixture standardization

Using the pooled six-task mixture:

- step 0 to step 25: `17.77% -> 39.41%`, delta `+21.64 pp`,
  stratified bootstrap CI95 `[+11.22,+32.32] pp`;
- step 15 to step 25: delta `+2.26 pp`, CI95
  `[-9.32,+13.87] pp`;
- step 20 to step 25: delta `+1.75 pp`, CI95
  `[-9.73,+13.23] pp`.

Thus seed 2 independently supports learning from initialization, but its
recent five/ten-update increment is not robust to coarse task/game
difficulty. No monotonic-learning claim is made.

## Reward-channel integrity through step 25

The audit passed over 25 updates:

- 3,200 trajectories, 139,434 unique behavior rows, 142,592 loss rows;
- online success `.2381`, admissible-action rate `.8097`;
- oracle row coverage `.8234`, complete-trajectory rate `.7459`;
- complete success/failure trajectory rates `.9449/.6838`;
- zero missing-oracle rows with nonzero process credit;
- 67,851 full-state and 92,309 core-state cycles;
- zero positive raw/effective process circulation in every cycle class.

The 45.25% all-fail group rate means causal value still depends on the
matched beta=0 arm and the one-time sealed endpoint.

Artifacts:

- `reports/lexiflux_seed2_step0_25_development_pair.json`
- `reports/lexiflux_seed2_step15_25_development_pair.json`
- `reports/lexiflux_seed2_step20_25_development_pair.json`
- `reports/LEXIFLUX_SEED2_STEPS1_25_REWARD_CHANNELS.md`
- `reports/lexiflux_seed2_steps1_25_reward_channels.json`
