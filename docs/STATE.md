# 当前状态（2026-11-11，本地端维护）

## 项目
课程 11-768 AI Agents（CMU，Team 30：Wendy Wu、Hanyu Zhou，TA Aditya Soni）。研究小模型 agentic RL 中 progress reward 的设计、估计与 advantage 耦合。Project Hours 已于 2026-11-05 完成。poster 计划 12/1，报告 ACL 6–9 页。

## 已有
- 旧集群上的 FluxPO（原名 LexiFlux-GRPO）实现、测试与大量审计（`reference_code/`、`reference_analysis/`）。
- 文献撞车判定：核心机制已被 ProCredit、Tev、DARS 抢先；仍可主张的是 actor 度量下的 cycle 零和恒等式、缺 oracle 整条回退、exact planner + 配套 shuffle placebo。
- 旧集群的 pilot 数字（见 `reference_analysis/INDEX.md`）：单环境、单模型、两 seed，对 chronological-turn 的区间含 0。仅作动机，不算结果。

## 尚无
- Babel 上的任何代码、环境、实测（Day-1 测试 T1–T3 未做）。
- 预注册文件。
- 无 planner 的 estimator（E3–E7）的实现与评估。
- 第二环境（ScienceWorld、Sokoban）管线。

## 决定（2026-11-11）
- 幻灯片里的实验设计作废，改用 `docs/RESEARCH_DESIGN.md`：多种 progress estimator × 多种 coupling，reward scale 为补充轴；先离线审计再训练。
- 远程只能跑 ≤4B 模型。
- 两端按 `docs/SYNC_PROTOCOL.md` 分区写入，同一 GitHub 仓库。

## 未决
- Babel 的 GPU 型号、排队时间、可用 QoS。
- 报告截止日期。
- API 额度（训练不需要）。
- 存档 rollout 是否能从旧集群取回；否则 Stage 0 用 Babel 上基础模型重新采样。
