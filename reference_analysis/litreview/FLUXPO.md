# FLUXPO — 近似工作、撞车判定与定位改写

日期：2026-10-20　截止点：2026-07-28　范围：此后的论文/预印本/投稿/实现

## 0. FluxPO 指的是什么（依据）

仓库里没有一份以 "FluxPO" 命名的设计文档。依据如下，未补全任何设计：

| 证据 | 位置 | 说明 |
|---|---|---|
| 名称更新记录 | `sources/resume/resume/PROVENANCE.md` 第 171 行 | 2026-09-27 起，简历中把原 `LexiFlux`（`LexiFlux-GRPO`）的展示名改为 `FluxPO`；“实验与数值不变”。 |
| 简历条目 | `sources/resume/resume/research_2026.tex:121-127` | `FluxPO: Potential-Flux Policy Optimization for Agentic RL`；Qwen2.5-3B-Instruct、ALFWorld、veRL。 |
| 设计与实验 | `notes/LEXIFLUX_GRPO_2026-07-27.md`；`notes/LEXIFLUX_MATCHED_BETA0_SEED1_SAMPLERFIX_PROTOCOL_2026-07-28.md`；`reports/BOUNDED_PILOT50_GLOBAL_MINIBATCH_FLUX.md` | 更新式 `A = A_outcome + beta·p`；离线 loss 度量审计。 |
| 实现 | `harness/agentic_regret_algo.py`（`flux_potential_scale`，约第 1057 行） | 代码内变量名含 flux。 |

因此本文把 **FluxPO ≡ LexiFlux-GRPO**。`IDEAS_AGENTIC.md` 中没有 flux 字样，`work_log` 与 sessions 归档里未检出 "fluxpo" 字符串（`grep` 全库，仅简历文件与 flux 相关的 harness/reports 命中）。

已记录的证据（均为此前的记录，本次未新增任何实验，也未读取任何 sealed 实验的 success/reward/validation）：封存 valid_unseen 合并结果 122/268=45.52%（FluxPO）对 86/268=32.09%（matched outcome-only GRPO），两个 seed 单独为 +20.2 与 +6.7 pp（出处：`PROVENANCE.md` 第 176、191 行）。单环境（ALFWorld）、单模型（Qwen2.5-3B-Instruct）、两个 seed；对 chronological-turn 控制的区间跨 0（`LEXIFLUX_GRPO` 头部）。证据等级：candidate，未过“强基线”门。

## 1. 结论（先行）

1. **FluxPO 的主体已被抢先。** “环境状态 potential 的 per-turn 差分 + 终局结果优先 + 成功轨迹严格高于失败轨迹 + 回到同一状态不净赚”这一组合，在窗口内已有两篇同构工作：
   - **ProCredit**（2609.27532，Alibaba Tongyi；AppWorld，3 seed，3 个规模）；
   - **Tev / PPRS**（2610.18868，Adobe；精确隐藏 oracle 势能，路径无关）。
   另有 **DARS**（2610.01207）在 ALFWorld 上给出 κ=1 时 telescoping、回到同一势能不增加 shaping 回报的明确表述。
   判定：目标、粒度、信号类型、outcome 优先、telescoping 五项**均按“已被做过”处理**。
2. **FluxPO 仍可主张的只剩三件窄事**：(a) 以 actor 实际同步 global-minibatch token 分母（含 DP padding copies）定义的 cycle 零质量恒等式，以及它对 `A_outcome + beta·p` 在 advantage 空间的 success–failure 间隔界 `1−2beta`；(b) 整条轨迹缺 oracle 即关闭 process 的缺失处理；(c) 在 ALFWorld 上用 **PDDL 规划器的精确最短路距离** 作为 potential，并配套 semantic-shuffle 安慰剂。(a) 与 FACTOR（2608.07118）的“按 action 的 surrogate 等于分配的 credit”**部分重叠**，需要把差异做成实验而不是文字。
3. **不能再写**：“新的 potential-based 过程信用”“outcome-priority 的 dense credit”“cycle-safe shaping”作为创新点。简历此前已用 “Built and evaluated”（`PROVENANCE.md` 第 197 行，BEACON 已占），这条边界现在多了 ProCredit、Tev、DARS。
4. **最大的方法风险不是撞车，而是强基线缺失**：ProCredit 的 Table 1 里 GRPO-Φ（outcome + 进度，轨迹级）与 GiGPO 在 4B 上并不优于 GRPO，而 turn 级 ProCredit 才有增益；FluxPO 对 chronological-turn 的区间已经跨 0。必须补 “ProCredit 式 turn 级 ΔΦ return-to-go（同一 h* oracle）” 与 “Tev 式 reward 空间 PPRS” 两个 matched 基线，否则 +13 pp 只证明“比 outcome-only GRPO 好”。
5. 两篇测量类论文对“dense 信用有效”这一前提给出反向证据，必须在相关工作中处理：2608.19760（ALFWorld，三种学出来的 step 信用都不优于边际匹配的 shuffle，Table 1，第 5 页）；2609.02417（τ²-bench/BFCL，均匀铺开的 dense 奖励胜过稀疏；把同样的优势集中到特定 turn 同样有害）。它们针对的是**学出来的/LLM 打分的**信号；FluxPO 用精确 planner，不在其靶心，但同样需要 placebo 对照来证明信号内容而非位置在起作用。

