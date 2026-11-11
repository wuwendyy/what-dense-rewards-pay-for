# Failure-only unrecovered-cycle reward-hacking audit

Post-hoc matched-step diagnostic. An unrecovered cycle is certified only when its close and entire future suffix have exact h* labels and no strictly lower h* occurs later. This is neither a causal effect nor a validated reward.

Candidate signal: Penalize the union of cycle actions only when the episode fails and an exact-complete suffix certifies that no later lower h* occurs; missing suffix labels fail closed to zero.

## Frozen-rollout coverage and escape routes

| state | arm | failed trajectories hit | failed actions hit | failed no-cycle escape | failed only-recovered cycles | success false positive without failure gate | later lower h* | transient recovery then failure |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| full | candidate | 63.37% | 13.28% | 5.47% | 11.14% | 0.00% | 47.32% | 29.48% |
| full | beta0 | 57.37% | 11.50% | 6.47% | 15.29% | 0.00% | 50.55% | 31.04% |
| core | candidate | 72.95% | 29.25% | 0.96% | 6.94% | 0.00% | 50.45% | 29.04% |
| core | beta0 | 70.02% | 27.60% | 0.70% | 9.41% | 0.00% | 53.63% | 29.89% |

## Does it add signal where outcome-only GRPO is dead?

| state | arm | all-fail groups | any negative signal | varying cost within group | mixed groups | mixed varying cost |
|---|---|---:|---:|---:|---:|---:|
| full | candidate | 148 | 93.92% | 93.92% | 153 | 90.85% |
| full | beta0 | 154 | 90.26% | 90.26% | 154 | 87.66% |
| core | candidate | 148 | 94.59% | 94.59% | 153 | 95.42% |
| core | beta0 | 154 | 91.56% | 91.56% | 154 | 91.56% |

## Paired training-step differences

- `full.later_lower_hstar_rate`: `-0.034333`, block-CI95 `[-0.054288,-0.015791]`
- `full.terminal_lower_hstar_rate`: `-0.018649`, block-CI95 `[-0.041612,+0.004668]`
- `full.transient_recovery_failure_rate_among_recovered_events`: `-0.009465`, block-CI95 `[-0.039262,+0.019700]`
- `full.failure_trajectory_penalty_coverage`: `+0.059203`, block-CI95 `[+0.023249,+0.096305]`
- `full.penalized_failure_action_rate`: `+0.017585`, block-CI95 `[+0.006264,+0.028048]`
- `full.penalized_action_rate_all`: `+0.015328`, block-CI95 `[+0.006878,+0.023382]`
- `full.penalized_actions_per_trajectory`: `+0.610547`, block-CI95 `[+0.254688,+0.953906]`
- `full.failure_trajectory_no_cycle_escape_rate`: `-0.008257`, block-CI95 `[-0.025824,+0.008902]`
- `full.failure_trajectory_only_recovered_cycle_rate`: `-0.041149`, block-CI95 `[-0.070282,-0.013778]`
- `full.success_trajectory_false_positive_without_failure_gate_rate`: `+0.000000`, block-CI95 `[+0.000000,+0.000000]`
- `full.prompt_group_support.all_fail.group_any_penalty_rate`: `+0.039721`, block-CI95 `[+0.008225,+0.074661]`
- `full.prompt_group_support.all_fail.group_variation_rate`: `+0.039721`, block-CI95 `[+0.008155,+0.074818]`
- `core.later_lower_hstar_rate`: `-0.032519`, block-CI95 `[-0.051484,-0.015574]`
- `core.terminal_lower_hstar_rate`: `-0.018721`, block-CI95 `[-0.043456,+0.004975]`
- `core.transient_recovery_failure_rate_among_recovered_events`: `-0.007450`, block-CI95 `[-0.034500,+0.019851]`
- `core.failure_trajectory_penalty_coverage`: `+0.030172`, block-CI95 `[+0.008530,+0.052975]`
- `core.penalized_failure_action_rate`: `+0.016836`, block-CI95 `[+0.000736,+0.034749]`
- `core.penalized_action_rate_all`: `+0.014299`, block-CI95 `[+0.002132,+0.027910]`
- `core.penalized_actions_per_trajectory`: `+0.453906`, block-CI95 `[-0.036719,+0.986719]`
- `core.failure_trajectory_no_cycle_escape_rate`: `+0.002672`, block-CI95 `[-0.002530,+0.008454]`
- `core.failure_trajectory_only_recovered_cycle_rate`: `-0.023996`, block-CI95 `[-0.040606,-0.004690]`
- `core.success_trajectory_false_positive_without_failure_gate_rate`: `+0.000000`, block-CI95 `[+0.000000,+0.000000]`
- `core.prompt_group_support.all_fail.group_any_penalty_rate`: `+0.035614`, block-CI95 `[+0.003862,+0.072428]`
- `core.prompt_group_support.all_fail.group_variation_rate`: `+0.035614`, block-CI95 `[+0.003776,+0.072424]`

## Decision rules

1. A generic loop penalty is rejected: recoverable cycles are common, and the candidate arm can cycle more while succeeding more.
2. Omitting the final-failure gate is rejected if successful trajectories frequently contain an apparently unrecovered cycle.
3. High `failed no-cycle escape` means the agent can evade the signal by visiting irrelevant new states; this is direct reward-hacking surface, not benign missing coverage.
4. `later lower h*` can be transient. A cycle followed by lower h* and eventual failure is not evidence that the recovery was useful.
5. A missing future h* cannot certify non-recovery; the signal must fail closed to zero for the whole candidate cycle.
6. Standard group-centering of the cycle cost gives a positive relative advantage to the least-penalized failure in every varying all-fail group. Only a one-sided negative auxiliary advantage avoids that failure-as-winner channel.
7. This audit can reject the candidate before training; it cannot establish that the reward improves policy optimization.
