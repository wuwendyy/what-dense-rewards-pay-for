# DECISIONS（Babel 端）

每条：日期 · 决定 · 理由 · 证据路径。只追加，不改旧条目；推翻旧条目时新增一条并引用。

---

## D1 · 2026-11-11 · 训练栈：verl-agent（GiGPO 官方仓库）@ 20bd331，vLLM 0.11.0，Python 3.12

- 理由：旧集群的 FluxPO 是在 verl-agent（当时叫 sdar）上做的 overlay；它自带 ALFWorld 的 step-independent 多轮 rollout 和 GiGPO 原生实现（C7 用原生实现最公平）。
- 安装：`src/env/install_babel.sh`（可重复执行；pin commit）；版本记录 `results/babel/env/versions.json`。
- 我们的代码不改 verl-agent 源码，只在 `src/fluxpo_verl/` 里子类化/替换 advantage 计算与 rollout 记录。

## D2 · 2026-11-11 · estimator / coupling 接口与实现取舍

- 接口：`Estimator.phi(trajectory) -> PhiResult(values[T+1], uncertainty|None)`；需要组上下文的（E4、E5）用 `phi_group`；整条轨迹任一状态缺失 → 该轨迹回退 outcome-only（所有 coupling 在基类里统一强制）。代码 `src/estimators/`、`src/couplings/`，测试 `src/tests/`（70+ 项）。
- **E2（subgoal certificate）**：旧实现的 `agentic_sg_progpo_algo.py` 不在快照里，按审计报告描述（有序子目标 + 环境模板确认句 + 满足前缀）重写，加入实例绑定（加工/放置必须是拿起的那个实例）。它是 history-based：Φ 单调不减，**不是 cycle-safe**（拿起再放回，世界状态不变但 take 的证书保留）。这一点在 Stage 0 的 cycle 违例指标里量化，而不是靠文字。
- **E3（stage 规则）** 刻意设计为“当前状态的函数”（是否看得见目标、是否拿着、是否已加工、是否已放好），因此对文本抽象状态的闭环是 cycle-safe；代价是离开目标所在位置时 Φ 会掉回去（阶段内无梯度、且有抖动）。
- **E6** 不用“冻结 backbone embedding”，改为 hashed n-gram + 解析状态特征上的 bootstrap ridge ensemble（按 game 做 cluster bootstrap，ensemble std 作不确定度），目标是 γ^{剩余步数}（成功轨迹）/0（失败轨迹），即折扣成功价值。理由：可在 CPU env worker 内运行、确定性、无第二个 GPU 模型；backbone 版本列为后续（若 Stage 0 显示 E6 有希望再做）。
- **E7** 用本地 ≤4B 模型的 Yes/No logprob；只在 Stage 0 离线打分，是否进训练由 Stage 0 决定（在线需要额外 GPU 推理）。

## D3 · 2026-11-11 · 对文档设计的改进（提议，已实现）

1. **C4 改为“势能收缩”而不是“逐步加权”**：文档写 β_t = β·c_t。逐步权重会破坏闭环零和（A→B→C→A 上 Σ c_t d_t ≠ 0）。改为 Φ̃(s) = c(s)Φ(s) + (1−c(s))·mean_g Φ，c(s)=1/(1+(u(s)/u0)²)，再走 C1。Φ̃ 仍是状态函数，所以 cycle 零和精确保持（`test_c4_shrinkage_keeps_cycle_zero_sum_with_state_uncertainty`），而高不确定状态的进度被拉向组均值。
2. **新增 C9（仅 uniform 组加性）**：只在 all-fail / all-success 组用 C1，混合组纯 outcome。与 C8（uniform 组 tie-break + 混合组小 β）配对，可以把“progress 在混合组里有益还是有害”单独拆出来；同时与 C1 对照得到“all-fail 组里的贡献”这一设计要求的分解，而无需事后归因。
3. **噪声分两类**：N_state(σ)（按状态键的确定性高斯，仍是势能，cycle-safe）与 N_flip(precision, recall)（检测器式事件错误，path-dependent）。剂量–响应因此能区分“势能结构保留但数值有噪”与“检测器漏报/误报”两种误差，后者正是 E2 / BEACON / ProGPO 这类检测器的误差形态。
4. **Stage 0 增加“耦合后”质量指标**：除 Φ 层面的 sign/Spearman/precision/recall 外，记录 (a) C1 progress 项与 E1 下同一项的符号一致率 `coupled_sign_C1`；(b) all-fail 组里 estimator 能否拉开轨迹（`allfail_signal_rate`）以及与 exact 净进度排序的 Kendall τ（`allfail_rank_tau`）——后者直接对应 C2/C8 在 all-fail 组的作用，预期比 Φ 层面的相关更能预测训练收益（Stage 3 检验）。
5. **outcome advantage 一轨一票**：verl-agent 原生 GRPO 的均值/方差按“行（step）”计算（`compute_mean_std_cross_steps=True`），长的失败轨迹票数更多。我们所有 coupling（含 C0）都用一轨一票；verl-agent 原生 GRPO 只作参考臂，不作主对照。

