# LexiFlux ALFWorld task-taxonomy correction

冻结时间：2026-07-28 23:59 UTC。  
状态：seed-1 beta0 尚未产生 step20，亦未产生 fixed step50；candidate step50
已经存在。因此该修正对 matched endpoint 是 semi-prospective，不能写成完全盲化。

## 发现的确定性 bug

旧 analyzer 只把以 `clean`、`heat`、`cool` 开头的任务分别归入 transform
task。ALFWorld 同一 task family 还使用下列等价目标句式：

- `put a clean ...`；
- `put a hot ...`；
- `put a cool ...`。

旧规则把它们错误归为普通 `place`。正确的 step15 128-trajectory task counts 是：

| task | old count | corrected count |
|---|---:|---:|
| place | 80 | 43 |
| clean | 13 | 24 |
| heat | 2 | 12 |
| cool | 4 | 20 |
| two | 17 | 17 |
| look | 12 | 12 |

corrected counts 与 validation JSONL 中各 task-family success-rate 分母完全一致：
place `43`、clean `24`、heat `12`、cool `20`、two `17`、look `12`。
这是由环境 goal grammar 决定的修复，不使用 arm outcome 选择规则。

## 哪些统计改变、哪些不改变

不改变：

- overall success、matched gain/loss、McNemar、identity-cluster CI；
- full-curve 每 checkpoint raw matched delta 与等 checkpoint AUC；
- episode length、valid action、navigation、observation、revisit 等行为 delta。

改变：

- task counts；
- task-stratified effect；
- 使用 task strata 的 secondary standardized bootstrap interval。

修正后的 seed1 step15 task effect：

- place `+27.91 pp`（43 pairs，Holm-six `p=.01099`）；
- clean `+8.33 pp`（24）；
- heat `+8.33 pp`（12）；
- cool `0 pp`（20）；
- two `+5.88 pp`（17）；
- look `+8.33 pp`（12）；
- max−min task-delta sign-flip heterogeneity `p=.432036`。

六类 point estimate 仍非负，但证据不再支持旧的“clean +23.08 pp”描述。主要
可分辨增益集中在普通 place；其余 strata CI 很宽。修正后的 pooled-task
standardized bootstrap CI95 为 `[+3.125,+23.438] pp`。

## 冻结代码与测试

- `analyze_alfworld_development_pair.py`
  - old SHA-256:
    `ed54094ddbdb48555e0709c0446ac5a1f61bda34d88c094b13e9e673be3a80d4`
  - corrected SHA-256:
    `e70d531e627b7d3d6ac889c7f7512e58e5c396f956f2fb239929c97382c0e234`
- `analyze_alfworld_matched_flip_behavior.py`
  - old SHA-256:
    `640af2a47a14e5360a4add58108ba1b9c2549896cbecac80ef010d33190182f2`
  - corrected SHA-256:
    `26be0f49729b08aba5e1ee07cc4fe1ad1aa0bf1cf73845c1df7f44b8c8a62488`
- `analyze_alfworld_matched_task_effects.py`
  - SHA-256:
    `2c6827f2e77c10c1bfa22b13741113c67430291588583dfba11e7c057f560968`
  - it imports the corrected task parser above at execution time.

新增 taxonomy cross-analyzer test，并为两种 transform goal wording 加回归测试。
修正时所有相关 synthetic tests 通过。fixed endpoint 前不再修改 task taxonomy。

原始 protocol 与 primary curve analyzer 保持不变；endpoint queue 额外验证本修正
文件及 corrected analyzer SHA，避免静默改变预注册分析。step50 task-stratified
table is a fixed-checkpoint secondary localization analysis, not primary inference.
