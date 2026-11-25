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

## D6 · 2026-11-11 · 读完既有研究记录后的定位修正（取代 D5 中"新提案"的部分表述）

已通读 `reference_analysis/`（全部 notes/reports/litreview）、`legacy_slides_era/`、`reference_code` 模块说明，以及 `/data/user_data/wendywu2/agentic_rl/`、`traj_verify_bench/` 等仓库外记录。要点与后果：

**不再主张为新（她已有或文献已有）**
- 势能差 + outcome 优先、cycle-safe/telescoping、缺 oracle 整条回退、shuffle placebo、actor 度量零和恒等式 —— 均为她的 FluxPO/LexiFlux（`RA/notes/LEXIFLUX_GRPO_2026-07-27.md`）或 ProCredit/Tev/DARS/FACTOR（`RA/litreview/FLUXPO.md`）。
- **C9（仅 uniform 组加性）不是新**：她的 all-fail-only LexiFlux 已在 `RA/reports/LEXIFLUX_GROUP_SCOPE_AUDIT_2026-07-28.md` 被判为与 VeriGate 撞车。C9 只保留为消融，不作贡献。
- subgoal certificate（E2）、BG-ProGPO、CAST、ECPO、GiGPO+SG 都是她暑期已建的；E2 在本项目只是被测 estimator 之一。
- 精确 planner 势能（E1）是她暑期的核心想法：本项目里只作**标尺**与**已知质量信号源**（D5 不变）。

**她自己记录的、尚未回答的关键问题（本项目要正面回答）**
1. "检测器 precision → 任务成功"是未经检验的假设，本地证据是 null（`RA/reports/PROGRESS_DETECTOR_AUDIT_2026-08-08.md` §7.6, §10）。她写明需要"只改变 precision 的配对臂"或"第二个有真值 oracle 的环境"。
2. FluxPO 的收益主要是**保持已会任务（retention +5.7~+17.1 pp）而非学会新任务（acquisition ≤+3.4 pp）**，且连无内容的 shuffle 也抑制了语言/协议漂移（1.51% vs β=0 的 6.90%）（`RA/reports/LEXIFLUX_PAIRED_ACTUAL_ROLLOUT_ACQUISITION_RETENTION_2026-07-29.md`, `LEXIFLUX_BETA0_ENDPOINT_PROTOCOL_DRIFT.md`）。即：progress 项的作用可能是"稳定化"而非"信用分配"。
3. 低 recall 检测器在 std 归一化下"沉默 = 负"：GiGPO episode 通道里 75.5% 的真实进展动作被赋负值（`RA/reports/GIGPO_PARENT_AND_CERTIFICATE_INTEGRATION_2026-08-02.md`）。
4. LLM judge 与学出来的 PRM 被她的检测器审计明确排除（§5）；她的 RLAnything 分析指出学出来的步奖励会塌缩成 outcome 预测器（`agentic_rl/RLANYTHING_BIAS_分析.md`），但未实测。
5. ChronoTurn 对照从未有效跑过（seed-1 被 sampler bug 作废）。

**据此调整的新意（按优先级）**
- N1 **误差类型剂量–响应**：在 E1 上分别注入 漏报（FN）、误报到惰性步（FP-inert，ProGPO 式）、误报到后退步（FP-backward，BEACON-described 式）三类错误，跨 2–3 个 coupling，回答"什么样的错误、多大剂量开始伤害训练"——正是 her §7.6 缺的因果证据。`EventFlip` 将扩展为三类独立旋钮。
- N2 **"沉默 ≠ 负"的 coupling**：低 recall estimator 不发声处视为未知：tie-break（C2）、只在发声事件上居中的加性项（新 C10），对比 C1/C5/C7 在低 recall 下的退化；直接面向 WebShop（任何 estimator 都是低 recall）。
- N3 **稳定化 vs 信用假说**：用 placebo（shuffle / length / noise）与真信号对比 retention、acquisition、invalid/语言漂移率——若无内容信号也复现"保持"，则论文结论是"progress 项主要起正则/稳定作用"。这是她数据里冒出来但没检验的机制问题，课程尺度可做完，负结果也成立。
- N4 **第二个有标尺的环境 WebShop**：用环境奖励函数对"当前页面商品"的即刻部分分作仅训练期可见的 Φ_env 标尺（需检查目标泄露），在上面审计无 planner estimator，回答"离线质量能否跨环境预测训练收益"。
- N5 **学出来/LLM estimator 的 outcome 共线性诊断**：控制轨迹 outcome 后，估计进度与真进度的偏相关；E6 加"同轨迹内/同锚点对比"训练目标作修正，她提出未测的 LOO 与 O→0 作基线。

