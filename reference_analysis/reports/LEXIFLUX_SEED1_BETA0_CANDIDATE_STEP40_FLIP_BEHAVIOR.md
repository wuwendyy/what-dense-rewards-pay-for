# ALFWorld matched validation flip-behavior audit

Comparison: `seed1 LexiFlux step40 − seed1 beta0 step40`.

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 59 | 61.0% | 1.0 |
| seed1 LexiFlux step40 gain | 14 | 35.7% | 0.0 |
| seed1 LexiFlux step40 loss | 13 | 61.5% | 1.0 |
| both success | 42 | 54.8% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -0.9766 | [-3.4147, +1.3920] |
| valid_action_rate | +0.208 pp | [-0.082 pp, +0.595 pp] |
| distinct_action_rate | +2.473 pp | [-1.460 pp, +6.500 pp] |
| revisited_action_rate | -2.473 pp | [-6.500 pp, +1.460 pp] |
| consecutive_repeat_rate | -0.118 pp | [-1.098 pp, +0.872 pp] |
| navigation_rate | -6.946 pp | [-10.254 pp, -3.718 pp] |
| observation_rate | +1.427 pp | [-1.747 pp, +4.375 pp] |

The two arms share all 128 initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.
