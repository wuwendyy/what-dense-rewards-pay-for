# LexiFlux seed-1 matched beta=0 development prefix

时间：2026-07-28 23:10 UTC  
范围：sampler-fixed seed-1，candidate 与 `beta=0` 同机串行；development only。

## 结论

前三个共同 checkpoint 都偏向 LexiFlux，差值从 step5 的 `+3.125 pp`、step10
的 `+6.25 pp` 增至 step15 的 `+13.281 pp`。step15 首次在完整 matched
identity 与 task-standardized 两种口径上排除零：`27` 个 beta0 fail→LexiFlux
pass、`10` 个反向，identity-cluster CI95 `[+4.44,+22.48] pp`，
McNemar `p=.00763`。这是第一个强 matched causal **development** signal，
仍不是固定 step50 或 sealed endpoint 的 superiority 结论。

| checkpoint | LexiFlux | beta=0 | delta | matched gains/losses | identity-cluster CI95 | McNemar p |
|---:|---:|---:|---:|---:|---:|---:|
| 5 | 33/128 | 29/128 | +3.125 pp | 13 / 9 | [-4.55,+10.43] pp | .5235 |
| 10 | 45/128 | 37/128 | +6.250 pp | 17 / 9 | [-0.78,+13.68] pp | .1686 |
| 15 | 57/128 | 40/128 | +13.281 pp | 27 / 10 | [+4.44,+22.48] pp | .00763 |

每个 checkpoint 的两臂都有完整 128/128 identity occurrence 配对，task counts
逐类完全相同；所以这里的 raw delta 也是真正同任务比较，不受粗 task-mixture
漂移影响。step15 pooled-task standardized delta 同为 `+13.281 pp`，修正
taxonomy 后的 bootstrap CI95 为 `[+3.125,+23.438] pp`。

ALFWorld transform goal wording 的确定性 taxonomy bug 修正后，六类 task
分层为：place `+27.91 pp`（43 pairs，Holm-six `p=.01099`），clean/heat
`+8.33/+8.33 pp`（24/12），cool `0`（20），two/look
`+5.88/+8.33 pp`（17/12）。没有 task point estimate 为负，但除 place 外
CI 都很宽。max−min task-delta 的 identity-cluster sign-flip heterogeneity
`p=.432036`。因此当前可分辨增益主要集中在普通 place，不能外推为所有 agent
task；旧的“clean +23.08 pp”结论已撤回。完整 correction record：
`reports/LEXIFLUX_ALFWORLD_TASK_TAXONOMY_CORRECTION_2026-07-28.md`。

限制：

1. 这是训练时反复观察的 `valid_seen` development schedule，不是 sealed
   `valid_unseen`；
2. 三个 checkpoint 是 correlated repeated looks，没有预注册 intermediate
   alpha spending；step15 的 nominal p 不能替代 fixed step50 inference；
3. pre-update 行为 128/128 相同，但 exact planner evidence 有 1/128
   trajectory mismatch，因此不声称严格 common-evidence；
4. 固定结论点仍为 step50，之后才打开一次 sealed endpoint。

机器可读结果：

- `reports/lexiflux_seed1_candidate_minus_beta0_step5_development.json`
- `reports/lexiflux_seed1_candidate_minus_beta0_step10_development.json`
- `reports/lexiflux_seed1_candidate_minus_beta0_step15_development.json`
- `reports/lexiflux_seed1_candidate_minus_beta0_step15_task_effects.json`
