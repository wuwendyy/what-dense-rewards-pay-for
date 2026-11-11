# LexiFlux seed-2 step-20 development audit

Status: **task-standardized learning from initialization remains supported,
but the step-20 repeated-identity interval crosses zero and the step-15 to
step-20 increment is unresolved. No baseline-superiority claim.**

## Frozen-schedule outcome

| checkpoint | successes | rate |
|---|---:|---:|
| step 0 | 22/128 | 17.19% |
| step 15 | 37/128 | 28.91% |
| step 20 | 47/128 | 36.72% |

These are successive deterministic development batches, not the same 128
games. Raw checkpoint differences are therefore descriptive only.

## Repeated-gamefile inference

For step 0 versus step 20, 61 repeated gamefile occurrences in 53 identity
clusters give:

- matched success `11/61=18.03% -> 16/61=26.23%`;
- 7 failure-to-success and 2 success-to-failure pairs;
- paired delta `+8.20 pp`;
- identity-cluster bootstrap CI95 `[-1.67,+18.97] pp`;
- exact paired binary p-value `.1797`.

The six-task standardized endpoint is `19.02% -> 34.14%`, a `+15.12 pp`
change with stratified bootstrap CI95 `[+5.31,+24.92] pp`. Thus the
task-standardized signal excludes zero, while the repeated-identity signal
does not. This is weaker convergence than step 15, where both views excluded
zero; it must not be summarized as monotonic second-seed growth.

For the local step 15 versus step 20 comparison, 62 repeated gamefile
occurrences in 51 identity clusters give:

- matched success `25/62=40.32% -> 27/62=43.55%`;
- 8 failure-to-success and 6 success-to-failure pairs;
- paired delta `+3.23 pp`;
- identity-cluster bootstrap CI95 `[-7.69,+14.52] pp`;
- exact paired binary p-value `.7905`.

Task-standardization gives `35.56% -> 36.90%`, delta `+1.34 pp`, CI95
`[-9.64,+12.30] pp`. Thus the raw `+7.81 pp` rise from step 15 is not yet a
resolved within-identity or mixture-standardized improvement.

## Reward-channel integrity through step 20

The cumulative online audit passes:

- 2,560 trajectories, 112,358 unique behavior rows, 114,688 loss rows;
- online success `.2289`, admissible-action rate `.8057`;
- oracle row coverage `.8278`, complete-trajectory rate `.7426`;
- complete success/failure trajectory rates `.9454/.6824`;
- zero missing-oracle rows with nonzero process credit;
- 55,253 full-state and 74,835 core-state cycles;
- zero positive raw or effective process circulation.

The learning result remains observational until the same-seed, same-worker
matched `beta=0` control and sealed unseen endpoint finish.

Artifacts:

- `runs/agentic_alfworld_exactregret_progress_flux_global_complete_b025_q3i_full_n1018189_seed2_samplerfix_sequential_matched_pilot50_0728/validation/20_0000.jsonl`
- `reports/LEXIFLUX_SEED2_STEPS1_20_REWARD_CHANNELS.md`
- `reports/lexiflux_seed2_steps1_20_reward_channels.json`
