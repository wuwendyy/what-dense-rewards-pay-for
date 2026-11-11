# LexiFlux matched multistep-cycle recovery audit

Matched training-step behavioral diagnostic. Reaching a lower exact h* after a revisit is compatible with recovery but does not prove the revisit caused success.

| state | arm | cycles/100 actions | cycle-trajectory success | later lower h* | cycle-trajectory length | positive effective cycle mass |
|---|---|---:|---:|---:|---:|---:|
| full | candidate | 11.1376 | 0.1912 | 0.4856 | 46.50 | 0 |
| full | beta0 | 10.2872 | 0.1557 | 0.4827 | 47.17 | 0 |
| core | candidate | 20.3896 | 0.2406 | 0.5213 | 44.83 | 0 |
| core | beta0 | 19.4774 | 0.2018 | 0.5143 | 45.65 | 0 |

## Paired training-step differences

- `full.multistep_cycles_per_100_actions`: `+0.838943`, block-CI95 `[-0.536043,+2.198578]`
- `full.success_multistep_cycles_per_100_success_actions`: `+0.046135`, block-CI95 `[-0.950962,+0.973142]`
- `full.failure_multistep_cycles_per_100_failure_actions`: `+1.258645`, block-CI95 `[-0.229284,+2.747222]`
- `full.trajectory_any_multistep_cycle_rate`: `-0.037344`, block-CI95 `[-0.063125,-0.013281]`
- `full.success_rate_among_cycle_trajectories`: `+0.037392`, block-CI95 `[+0.019747,+0.055244]`
- `full.mean_length_among_cycle_trajectories`: `-0.732598`, block-CI95 `[-1.072786,-0.384487]`
- `full.event_eventual_success_rate`: `+0.012034`, block-CI95 `[+0.002657,+0.022118]`
- `full.event_later_lower_exact_hstar_rate`: `+0.003306`, block-CI95 `[-0.016852,+0.025605]`
- `core.multistep_cycles_per_100_actions`: `+0.877530`, block-CI95 `[-1.032556,+2.759922]`
- `core.success_multistep_cycles_per_100_success_actions`: `-0.078507`, block-CI95 `[-1.850943,+1.607253]`
- `core.failure_multistep_cycles_per_100_failure_actions`: `+1.430983`, block-CI95 `[-0.558070,+3.413892]`
- `core.trajectory_any_multistep_cycle_rate`: `-0.039844`, block-CI95 `[-0.058125,-0.021250]`
- `core.success_rate_among_cycle_trajectories`: `+0.040733`, block-CI95 `[+0.022944,+0.058396]`
- `core.mean_length_among_cycle_trajectories`: `-0.888840`, block-CI95 `[-1.354970,-0.431056]`
- `core.event_eventual_success_rate`: `+0.017092`, block-CI95 `[+0.006287,+0.028017]`
- `core.event_later_lower_exact_hstar_rate`: `+0.008515`, block-CI95 `[-0.009329,+0.027929]`

Positive effective cycle mass must remain zero. More revisits together with shorter episodes, higher success and later lower h* is evidence against a simple stalling explanation, but not proof that cycling is causally useful.
