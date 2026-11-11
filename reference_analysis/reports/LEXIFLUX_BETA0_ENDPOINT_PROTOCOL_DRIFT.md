# LexiFlux step-50 beta0 protocol-drift diagnostic

生成时间：2026-07-27 16:14 UTC。

## 口径

这是冻结 primary endpoint 之后的**事后行为诊断**，不是新 endpoint，也不进入
launch gate。三臂在 step 50 的 128 个 collector-order initial inputs 全部逐位置
hash 对齐。

框架字段 `audit_action_valid` 只检查 `<think>/<action>` protocol 并把含中文字符的
输出判为 false；它不检查 action 是否属于环境给出的 admissible set。因此本页将它
称为 `protocol-valid`，并把真正 action-set membership 单列。

## 三臂终点

| arm | success | protocol-invalid turns / all turns | 含中文的 invalid turns | 有至少一个 invalid turn 的 trajectories | action in admissible set |
|---|---:|---:|---:|---:|---:|
| matched beta0 | `56/128=.4375` | `322/4668=.0690` | `318/322` | `92/128` | `.8541` |
| LexiFlux real | `67/128=.5234` | `7/3965=.0018` | `6/7` | `7/128` | `.8931` |
| semantic shuffle | `49/128=.3828` | `74/4896=.0151` | `72/74` | `52/128` | `.8664` |

beta0 的 `.9310` protocol-valid 因而不是报告 parser 误差：几乎全部无效 turn 都是
真实的中文漂移。real 与 shuffle 的 process pressure 都比 beta0 更少发生这种漂移，
而 semantic real 又最少；这是一个值得跨 seed 复核的行为现象。

## Real 与 beta0 的 paired outcome strata

| outcome stratum | pairs | real invalid turns / rows | beta0 invalid turns / rows | real / beta0 trajectories with any invalid turn |
|---|---:|---:|---:|---:|
| both success | 46 | `1/515=.0019` | `80/765=.1046` | `1/22` |
| real only | 21 | `1/400=.0025` | `74/1050=.0705` | `1/19` |
| beta0 only | 10 | `1/500=.0020` | `19/303=.0627` | `1/9` |
| both failure | 51 | `4/2550=.0016` | `149/2550=.0584` | `4/42` |

该差异并不只集中在 real-only 的 21 个净胜位置：双方成功、beta0-only 与双方失败
中也都存在。因此不能把 `+.0859` success delta 简化成“beta0 恰好在净胜位置说了
中文”。更保守的解释是：process pressure 可能同时影响任务 credit 与
protocol/language stability；single seed 无法分离两者。

## 判决

1. 这是 behavior-integrity signal，不是 reward-hacking endpoint，也不是新的算法
   组件。
2. 不据此添加 language penalty、invalid-action reward 或 constrained decoding；
   那会把冻结的一因子 credit test 变成多因素算法。
3. 后续 seed-1/seed-2 报告继续预注册 success 为 primary，同时原样报告
   protocol-valid、真正 action-set membership、trajectory length 与 outcome strata，
   用于判断该现象是否复现。

