# ALFWorld matched validation flip-behavior audit

Comparison: `LexiFlux − beta0`.

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 53 | 49.1% | 0.0 |
| LexiFlux gain | 26 | 53.8% | 1.0 |
| LexiFlux loss | 8 | 25.0% | 0.0 |
| both success | 41 | 51.2% | 0.5 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -7.3359 | [-10.5242, -4.1393] |
| valid_action_rate | +0.497 pp | [+0.267 pp, +0.794 pp] |
| distinct_action_rate | +8.600 pp | [+4.351 pp, +12.808 pp] |
| revisited_action_rate | -8.600 pp | [-12.808 pp, -4.351 pp] |
| consecutive_repeat_rate | -1.127 pp | [-2.074 pp, -0.221 pp] |
| navigation_rate | -4.460 pp | [-7.312 pp, -1.549 pp] |
| observation_rate | -1.891 pp | [-4.435 pp, +0.606 pp] |

The two arms share all 128 initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.
