# ALFWorld matched validation flip-behavior audit

Comparison: `lexiflux_step45 − beta0_step45`.

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 65 | 50.8% | 1.0 |
| lexiflux_step45 gain | 11 | 27.3% | 0.0 |
| lexiflux_step45 loss | 9 | 44.4% | 0.0 |
| both success | 43 | 44.2% | 0.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -1.1484 | [-3.5854, +1.3120] |
| valid_action_rate | +3.372 pp | [+2.693 pp, +4.079 pp] |
| distinct_action_rate | +0.220 pp | [-3.443 pp, +3.859 pp] |
| revisited_action_rate | -0.220 pp | [-3.859 pp, +3.443 pp] |
| consecutive_repeat_rate | +0.626 pp | [-0.342 pp, +1.736 pp] |
| navigation_rate | -1.694 pp | [-4.011 pp, +0.718 pp] |
| observation_rate | -0.040 pp | [-2.502 pp, +2.339 pp] |

The two arms share all 128 initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.