D5 里的 E8c（LLM checklist）与 E9（成功-失败对比状态价值）降为 N4/N5 下的候选 estimator，不单独作贡献主张。

## D7 · 2026-11-11 · h* 标尺校验与修正；GPU 申请方式

- 第一轮校验（`results/babel/env/hstar_validation.json`，159 个 train game、568 个状态）：快速 BFS 与 Fast Downward 一致 98.06%，11 处不一致全部是"我们更长"。原因：ALFWorld PDDL 允许一个物体同时 `inReceptacle` 多个容器（如锅跨两个灶眼），拿起时只删一条关系，于是"拿着锅冷却"即可满足目标；求解器原先每个物体只记一个容器。已改为集合语义（与环境的 won 判定一致），第二轮校验见 `hstar_validation_v2_seed{0,1}.json`。v1 结果保留作为 bug 记录。
- GPU：改为 `--gres=gpu:N --constraint=VRAM_48GB|VRAM_80GB`（L40S/L40/A6000/6000Ada/A100-80/H100 任一），因为按单一型号排队等待明显更久（T1）。代价是同一比较内硬件可能不同；每次启动把 GPU 型号写进 `launches.log`，耗时统计按型号分开报。
- WebShop 数据：Google Drive 拒绝自动下载；改用 HF 镜像 `HongbangYuan/webshop`（同名同集合文件），来源记录在 `results/babel/env/webshop_data.json`。

## D8 · 2026-11-11 · Stage 0 结论与进入训练的集合（证据：`analysis/babel/STAGE0_REPORT.md`, `results/babel/stage0/*.json`）

- 进入训练：**E3**（主无 planner estimator；偏相关 .56 [.50,.60]，all-fail 排序 τ .75）、**E2**（高 precision/低 recall 对照，服务 N1）、E1 仅作参照上界与噪声源。
- 不进入训练：E4/E5（all-fail 组零信号）、E6/E7（偏相关 ≤ .18，C1 符号一致率 .34/.37 低于 shuffle placebo 的 .78——基本是 outcome 的影子）。它们的"质量 → 收益"位置由 Stage 3 的受控噪声剂量覆盖，不再单独花训练预算。
- coupling：C1（局部加性，唯一对进展不误判符号的）、C2、C8；基线 C5（ProCredit 式）、C6（Tev 式）、native GiGPO，各自在 dev 上调强度。C3 不进训练（混合组 70% 真实进展得负 credit，且 all-fail 组无作用）。
- 新增 Stage 0 发现（N2 已得到离线证据）：即使用精确 E1，轨迹级/归一化 coupling（C2/C5/C6/C7）把 26–63% 的真实进展步记为负 credit；这把她 GiGPO 的"沉默=负"几何推广到所有 coupling。训练阶段要检验的是：这种误符号是否转化为训练损失。
- 训练配置：loss_agg_mode=seq-mean-token-sum-norm + dynamic bsz（所有臂相同）。在这种聚合下每个 token 的全局权重恒定，C1 的 token 度量循环零和精确成立；Adam 对损失尺度近似不变，故不改学习率。宿主内存按每 GPU 80 GB 申请（96 GB/2GPU 时 raylet 被 OOM 杀掉，`logs/arm_fx_t3_*_11122008/11`）。

## D9 · 2026-11-11 · Stage 1 首次提交失败与修复（不影响预注册内容）

