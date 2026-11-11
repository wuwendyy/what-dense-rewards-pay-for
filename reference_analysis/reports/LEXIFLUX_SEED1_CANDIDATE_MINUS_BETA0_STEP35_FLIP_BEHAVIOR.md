# ALFWorld matched validation flip-behavior audit

Comparison: `LexiFlux − beta0`.

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 70 | 48.6% | 0.0 |
| LexiFlux gain | 21 | 47.6% | 0.0 |
| LexiFlux loss | 12 | 25.0% | 0.0 |
| both success | 25 | 64.0% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -2.4219 | [-5.4016, +0.3967] |
| valid_action_rate | +0.172 pp | [-0.045 pp, +0.384 pp] |
| distinct_action_rate | +5.183 pp | [+0.982 pp, +9.816 pp] |
| revisited_action_rate | -5.183 pp | [-9.816 pp, -0.982 pp] |
| consecutive_repeat_rate | +0.126 pp | [-0.937 pp, +1.210 pp] |
| navigation_rate | -10.737 pp | [-14.232 pp, -7.143 pp] |
| observation_rate | +2.062 pp | [-0.429 pp, +4.525 pp] |

The two arms share all 128 initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.
