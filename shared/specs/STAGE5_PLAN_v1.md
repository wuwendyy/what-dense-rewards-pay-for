# Stage 5 计划 v1：2025–26 credit assignment / process reward 方法的筛选、融合创新与验证

日期：2026-11-28。状态：**计划，待 Wendy 确认后才提交任何训练。**

## 0. 原则（按 Wendy 11/28 要求）

1. 不再跑 placebo / shuffle 这类没有算法创新的对照。
2. 先单 seed 筛选不同算法（2025–26 的方法作 baseline，加上我们在它们之上的融合新方法）。只有效果好的才做多 seed 显著性验证。
3. 每个方法都做训练过程分析（dynamics），并对效果好的方法做质量分析：它们强化了什么行为 pattern。
4. 所有新实验都全程记到 WandB（项目 `fluxpo-babel`）。已有的 Stage 0–4 也补传上去。
5. 只用小模型：Qwen2.5-1.5B-Instruct；ALFWorld；verl-agent。不在 H100 上跑（D18）。
6. 与组员不重复：我做"无 critic 的 advantage / credit 构造"这一族；组员做"学出来的 process reward 与 critic"这一族（见 `TEAMMATE_TRACK_v1.md`）。

## 1. 已清理的排队任务（11/28）

| 取消的任务 | 理由 |
|---|---|
| E1~shuffle s3 | placebo，无算法创新 |
| E2·C1、E3·C8、E3·C5(.25)、E3·C6(.1) 的补 seed | Stage 1/2 证明无效，不值得多 seed |
| WebShop seed 1（6 个） | W3 与 chrono 对照无差别，复制无效方法 |
| 3B 确认（8 个，每个 4 GPU） | 老方法换模型。一条命令可重交，等新方法有赢家后再说 |
| 无效方法的 eval | 同上 |

保留的有：GiGPO(.5) s1 的 eval（有效方法），以及 autopilot。

## 2. 文献全景：2025–26 方法分族，以及谁来跑

来源：`agentic_rl/AGENTIC_RL_PROCESS_REWARD_全景.md`（38 个方法），以及 litreview（2026-07→10，204 篇新条目）中 7 篇方法原文的公式抽取。
ALFWorld 1.5B 的数字来自各论文 Table 1，训练约 150–300 次更新。

| 族 | 方法（arXiv） | ALFWorld 1.5B 报告值 | 谁跑 |
|---|---|---|---|
| A. 状态/锚点分组的 step credit | GiGPO (2505.10978) 86.7；**GRAFT** (2609.28963) **97.4**；**MVPO** (2609.37111) 91.1；**TRCA** (2608.16156) 92.0；PGPO (2609.02236，只有摘要)；HGPO；GraphGPO 92.7 | 见左 | **我** |
| B. 可验证进度势能 | ProCredit (2609.27532)；Tev (2610.18868)；DARS；MileGPO；ADMIRE | 已有 C5/C6 | 我（已跑，作参照） |
| C. 不确定性 / 粒度自适应 | **GACA** (2609.12424) **96.9**；EMPG (2025)；AT²PO 熵引导 | 见左 | **我** |
| D. 轨迹内重加权 / 归一化 | **BATON** (2609.19830)：GRPO→85.6、GiGPO→94.1（TMN 单独 90.7）；DeltaTTG（=C3）；TASPO | 见左 | **我**（只做 TMN；BFA 需要反事实采样，太贵） |
| E. loss / ratio 层面 | **DAPO** (2503.14476)；GSPO (2507.18071)；Dr.GRPO；FACTOR action-mean | — | **我**（DAPO 必跑，其余可选） |
| F. 学出来 / 隐式 PRM | PRIME；iStar；**SPA-RL** (2505.20732，有代码，含 ALFWorld)；AgentPRM；RLAnything；TIPS | — | **组员** |
| G. turn 级 critic | **Turn-PPO** (2512.17008)；SWEET-RL（非对称 critic）；PACT；VETTA | — | **组员** |
| H. 树 / 分叉 rollout | Tree-GRPO；AT²PO；ARPO | — | 不跑（rollout 基础设施改动太大） |
| I. 分层 | HiPER（ALFWorld 97.4）；HCAPO；STEP-HRL | — | 不跑（需要改 agent 结构） |

## 3. 第一波：单 seed 筛选（seed 0，30 步）

设置与 Stage 1 完全一致：16 个 prompt × 8 条 rollout；dev 在第 10/20/30 步评估；第 30 步跑 valid_seen 和 train-probe。
Stage 1 的 C0、E3·C1、GiGPO(1)、E3·C5、E3·C6 用的是同一 seed、同一步数，**直接复用为参照，不重跑**。

### 3a. 2025–26 baseline（按原文公式复现，标 "-style" 的地方说明了偏离）

| # | 方法 | 我们的实现要点 |
|---|---|---|
| B1 | **GRAFT** | 同组 rollout 按 env 状态 hash 合并成图；用经验转移概率做 Bellman 迭代（γ=.99），成功终点 V=1；A_t=γV(s_{t+1})−V(s_t)，graph-GAE λ=.95；按节点出边组归一化 |
| B2 | **GACA** | 在 GiGPO 的 A^E、A^S 上做 per-step 凸组合 λ_t=min{λ0(1+α·c_t),1}，c_t=NLL_t/轨迹均值 NLL；λ0=α=.5 |
| B3 | **MVPO-style** | 锚点组有信息时用 GiGPO 的 anchor credit；锚点组退化（std≈0）时用里程碑势能差；单例组记 0。A=A_epi+.5·A_route。里程碑用 E3 的阶段（原文的里程碑向量在 ALFWorld 上即为子目标完成） |
| B4 | **TRCA-style** | rubric = E3 阶段条目加无效动作项；coverage 取历史最大值，所以重复达成只算一次；breakthrough 奖励 λ=.8；context 分组的 step advantage 加 episode advantage |
| B5 | **BATON-TMN + GiGPO** | 每条轨迹等权（q_i=1/B），不再按 token 数加权 |
| B6 | **DAPO** | clip-higher（.2/.28）、token-level loss、dynamic sampling（过滤全对或全错的组），advantage 用 C0 |
| B7（可选） | GSPO 或 PGPO-style | PGPO 只有摘要，保真度低；GSPO 是 loss 层面的方法 |

