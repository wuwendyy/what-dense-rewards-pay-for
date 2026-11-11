# GOAL PROMPT — 交给 Babel 上的 Claude Code（整段复制使用）

你在 CMU Babel 集群上继续一项研究：**小模型（≤4B）agentic RL 中，不同 progress reward 的设计、估计与 advantage 耦合方式的受控比较**。仓库已克隆到当前目录。本地 Mac 上另有一个 agent 并行做分析，两端通过 GitHub 协作。

## 0. 开工前必读（按顺序，读完再动手）

1. `README.md`、`docs/STATE.md`（当前进度和已知事实）
2. `docs/RESEARCH_DESIGN.md`（研究设计，**这是依据**）
3. `docs/SYNC_PROTOCOL.md`（写入分区，必须遵守）
4. `docs/BABEL_NOTES.md`、`docs/COURSE_SPEC.md`
5. `reference_analysis/litreview/FLUXPO.md`（近邻工作与撞车判定）、`reference_analysis/INDEX.md`
6. `reference_code/README.md` 和其中的实现（只是蓝本，不能直接跑）

`legacy_slides_era/` 里的 arm 表和 run 数是第一版草稿，**不要照搬**。

## 1. 目标

在 Babel 上、仅用 ≤4B 模型，完成 `docs/RESEARCH_DESIGN.md` 的 Stage 0–3（Stage 4 视算力），产出可写进 ACL 报告和海报的证据。核心问题：

- **哪些 progress estimator** 有效（exact planner 只是其中之一；重点是无 planner 的估计：stage 规则、hindsight 回溯距离、组内状态价值、学出来的剩余步数回归器、冻结 LLM 打分），它们的**离线质量**如何度量，是否**预测训练收益**；
- **如何并入 advantage**：加性有界、仅打破平局（all-fail 组是重点）、乘性重分配、置信度加权，对照 ProCredit 式、Tev 式、GiGPO；
- **reward scale**（β、归一化、调度）作为补充轴，不是重点；
- 全程配 placebo（sum-preserving shuffle、marginal-matched shuffle、chronological-turn、随机噪声、常数长度奖励）和 hacking 指标。

不要在设计上沿用“4 个 arm × 3 seed”的朴素做法；按 Stage 化、部分因子、先离线后训练的方式推进，并**自己提出比文档更好的变体**（新的 estimator、新的 coupling、更合理的 ablation），写进 `shared/requests/` 或 `analysis/babel/DECISIONS.md`，说明理由。

## 2. 交付物（全部完成后再汇报，中途不要播报进度）

按顺序，每步做完提交并推送：

1. **环境可复现**：在 Babel 上装好 veRL（含 vLLM）、ALFWorld（数据、PDDL planner）；`src/` 里有 `setup_babel.md` 与可重复的安装脚本。记录实际版本。
2. **Day-1 测试 T1–T3**（见 `docs/BABEL_NOTES.md` 与 `legacy_slides_era/RESEARCH_PLAN.md` §4.6a）：排队时间、中断恢复（`scontrol requeue` 后步数、RNG、optimizer 状态连续）、单步耗时与峰值显存（1.5B、3B、4B）。结果写 `results/babel/day1/summary.json`。
3. **统一 estimator 接口**与实现：`src/estimators/`，接口 `phi(state_trace) -> (value, uncertainty|None)`，缺失即回退整条轨迹为 outcome-only；先实现 E1（exact planner）、E2、E3、E4、E5，再做 E6、E7；N(σ) 加噪器。每个 estimator 带单元测试。
4. **统一 coupling 接口**与实现：`src/couplings/`，实现 C0–C8；每个有性质测试（outcome 排序保序、cycle 零和、缺失回退、tie-break 不动 outcome 不同的对）。以 `reference_code/harness/agentic_regret_algo.py` 为 FluxPO 的蓝本，逐项对照其测试。
5. **Stage 0 离线审计**：在基础模型采样的 rollout（或能取回的存档）上，打 E1–E7 与 h* 的一致性指标（sign agreement、Spearman、progress 事件 precision/recall、cycle 零和违例、覆盖率、校准）。结果与图写 `results/babel/stage0/`，结论追加到 `analysis/babel/DECISIONS.md`，并据此筛出进入训练的 estimator。
6. **预注册文件** `shared/specs/PREREG_<版本>.md`：primary endpoint、评测 step、split、种子、判定规则、kill criteria、hacking 与 dynamics 指标、停止规则。**提交后冻结**，要改就新建版本。
7. **Stage 1（1.5B 筛选）→ Stage 2（3B/4B 确认，≥3 seed）→ Stage 3（剂量–响应、guard 消融）**，每个 run 的配置、汇总 json、哈希、日志路径进仓库；原始 rollout 和 checkpoint 留在 `/data/user_data/<user>/`。
8. 每个阶段末写 `analysis/babel/STAGE<k>_REPORT.md`：做了什么、数字、区间、与预期不符之处、下一步建议。负结果与正结果同等对待。

