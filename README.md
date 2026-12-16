# What Should a Dense Reward Pay For?

**A controlled study of progress rewards for small LLM agents** (CMU 11-768 AI Agents, Fall 2026, Team 30:
Wendy Wu, Hanyu Zhou). We train Qwen2.5-1.5B-Instruct with GRPO on ALFWorld and vary one property of a dense reward
at a time. A progress reward helps through its content but only modestly; what matters most is whether a reward
charges redundant steps.

| Looking for | Where |
|---|---|
| The paper (submitted version) | [`report/final/11768-final-report-team30.pdf`](report/final/11768-final-report-team30.pdf); LaTeX in [`report/final/`](report/final/) |
| Result files behind every number | [`results/`](results/) (`results/babel/` for the main study) |
| Analyses and decision log | [`analysis/babel/FINAL_REPORT.md`](analysis/babel/FINAL_REPORT.md), [`analysis/babel/DECISIONS.md`](analysis/babel/DECISIONS.md) |
| Code (estimators, couplings, training entry points) | [`src/`](src/) |
| Pre-registrations | [`shared/specs/`](shared/specs/) |
| Poster | [`poster/`](poster/) |

---

## 协作说明（中文）

小模型（≤4B）agentic RL 中，**progress reward 的多种设计与估计方式、以及它们如何并入 advantage** 的受控比较。起点是一个 outcome 优先、绕圈零净值的 advantage 空间 progress 项，但研究对象是整个设计空间：exact planner 之外的估计型信号、不同 coupling、reward scale、placebo 与 hacking 测量。

课程：11-768 AI Agents（CMU，Fall 2026）。计算：CMU Babel。

## 从哪里开始

| 想做什么 | 读 |
|---|---|
| 了解当前设计 | `docs/RESEARCH_DESIGN.md` |
| 了解 Babel 实验进度与决定 | [当前报告](analysis/babel/FINAL_REPORT.md)、[决策记录](analysis/babel/DECISIONS.md) |
| 两端怎么不互相干扰 | `docs/SYNC_PROTOCOL.md` |
| 远程 agent 的任务书 | `babel/GOAL_PROMPT.md`（本地写报告用 `babel/GOAL_PROMPT_LOCAL.md`） |
| Babel 约束 | `docs/BABEL_NOTES.md` |

## 目录

```
docs/               本地维护的设计、状态、协议
babel/              goal prompt（远程 GOAL_PROMPT.md、本地 GOAL_PROMPT_LOCAL.md）与启动模板
report/             论文：final/ 是提交版，wendy/、hanyu/ 是各自草稿
poster/             海报（PDF、PPTX、Google Slides 链接）
src/                Babel 端写的可运行代码（estimators/、couplings/、训练入口）
shared/specs/      预注册与接口约定（冻结后只增不改）
shared/requests/   两端互相提出请求（只增不改）
results/local|babel/   各端自己的结果汇总（大文件不入库）
analysis/local|babel/  各端自己的分析与 DECISIONS.md
```

## 远程第一次使用

```bash
git clone git@github.com:wuwendyy/what-dense-rewards-pay-for.git && cd what-dense-rewards-pay-for
claude        # 然后把 babel/GOAL_PROMPT.md 的全文作为第一条消息
```
