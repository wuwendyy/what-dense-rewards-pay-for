# 研究设计（v2，取代 Project Hours 幻灯片中的实验设计）

状态：2026-11-11 起草。幻灯片和 `legacy_slides_era/RESEARCH_PLAN.md` 是第一版，其中的 arm 列表（A0–A7）过于朴素，只保留作历史参考。本文是当前依据。

## 1. 研究问题

小模型（≤4B）在多轮文本环境中做 critic-free RL（GRPO 族）时，**什么样的 progress 信号、以什么方式进入 advantage，才能稳定地提高 held-out 成功率而不被 hack？**

核心不是证明 FluxPO 更好，而是回答三件可检验的事：

1. **Estimator 轴**：progress 信号有哪些来源（精确 planner、无 planner 的估计、自监督估计、LLM 估计），各自的质量如何度量，质量与训练收益之间是什么关系。
2. **Coupling 轴**：同一个信号以不同方式并入 advantage（加性有界、乘性重分配、仅打破平局、reward 空间、终局势能、置信度加权），哪种对信号误差最不敏感。
3. **Scale 轴**：progress 项相对 outcome 项的强度（β、归一化、调度）如何影响收益与 hacking。这是在前两轴基础上的补充，不是重点。

FluxPO（`A = A_outcome + β·p`，β<1/2，cycle 安全）只是 coupling 轴上的一个格子。其主体已被 ProCredit、Tev、DARS 抢先（见 `reference_analysis/litreview/FLUXPO.md`），因此论文定位是**受控测量与新的 estimator/coupling 设计**，不是“新算法”。

## 2. 记号

- 轨迹 τ，状态序列 s_0…s_T，动作 a_t，转移 (s_t, a_t, s_{t+1})。
- 势函数 Φ(s)：越大越接近目标。转移进度 d_t = Φ(s_{t+1}) − Φ(s_t)。
- Exact：Φ = −h*(s)，h* 为 PDDL 规划器给出的最短路径长度。
- 组内（同一 prompt 的 G 条 rollout）outcome advantage A_out（GRPO 标准化）。

## 3. Estimator 族（本研究的主要创新空间）

分四类。每个 estimator 都在同一批 rollout 上与 h* 对照，所以可以先离线打分，再决定值得训练哪些。

| ID | Estimator | 需要什么 | 做法 | 预期弱点 |
|---|---|---|---|---|
| E0 | 无 | — | 仅 outcome（floor） | 全失败组 advantage 为 0 |
| E1 | **Exact planner** | PDDL 规划器 | Φ = −h*(s) | 慢，只适用有规划器的环境；本研究的“金标” |
| E2 | **Subgoal certificate** | 规则 | 旧工作的无 planner 证书，离线 98% precision / 26% recall（4,032,989 转移） | recall 低，漏掉大多数进展 |
| E3 | **Stage 规则** | 观测文本解析 | ALFWorld 的任务阶段：找到物体 → 拿起 → 加工（heat/clean/cool）→ 放置；Φ 为已完成阶段数，ScienceWorld 用环境自带分数 | 阶段粒度粗，阶段内无梯度 |
| E4 | **Hindsight 回溯距离** | 同组或回放缓冲里的成功轨迹 | 对成功轨迹，每个状态的 Φ = −(到成功剩余步数)；对新状态用状态键（归一化后的观测/库存/位置）在成功轨迹里最近邻查询，查不到则为 0 | 覆盖率依赖成功率；早期成功很少 |
| E5 | **组内状态价值（MC）** | 同组 rollout | Φ(s) = 经过该 anchor 状态的 rollout 的成功率（GiGPO/PGPO 方向） | 全失败组仍为 0；本研究要量化这一点 |
| E6 | **学出来的剩余步数回归器** | 成功轨迹 | 小回归头（冻结 backbone 的 embedding 上线性或两层 MLP）在线回归“到成功的剩余步数”；用 ensemble 的方差作不确定度 | 分布漂移；需要防自我强化 |
| E7 | **冻结 LLM 打分** | 本地 4B 模型（Babel 上无 API 开销） | 以 logprob 读出 P(“已接近完成” | 前缀)，对转移取差 | 与 2608.19760 的负面结论同类，必须过 shuffle 检验 |
| E8 | **Counterfactual rollout 价值** | 额外 rollout | 从 s_t 起 K 条短续写的成功率 | 贵；只在小子集上做，用来校准 E3–E7，不进正式训练 |
| N(σ) | **加噪 exact** | 同 E1 | 以受控 precision/recall 注入错误转移标签 | 用于剂量–响应曲线 |

设计要求：

- 所有 estimator 输出同一接口：`phi(state_trace) -> float` 与可选 `uncertainty`。coupling 不关心来源。
- 缺失处理统一：整条轨迹只要有一个状态无估计，该轨迹回退到 outcome-only（沿用 FluxPO 的 availability 规则）。E4/E6 另设“覆盖率”指标并记录。
- **离线估计质量指标**（Stage 0 产出，是论文的独立贡献）：转移级 sign agreement 与 Spearman 相关（对 h*）；progress 事件的 precision/recall；对 cycle 的零和违例量；跨 prompt 的校准曲线；覆盖率。

## 4. Coupling 族（如何并入 advantage）