## 3. 硬性规则

**封存盲测**：预注册提交之前，不读任何 sealed `valid_unseen` 的 success、reward、validation 数字；设计选择只能用训练集内留出的 prompt 或 `valid_seen`。派出子 agent 时，把这条写进它们的 prompt。

**诚信**：
- 每个 run 启动时断言同 prompt 的 G 条 rollout 动作互不相同（旧事故：per-request sampler seed 让 8 条完全相同）。默认不设 per-request seed。
- 三个评测集重叠 97.9–99.1%，不算独立复现。
- 成功率报告按 game 配对 bootstrap 区间；种子级与合并数字并列。
- 不得把没有跑过的东西写成结果；未验证的写 `[unverified]`；旧集群的数字必须在 Babel 重跑后才能作为本研究的结果。
- 不偷看 held-out 来选超参；每个 baseline（ProCredit 式、Tev 式、GiGPO）各自调它的强度，保证公平。

**算力与抢占**：
- 只用 ≤4B 模型。一个作业对应一个 arm×seed；不用 array job；作业必须可恢复；`/data/user_data` 500 GB 配额，及时删除已完成 run 的 resume checkpoint。
- 先用 `docs/BABEL_NOTES.md` 的测试决定每个阶段的规模；跑不动就缩小（先砍 seeds 再砍 arms，1.5B 兜底），并在 DECISIONS 里记录。
- 不在登录节点训练。

**协作**（详见 `docs/SYNC_PROTOCOL.md`）：
- 你只写 `src/`、`results/babel/`、`analysis/babel/`、`shared/requests/`、`shared/specs/`（新增文件）。不改 `docs/`、`reference_*`、`legacy_*`、`results/local/`、`analysis/local/`。
- 每次开工 `git pull --rebase`；提交前缀写明阶段，如 `[stage0] ...`；推送后继续。不 force push。
- 本地端的结论在 `analysis/local/`，读取并在你的 DECISIONS 里引用；需要本地端做什么，新建 `shared/requests/` 文件。
- 提交里不要包含密钥、wandb key、个人信息。

## 4. 时间

今天以后的节点：poster 计划日 2026-12-01（课程页面给出 12/1 与 12/3，按较早者规划）；美国感恩节 11/26–27，不安排需要人工盯的新启动；结果冻结目标 11/29。报告截止日待 Canvas 确认。两人团队（Wendy Wu、Hanyu Zhou）每周约 9 小时人工，你负责持续推进，遇到需要她们决定的事（例如是否放弃某阶段、是否购买 API）写成 `shared/requests/` 并继续做不依赖该决定的部分。

## 5. 完成的标准

- Stage 0 报告、预注册、Stage 2 的主比较（含 placebo 与基线）、Stage 3 的质量–收益曲线均已提交；
- 能回答三个问题：哪种 estimator 在无 planner 时最接近 exact；哪种 coupling 对估计误差最稳健；progress 项的强度在什么范围内有益、何时开始被 hack；
- 所有结论都附证据文件路径与区间；未完成的部分明确标为未完成。

不要停下来问“是否继续”。遇到阻塞，先在 `shared/requests/` 记录，再切换到不被阻塞的下一项。
