# ALFWorld matched validation flip-behavior audit

Comparison: `lexiflux_step40 − beta0_step40`.

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 55 | 50.9% | 1.0 |
| lexiflux_step40 gain | 21 | 42.9% | 0.0 |
| lexiflux_step40 loss | 16 | 56.2% | 1.0 |
| both success | 36 | 52.8% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -3.6484 | [-6.8615, -0.4885] |
| valid_action_rate | +1.752 pp | [+1.198 pp, +2.341 pp] |
| distinct_action_rate | +6.334 pp | [+2.267 pp, +10.438 pp] |
| revisited_action_rate | -6.334 pp | [-10.438 pp, -2.267 pp] |
| consecutive_repeat_rate | -0.752 pp | [-1.737 pp, +0.159 pp] |
| navigation_rate | -9.080 pp | [-12.016 pp, -6.316 pp] |
| observation_rate | +0.415 pp | [-2.534 pp, +3.028 pp] |

The two arms share all 128 initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.
