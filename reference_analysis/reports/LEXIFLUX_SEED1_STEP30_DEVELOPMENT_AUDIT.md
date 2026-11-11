# LexiFlux seed-1 step-30 development audit

审计时间：2026-07-28 16:56 UTC。

注意：这里使用的是已被研究循环多次查看的 deterministic `valid_seen`
development schedule。它能诊断学习与退化，不能替代固定 step-50 的 matched
control 或一次性 `valid_unseen` sealed endpoint。

## Validation curve

| update | success |
|---:|---:|
| 0 | 25/128 = 19.53% |
| 5 | 33/128 = 25.78% |
| 10 | 45/128 = 35.16% |
| 15 | 57/128 = 44.53% |
| 20 | 61/128 = 47.66% |
| 25 | 43/128 = 33.59% |
| 30 | 47/128 = 36.72% |

## Paired gamefile diagnostics

同一 checkpoint 的 128 个 worker 使用 deterministic 但推进中的 game
schedule，所以跨 checkpoint 原始总体率不 paired。以下只对两个 checkpoint
都出现的 `(task, initial observation)` identity occurrence 配对，并按 identity
cluster bootstrap 200,000 次。

| contrast | pairs / clusters | left → right | gain/loss | delta | cluster CI95 | exact paired p |
|---|---:|---:|---:|---:|---:|---:|
| step0 → step30 | 66 / 57 | 15.15% → 40.91% | 20 / 3 | +25.76 pp | [+12.12,+39.06] | 0.000488 |
| step20 → step30 | 55 / 49 | 40.00% → 34.55% | 3 / 6 | -5.45 pp | [-16.36,+5.36] | 0.5078 |
| step25 → step30 | 63 / 55 | 31.75% → 31.75% | 6 / 6 | 0.00 pp | [-10.77,+11.11] | 1.0 |

这里 gain/loss 分别指 fail→pass / pass→fail。

## Task-mixture standardization

用左右 checkpoint 的 pooled 六类 task mixture 固定权重：

- step0 → step30：`20.98% → 36.99%`，`+16.01 pp`，
  stratified bootstrap CI95 `[+5.87,+26.10] pp`；
- step20 → step30：`44.90% → 36.33%`，`-8.56 pp`，
  CI95 `[-19.80,+2.63] pp`。

## Interpretation

1. 从初始化到 step30 的正向学习不是 task-mixture 假象；paired identities 和
   task-standardized 两个检查都排除零。
2. step25→30 的 raw `+3.13 pp` 回升在重复 identities 上净变化为零，不能称为
   同任务能力恢复。
3. step30 仍低于 step20 peak；paired/standardized 比较方向为负但没有排除零。
4. 这只能证明 candidate 自身随训练学习，不能识别 LexiFlux 相对 outcome-only
   mean-only GRPO 的增益。算法因果结论仍需同机顺序 matched `beta=0` 与 sealed
   `valid_unseen` endpoint。
