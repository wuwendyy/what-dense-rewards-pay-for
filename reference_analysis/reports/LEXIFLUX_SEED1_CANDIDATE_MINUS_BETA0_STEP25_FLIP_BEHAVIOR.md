# ALFWorld matched validation flip-behavior audit

Comparison: `lexiflux − beta0`.

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 75 | 58.7% | 1.0 |
| lexiflux gain | 14 | 50.0% | 0.5 |
| lexiflux loss | 10 | 50.0% | 0.5 |
| both success | 29 | 58.6% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -3.5391 | [-5.8846, -1.2917] |
| valid_action_rate | +0.071 pp | [-0.063 pp, +0.205 pp] |
| distinct_action_rate | +2.696 pp | [-1.187 pp, +6.664 pp] |
| revisited_action_rate | -2.696 pp | [-6.664 pp, +1.187 pp] |
| consecutive_repeat_rate | -0.647 pp | [-1.587 pp, +0.284 pp] |
| navigation_rate | +2.420 pp | [-1.108 pp, +6.162 pp] |
| observation_rate | -6.213 pp | [-8.647 pp, -3.888 pp] |

The two arms share all 128 initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.
