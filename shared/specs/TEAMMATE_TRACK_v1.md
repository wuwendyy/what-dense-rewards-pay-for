# 组员方向 v1：学出来的 process reward 与 turn 级 critic（给组员 agent 的任务书）

把下面"任务书"一节整段交给组员的 coding agent。它和主线（`STAGE5_PLAN_v1.md`）**不重复**：主线只做无 critic 的 advantage / credit 构造（分组、可验证势能、不确定性门控、轨迹归一化、loss 层面）；这里只做**需要额外学习一个打分模型**的方法族。

---

## 任务书（交给组员的 agent）

你在 CMU Babel 上参与 FluxPO 项目：比较小模型 agentic RL 中，各种 process reward 和 credit assignment 方法在 ALFWorld 上的效果与训练动态。
仓库：`git@github.com:wuwendyy/FluxPO.git`。先读这些：`README.md`、`analysis/babel/FINAL_REPORT.md`、`docs/RESEARCH_DESIGN.md`、`docs/SYNC_PROTOCOL.md`、`shared/specs/PREREG_v1.md`、`shared/specs/STAGE5_PLAN_v1.md`、本文件。

### 你的方向

**只跑"学出来的 process reward"和"turn 级 critic"这两族**，在 Qwen2.5-1.5B-Instruct、ALFWorld 上，与主线用完全相同的训练设置。
主线已经离线测过两个学出来的信号：ridge 价值模型 E6 和冻结 3B 的 judge E7。两者离线都接近 placebo 水平（`analysis/babel/STAGE0_REPORT.md`）。你的问题是：**在训练中在线学的 PRM / critic 能不能补上这一点，它们给出的 credit 有多准。**

按优先级：
1. **PRIME**（隐式 PRM）：从 outcome 标签在线训练一个 implicit reward model，取逐 token 的 β·log(π_rm/π_ref) 作为过程奖励，与 outcome 一起进 advantage（官方代码：github.com/PRIME-RL/PRIME）。
2. **SPA-RL**（arXiv 2505.20732，有代码 github.com/WangHanLinHenry/SPA-RL-Agent，原文含 ALFWorld）：训练一个 progress estimator，把终局 outcome 分解成逐步增量，约束 Σ c_t ≈ R；逐步奖励 r_t = α·c_t + β·g_t。
3. **Turn-PPO**（arXiv 2512.17008）：turn 级 MDP 上的可学习 critic，做 turn 粒度的 GAE。
4. 时间允许再做：RLAnything 式逐步 RM（+1/−1 hindsight）或 SWEET-RL 式非对称 critic（critic 能看到特权信息，即 PDDL 规划器距离）。

### 不能做的事（避免与主线重复，避免浪费）

- 不跑以下任何 arm：
  - C0、GiGPO、E1/E2/E3 + C1–C9；
  - GRAFT、GACA、MVPO、TRCA、BATON/TMN、DAPO、GSPO、PGPO 及其融合版。

  这些在主线。需要对照时，**直接引用主线结果**：
  - 30 步 seed 0：`results/babel/stage1/`、`analysis/babel/EVAL_UNSEALED.md`；
  - 50 步 3 seed：`results/babel/stage2/`、`analysis/babel/STAGE2_TABLES.md`。
- 不跑任何 placebo / shuffle 对照。
- 不对没效果的方法补 seed：先单 seed 筛选，只有在 valid_seen 上明确优于 C0 的才做 3 seed。
- 不用 3B 及以上模型，不在 H100 节点上跑（排除 `babel-s5-16`、`babel-t5-16`、`babel-u5-16`；课程汇报只用非 H100 的 Babel 结果）。

### 设置（必须与主线一致，才能直接比较）

- 用仓库的 `src/train/run_arm.sbatch` 和 `src/train/submit_arm.sh`，超参不改：
  - 每步 16 个 prompt × 8 条 rollout，最多 50 轮；lr 1e-6，KL 0.01；
  - dev 每 10 步评估；
  - 筛选 30 步 seed 0，验证 50 步 seed 1–3。
- 你的方法通过 `src/estimators/`（估计器接口 `phi`）或 `src/couplings/`（advantage 接口）接入，或在 `src/prm_track/` 里写新的 advantage hook。不要改主线已有方法的行为，主线的 86 个测试必须继续通过（`cd src && python -m pytest -q tests`）。
- 每个 run 必须全程记到 **WandB**（项目 `fluxpo-prm-track`），包括：
  - verl 的全部指标；
  - 你的 PRM / critic 自己的训练曲线（loss、校准）；
  - 主线的 fx 指标：用 PDDL 规划器距离 h* 作为仪器，测你的过程奖励与真实进度的符号一致率、在失败轨迹里给正 credit 的份额、cycle mass、proxy−true gap。
- 训练结束跑 valid_seen 和 train-probe（`src/eval/submit_eval.sh seen|probe`）。

### 写入分区（只写这些，新增文件）

| 内容 | 位置 |
|---|---|
| 代码 | `src/prm_track/`（新目录），以及在 `src/estimators/`、`src/couplings/` 中**新增**的文件 |
| 结果 | `results/babel_prm/` |
| 分析 | `analysis/babel_prm/` |
| 请求 | `shared/requests/` |

