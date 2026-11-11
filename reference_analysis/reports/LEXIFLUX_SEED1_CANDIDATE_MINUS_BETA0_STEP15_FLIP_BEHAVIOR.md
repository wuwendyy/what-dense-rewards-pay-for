# ALFWorld matched validation flip-behavior audit

Comparison: `LexiFlux − beta0`.

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 61 | 57.4% | 1.0 |
| LexiFlux gain | 27 | 44.4% | 0.0 |
| LexiFlux loss | 10 | 50.0% | 0.5 |
| both success | 30 | 46.7% | 0.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -4.2344 | [-6.9365, -1.6693] |
| valid_action_rate | +0.177 pp | [+0.032 pp, +0.359 pp] |
| distinct_action_rate | +2.000 pp | [-1.701 pp, +5.791 pp] |
| revisited_action_rate | -2.000 pp | [-5.791 pp, +1.701 pp] |
| consecutive_repeat_rate | +0.202 pp | [-0.800 pp, +1.207 pp] |
| navigation_rate | +9.336 pp | [+6.336 pp, +12.353 pp] |
| observation_rate | -9.489 pp | [-11.573 pp, -7.298 pp] |

The two arms share all 128 initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.
