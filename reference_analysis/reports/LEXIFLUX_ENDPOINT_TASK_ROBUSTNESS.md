# LexiFlux step-50 task-family robustness audit

生成时间：2026-07-27 14:06 UTC。

## 口径

这是冻结 step-50 primary endpoint 之后的**事后诊断**，不是新增 endpoint，也不作
subgroup significance claim。三臂在 128 个 collector-order position 的 initial
prompt SHA-256 全部严格一致；同一 initial prompt 的重复位置先合并，再用于
equal-unique-task 统计。ALFWorld goal 仅按预先存在的六种任务语法分成
`pick_place / pick_two / clean / cool / heat / look_at`。

总体 interval 仍以主报告
`reports/LEXIFLUX_TURN_CONTROL_VALIDATION.md` 为准。下面 task-family interval
使用固定 seed `20260727` 的 20,000 次 bootstrap，未作六类 multiplicity correction，
也不包含 training-seed variance。可复现脚本为
`harness/audit_endpoint_task_robustness.py`。

## 分任务族结果

| family | positions / unique tasks | real / shuffle success | real-shuffle position delta | unique-task delta | real-only / shuffle-only | real / turn success | real-turn position delta | real-only / turn-only |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| clean | 23 / 18 | 14 / 8 | `+.2609` | `+.3241` | 7 / 1 | 14 / 10 | `+.1739` | 6 / 2 |
| cool | 27 / 18 | 8 / 5 | `+.1111` | `+.0648` | 5 / 2 | 8 / 7 | `+.0370` | 3 / 2 |
| heat | 15 / 11 | 3 / 3 | `.0000` | `.0000` | 0 / 0 | 3 / 4 | `-.0667` | 0 / 1 |
| look_at | 6 / 4 | 4 / 2 | `+.3333` | `+.5000` | 2 / 0 | 4 / 2 | `+.3333` | 2 / 0 |
| pick_place | 29 / 23 | 23 / 22 | `+.0345` | `+.0109` | 3 / 2 | 23 / 25 | `-.0690` | 2 / 4 |
| pick_two | 28 / 17 | 15 / 9 | `+.2143` | `+.1765` | 7 / 1 | 15 / 9 | `+.2143` | 8 / 2 |
| **overall** | **128 / 91** | **67 / 49** | **`+.1406`** | **`+.1346`** | **24 / 6** | **67 / 57** | **`+.0781`** | **21 / 11** |

real-shuffle 的 24 个 gross wins 中，clean 与 pick-two 各贡献 7 个，look-at 贡献
2 个；6 个 regressions 分散为 clean 1、cool 2、pick-place 2、pick-two 1。
因此 gross regression tax 是 `6/24=25%`，不是由延长失败轨迹换来的多数抵消。
但 heat 完全没有净贡献，普通 pick-place 也几乎打平，不能把总体结果写成所有任务
类型的普适提升。

real-turn 更能反证宽解释：clean、look-at、pick-two 同向；heat 与普通 pick-place
反向，cool 接近打平。总体 interval 跨 0 与这种 task-family 异质性一致，而不只是
样本量不足的一句空话。

## 去一法

### 每次删除一个 unique initial task

| comparison | unique tasks | leave-one-task-out equal-unique delta range | non-positive estimates |
|---|---:|---:|---:|
| real - shuffle | 91 | `[+.1250,+.1472]` | 0 / 91 |
| real - turn | 91 | `[+.0648,+.0870]` | 0 / 91 |

所以两个点估计都不是由某一个重复 initial task 单独制造。注意这不是 confidence
interval；real-turn 的正式 bootstrap interval 仍跨 0。

### 每次删除一个完整 task family

real-shuffle 的 position point estimate 在六种删除下均保持
`+.1143~+.1717`。unique-task point estimate保持 `+.0879~+.1765`；除删除 clean
外，20k unique-task bootstrap interval 均高于 0。删除 clean 时为
`+.0879 [-.0046,+.1826]`，下界轻微跨 0。clean 因而是总体不确定性中的
load-bearing family，但不是单一 task 异常。

real-turn 的 leave-one-family-out point estimate均为正，但除删除普通
pick-place 外，大多数 bootstrap interval仍跨 0；删除 pick-place 后
position/unique-task interval 才为
`[+.0202,+.2222] / [+.0172,+.2426]`。这是明确的 post-hoc heterogeneity，
不能反过来把 pick-place 排除后宣称新 primary endpoint。

## 研究判决

1. step-50 real-shuffle primary result 对任一单独 initial task 稳健，因而不是一个
   duplicate/task outlier。
2. semantic benefit 明显集中在 clean、pick-two 与小样本 look-at；heat 和普通
   pick-place 不支持同样解释。
3. 这只产生一个下一轮的**预注册分层假设**：若 beta0 与 exact replay gate 通过，
   multi-seed/第二环境应保留 overall primary，同时预先分层报告 multi-stage
   manipulation 与 simple placement，不能从本次事后分解中挑 subgroup。
4. 不据此修改 LexiFlux operator，也不增加 task-aware weight；那会把一个干净的
   single-factor结果变成 post-hoc curriculum/selection 算法。
