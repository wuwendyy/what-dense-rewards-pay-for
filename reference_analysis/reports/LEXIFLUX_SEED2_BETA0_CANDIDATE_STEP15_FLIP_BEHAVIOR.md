# ALFWorld matched validation flip-behavior audit

Comparison: `seed2 LexiFlux step15 − seed2 beta0 step15`.

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 63 | 58.7% | 1.0 |
| seed2 LexiFlux step15 gain | 12 | 66.7% | 1.5 |
| seed2 LexiFlux step15 loss | 19 | 52.6% | 1.0 |
| both success | 34 | 47.1% | 0.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | +0.6250 | [-1.6818, +2.8607] |
| valid_action_rate | +0.011 pp | [-0.171 pp, +0.228 pp] |
| distinct_action_rate | +1.702 pp | [-1.425 pp, +5.047 pp] |
| revisited_action_rate | -1.702 pp | [-5.047 pp, +1.425 pp] |
| consecutive_repeat_rate | -0.937 pp | [-1.950 pp, +0.083 pp] |
| navigation_rate | -6.287 pp | [-9.534 pp, -2.971 pp] |
| observation_rate | +1.105 pp | [-1.889 pp, +4.026 pp] |

The two arms share all 128 initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.
