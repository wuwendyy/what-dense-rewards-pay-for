# ALFWorld matched validation flip-behavior audit

Comparison: `LexiFlux − beta0`.

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 69 | 55.1% | 1.0 |
| LexiFlux gain | 20 | 45.0% | 0.0 |
| LexiFlux loss | 7 | 28.6% | 0.0 |
| both success | 32 | 50.0% | 0.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -2.4922 | [-5.0984, +0.0318] |
| valid_action_rate | -10.075 pp | [-11.209 pp, -8.922 pp] |
| distinct_action_rate | +2.161 pp | [-1.342 pp, +5.798 pp] |
| revisited_action_rate | -2.161 pp | [-5.798 pp, +1.342 pp] |
| consecutive_repeat_rate | -0.338 pp | [-1.252 pp, +0.577 pp] |
| navigation_rate | -4.000 pp | [-7.026 pp, -0.894 pp] |
| observation_rate | -1.203 pp | [-3.315 pp, +0.955 pp] |

The two arms share all 128 initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.
