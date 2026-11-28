# 01 · 发送 goal 之前的准备（组员本人做）

这些步骤 agent 自己没法完成，需要你先做好，再把 `GOAL_PROMPT.md` 发给它。

## 1. 账号与登录（都用你自己的）

| 需要 | 怎么确认 |
|---|---|
| CMU Babel 账号 | 用你平时的方式 ssh 到 Babel 登录节点，`squeue` 能用 |
| GitHub 仓库权限 | 仓库是私有的话，请 Wendy 把你加为 collaborator；在 Babel 上 `ssh -T git@github.com` 显示你的用户名 |
| Claude Code | Babel 上装好 `claude`，第一次运行时按提示登录（会给一个链接，在浏览器里打开） |
| WandB | Babel 上运行 `wandb login`，用你自己的 key；不要把 key 写进任何文件或提交 |

## 2. 仓库与环境

```bash
cd /data/user_data/$USER
git clone git@github.com:wuwendyy/FluxPO.git
# 训练脚本固定用 /data/user_data/$USER/miniconda3，没有的话先装 Miniconda 到这个位置
bash FluxPO/src/env/install_babel.sh          # 建 conda 环境 fluxpo，克隆 verl-agent，下载 ALFWorld 数据
cd FluxPO/src && conda activate fluxpo && python -m pytest -q tests   # 应全部通过
```
工作目录是 `/data/user_data/$USER/fluxpo_work`，安装脚本会自动建。主线的工作目录你没有读权限；需要对照的结果都已经在仓库里（见 `02_SCOPE.md`）。

## 3. 开一个不会挂的节点，让 agent 一直运行

登录节点会被回收，长时间跑的进程会被杀掉。做法：先用一个只占 CPU 的长作业"占住"一个计算节点，再连进那个节点跑 Claude Code。Babel 允许 SSH 到自己有作业在跑的节点，连进去的会话会被并入这个作业。主线的 agent 就是这样跑的。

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
3. 在节点上开 tmux，再启动 agent：
   ```bash
   tmux new -s goal
   cd /data/user_data/$USER/FluxPO && claude
   ```
   在 Claude Code 里输入 `/goal`，后面粘贴 `GOAL_PROMPT.md` 里的那段文字。它会一直工作到完成标准满足。
   用 `Ctrl-b d` 离开；之后 `ssh <节点名>` 再 `tmux attach -t goal` 回来。
4. 宿主作业被抢占或到 7 天上限后：
   - 用 `squeue` 找到新节点；
   - 重新开 tmux，执行 `claude --continue`，接着原来的对话继续。
