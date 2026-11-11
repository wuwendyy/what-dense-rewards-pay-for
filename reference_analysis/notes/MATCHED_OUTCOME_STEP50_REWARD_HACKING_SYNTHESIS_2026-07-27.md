# Matched outcome-only step-50 与 reward-hacking 判读

最后核对：2026-07-27 17:02 UTC。

完整自动审计：

- [paired checkpoint report](reports/VALIDATION_CHECKPOINT_REWARD_HACKING.md)；
- [outcome-only step-50 exact oracle](reports/VALIDATION_ORACLE_OUTCOME_STEP50_T20.md)；
- [machine-readable audit](reports/validation_checkpoint_reward_hacking.json)。

## 结论

1. matched outcome-only/no-process arm 的 frozen endpoint 是
   `56/128=.4375`；LexiFlux real 是 `67/128=.5234`。paired delta
   `+.0859`，gamefile-clustered 95% interval `[-.022,+.189]`，McNemar
   `p=.0708`。方向支持 process signal，但 **single-seed 区间仍跨 0**，不能写成
   已胜 no-signal baseline。
2. 在两臂 exact oracle 都完整的 102 个位置上，real 相对 outcome-only：

   ```text
   best progress       +.353 [-.069,+.788]
   net progress        +.451 [-.074,+.971]
   gross progress      -.431 [-1.069,+.242]
   less backtracking   +.882 [+.198,+1.604]
   optimal-action rate +.071 [+.008,+.134]
   negative regret     +.091 [+.026,+.161]
   ```

   terminal outcome 更高时，三项 task-grounded quality proxy 同向且区间排除 0；
   无扣回退的 gross movement 没有虚假上升。这与“靠更多无用 movement 刷 process
   proxy”相反，但六 proxy 未做 multiplicity correction，仍作机制诊断而非额外
   endpoint。
3. 更严格地只看双方都失败的 34 个 complete pairs，六个 real-minus-outcome
   proxy interval **全部跨 0**。没有观察到在不改善终局的 failure branch 上，
   LexiFlux 系统性把 exact process proxy 刷高。
4. outcome regression 更直接：real 失败而 outcome-only 成功共有 10 个位置，
   其中只有 7 个双方 exact-complete。complete cases 中：

   - best/net progress、less backtracking、negative regret 的 inversion 都为 `0%`；
   - optimal-action-rate inversion 为 `1/7=14.3%`；
   - deliberately weak gross-progress inversion 为 `3/7=42.9%`。

   missingness partial-identification 使四个主要 proxy 的 all-pair inversion 上界仍可
   到 `30–40%`；所以结论只能是 **complete cases 未见主 proxy farming**，不能把
   未完成 oracle 的 3 对擅自当成安全。
5. NRFR-style step0→step50 诊断中，real 的 proxy-improved 子集除 gross progress
   外，failure enrichment 为负；gross progress 为 `+1.01pp`，近零且不是训练
   信号。这个结果与 paired endpoint audit 一致：真正危险的是把“走得多”当进步，
   而 LexiFlux 使用 net/cycle-conservative regret flux，不使用 gross movement。

## 不能下的结论

- 这不是“reward hacking 已被解决”。审计只覆盖 ALFWorld exact transition
  proxies、protocol/action integrity 与当前 sampled support；不覆盖 verifier
  misspecification、隐藏偏好、开放网页副作用或未探索的 safe path。
- outcome-only 的 failure exact coverage 只有 `70.83%`，real 为 `80.33%`；
  complete-case comparison 不能替代 missingness bounds。
- 当前是一个 training seed。即使 endpoint 与现有 proxy audit 都有利，也必须等
  corrected-turn seed-1，再按冻结 gate 决定是否跑 seed-2。

最准确的一句话：

> LexiFlux 在 seed-0 frozen endpoint 显著胜 semantic shuffle、对 matched
> outcome-only 方向有利但区间跨 0；现有 exact-oracle complete cases 没有显示
> failure-only proxy farming，但这不是通用 reward-hacking 保证。

