# results/babel_prm/ — 组员方向（学出来的 PRM 与 turn 级 critic）的结果汇总

由组员 agent 写入（见 `shared/specs/teammate/`）。放每个 `p5_*` 训练的汇总 JSON：
- `dynamics/runs/<run>.json`：逐步训练动态（`FX_RESULTS_DIR=results/babel_prm python -m analysis.dynamics extract --runs p5_`）
- `eval_pergame/`：逐游戏评测成功率
- 每个 run 的 `config.json`

原始 rollout、traj 记录和 checkpoint 不入库，留在工作目录。
