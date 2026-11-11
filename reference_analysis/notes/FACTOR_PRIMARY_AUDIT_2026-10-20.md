# FACTOR (arXiv 2608.07118): primary-paper audit

Date: 2026-10-20 UTC。读法：本地 pdftotext 读原文（2026-08-07）§3、Table 1/2/4；官方代码：未核（unverified）。

## Bottom line

把 loss 聚合方式当作 credit 的一部分：action-mean surrogate 使“每个 action 在行为策略点的 surrogate 值恰等于其分得的 credit”，各 action 的 TD credit 经 telescoping 回到轨迹 advantage。与 FluxPO 的 actor 度量恒等式**部分重叠**，是仓库该项最近的先例；但 credit 来自学到的 value head（＋Monte Carlo 续写），不是精确 oracle，也没有 cycle 零和与 DP rank 全局分母。

## 核心更新式

- TAC：A⋆_{i,t} = r_{i,t} + Ṽ(x_{i,t+1}) − Ṽ(x_{i,t})，边界项调整使 Σ_t A⋆ = G_i − b_i = A^seq_i（Eq.4–6，p.3）。
- HTA/APM：token 分配为非负、均值为 1，不改变 action 级 credit；surrogate 取 action-mean（Eq.10，p.4）。
- 环境交互：Monte Carlo 续写使环境交互增加约 3.5×（子任务转述，未核页码）。

## 数字（原文）

Table 1（Qwen2.5-7B，3 seed）：FACTOR ALFWorld 92.0±0.5，WebShop 82.4±0.6，ScienceWorld 48.9±0.8；GRPO 75.4±1.2；GiGPO/HGPO 为引用值（不同协议）。Table 2（p.6）：token-mean FACTOR 90.3±0.9 对 action-mean 92.0±0.5；SERL-Repro 88.5 / 89.8。Table 4（p.7）：CreditShuffled −1.2（ALF），TokenShuffled −1.7（ALF）。

## 与仓库方法的关系

- FluxPO：部分重叠（actor 度量、守恒、shuffle 对照）。判定：FluxPO 的“度量修正”不能当作新点，需用 E4（FLUXPO.md）证明相对 action-mean 有增益，否则降级为清洁性质。