| ID | 方式 | 公式（要点） | 动机 |
|---|---|---|---|
| C0 | 无 | A = A_out | floor |
| C1 | **加性有界（FluxPO）** | A = A_out + β·p，|p|≤1，β<½ | outcome 排序不被颠倒；cycle 零和 |
| C2 | **仅打破平局（tie-break）** | 仅在 outcome 相同的轨迹之间，用 progress 的组内排序产生 advantage；outcome 不同的对完全不动 | 旧分析显示 45.5% 的 step advantage 恰为 0、69% 的组回报相同；progress 只在 outcome 无信息处发挥作用，排序严格保序（BG-ProGPO 的方向，需推广） |
| C3 | **乘性重分配** | A_t = A_traj · (1 + γ·p_t̃)，均值为 1，符号不变 | 不引入新方向，只在轨迹内分配幅度（DeltaTTG/TASPO 方向） |
| C4 | **置信度加权加性** | β_t = β·c_t，c_t 来自 estimator 不确定度或离线校准的 precision | 噪声大时自动衰减，直接回应 Dark Room 崩溃 |
| C5 | **Reward 空间 return-to-go（ProCredit 式）** | r_t = c·ΔΦ_t，经标准化后做 return-to-go | 已发表基线 |
| C6 | **终局势能（Tev 式）** | R = 1[success] + λΦ(s_T) | 已发表基线 |
| C7 | **State 分组（GiGPO）** | anchor-state 分组的 step advantage | 已发表基线 |
| C8 | **混合：C2 + C1** | 全失败/同回报组用 tie-break，混合组用小 β 加性 | 待测 |

需要特别回答的问题：**在全失败组（A_out≡0）里，progress 是唯一信号，它的质量决定一切；在混合组里，它只是修饰。** 因此每个 coupling 都要分别报告在 all-fail 组、mixed 组、all-success 组内的贡献。

## 5. Scale 轴（补充）

- β ∈ {0, 0.1, 0.25, 0.4, 0.5, 0.75}（含 β≥½，检验间隔界失效）。
- 归一化：不归一、按组 std、按 batch。记录 progress 项与 outcome 项的 advantage 幅度比。
- 调度：常数、线性退火到 0、按近期成功率自适应。
- 每个 baseline（C5、C6、C7）也要各自调它的强度（c、λ），否则比较不公平。

## 6. Placebo 与控制

对每个“真”signal，配套：

- sum-preserving semantic shuffle（保持 ΔΦ 多重集，破坏对齐）；
- marginal-matched shuffle（2608.19760 式）；
- chronological-turn（仅位置）；
- 随机同分布噪声；
- 长度奖励（每步常数），检验是否只是在奖励“更长”或“更短”。

判定规则沿用：真信号必须在配对区间下界 >0 地胜过全部 placebo，才称“信号内容有效”。

## 7. 阶段化实验（取代“4 个 arm × 3 seed”）

**Stage 0 — 离线 estimator 审计（零训练成本）**
对存档 rollout（`reference_analysis` 里有说明；需从原集群取回或在 Babel 上用基础模型重新采样一批）计算 E1–E7 与 h* 的一致性指标。产出：估计质量表、覆盖率、cycle 零和违例量。据此淘汰明显无效的 estimator，决定进入训练的集合。

**Stage 1 — 小模型筛选（1.5B，短程）**
Qwen2.5-1.5B-Instruct，约 30 步，同一批 prompt 和初始化，多 estimator × 少数 coupling 的**部分因子设计**（不做全笛卡尔积）。指标除成功率外，重点看早期 dynamics：all-fail 组比例、零 advantage 比例、熵、响应长度、invalid-action 率、progress 项幅度比。目的是淘汰，不是下结论。dev 判断只用 train 内留出的 prompt 或 `valid_seen`，**不读 sealed `valid_unseen`**。

**Stage 2 — 确认（3B / 4B，≥3 seed）**
Stage 1 留下的 3–4 个组合，加 A0（outcome-only）、C5、C6、C7 基线，以及对应 placebo。预注册 endpoint、step、split、判定规则后再启动。

**Stage 3 — 剂量–响应与 hacking**
加噪 exact N(σ) 扫 precision/recall，画“估计质量 → 训练收益”曲线，检验 Stage 0 的离线质量指标能否预测训练收益。移除 guard（无 cycle 守护、β≥½、reward 空间耦合）看 hacking 指标。

**Stage 4 — 泛化**
ScienceWorld（环境自带分数作 E1 的对应物，同时测 E3/E4/E6/E7）、Sokoban（BFS 精确距离，廉价 hacking 试验场）。若可行再看 WebShop（只能用估计型 signal，是估计方案的真实用武之地）。

## 8. 指标

沿用 `legacy_slides_era/RESEARCH_PLAN.md` §4.4（primary：sealed `valid_unseen` 成功率，按 game 配对 bootstrap；hacking：cycle mass、重复状态率、回溯率、等成功长度膨胀、proxy-vs-true gap、invalid-action 率；dynamics：见上）。新增：

- 每个 estimator 的**覆盖率**与回退比例；
- all-fail / mixed / all-success 三类组中各自的 progress 贡献；
- estimator 离线质量与训练收益的相关（Stage 3 的主图）。

## 9. 诚信规则（沿用）

- 预注册先于训练；sealed 结果在冻结前不读 success/reward/validation。
- 每个 run 启动即断言 rollout 多样性（旧 seed-1 事故：per-request sampler seed 让 8 条 rollout 完全相同）。
- 三个评测集重叠 97.9–99.1%，不当作独立复现。
- 种子级数字与合并数字并列报告；负结果同等篇幅。

## 10. 与课程交付的对应

poster：2026-12-01（计划日期）；报告：ACL 格式 6–9 页，截止日待 Canvas 确认。课程重视负结果与分析深度。Stage 0 的 estimator 质量审计和 Stage 3 的剂量–响应，即便训练收益不显著，也构成完整结果。