## D4 · 2026-11-11 · 封存规则的执行方式

- 训练期 validation 只用 `valid_seen` 和训练集内留出的 game（dev split）；env 包装层对 `valid_unseen` 路径直接 raise，直到 `shared/specs/PREREG_*.md` 提交且训练冻结。Stage 0 rollout 只在 train split 上采样。

## D5 · 2026-11-11 · 重新定位：exact planner 只作"标尺"，新意放在无 planner、可迁移到开放环境（WebShop）的 progress 信号

- 触发：Wendy 指出 PDDL planner 势能（E1 + FluxPO coupling）就是她暑期研究已有的想法，本项目不能只重复它，应做能用于 WebShop 这类开放环境的新东西。
- 决定：
  1. **E1 降级为测量工具**：只用于 (a) Stage 0 给其它 estimator 打分，(b) Stage 3 的 N(σ) 剂量–响应（构造"已知质量"的信号）。不再作为任何主张的 treatment；主比较里 E1 只作"上界参照臂"。快速 h* 求解器（`src/envs/alfworld_hstar.py`，与 FD 规划器逐状态核对）是为此服务的基础设施，不是贡献。
  2. **主研究对象 = 环境无关的 progress estimator**（只读文本与组内 rollout，不读 PDDL）：E4 hindsight、E5 组内 MC、E6 学出来的价值、E7 冻结 LLM，以及下面两个新提案。它们在 ALFWorld 上用 h* 校准，再原样搬到 WebShop。
  3. **新提案 E8c（LLM checklist progress）**：每个任务一次性让冻结的 ≤4B 模型把指令拆成可核验的子目标清单（WebShop：查询含关键属性 / 点开类型匹配的商品 / 选对颜色尺码等选项 / 价格在限 / 购买；ALFWorld：找到-拿起-加工-放置），之后每个状态只做"清单项是否已被观测满足"的判定，Φ = 满足比例。与 E7 的区别：E7 让 LLM 直接给"离完成多近"打分（2608.19760 已显示这类信号常不胜过 shuffle），E8c 把 LLM 用在**分解**而不是**打分**上，判定是可审计的。
  4. **新提案 E9（成功-失败对比状态价值）**：在同组/近期 rollout 中，按文本状态键统计"出现在成功轨迹中的频率 − 出现在失败轨迹中的频率"并做 LOO，作为不需要任何环境知识的势能；在 all-fail 组靠跨组回放缓冲给信号。它是 E4/E5 的环境无关推广，WebShop 上直接可用（状态键 = 页面类型 + 已选选项 + 商品 id）。
  5. **WebShop 作为第二主环境（原 Stage 4 提前）**：WebShop 没有 planner，但环境奖励函数本身给出"若此刻购买当前页面商品可得的部分分"（属性/选项/类型/价格匹配）——这是一个**环境原生的、可在每个状态计算的 Φ_env**，扮演 ALFWorld 里 h* 的"标尺"角色，用来给 E4–E9 打离线质量分。这样两个环境都有"标尺 + 无 planner estimator"的同构设计，核心问题变成：**无 planner estimator 的离线质量能否跨环境预测训练收益**。
  6. 研究问题的第一条因此改写为："哪种**无 planner** estimator 最接近标尺（h* / Φ_env），且这种接近程度在两个环境里是否以同样方式预测训练收益"。
- 待决（已写入 shared/requests）：WebShop 安装与索引（约 3.7 GB、需 Java）由谁做；是否需要 API（不需要，E8c 用本地模型）。
