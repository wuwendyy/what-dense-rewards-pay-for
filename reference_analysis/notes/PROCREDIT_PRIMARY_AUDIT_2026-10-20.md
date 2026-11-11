# ProCredit (arXiv 2609.27532): primary-paper audit

Date: 2026-10-20 UTC。读法：本地 pdftotext 读原文 v3（2026-10-19）；官方代码：未找到链接/未读（unverified）。

## Bottom line

**与 FluxPO 的目标、粒度、信号类型、结果优先四项重叠；按“已被做过”处理。** 仓库里 FluxPO 剩下的只有 actor 度量恒等式、缺 oracle 退回、planner 精确距离与 placebo（见 `LITREVIEW_2026-10/FLUXPO.md`）。

## Sources and artifact identity

- Paper: arXiv:2609.27532v3, Alibaba Tongyi Lab 等；v3 于 2026-10-19。
- 环境：AppWorld（Test-Normal / Test-Challenge），第二环境 ToolSandbox（Table 2）；Qwen3.5 4B / 9B / 35B-A3B；每方法 3 个独立训练 run（p.7）。
- 官方代码：未核（unverified）。

## 核心更新式

- 进度 Φ_t：每个 turn 后重跑验收检查，通过比例（§3.2，p.5）；只含初始失败的检查，Φ_0=0；训练时才读。
- 进度奖励 r_t = c(Φ_t − Φ_{t−1})（Eq.4）；轨迹分 S = R + c(Φ_T − Φ_0)（Eq.5）；c=0.5，γ=1（p.7）。
- A_traj = (S_i − mean)/(std+ε)（Eq.6）；turn 回报 G_{i,t} = R_i + c(Φ_{i,T_i} − Φ_{i,t−1})（Eq.8）；A_turn = G − mean（任务内所有 turn 的均值，不除 std，Eq.9）；A = A_traj + A_turn（Eq.10）；A_t − A_{t+1} = r_t（Eq.11）。
- 声明：成功轨迹严格高于任何失败轨迹；可解时最优策略集合不变（附录 G，未读）。

## 数字（原文）

Table 1（p.7）Test-Normal，TGC：4B ProCredit 71.53±0.48，GRPO 66.32±1.27，DAPO 67.46±5.62，GRPO-Φ 65.40±4.12，GiGPO 64.53±3.78；9B 78.15±2.61 对 GRPO 72.79±0.96；35B 78.65±0.85 对 GRPO 75.00±0.61。Table 3（p.9）：turn 级 71.53 对 token 级 63.19（4B）；γ=0.95 时 4B 降到 68.48±2.53。

## 与仓库方法的关系

- FluxPO：**部分重叠**（目标/粒度/信号/机制）。差异：ProCredit 的进度项经 std 归一化与 return-to-go 进入，没有 `beta<1/2` 的 advantage 空间界；turn 项可能使成功/失败的逐 turn advantage 排序不再保证（unverified，需用其公式数值验证）。
- 对 FluxPO 的实验含义：它的 GRPO-Φ（轨迹级 outcome＋进度）并不优于 GRPO，增益来自 turn 级信用——FluxPO 必须以 ProCredit-turn 为强基线（FLUXPO.md E1）。
- 复现性：协议完整（c、γ、3 seed、基线齐全）；代码未核。