### 3b. 我们的融合新方法（建立在上面的 baseline 和本项目已证实的发现上）

本项目已证实的发现：
- E3·C1 在封存集上显著优于 C0 和 shuffle（H1a/H1b）；
- 分组类方法（GiGPO/GRAFT/E5）在全失败组里没有信号，而 1.5B 下全失败组占 65–72%（Stage 0）；
- C5/C6 有效，但约 46% 的 credit 符号是反的，主要在惩罚绕圈（Stage 2 动态分析）。

| # | 新方法 | 想法 |
|---|---|---|
| N1 | **GRAFT-E3** | 图 Bellman 值 + E3 先验。到不了成功终点的节点（全失败组）不再是 V=0，而是用 E3 阶段势能作先验。这正好补上分组类方法最大的盲区 |
| N2 | **GACA-gated FluxPO** | E3·C1 的进度项按策略不确定性门控：把 credit 给在决策点（NLL 高的地方），不给例行动作。β·g_t<½，保留 outcome 排序 |
| N3 | **GiGPO + E3·C1 + TMN** | 最强的分组 baseline + 已证实的进度项 + 轨迹等权 |
| N4 | **E3·C1 + 反绕圈项** | 直接检验"C5/C6 靠惩罚绕圈起作用"这个机制假设。如果一个显式的回访惩罚就能复现 C6 的收益，这本身就是机制结论，也是更简单的方法 |
| N5 | **C6 终局势能 + C1 逐步项** | 把 Stage 2 最好的耦合（C6）和唯一符号忠实的耦合（C1）融合 |
| N6 | **E3-max（coverage）· C1** | 借 TRCA 的历史最大值，修掉 E3 离开目标位置就掉分的抖动。代价最低的估计器改进 |

第一波共 12–13 个 run，每个 2 GPU，单个用户上限 24 GPU，所以基本同一轮跑完。每个约 8–10 小时，加排队时间。

## 4. 第二波：只对有效的做多 seed 显著性验证

- **入选规则：** 第一波按 valid_seen@30（140 局 × 4 次，比 dev 精确）对 C0 的配对差排序，取前 3，再加上任何与第 1 名相差在 1 个 SE 以内的融合新方法。
- **设置：** seed 1–3，50 步，与 Stage 2 相同。Stage 2 已有的 C0、E3·C1、GiGPO(1)、E3·C6 的 3 seed 直接复用为对照。
- **统计：** game-paired bootstrap（合并 seed，同时给出 seed 级差值），Holm 校正。终点为 valid_seen 和**封存的 valid_unseen**。新的 `PREREG_v2.md` 必须在任何新 run 的封存评测之前提交，沿用 PREREG_v1 §5 的封存流程。

## 5. 监控与分析（每个 run 都做）

- **WandB：** run id = run 名，被抢占重排后续写同一个 WandB run。记录 verl 的全部 console 指标，加上 fx 层指标：credit fidelity、cycle mass、proxy−true gap、零 advantage 率、组构成。新方法另加：
  - 图覆盖率，以及能到达成功的节点比例（GRAFT）；
  - λ_t 分布（GACA）；
  - 锚点组退化率和路由份额（MVPO）；
  - 回访惩罚质量（N4）。
- **训练动态：** 沿用 `analysis.dynamics`，记早期与后期的变化，以及早期指标对终点的预测力。
- **质量分析：** 先对 Stage 2 已证实有效的 E3·C1、E3·C6、GiGPO 做，第二波出结果后再做新赢家。看这些方面：
  - 动作类型分布的变化；
  - 子目标顺序（找→拿→加工→放）是否更规整；
  - 找到目标物体所用步数与 h* 之比；
  - 回访 / 绕圈和 "Nothing happens" 的比例；
  - 无效格式的比例；
  - think 文本长度和内容。

  方法上：在"该方法成功而 C0 失败"的同一批 game 上做配对比较；比较同一 run 训练早期和后期的轨迹，看哪些行为被强化；附 casebook，给出具体轨迹例子。

## 6. 时间表（ET）

| 时间 | 事 |
|---|---|
| 11/28 确认后 0–5 小时 | 实现 B1–B6、N1–N6，单元测试，接好 WandB；补传 Stage 0–4 到 WandB；开始质量分析（不占 GPU） |
| 11/28 确认后约 5 小时 | 提交第一波（12–13 个 run） |
| 11/29 | 第一波出结果（取决于排队）；提交 PREREG_v2；提交第二波（约 9 个 run） |
| 11/30 | 第二波训练和封存评测；解封、统计、质量分析 |
| 12/01 | poster |

**风险：**
- 排队可能让第二波赶不上 12/01，到时第一波的筛选结果仍然可以上 poster，并标为单 seed。
- 我们 30–50 步的预算远小于论文的 150–300 次更新，测到的是早期学习效率。排名在收敛时可能不同，这一点要写进结论。

## 7. 需要 Wendy 确认

1. 这 12–13 个 arm 是否同意（可删可换）。
2. 第一波和第二波结果晚于 11/29 冻结，是否作为"冻结后补充"上 poster。
3. 组员的写入分区和 run 前缀（建议见 `TEAMMATE_TRACK_v1.md`）。
