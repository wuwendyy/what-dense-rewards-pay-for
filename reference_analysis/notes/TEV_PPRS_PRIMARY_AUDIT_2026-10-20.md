# Tev / PPRS (arXiv 2610.18868): primary-paper audit

Date: 2026-10-20 UTC。读法：本地 pdftotext 读原文 v1（2026-10-13）§3、附录 B、Table 5；官方代码：项目页 tev-agent.github.io，未读代码（unverified）。

## Bottom line

**精确、确定性的 oracle 势能 + 终局结果优先 + 路径无关，已有同构实现；FluxPO 不能再以此为新意。** 但 PPRS 保留终局势能 λΦ(s_T)，作者明说它不是 PBRS 不变，而是刻意改变目标；这与 FluxPO 的 advantage 空间有界项和度量恒等式是不同的路线。

## Sources and artifact identity

- Paper: arXiv:2610.18868v1，Adobe Research / UCLA。内容：Tev-Gym（1,170 个已验证任务环境、7 个领域）＋ PPRS 训练配方＋ Tev-27B。
- 评测：Agents’ Last Exam 的 computing & math 子集（ALE-CM）、Terminal-Bench 3.0/4.0/2.1 子集；消融在 Qwen3.5-9B（Table 5）。seed 数：unverified。

## 核心更新式

- 势能 Φ(s) = Σ_v w_v c̃_v(s) ∈ [0,1]，由隐藏“正确世界”生成的 progress contract 计算，前置依赖门控（Eq.3，p.5）；锚定（Φ(s0)=0；严格验证器通过时 Φ=1）、单调（完成上升，破坏下降）、独立于验证器代码（§3.2，p.5–6）。
- 每步 r_t = Φ(s_t) − Φ(s_{t−1})；R(τ) = 1[pass] + λ ΣΔΦ = 1[pass] + λΦ(s_T)，λ=0.25（Eq.4，p.6）。
- 路径无关：同一终态不同路线得同一奖励；任一通过得 1+λ，高于任一失败（p.6）。
- 附录 B（p.32）：期望下可能偏好成功率更低策略，当且仅当 p2−p1 < λ(1−p1)/(1+λ) ≤ λ/(1+λ)=0.2。

## 数字（原文）

Table 5（p.9，Qwen3.5-9B，ALE-CM）：Sparse S@1 0.25 / S@5 0.32；PPRS（per-turn 归一化，Δ Φ + 终局）S@1 0.29 / S@5 0.40；pooled 归一化 0.28 / 0.35；Direct additive 0.29 / 0.35；GPU-h/step 9.0（PPRS）对 16.7（Sparse）。

## 与仓库方法的关系

- FluxPO：**部分重叠**（目标、信号、机制：结果优先、telescoping/路径无关、精确 oracle）。不同：领域（非 ALFWorld）、保留 λΦ(s_T)、无 actor 度量、per-turn 归一化。
- 价值：它是“精确 oracle 势能在全失败组里恢复梯度”的直接实验证据（附录 B：192 个 rollout 终局奖励全 0，24 个组在 Φ 下均有方差）——与 FluxPO 的 all-fail 信号（188/293 组有信号，`BOUNDED_PILOT50_GLOBAL_MINIBATCH_FLUX.md`）同构。
