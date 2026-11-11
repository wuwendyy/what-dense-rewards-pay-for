# Babel 事实与约束（2026-11-05 实测，需在远程重新确认）

- 登录：`login.babel.cs.cmu.edu`，登录节点不得训练。
- Slurm 默认分区 `preempt`：作业可被抢占并重排队（`PreemptMode=REQUEUE`），**不支持 array job**，GPU 作业用 QoS `preempt_qos`。`general` 分区面向教职/博士，硕士生按 `preempt` 规划；账号 QoS 里另有 `lilab_qos`，是否可用需要试提交。
- 当时 `preempt` 有 130 节点、993 GPU，最长 31 天；节点类型含 8×H100、4×H200、8×A100-80GB、8×A100-40GB、8×RTX PRO 6000、8×L40S、8×L40、A6000/6000Ada。
- 存储：`/home` 100 GB；`/data/user_data/<user>` 500 GB（计算节点运行作业时才挂载，用完整路径）；`/scratch` 本地，作业结束即清空。
- 容器是 Apptainer，不是 Docker。
- 本项目只能跑 **≤4B** 模型（远程限制）。规划单位：4 张 ≥48GB 的卡跑一个 3B GRPO run。1.5B 用于筛选。
- 抢占对策：每个 run 必须有可恢复 checkpoint（actor、optimizer、step、RNG、rollout 日志），一个作业对应一个 arm×seed，由 driver 脚本提交，重排队后自动恢复，并通过 rollout 多样性断言。
- 未知项（第一天测）：`preempt` 实际排队时间；veRL 版本是否支持 DAPO/GSPO；单步耗时与峰值显存；API 额度（训练不用 API，LLM 打分 estimator 用本地模型）。
