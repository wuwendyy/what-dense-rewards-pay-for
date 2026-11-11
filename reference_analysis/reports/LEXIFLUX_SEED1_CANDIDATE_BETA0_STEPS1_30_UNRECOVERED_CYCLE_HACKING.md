# Failure-only unrecovered-cycle reward-hacking audit

Post-hoc matched-step diagnostic. An unrecovered cycle is certified only when its close and entire future suffix have exact h* labels and no strictly lower h* occurs later. This is neither a causal effect nor a validated reward.

Candidate signal: Penalize the union of cycle actions only when the episode fails and an exact-complete suffix certifies that no later lower h* occurs; missing suffix labels fail closed to zero.

## Frozen-rollout coverage and escape routes

| state | arm | failed trajectories hit | failed actions hit | failed no-cycle escape | failed only-recovered cycles | success false positive without failure gate | later lower h* | transient recovery then failure |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| full | candidate | 60.48% | 13.92% | 6.03% | 12.84% | 0.00% | 50.22% | 26.81% |
| full | beta0 | 58.14% | 11.73% | 7.58% | 13.40% | 0.00% | 49.18% | 29.87% |
| core | candidate | 70.19% | 29.50% | 0.93% | 8.82% | 0.00% | 53.74% | 25.91% |
| core | beta0 | 69.59% | 27.54% | 0.86% | 8.81% | 0.00% | 52.41% | 28.90% |

## Does it add signal where outcome-only GRPO is dead?

| state | arm | all-fail groups | any negative signal | varying cost within group | mixed groups | mixed varying cost |
|---|---|---:|---:|---:|---:|---:|
| full | candidate | 189 | 89.42% | 89.42% | 247 | 89.88% |
| full | beta0 | 225 | 84.89% | 84.89% | 232 | 90.09% |
| core | candidate | 189 | 91.01% | 91.01% | 247 | 92.71% |
| core | beta0 | 225 | 88.00% | 88.00% | 232 | 92.24% |

## Paired training-step differences

- `full.later_lower_hstar_rate`: `+0.002965`, block-CI95 `[-0.025575,+0.030824]`
- `full.terminal_lower_hstar_rate`: `+0.014830`, block-CI95 `[-0.015393,+0.045303]`
- `full.transient_recovery_failure_rate_among_recovered_events`: `-0.026799`, block-CI95 `[-0.059934,+0.002711]`
- `full.failure_trajectory_penalty_coverage`: `+0.023690`, block-CI95 `[-0.003326,+0.051923]`
- `full.penalized_failure_action_rate`: `+0.023865`, block-CI95 `[+0.011763,+0.036234]`
- `full.penalized_action_rate_all`: `+0.015479`, block-CI95 `[+0.006306,+0.025070]`
- `full.penalized_actions_per_trajectory`: `+0.417448`, block-CI95 `[+0.092708,+0.746354]`
- `full.failure_trajectory_no_cycle_escape_rate`: `-0.015424`, block-CI95 `[-0.030188,-0.000821]`
- `full.failure_trajectory_only_recovered_cycle_rate`: `-0.004071`, block-CI95 `[-0.021562,+0.012567]`
- `full.success_trajectory_false_positive_without_failure_gate_rate`: `+0.000000`, block-CI95 `[+0.000000,+0.000000]`
- `full.prompt_group_support.all_fail.group_any_penalty_rate`: `+0.077535`, block-CI95 `[+0.002652,+0.163783]`
- `full.prompt_group_support.all_fail.group_variation_rate`: `+0.077535`, block-CI95 `[+0.002152,+0.164191]`
- `core.later_lower_hstar_rate`: `+0.009055`, block-CI95 `[-0.017340,+0.034562]`
- `core.terminal_lower_hstar_rate`: `+0.021134`, block-CI95 `[-0.003305,+0.045418]`
- `core.transient_recovery_failure_rate_among_recovered_events`: `-0.027454`, block-CI95 `[-0.051029,-0.004573]`
- `core.failure_trajectory_penalty_coverage`: `+0.008104`, block-CI95 `[-0.014262,+0.029905]`
- `core.penalized_failure_action_rate`: `+0.021917`, block-CI95 `[+0.005647,+0.038896]`
- `core.penalized_action_rate_all`: `+0.008448`, block-CI95 `[-0.004618,+0.022127]`
- `core.penalized_actions_per_trajectory`: `-0.140104`, block-CI95 `[-0.686198,+0.409375]`
- `core.failure_trajectory_no_cycle_escape_rate`: `+0.001411`, block-CI95 `[-0.003572,+0.005914]`
- `core.failure_trajectory_only_recovered_cycle_rate`: `-0.000812`, block-CI95 `[-0.017762,+0.015026]`
- `core.success_trajectory_false_positive_without_failure_gate_rate`: `+0.000000`, block-CI95 `[+0.000000,+0.000000]`
- `core.prompt_group_support.all_fail.group_any_penalty_rate`: `+0.060736`, block-CI95 `[+0.012451,+0.114705]`
- `core.prompt_group_support.all_fail.group_variation_rate`: `+0.060736`, block-CI95 `[+0.012266,+0.115048]`

## Decision rules

1. A generic loop penalty is rejected: recoverable cycles are common, and the candidate arm can cycle more while succeeding more.
2. Omitting the final-failure gate is rejected if successful trajectories frequently contain an apparently unrecovered cycle.
3. High `failed no-cycle escape` means the agent can evade the signal by visiting irrelevant new states; this is direct reward-hacking surface, not benign missing coverage.
4. `later lower h*` can be transient. A cycle followed by lower h* and eventual failure is not evidence that the recovery was useful.
5. A missing future h* cannot certify non-recovery; the signal must fail closed to zero for the whole candidate cycle.
6. Standard group-centering of the cycle cost gives a positive relative advantage to the least-penalized failure in every varying all-fail group. Only a one-sided negative auxiliary advantage avoids that failure-as-winner channel.
7. This audit can reject the candidate before training; it cannot establish that the reward improves policy optimization.
