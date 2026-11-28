# 04 · 训练动态怎么存：指标、WandB、本地文件、GitHub

**每个训练的全部训练动态都要保存三份：WandB、本地工作目录、GitHub 仓库里的汇总。** 目的是事后能回答"这个方法在训练中到底强化了什么"，而不只是看最后一个成功率。

## 1. 训练时自动记录的（用 `run_arm.sbatch` 就有，不用另外写）

| 内容 | 位置（`$W=/data/user_data/$USER/fluxpo_work`） |
|---|---|
| verl 的全部 console 指标：成功率、长度、熵、KL、各段耗时、token 数 | `$W/logs/arm_fx_<run>_<job>.out` |
| fx 层逐步诊断：组构成、零 advantage 率、credit 方向、cycle mass 等 | `$W/runs/<run>/fx/fx_steps.jsonl` |
| 逐轨迹逐轮：动作、h*、状态 hash、进度、advantage | `$W/runs/<run>/fx/traj/step_NNN.jsonl.gz` |
| dev 逐游戏结果 | `$W/runs/<run>/fx/val/val_stepNNN.jsonl` |
| 每轮完整输入和输出文本 | `$W/runs/<run>/rollouts/<step>.jsonl` |
| 每分钟宿主机内存 | `$W/runs/<run>/fx/mem.jsonl` |
| 启动、抢占、重排记录和 GPU 型号 | `$W/runs/<run>/launches.log` |

## 2. WandB（在线，全程）

- 设置 `export WANDB_PROJECT=fluxpo-prm-track` 再提交训练。`run_arm.sbatch` 会打开 verl 的 wandb logger，run id = run 名，所以被抢占重排后续写同一个 WandB run。
  - 节点连不上 WandB 时会自动改成离线写到 `$W/runs/<run>/wandb`，之后在登录节点 `wandb sync` 上传。
- fx 层诊断会自动并进同一步的 WandB 记录。
- **你的方法额外要记**（用 `wandb.log(..., commit=False)` 并进当前步）：
  - PRM / critic 的训练 loss；
  - 预测值分布；
  - 过程奖励与真实进度 h* 的符号一致率和相关性；
  - 失败轨迹里给正 credit 的份额。

## 3. 本地汇总，然后推到 GitHub

每个训练结束后（至少每天一次）：
```bash
cd /data/user_data/$USER/FluxPO
export FX_RESULTS_DIR=results/babel_prm FX_ANALYSIS_DIR=analysis/babel_prm
PYTHONPATH=src python -m analysis.dynamics extract --runs p5_      # 每个 run 的逐步序列 -> results/babel_prm/dynamics/runs/<run>.json
PYTHONPATH=src python -m analysis.dynamics report --prefix p5_     # 跨 run 的表和图 -> analysis/babel_prm/DYNAMICS_p5.md
WANDB_PROJECT=fluxpo-prm-track PYTHONPATH=src python -m analysis.wandb_backfill --runs p5_   # 把派生指标也补到 WandB
```
提交到 GitHub 的：
- `results/babel_prm/` 下所有汇总 JSON，包括逐 run 动态、逐游戏评测成功率、每个 run 的 `config.json`；
- `analysis/babel_prm/` 下的报告和图。

不提交的：原始 rollout、traj 记录、checkpoint、模型权重。它们太大，留在 `$W`，路径写进报告。