## 2. 特征指纹

| 项 | 内容 |
|---|---|
| 目标/更新式 | critic-free GRPO；`A_a = A_outcome + beta·p_a`，`0≤beta<1/2`；`d_a = h*(s_a) − h*(s'_a)`；`p_a = L_x·d_a / (H_x·w_a)`，`w_a` 为 actor 的 synchronized global-minibatch token 质量（折叠 padding copies）。 |
| 粒度 | 每个 (s,a,s') transition / turn；整条轨迹全部有 oracle 才启用，否则整条退回 outcome-only。 |
| 改动的信号 | 仅 advantage 构造 + actor token 聚合；无 critic / PRM / 额外 rollout。 |
| 场景 | ALFWorld 类文本环境，有精确 planner（最短路 h*）。 |
| 与 GRPO/GiGPO 差异 | 不做 state 分组 baseline；dense 项是 potential flux，有界且结果优先；不做 episode+step 两级归一化相加。 |
| 稳定性机制 | outcome 间隔 ≥ `1−2beta`；完整 state cycle 在 actor scalar measure 下 `Σ w_a p_a = 0`；缺 oracle 整条关闭。 |
| 证据 | 见第 0 节：单环境、两个 seed、封存 valid_unseen；对 beta=0 与 chronological-turn 区间含零。 |

## 3. 近似工作表（按重叠度排序）

判定词：**完全撞车** / **部分重叠** / **互补** / **无关**。“读到”列：原文（本地 pdftotext，页码为 PDF 页）/ 代码 / 仅摘要。撞车一律按“已被做过”处理。

| # | 论文 | 判定 | 重叠在哪一项 | 不重叠 | 数字出处 | 读到 |
|---|---|---|---|---|---|---|
| 1 | **ProCredit**（2609.27532 v3，2026-10-19）| **部分重叠（目标/粒度/信号/机制四项已被做过）** | 目标：轨迹分 `S = R + c(Φ_T−Φ_0)`，“成功严格高于任何失败”（Eq.5，p.5）；粒度：turn 级奖励 `r_t = c(Φ_t−Φ_{t−1})`，`A_t − A_{t+1} = r_t`（Eq.4/11，p.5–6）；信号：每 turn 重跑验收检查得到的可验证进度，训练时才读；机制：telescoping，只有 Φ_T、Φ_0 决定总分。 | 进度项在 reward 空间、经 std 归一化和 return-to-go 进入；无 `beta<1/2` 的 advantage 空间有界项；无 actor 度量/DP copies；环境是 AppWorld，信号是验收检查而非 planner 距离；无缺 oracle 退回规则；无 placebo。 | Table 1（p.7）Test-Normal 4B TGC：ProCredit 71.53±0.48，GRPO 66.32±1.27，GRPO-Φ 65.40±4.12，GiGPO 64.53±3.78（3 seed）；Table 3（p.9）turn 级 vs token 级 71.53 vs 63.19（4B）。 | 原文 |
| 2 | **Tev / PPRS**（2610.18868 v1，2026-10-13）| **部分重叠（目标/信号/机制）** | 目标：`R = 1[pass] + λΦ(s_T)`，λ=0.25（Eq.4，p.6），任一通过得 `1+λ`，高于任一失败，“无 rollout 因拿完成度换部分进度而得奖”；信号：隐藏正确世界生成的**精确、确定性**势能 Φ，锚定 Φ(s0)=0、单调、回退时下降（§3.2，p.5–6）；机制：路径无关——到达同一工作区状态的不同路线得同一奖励（p.6）。附录 B（p.32）给出“期望下可能偏好成功率更低策略”的条件 `p2−p1 < λ/(1+λ)=0.2`。 | 终局势能 `Φ(s_T)` 保留（刻意不零化，作者声明不是 PBRS 不变）；环境为计算/数学科学任务与 Terminal-Bench，不是 ALFWorld；无 actor 度量；per-turn 归一化。 | Table 5（p.9，Qwen3.5-9B）：Sparse S@1 0.25，PPRS per-turn S@1 0.29，pooled-norm 0.28，Direct additive 0.29；seed 数 unverified。 | 原文（节选）|
| 3 | **DARS**（2610.01207 v1，2026-10-01，有代码 `judgerl/rewards/dars.py`）| **部分重叠（场景/机制）** | 场景：ALFWorld、WebShop、GiGPO 之上；机制：κ=1 时无折扣奖励和 telescoping 为 ρΦ(T)，“回到同一势能不能增加总 shaping 回报”（p.6）。 | 信号为 LLM/蒸馏标注器标出的依赖图谓词，不是精确 oracle；部署用 κ=0.3，作者明说不主张 policy invariance；无 outcome 间隔界。 | Table 1（p.7）；个别配置单 seed（待核）。 | 原文节选 + 代码 |
| 4 | **FACTOR**（2608.07118，2026-08-07）| **部分重叠（actor 度量/守恒）** | 机制：action-mean surrogate 使“每个 action 的 surrogate 等于其分得 credit”，各 action credit telescoping 回轨迹 advantage（Eq.5/6/10，p.3–4）；有 CreditShuffled/TokenShuffled 对照（Table 4，p.7）。 | credit 来自学到的 value head（+Monte Carlo 续写，约 3.5× 环境交互，二手）；无 exact oracle、无 cycle 零和、无 DP rank 全局分母、无 outcome 间隔界。 | Table 2（p.6）ALFWorld：action-mean FACTOR 92.0±0.5 vs token-mean 90.3±0.9；SERL-Repro 89.8 vs 88.5；Table 4（p.7）CreditShuffled −1.2（ALF）。3 seed。 | 原文 |
| 5 | **PGPO**（2609.02236，2026-09-02）| **部分重叠（信号形式/粒度）** | 信号：状态势能 `Φ` 之差 `δ_t = γΦ(s̃_n) − Φ(s̃_m)`（Eq.6–7，p.5），加到 GiGPO 的 step advantage 上（Eq.11）。 | 势能是 anchor-state 组内回报的**经验估计**，不是 oracle；组内 z-score，singleton 为 0（p.5）；无结果优先界；作者明说不是 PBRS 不变。 | Table 1（p.7）ALFWorld Qwen2.5-1.5B Seen/Unseen：PGPO 93.03/88.73，GiGPO 90.16/84.76，HGPO 92.77/90.16；Table 2（p.7）：仅 Aϕ 80.33/74.41，仅 AS 89.71/83.65。 | 原文 |
| 6 | **DeltaTTG**（2610.17666，有代码）| 部分重叠（机制） | 结果 advantage 决定方向，进度仅重分配幅度；token 乘子使轨迹 token-mean=1；学到的 meter 缺失时退回原 advantage。 | 无加性 `beta·p`；学出来的 token-to-go meter；无分离界。 | 数字 unverified。 | 摘要 + 代码（credit/progress.py、step.py、token.py，与论文 Eq.8–11 一致）|
| 7 | **TASPO**（2608.31077 v2）| 部分重叠（机制：守恒/有界） | 正的、有界、均值为 1 的权重重加权原 advantage，保持符号与轨迹均值（摘要、Eq.1）。 | 信号为 OPSD 特权信息似然，不是环境势能。 | Table 1（p.7）ALFWorld Qwen2.5-3B Avg：TASPO 86.3，GRPO 74.2，SDAR 84.4。 | 原文 |
| 8 | GraphHCA（2609.35084）、MVPO（2609.37111）、MileGPO（2608.19803）、SWE-MILE（2609.32631）、VICT（2608.28128）、WPM（2610.09560）、TRCA（2608.16156）| 部分重叠/互补 | 分别占：closed-form telescoping 与 cycle-safe 不动点；loop 统计惩罚；milestone/trap 有界势能增量；测试状态对齐势能；证据不足则退回基础 advantage；LLM 评估的进度势能；max-over-history 覆盖使重复满足只计一次。 | 信号均为学出来/经验估计/LLM 打分，不是 planner 精确距离。 | 仅摘要或子任务摘要读取，数字 unverified。 | 摘要 |
| 8b | **BATON / Dual-Axis PO**（2609.19830）| 部分重叠（loss 度量） | Trajectory Mass Normalization：每条完整轨迹获得相等优化权重，即 loss 聚合/分母改动，可叠在 GRPO 与 GiGPO 上。 | 信号为反馈条件后验归因；无 cycle 零和、无 outcome 间隔界。 | 摘要页，无数字，unverified。 | 摘要 |
| 9 | 2608.19760（Credit Without Ground Truth）| 互补（方法学） | 在 ALFWorld 上用 replay 地面真值审计三类 step 信用，均不优于 **marginal-matched shuffle**；7 臂训练无一可靠优于未训练策略。 | 不是方法论文。 | Table 1（p.5）、Table 5。 | 原文节选 |
| 10 | 2609.02417（Coverage, Not Targeting）| 互补（反证） | τ²-bench 上均匀 dense 奖励胜稀疏；集中到特定 turn 同样有害。 | 非 ALFWorld，非 planner 信号。 | 摘要级。 | 摘要 |

## 4. FluxPO 仍独有的部分

只列在本次检索范围内未找到先例的项；“未找到”不等于不存在（见 COVERAGE.md 的局限）：

1. **advantage 空间的 actor 度量零和恒等式**：`Σ_{a∈cycle} w_a p_a = 0`，其中 `w_a` 由跨 DP rank 的同步 global-minibatch token 分母并折叠 padding copies 得到。离线审计（`reports/BOUNDED_PILOT50_GLOBAL_MINIBATCH_FLUX.md`）显示：real flux 在 progress/shuffled 两个 run 上完整 cycle 的最大绝对质量为 0.00000000，而“旧版 whole-update global-token”公式有 6422 / 6089 个非零 cycle，shuffled flux 有 23692 / 23437 个。这是**测量**，不是训练结果。ProCredit/Tev/DARS 的 telescoping 在 reward 空间成立，经 std 归一化、return-to-go 与 token 聚合后不再保证——DARS 自己也承认（p.6）。
2. **整条轨迹缺 oracle 即关闭 process 项**（防 availability hacking）；FACTOR/VICT/DeltaTTG 有“退回”机制，但粒度与触发条件不同，尚无同形规则。
3. **精确 PDDL planner 距离作为 potential，并与 planner-free subgoal certificate 的 offline 校准配套**（98% precision / 26% recall，4,032,989 transitions，`PROGRESS_DETECTOR_AUDIT_2026-08-08.md` §1.1）。
4. **sum-preserving 的 semantic-shuffle 安慰剂**（保持 delta 多集合、破坏 action/state 对齐）：2608.19760 与 FACTOR 都有 shuffle 类对照，因此只有“用在精确 oracle 信号上、并保持 actor 度量不变”这一点是新的。

## 5. 被抢先的部分

| FluxPO 的主张 | 抢先者 |
|---|---|
| outcome + potential 差分，成功严格高于失败 | ProCredit Eq.5（p.5）；Tev Eq.4（p.6） |
| turn 级 potential-difference 信用 | ProCredit Eq.4/11；PGPO Eq.7；GraphHCA；MileGPO |
| 精确/可验证（非学习）的环境进度信号 | Tev §3.2（精确、确定、锚定、单调）；ProCredit §3.2（验收检查） |
| 回到同一状态不净赚 / telescoping | DARS（κ=1，p.6）；Tev（路径无关，p.6）；ProCredit（只依赖 Φ_T、Φ_0）；TRCA（max-over-history） |
| 保持 outcome 方向、只重分配幅度 | DeltaTTG；TASPO；OAR/CW-GRPO（此前已记） |
| 缺证据时退回 outcome-only | VICT；DeltaTTG |
| action 级 surrogate 与分配 credit 一致 | FACTOR |
| 有害性/无益性的审计方法学（shuffle 对照） | 2608.19760；FACTOR Table 4 |

## 6. 建议的定位改写

- 从“新的 potential-flux 过程信用算法”改为：**“在精确 planner 信号下，对 advantage 空间的 outcome 优先、cycle 安全 shaping 做受控测量，并给出 actor 度量层面的可验证恒等式与消融”**。贡献写成三件可检验的事：恒等式在真实分布式 actor 下是否成立（已有离线数）；该恒等式是否带来训练收益（需对照）；信号内容 vs 位置的 placebo 结果。
- 相关工作里必须并列 ProCredit、Tev、DARS，并**明说** potential 差分 + 结果优先是它们的设计，FluxPO 的差异是第 4 节四项。
- 简历/材料措辞维持 “Built and evaluated”；不写 “Designed a new”。（简历已冻结，此处仅提醒，不做修改。）

## 7. 需补的 baseline 与对比实验

统一设置：Qwen2.5-3B-Instruct、ALFWorld、veRL、与已有 FluxPO 臂相同的训练预算与封存评测协议；≥3 个训练 seed；成本单位 **1 run = 一次现有 step-50 单臂训练**（绝对 GPU 小时未在本次核实，需从 work_log 补）。

| # | 实验 | 假设 | 改动点 | 判据 | 成本 |
|---|---|---|---|---|---|
| E1 | **ProCredit-turn（同 h* oracle）** | FluxPO 的增益主要来自 turn 级 ΔΦ 的 return-to-go，而非有界/度量机制 | 用同一 `h*` 做 `Φ=−h*`，实现 Eq.4–11（`A=A_traj+A_turn`，γ=1，c 取 0.5 作默认并扫 2 个值） | FluxPO − E1 在 3 seed 配对差的 95% 区间下界 >0 才可称“超出 ProCredit”；否则按已被做过处理 | 3 seed × 1 臂 = 3 runs |
| E2 | **Tev-PPRS（reward 空间）** | 路径无关的 `R=1[pass]+λΦ(s_T)`（λ=0.25）足以拿到同样收益 | 在 reward 里加 `λ·Φ(s_T)`，用标准 GRPO 归一化，不加 per-turn 项 | 同 E1 | 3 runs |
| E3 | **GiGPO（matched 预算）** | FluxPO 优于 anchor-state 分组 | 仓库已有 GiGPO 复现条目（`reports/gigpo_reproduction_assignments.tsv`）；补同预算、同评测 | 同 E1；同时报告 GiGPO 与 FluxPO 的 invalid-action 率 | 3 runs（若已有 seed 可复用） |
| E4 | **action-mean vs token-mean vs 全局分母**（FACTOR 式消融） | actor 度量修正本身有训练收益 | 同一 FluxPO，分别用 token-mean、FACTOR 的 action-mean、现有 global-minibatch 分母 | 三者 success 差 <1 个配对标准误则判“度量修正仅为清洁性质，无训练收益”，并在稿中降级 | 3 臂 × 3 seed = 9 runs |
| E5 | **marginal-matched shuffle 安慰剂（2608.19760 式）** | 信号内容而非位置/幅度在起作用 | 在 sum-preserving semantic shuffle 之外，加 2608.19760 的 marginal-matched shuffle；每 seed 同步 | real 对两种 shuffle 的配对差均 >0 | 3 seed × 1 臂 = 3 runs（real 臂复用） |
| E6 | **第二环境** | 结论不依赖 ALFWorld | 有 exact oracle 的 ScienceWorld（`IDEAS_AGENTIC.md` 记载已跑通）；沿用 E1–E3 中最强的两个基线 | FluxPO 与最强基线的差在第二环境同号 | 约 E1–E3 的一半 |
| E7 | **beta 与 cycle 压力测试** | 间隔界 `1−2beta` 在训练中确实防止 outcome 颠倒 | 记录 success/failure 轨迹 advantage 间隔的最小值与 repeated-state 率，对照 E1 的 turn 项 | FluxPO 的最小间隔 ≥ `1−2beta`，且 E1 出现违反（若 E1 也不违反，则该界无增益） | 随 E1/E2 免费 |

## 8. 检索记录（摘要）

FLUXPO 专项共 55 组查询（A 组 39，B 组 16，含 21 条 WebSearch、18 条 arXiv API 倒序检索），关键词覆盖：potential-based shaping + GRPO、potential difference advantage、lexicographic/outcome-priority reward、order-preserving process reward、state-cycle/loop/detour farming、exact planner/BFS/A* 距离 reward、ALFWorld/ScienceWorld/TextWorld/BabyAI shaping、conservative/telescoping advantage、token denominator/长度聚合与 dense credit、padding copies、mass-preserving/zero-sum redistribution、process reward missing/availability hacking、semantic shuffle/placebo、flow/flux 命名的 policy optimization。逐条见 COVERAGE.md。

结果：未发现以 FluxPO/Flux-PO 命名、或讨论 distributed padding copies 对 advantage 质量影响的论文（只返回 AgentFlow/Flow-GRPO，2510.05592，早于截止点）。回查已收录 727 篇：此前已记录的近邻（VPR、TIPS、VLM-PBRS 2606.27180、GTPO、DuCA、DC-GRPO、AT²PO、Turn-PPO、GAGPO、STAPO、MICA、CIGPO、SIOP、RREDCoT、OAR/CW-GRPO、GEAR、G2PO、ProxMO、Dark Room、TRIAGE 等）均在 `LEXIFLUX_GRPO` 第 4 节；本次未发现在已收录中被漏判为无关的新近似项。Dark Room（2607.21273）v2 于 2026-08-04 更新，v1/v2 差异未读（子任务记录）。