- 首批 14 个作业（11122181–94）中两个失败，其余在开训前取消并重新提交（11122694–708）。日志移至 `fluxpo_work/logs/superseded/`。
  1. **显存溢出（OOM）**：在 46 GB 的 L40/L40S 上第一次 actor update 就溢出（`torch.OutOfMemoryError`，试图再分配 6.4 GB）。原因：dynamic bsz 每 GPU 上限 24576 token 时，152k 词表的 fp32 logits 与反传缓冲过大。修复：`ppo/log_prob_max_token_len_per_gpu` 改为 12288，并设 `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`。动态批的 token 上限只改变微批切分，不改变损失或梯度：在 seq-mean-token-sum-norm 下，每个 token 的全局权重保持不变。因此这不是 PREREG 偏离。
  2. **Hydra 解析失败**：Hydra 不接受未加引号的 `+fx.estimator=E1~shuffle`（`~`、`+`、`/` 都不行）。现在加上引号：`'+fx.estimator=...'`。已验证 `E1~shuffle`、`E1+err.75/0/0`、`E1+flip.95/.25` 均能正确解析。
- 4B 用 2 GPU、96 GB 宿主内存时 OOM（t3_q3_4b_2gpu，11122012）。4B 若要跑，需要 ≥4 GPU 或 ≥160 GB 宿主内存。它只属于可选确认项，按 PREREG 预算砍序第 1 项处理。

## D10 · 2026-11-11 · Stage 4（WebShop，探索性）设计

**目的**：回答 Wendy 的问题——progress 设计能否用到"更开放"的环境。这里没有 planner，只有环境奖励函数可以作为标尺。

**标尺**：Φ_env(s) = "此刻购买"时 WebShop 奖励函数给出的分数，按页面状态计算：
- 搜索结果页：取当页商品中的最大值
- 商品页：按当前商品与已选选项计算
- 购买后：等于最终分数

Φ_env 读取隐藏的目标属性，所以只用于审计与诊断，与 ALFWorld 中 h* 的角色相同。

**无 planner estimator**（只读指令文本、页面文本和自身动作）：
- **W3**（阶段规则，E3 的类比）：开始 0 → 结果页 .2 + .2·标题匹配 → 商品页 .5 + .2·标题匹配 + .3·已选中的指令选项比例。它是状态函数。
- **W2**（证书，E2 的类比）：只在强匹配事件上记分，precision 高、recall 低。

**冒烟数据（8×4）的初步观察**：
- W3 的偏相关为 .39–.48。
- 位置 placebo（chrono）在 WebShop 上很强（偏相关 .35；对标尺本身 X~chrono 为 .76）。原因是 WebShop 的进展大多是"搜索 → 点商品"这种时间上单调的步骤。
- 因此 WebShop 的关键对照是 **chrono placebo**，不是 shuffle。完整审计等 128×8 采样完成后再下结论。

**目标划分**（WebShop session 编号）：
- train：1500–6909
- dev：500–627（每次评估用）
- test：0–499（WebShop 标准测试集，只在训练结束时评一次）

verl-agent 原本在 500+ 上训练；这里把 500–1499 留出来，避免 dev 与 train 重叠。

**结果定义**：沿用 verl-agent 的二值 won（score == 1）。另设一个"分级结果"臂，o = task score ∈ [0,1]（`+fx.outcome=score`），它是稠密终端奖励这一最常见替代方案的基线。

**臂**（1.5B，2 seeds）：
- C0（二值）
- C0-graded
- W3·C1(.25)
- W3~chrono·C1(.25)
- W3~shuffle·C1(.25)
- 若时间允许：native GiGPO

全部标记为**探索性**，不进入 PREREG 的主要比较。

**环境**：训练需要把 web_agent_site 装进训练用的 py3.12 环境，在克隆出的 `fluxpo-wst` 中进行。安装脚本为 `src/env/install_webshop_train.sh`。

## D11 · 2026-11-15 · 第三次提交的崩溃原因；训练动态的完整记录与分析

