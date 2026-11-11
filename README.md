# FluxPO / progress-reward study

小模型（≤4B）agentic RL 中，**progress reward 的多种设计与估计方式、以及它们如何并入 advantage** 的受控比较。起点是 FluxPO（outcome 优先、cycle 安全的 advantage 空间 progress 项），但研究对象是整个设计空间：exact planner 之外的估计型信号、不同 coupling、reward scale、placebo 与 hacking 测量。

课程：11-768 AI Agents（CMU，Fall 2026）。计算：CMU Babel。

## 从哪里开始

| 想做什么 | 读 |
|---|---|
| 了解当前设计 | `docs/RESEARCH_DESIGN.md` |
| 了解进度与决定 | `docs/STATE.md` |
| 两端怎么不互相干扰 | `docs/SYNC_PROTOCOL.md` |
| 远程 agent 的任务书 | `babel/GOAL_PROMPT.md` |
| Babel 约束 | `docs/BABEL_NOTES.md` |
| 前人工作与撞车判定 | `reference_analysis/litreview/FLUXPO.md` |
| 旧集群的 FluxPO 实现 | `reference_code/`（快照，不可直接运行） |
| 第一版计划（已部分作废） | `legacy_slides_era/` |

## 目录

```
docs/               本地维护的设计、状态、协议
babel/              给远程的 goal prompt 与启动模板
src/                Babel 端写的可运行代码（estimators/、couplings/、训练入口）
shared/specs/      预注册与接口约定（冻结后只增不改）
shared/requests/   两端互相提出请求（只增不改）
results/local|babel/   各端自己的结果汇总（大文件不入库）
analysis/local|babel/  各端自己的分析与 DECISIONS.md
reference_code/    旧集群实现快照（只读）
reference_analysis/ 既有分析记录（只读）
legacy_slides_era/ 第一版计划与幻灯片（只读）
```

## 远程第一次使用

```bash
git clone git@github.com:<user>/fluxpo.git && cd fluxpo
claude        # 然后把 babel/GOAL_PROMPT.md 的全文作为第一条消息
```
