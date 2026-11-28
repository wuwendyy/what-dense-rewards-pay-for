# 03 · 训练设置与代码接入

## 设置（必须与主线一致，结果才能直接比较）

- 用 `src/train/run_arm.sbatch` 和 `src/train/submit_arm.sh`，超参不改：
  - Qwen2.5-1.5B-Instruct；
  - 每步 16 个 prompt × 8 条 rollout，最多 50 轮；
  - lr 1e-6，KL 0.01，2 张 GPU。
- **筛选：** seed 0，30 步，dev 每 10 步评估（`VAL_N=128 TEST_FREQ=10`）。
- **验证：** seed 1–3，50 步。
- run 名前缀 `p5_`，例如 `./submit_arm.sh p5_PRIME_s0 Qwen/Qwen2.5-1.5B-Instruct E3 <你的耦合> 0 30 2`。
- 训练结束后跑 valid_seen 和 train-probe：`src/eval/submit_eval.sh seen|probe <final_hf 路径> <run>_step<k>`。可以照 `src/train/autopilot.sbatch` 写一个你自己的自动提交作业。

## 代码怎么接入

- **估计器接口：** `src/estimators/`，`phi(trajectory) -> PhiResult(values[T+1])`。
- **advantage 接口：** `src/couplings/`，一个 GRPO 组 + 每条轨迹的 PhiResult → 每轮 advantage。
- **补丁：** `src/fluxpo_verl/patches.py` 在 verl-agent 里替换 advantage 计算、记录训练动态。需要训练额外模型（PRM / critic）的方法，放在 `src/prm_track/` 里写新的 hook。
- **不要改**主线已有方法的行为。改完 `cd src && python -m pytest -q tests` 必须全部通过，并给你的方法加单元测试。
- 写入分区：
  - 代码：`src/prm_track/`，以及 `src/estimators/`、`src/couplings/` 里**新增**的文件；
  - 结果：`results/babel_prm/`；
  - 分析：`analysis/babel_prm/`；
  - 请求：`shared/requests/`。