**崩溃原因**：`run_arm.sbatch` 启动时执行 `ray stop --force`。它会杀掉该用户在本节点上的**所有** Ray 进程，所以每当我的另一个 arm 被调度到同一节点，已在运行的 arm 就会被杀。证据：失败按节点和时间成簇，v9-32 在 02:27、x5-32 在 03:05、u9-28 在 05:29；报错是 Ray `actor_creation_task_done_ ... Broken pipe` 和 raylet 意外终止。

**修复**（commit e2734b6）：
- 删掉 `ray stop`，各 job 的 Ray 由 Slurm cgroup 回收。
- `ray_init.num_cpus=48`，原先默认取全节点 CPU，会预启动 700 多个 Python worker。
- 内存改为 96 GB/GPU。s3_E1err_fpb30 在第 25 步出现过一次 host OOM。

受影响的 run 从各自最近的 checkpoint 续跑（`ONLY=` 过滤），训练数学没有任何改动，预注册不变。

**训练动态记录**（只加日志，不改训练）：
- `fx/traj/step_NNN.jsonl.gz`：逐轨迹、逐 turn 记录 h*、Φ、advantage、outcome advantage、合法性、token 数、动作、"Nothing happens"。
- `fx/val/val_stepNNN.jsonl`：dev 上逐 game 的结果。只限 dev，不触及 sealed。

**分析**：`python -m analysis.dynamics extract|report`，合并五个来源：
- verl 控制台全部指标
- fx_steps
- 轨迹派生指标：in-vivo credit fidelity、失败轨迹正 credit 占比、GiGPO 式 state-group 打平率、按任务类型的成功率、cycle 上的 progress 质量、等成功长度膨胀
- dev 逐 game 的 acquisition/retention
- 生成文本指标：think 长度、action 格式、动作多样性

产出 `analysis/babel/DYNAMICS_<stage>.md`、`analysis/babel/figs/dynamics_<stage>.png`、`results/babel/dynamics/`。

理由：Wendy 要求把 summer 做过的监控全部覆盖并扩展，用来理解 agentic RL 的 dynamics，而不只看 endpoint。summer 已有的指标都已覆盖：cycle mass、重复状态、回溯、proxy-true gap、invalid、GiGPO 打平组、"Nothing happens" anchor、acquisition/retention、任务类型效应。

新增两个关键量：
- **in-vivo credit fidelity**：训练中真实 advantage 的符号与真实 Δh* 是否一致。它把 Stage 0 的离线 fidelity 搬到 on-policy 分布上。
- **早期动态对最终 dev 成功的 Spearman 预测**：只作探索，n 为 run 数。

更早的 run 没有 traj/val 转储，它们的这部分指标为空，不做补算。

## D12 · 2026-11-18 · 第四轮提交的失败原因与修复（只改运行设施，不改训练逻辑和预注册设计）

11/16–11/17 这一轮：Stage 1 完成 02/06/07/11/12/14，Stage 3 完成 E1err_fn75；其余失败，分三类。

1. **宿主内存 OOM（s1_01、s1_03、s1_13）**：都在 step 10 前后被 cgroup 杀掉，上限 192G；完成的 run 里也有 5 个 MaxRSS 顶到 192G。
   Ray 对象存储默认按**整机**内存的 30% 定大小（节点 515G–1T），但 `/dev/shm` 计入 Slurm cgroup，这是最可能的来源 [unverified：要看新的 `fx/mem.jsonl`]。
   修复：对象存储上限 32G（`FX_RAY_STORE_GB`），`--mem` 升到每 GPU 128G，并每分钟记录 cgroup 的 anon/shmem/file 和最大进程。
2. **WebShop OOM（Stage 4 全部，启动 4–6 分钟内）**：每个 rollout 槽一个进程，每个进程各载入商品库和索引（实测约 1.3 GB），训练 128 + 验证 128 = 256 槽约 330 GB。冒烟只有 32 槽，所以没暴露。
   修复：每个 Ray worker 用一个 `SimServer` 承载多个槽（默认 6 worker），用 session 前缀隔离页面状态。逐步对照独立环境 48 步：观测、奖励、done、状态哈希、h* 全部一致。
