# ALFWorld matched validation flip-behavior audit

Comparison: `seed2 LexiFlux step35 − seed2 beta0 step35`.

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 69 | 49.3% | 0.0 |
| seed2 LexiFlux step35 gain | 17 | 52.9% | 1.0 |
| seed2 LexiFlux step35 loss | 7 | 42.9% | 0.0 |
| both success | 35 | 57.1% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -2.3047 | [-4.6135, -0.0308] |
| valid_action_rate | +0.404 pp | [-0.099 pp, +0.900 pp] |
| distinct_action_rate | +2.925 pp | [-1.061 pp, +7.024 pp] |
| revisited_action_rate | -2.925 pp | [-7.024 pp, +1.061 pp] |
| consecutive_repeat_rate | -1.394 pp | [-2.405 pp, -0.393 pp] |
| navigation_rate | +0.505 pp | [-2.251 pp, +3.314 pp] |
| observation_rate | -3.431 pp | [-5.744 pp, -1.153 pp] |

The two arms share all 128 initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.
