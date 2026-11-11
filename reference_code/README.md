# reference_code — 原集群的 FluxPO（LexiFlux-GRPO）实现快照

**这是参考快照，不能直接在 Babel 上运行。** 它来自另一台集群（路径硬编码 `/mnt/bn/themis/...`），依赖 verl-agent（GiGPO 官方仓库，仓库内叫 `sdar`）的 shadow overlay（`verl_shadow` 目录，**未包含**在此快照里）和作者环境里的 ALFWorld 数据。远程 agent 要做的是**在 Babel 上以此为蓝本重新实现并验证**，新代码写入 `src/`。

| 文件 | 内容 |
|---|---|
| `harness/agentic_regret_algo.py` | 核心：exact regret / progress advantage，FluxPO 的 `progress_flux_complete*` 变体（`flux_potential_scale` 约第 1057 行），loss 度量、cycle 处理、缺 oracle 回退 |
| `harness/agentic_regretshield_algo.py` | RegretShield 变体 |
| `harness/main_ppo_regret.py`、`main_ppo_algo.py` | 把算法挂到 veRL 的入口 |
| `harness/agentic_evidence*.py` | 训练期证据留存（rollout、state hash） |
| `harness/run_agentic.sh`、`launch_agentic_regret.sh` | 启动脚本（含全部环境变量含义；ALFWorld、Qwen2.5-3B、150 epoch 配置） |
| `harness/agentic_bg_progpo*`、`agentic_cert*`、`agentic_certified_first*`、`agentic_cast_comparator*` | tie-break 方向（BG-ProGPO）、planner-free certificate、对照 |
| `harness/test_*.py` | 单元测试，可作为新实现的验收测试（把 import 路径改过去） |
| `harness/analyze_*`、`audit_*` | 循环零和审计、planner 开销与覆盖率、sealed 配对分析、Dark Room 审计等 |

已知坑（来自原仓库记录）：

- vLLM `SamplingParams.seed` 若设为 RUN_SEED，会让同 prompt 的 8 条 rollout 完全相同。默认不设 per-request seed。
- `VLLM_WORKER_MULTIPROC_METHOD=spawn`、`VLLM_USE_V1=1` 对环境子进程是必要的。
- veRL 的 padding copies 与分布式布局会改变一个动作在 actor loss 里的真实质量，所以 FluxPO 用 global-minibatch token 分母。
- 不要用 `tools/python/success_rate` 这类 harness 计数当工具健康指标。