3. **NCCL 卡死（s3_fpi30、fpb30、flip95_25、s4_C0_s0）**：DDP 初始化的第一次 BROADCAST 卡满 30 分钟后超时，四例全在 babel-p5-16/24/28（L40S）。原因未确定 [unverified]；同节点也有成功的 run。
   处理：`NCCL_P2P_DISABLE=1`，并排除这三个节点。**NVML Unknown Error（s1_04、s1_10 同在 babel-w9-18）**：排除该节点。

另外：非抢占的非零退出自动 `scontrol requeue`，最多 3 次，从检查点继续，避免无人值守时整批停摆。
按 2026-11-15 请求里写明的默认方案：Stage 1 未在 11/18 前完成，Stage 4 只跑 seed 0。

## D13 · 2026-11-21 · Stage 1 选择结果；被淘汰的参考臂与基线如何处理

按 PREREG_v1 §3/§6 机械执行 `python -m analysis.stage1`（`results/babel/stage1/summary.json`）。
- **淘汰（无效动作率连续 3 步 >30%）：** E1·C1、E3·C8、E2·C1、GiGPO(1)、GiGPO(.5)。
- **主臂（Stage 2，按规则）：** C0、E3·C1、E3~shuffle·C1、E3·C2（无规划器方法里 dev 第一）、E3·C5(.5)、E3·C6(.25)。E3·C1 在 top-2 内，所以只有两个无规划器臂。

**冲突：** 预注册同时写了 "E1·C1 always in Stage 2" 和 "被淘汰的臂不进 Stage 2"。GiGPO 两档都被淘汰，Stage 2 就没有原生 GiGPO 基线。

**这条规则在这批数据上很吵：** C0 自己在 step 3–4 也到了 .30/.31；E1·C1 只在 step 17–19 超线（.43/.33/.35），之后回到 .21–.25。GiGPO(1) 的 dev 分数并列第一（.219），后 5 步无效率 .176，低于 C0 的 .192。

**处理（不改预注册的主分析）：** 主分析族（Holm、§5 解封条件）只含上面 6 个主臂。E1·C1（参考）和 GiGPO(1)（两档中 dev 较高的）作为**次要臂**照常跑 3 个 seed，报告时标明"Stage 1 被 §6 淘汰，非预注册主比较"，结论不进主表的显著性判断。
理由：没有这两个臂，就无法回答"无规划器方法是否接近规划器参考、是否优于强基线"。只把它们作为次要臂，又不会改动预注册的确认性检验。
已写成 `shared/requests/2026-11-21_stage1_kill_conflict.md` 请求确认；未答复前按此执行。

## D14 · 2026-11-21 · 按 Wendy 要求排上完整训练集（"做最完整的，训练都排队"）

主 Stage 2（D13：6 个主臂 + 2 个次要臂 × seed 1–3）已先提交。下面这些都加了 `--nice`，排在主实验之后，不会挤占主实验：
- **Stage 2 其余臂（次要，非预注册主比较）× seed 1–3：** E1~shuffle·C1（E1·C1 的安慰剂对照）、E3·C8、E2·C1、E3·C5(.25)、E3·C6(.1)、GiGPO(.5)。这样 Stage 1 的全部 14 个臂在 Stage 2 都有 3 个 seed，可以检验 Stage 1 单 seed 的筛选本身是否可靠。nice=30。
- **3B 确认（PREREG §3 次要）：** C0、E3·C1、E3·C6(.25)（存活基线中 dev 最高），以及 GiGPO(1)（次要）× seed 1–2，50 步。用 4 GPU、8192 tokens/GPU、micro 4：Day-1 的 2-GPU 3B 测试在 update_actor 处 GPU OOM。nice=50。
- **Stage 4 seed 1（WebShop 6 个臂）：** nice=100。
预算估算：Stage 2 每个 run 约 15–20 小时（2 GPU）。按每人 24 GPU 上限，全部跑完约需 4–5 轮。11/29 冻结前跑不完的，按优先级（主 Stage 2 > 次要 Stage 2 > 3B > Stage 4 s1）在报告中标为未完成。

