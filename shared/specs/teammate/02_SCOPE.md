# 02 · 做什么，不做什么

## 你的方向（按优先级）

1. **PRIME**（隐式 PRM，官方代码 github.com/PRIME-RL/PRIME）：用 outcome 标签在线训练 implicit reward model，取逐 token 的 β·log(π_rm/π_ref) 作过程奖励，和 outcome 一起进 advantage。
2. **SPA-RL**（arXiv 2505.20732，代码 github.com/WangHanLinHenry/SPA-RL-Agent，原文含 ALFWorld）：训练 progress estimator 把终局 outcome 分解为逐步增量，约束 Σ c_t ≈ R；逐步奖励 r_t = α·c_t + β·g_t。
3. **Turn-PPO**（arXiv 2512.17008）：turn 级 MDP 上的可学习 critic，turn 粒度 GAE。
4. 时间允许再做：RLAnything 式逐步 RM（+1/−1 hindsight），或 SWEET-RL 式非对称 critic（critic 可看特权信息，比如 PDDL 规划器距离）。

核心问题：主线离线测过的学出来的价值 E6 和冻结 3B 打分 E7 都接近 placebo（`analysis/babel/STAGE0_REPORT.md`）。**在训练中在线学的 PRM / critic 能不能补上这一点，它们给出的 credit 有多准。**

## 不要做（主线已经在做或已经做完）

- 这些方法和它们的融合版都在主线：C0、GiGPO、E1/E2/E3 + C1–C9、GRAFT、GACA、MVPO、TRCA、BATON/TMN、DAPO、GSPO、PGPO。完整清单见 `shared/specs/STAGE5_PLAN_v1.md`。
- 不跑 placebo / shuffle 对照。
- 不给没效果的方法补 seed：先单 seed 筛选，只有在 valid_seen 上明确优于 C0 的才做 3 seed。
- 不用 3B 及以上模型，不在 H100 节点上跑。

## 可以直接引用的主线结果（不要重跑）

| 需要 | 位置 |
|---|---|
| 30 步、seed 0 的 C0 / E3·C1 / GiGPO(1) 等（与你的筛选同设置） | `results/babel/stage1/summary.json`、`analysis/babel/EVAL_UNSEALED.md` |
| 50 步、seed 1–3 的 C0 / E3·C1 / GiGPO 等（与你的验证同设置） | `results/babel/stage2/`、`analysis/babel/STAGE2_TABLES.md` |
| 每个 run 的逐游戏成功率（valid_seen、train-probe），用来做配对比较 | `results/babel/eval_pergame/<split>_<run>_step<k>.json` |
| 每个 run 的逐步训练动态 | `results/babel/dynamics/runs/<run>.json`，以及 WandB 项目 `fluxpo-babel` |
