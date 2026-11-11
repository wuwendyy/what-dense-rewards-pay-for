# LexiFlux seed-2 step-10 development audit

Audit time: 2026-07-28 17:50 UTC.

This is an independent training seed on the deterministic advancing
`valid_seen` development schedule. It is not the sequential matched `beta=0`
comparison or sealed endpoint.

## Result

| update | success |
|---:|---:|
| 0 | 22/128 = 17.19% |
| 5 | 33/128 = 25.78% |
| 10 | 30/128 = 23.44% |

The raw rate improves by `+6.25 pp` from initialization, but task composition
and game identity change across checkpoints.

Repeated-identity occurrence pairing with 200,000 identity-cluster bootstrap
samples gives:

| contrast | pairs / clusters | left → right | gain / loss | delta | cluster CI95 | exact paired p |
|---|---:|---:|---:|---:|---:|---:|
| step0 → step5 | 71 / 61 | 18.31% → 19.72% | 5 / 4 | +1.41 pp | [-6.85,+10.00] | 1.0 |
| step5 → step10 | 54 / 47 | 24.07% → 20.37% | 5 / 7 | -3.70 pp | [-18.37,+10.71] | .7744 |
| step0 → step10 | 55 / 51 | 18.18% → 23.64% | 7 / 4 | +5.45 pp | [-7.41,+18.18] | .5488 |

With pooled six-task-type weights, step0→10 is
`20.69% → 20.17% = -0.52 pp`, stratified bootstrap CI95
`[-9.36,+8.24] pp`.

Therefore seed-2 currently provides **no early learning evidence** after
mixture/identity controls. It neither proves harm nor reproduces seed-1's
step-10 repeated-identity signal (`+15.79 pp`, CI95
`[+7.14,+25.45] pp`).

## Mechanism and reward-channel gate

The first ten updates pass the same audit:

- 1,280 trajectories, 57,987 unique behavior rows and 59,392 loss rows;
- training success `.1906`, advertised-admissible action rate `.7996`;
- oracle row coverage `.8057`, complete-trajectory coverage `.6961`;
- complete success/failure coverage `.9262/.6419`;
- missing-oracle rows with nonzero process credit: zero;
- full-state cycles per 100 actions `49.95`; positive effective cycles: zero.

The all-fail group rate is `.5188`, higher than seed-1 through step35
`.3786`, so a larger fraction of this run depends entirely on exact process
credit. That process channel passes the invariant checks, but the current
development outcome does not show that it has improved the policy.

At a properly matched first-ten-update window, the two seeds are much closer
than their development curves:

| metric | seed-1 | seed-2 |
|---|---:|---:|
| online train success | .2016 | .1906 |
| admissible action | .8080 | .7996 |
| oracle row coverage | .8173 | .8057 |
| complete trajectory | .7023 | .6961 |
| all-fail group rate | .5250 | .5188 |
| all-fail actor-measure rate | .5847 | .5717 |
| mixed-group mean abs process | .0246 | .0219 |
| full cycles / 100 actions | 49.18 | 49.95 |

Thus the seed divergence is not explained by a gross loss of sampling
support, planner coverage, process magnitude, or cycle integrity. It remains
compatible with optimizer/sampling variance and checkpoint-specific game
difficulty; only matched `beta=0` arms identify an algorithm effect.

Artifacts:

- `reports/LEXIFLUX_SEED2_STEPS1_10_REWARD_CHANNELS.md`
- `reports/lexiflux_seed2_steps1_10_reward_channels.json`
- `reports/LEXIFLUX_SEED1_SEED2_COMMON10_REWARD_CHANNELS.md`
- `reports/lexiflux_seed1_seed2_common10_reward_channels.json`

## Decision

Continue the frozen 50-step candidate and sequential `beta=0` arm. Do not tune
`beta`, select a checkpoint, or redesign the algorithm from this development
view. The valid conclusion at step10 is heterogeneous seed behavior, not
multi-seed success.