## D15 · 2026-11-21 · 无人值守的评测提交（autopilot）

11/19 上午 Stage 1/3/4 全部跑完，但会话已结束，结果闲置了约 40 小时才启动 Stage 2，评测也同样闲置。
为此新增 `src/train/autopilot.sbatch`：1 个 CPU 的 preempt 作业，每 15 分钟检查一次。
- 任何有 `final_hf` 却还没有评测的 run，自动提交 valid_seen + train-probe（未封存）评测。
- 当 Stage 2 全部 18 个主臂 run 都到 step 50（PREREG §5.1 的条件），自动提交 sealed valid_unseen 评测（`--sealed`，只写 sha256）。
它不读取、不打印任何封存结果。manifest 提交和解封仍由人工通过 `analysis.unseal` 完成（§5.2–5.3）。

## D16 · 2026-11-22 · Stage 2 宿主 OOM 的真正原因：h* 搜索没有状态上限

D12 之后 Stage 2 仍有 run 在 256G 处被杀（s2_06_E3C2_s2、s2_11_E3C6l025_s2）。逐分钟内存记录（`fx/mem.jsonl`）显示：
是**单个 ALFWorld 环境 worker**（`ray::_Worker.step`）在 1–2 小时内从约 1 GB 涨到 170–190 GB 的 anon 内存，不是 Ray 对象存储，也不是共享内存。
原因：精确 h* 的广度优先搜索（`envs/alfworld_hstar.py`）只有深度上限，没有状态数上限。状态里含"已打开的容器集合"和物体位置，在少数游戏状态上组合爆炸。
D12 之前 192G 的 OOM 很可能也有一部分是这个原因 [unverified]。

修复：
- 搜索访问超过 40 万个状态（约 0.5 GB）就返回 None，并在 step info 里记 `fx_hstar_capped`。
- h* 本来就允许 None（深度 > 60 时也是 None），E1 和各项仪器指标都按缺失处理。
- 影响：只影响极少数状态上 E1 的进度信号和 h* 指标。h* 验证集上的单次求解平均耗时很短，说明正常状态远低于上限。

正在运行的 job 仍用旧代码，被抢占或重排后会载入新代码，所以同一 arm 的不同 seed 可能新旧混用。
由于上限只在旧代码会 OOM 的状态上生效，凡是用旧代码跑完的 run，都没有碰到过超限状态。

## D17 · 2026-11-25 · Slurm 把反复被抢占的 job 永久挂起（MaxBatchRequeue=5）

Babel 的 `MaxBatchRequeue = 5`：一个 job 第 6 次被重排时，Slurm 会把它设为 `REQUEUE_HOLD`（launch failure limit exceeded），之后永远不会再启动。
- **发现：** 11/25 17:40 检查时，`s2_01_C0_s2`（主臂，剩 40 步，ckpt=10）已经在 14:56 被挂起。原因是它在 11/23 和 11/25 两次都在启动后约 20 分钟被抢占。
- **同样风险：** E3·C6(.25) s1、E3~shuffle s1、E3·C2 s2 的 restart 计数已经是 5，E3·C1 s3 是 4，下一次抢占就会被挂起。
- **抢占有多频繁：** 72 个 run 一共有 80 次抢占警告（`RUN_HYGIENE.md`）。
- **没有更早发现的原因：** 监视器只看"结束/卡住"，不看"挂起"。

处理：
1. 把这 5 个主臂 job 取消，重新提交为新 job（restart 计数清零），从各自的检查点继续。
   因为排队年龄在优先级里只占约 23 / 5100，重新提交基本不损失排队位置。
2. 新版 `autopilot.sbatch` 每 15 分钟 `scontrol release` 任何被挂起的 fx_ job。
3. `watch.sh` 发现被挂起的 job 会立即报告。

另外：11/24 把剩余 7 个主臂 job 的时限从 3 天缩到 12–36 小时（按剩余步数），以便 backfill 更早启动它们。
