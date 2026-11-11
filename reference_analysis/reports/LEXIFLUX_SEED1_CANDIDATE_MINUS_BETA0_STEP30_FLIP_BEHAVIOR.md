# ALFWorld matched validation flip-behavior audit

Comparison: `LexiFlux − beta0`.

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 71 | 59.2% | 1.0 |
| LexiFlux gain | 23 | 52.2% | 1.0 |
| LexiFlux loss | 10 | 60.0% | 1.0 |
| both success | 24 | 41.7% | 0.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -4.0000 | [-6.9690, -1.2213] |
| valid_action_rate | +0.095 pp | [-0.109 pp, +0.296 pp] |
| distinct_action_rate | +4.395 pp | [+0.150 pp, +8.742 pp] |
| revisited_action_rate | -4.395 pp | [-8.742 pp, -0.150 pp] |
| consecutive_repeat_rate | -0.185 pp | [-1.311 pp, +0.942 pp] |
| navigation_rate | +0.679 pp | [-2.982 pp, +4.405 pp] |
| observation_rate | -6.616 pp | [-9.266 pp, -3.947 pp] |

The two arms share all 128 initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.
