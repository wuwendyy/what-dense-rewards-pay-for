# LexiFlux matched multistep-cycle recovery audit

Matched training-step behavioral diagnostic. Reaching a lower exact h* after a revisit is compatible with recovery but does not prove the revisit caused success.

| state | arm | cycles/100 actions | cycle-trajectory success | later lower h* | cycle-trajectory length | positive effective cycle mass |
|---|---|---:|---:|---:|---:|---:|
| full | candidate | 11.0717 | 0.1427 | 0.4888 | 47.58 | 0 |
| full | beta0 | 9.8417 | 0.1058 | 0.4659 | 48.17 | 0 |
| core | candidate | 20.5339 | 0.1801 | 0.5185 | 46.36 | 0 |
| core | beta0 | 18.9186 | 0.1458 | 0.4967 | 47.03 | 0 |

## Paired training-step differences

- `full.multistep_cycles_per_100_actions`: `+1.259179`, block-CI95 `[+0.054401,+2.376442]`
- `full.success_multistep_cycles_per_100_success_actions`: `+1.218799`, block-CI95 `[+0.074452,+2.349418]`
- `full.failure_multistep_cycles_per_100_failure_actions`: `+1.464527`, block-CI95 `[+0.078508,+2.728571]`
- `full.trajectory_any_multistep_cycle_rate`: `+0.004687`, block-CI95 `[-0.014583,+0.025000]`
- `full.success_rate_among_cycle_trajectories`: `+0.037008`, block-CI95 `[-0.003649,+0.076372]`
- `full.mean_length_among_cycle_trajectories`: `-0.595427`, block-CI95 `[-1.296272,+0.115099]`
- `full.event_eventual_success_rate`: `+0.018544`, block-CI95 `[-0.000806,+0.037668]`
- `full.event_later_lower_exact_hstar_rate`: `+0.019053`, block-CI95 `[-0.003919,+0.046335]`
- `core.multistep_cycles_per_100_actions`: `+1.651006`, block-CI95 `[+0.182132,+3.010173]`
- `core.success_multistep_cycles_per_100_success_actions`: `+1.822694`, block-CI95 `[-0.273771,+3.620337]`
- `core.failure_multistep_cycles_per_100_failure_actions`: `+1.896767`, block-CI95 `[+0.208118,+3.488324]`
- `core.trajectory_any_multistep_cycle_rate`: `-0.003125`, block-CI95 `[-0.016667,+0.009896]`
- `core.success_rate_among_cycle_trajectories`: `+0.034736`, block-CI95 `[-0.003449,+0.072385]`
- `core.mean_length_among_cycle_trajectories`: `-0.680721`, block-CI95 `[-1.443228,+0.119795]`
- `core.event_eventual_success_rate`: `+0.019430`, block-CI95 `[-0.001064,+0.039597]`
- `core.event_later_lower_exact_hstar_rate`: `+0.019697`, block-CI95 `[+0.000428,+0.038527]`

Positive effective cycle mass must remain zero. More revisits together with shorter episodes, higher success and later lower h* is evidence against a simple stalling explanation, but not proof that cycling is causally useful.
