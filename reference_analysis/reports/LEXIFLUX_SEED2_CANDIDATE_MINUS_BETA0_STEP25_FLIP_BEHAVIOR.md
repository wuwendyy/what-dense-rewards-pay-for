# ALFWorld matched validation flip-behavior audit

Comparison: `LexiFlux − beta0`.

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 72 | 51.4% | 1.0 |
| LexiFlux gain | 21 | 61.9% | 1.0 |
| LexiFlux loss | 7 | 42.9% | 0.0 |
| both success | 28 | 57.1% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -4.5000 | [-7.2810, -1.8276] |
| valid_action_rate | -14.633 pp | [-16.011 pp, -13.278 pp] |
| distinct_action_rate | +6.082 pp | [+2.231 pp, +10.048 pp] |
| revisited_action_rate | -6.082 pp | [-10.048 pp, -2.231 pp] |
| consecutive_repeat_rate | -0.936 pp | [-2.009 pp, +0.094 pp] |
| navigation_rate | -3.259 pp | [-5.797 pp, -0.715 pp] |
| observation_rate | -2.096 pp | [-3.916 pp, -0.232 pp] |

The two arms share all 128 initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.