run 名前缀 `p5_`，工作目录用你自己的 `/data/user_data/<你的用户名>/fluxpo_work`。

协作规则：
- 每次开工先 `git pull --rebase`；提交前缀 `[prm] ...`；推送；不 force push。
- 不改 `docs/`，不改主线的 `analysis/babel/`、`results/babel/`。
- 提交里不放密钥、wandb key 或个人信息。

### 封存规则（必须遵守，派子 agent 时原文写进它们的 prompt）

> 新的预注册（`shared/specs/PREREG_v2.md`）提交之前，不读任何封存的 `valid_unseen` 的 success、reward、validation 数字；设计选择只能用 dev、`valid_seen` 或 train-probe。封存评测只按 PREREG_v2 的流程（先提交 sha256 manifest，再一次性解封）进行。

### Babel 上已知的坑（主线踩过）

- 不要在作业里 `ray stop --force`，会杀掉同节点上别的 run。
- Slurm `MaxBatchRequeue=5`：第 6 次被抢占重排后，作业会被永久挂起，需要 `scontrol release` 或重新提交，从 checkpoint 继续。
- 已知的慢节点和坏节点在 `submit_arm.sh` 的默认 exclude 里。

### 交付物

1. 每个方法的实现和单元测试。
2. 筛选结果：每个方法 seed 0、30 步的 dev@10/20/30、valid_seen@30、train-probe@30，与主线 C0、E3·C1、GiGPO(1) 的 seed 0 结果做 game-paired bootstrap 比较。
3. credit 质量：在线学出的过程奖励对 h* 的符号一致率随训练如何变化，对照主线 E6/E7 的离线结果。
4. 有效的方法做 3 seed（50 步），统计方法同主线（合并 seed 加 seed 级，Holm）。
5. `analysis/babel_prm/PRM_TRACK_REPORT.md`：做了什么、数字和区间、训练动态，以及有效方法强化了什么行为 pattern（动作类型、子目标顺序、绕圈、无效动作；在"该方法成功、C0 失败"的同一批 game 上配对看）。负结果与正结果同等对待；没验证的写 `[unverified]`。

### 开一个不会挂的节点，让 agent 和 goal 一直运行

登录节点会被回收，在上面长时间跑的进程会被杀掉。做法是先用一个只占 CPU 的长作业"占住"一个计算节点，再连进那个节点跑 Claude Code。Babel 允许 SSH 到自己有作业在跑的节点，连进去的会话会被并入这个作业。主线的 agent 就是这样跑的。

1. 在登录节点提交宿主作业（7 天，可重排；不要在里面跑训练）：
   ```bash
   cat > ~/agent_host.sbatch <<'SB'
   #!/bin/bash
   #SBATCH --job-name=agent-host
   #SBATCH --partition=<你实验室的 CPU 分区；没有就用 preempt>
   #SBATCH --qos=<你实验室的 QoS；没有就用 preempt_cpu_qos>
   #SBATCH --cpus-per-task=4
   #SBATCH --mem=16G
   #SBATCH --time=7-00:00:00
   #SBATCH --requeue
   #SBATCH --output=%x_%j.out
   echo "agent host $SLURM_JOB_ID on $(hostname) $(date)"
   sleep infinity
   SB
   sbatch ~/agent_host.sbatch
   squeue -u $USER -n agent-host -o "%i %T %N"      # 记下节点名，例如 babel-x9-30
   ```
   - 能用实验室自己的、不会被抢占的 QoS 最好。
   - `preempt_cpu_qos` 也能用，但可能被抢占：作业会自动重排，节点可能换。
2. 连进节点：在登录节点 `ssh <节点名>`，或在 VS Code 里用 Remote-SSH 连这个节点名。
3. 在节点上开 tmux 再启动 agent，断网或关掉 VS Code 都不影响它：
   ```bash
   tmux new -s goal
   cd /data/user_data/$USER/FluxPO && claude
   # 在 Claude Code 里用 /goal 粘贴本任务书，它会一直工作到完成标准满足
   ```
   用 `Ctrl-b d` 离开；之后 `ssh <节点名>` 再 `tmux attach -t goal` 回来。
4. 宿主作业被抢占或到 7 天上限后：
   - 用 `squeue` 找到新节点；
   - 重新开 tmux，执行 `claude --continue`，接着原来的对话继续。
5. agent 只在宿主节点上思考和提交作业，所有 GPU 训练和评测都用单独的 `sbatch` 提交。会话等结果时，可能有一段时间没人看着，所以让无人值守的事交给作业自己完成。仓库里有两个可以照搬的例子：
   - `src/train/autopilot.sbatch`：模型训练完就自动提交评测；被 Slurm 挂起的作业，它会自动放行。
   - `run_arm.sbatch`：训练崩溃后自动重排，从 checkpoint 继续。


---
**2026-11-28 更新：** 组员任务说明已拆分为 `shared/specs/teammate/`（00_README.md 起，按顺序读）；发给 agent 的 goal 见 `shared/specs/teammate/GOAL_PROMPT.md`。以那里为准。
