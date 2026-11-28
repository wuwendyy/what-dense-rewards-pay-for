# 组员方向：学出来的 process reward 与 turn 级 critic

这个目录是组员 agent 的全部任务说明。goal prompt（`GOAL_PROMPT.md`）只负责指向这里；**每次开工、每次不确定下一步做什么时，都回来重读这些文件**。

## 阅读顺序

| 文件 | 内容 |
|---|---|
| `01_SETUP.md` | 发送 goal 之前组员本人要做的准备：登录、环境、不会挂的节点 |
| `02_SCOPE.md` | 做哪些方法、不做哪些（与主线不重复），可以直接引用的主线结果 |
| `03_SETTINGS.md` | 训练设置（必须与主线一致）、怎么接入代码、怎么提交训练 |
| `04_LOGGING.md` | 训练动态怎么存：指标、WandB、本地文件、推到 GitHub |
| `05_RULES.md` | 封存规则、协作规则、Babel 上已知的坑 |
| `06_DELIVERABLES.md` | 交付物与完成标准 |

## 一句话

项目比较小模型（Qwen2.5-1.5B）在 ALFWorld 上各种 process reward 与 credit assignment 方法的效果和训练动态。主线（Wendy 的 agent）做无 critic 的 advantage / credit 构造；**你做需要额外学习一个打分模型的方法族**：PRIME、SPA-RL、Turn-PPO 等。
先读仓库根目录的 `README.md` 和 `analysis/babel/FINAL_REPORT.md`，了解目前的结论。
