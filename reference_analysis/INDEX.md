# reference_analysis — 既有分析记录（只读快照）

| 目录 | 内容 |
|---|---|
| `litreview/FLUXPO.md` | **先读**：FluxPO 的定义依据、近邻工作撞车判定、仍可主张的部分、需补的 baseline（E1–E7） |
| `litreview/COLLISIONS.md`、`SCOPE.md`、`COVERAGE.md`、`DIGEST.md` | 2026-10 文献扫描的范围、撞车表、检索覆盖、摘要 |
| `notes/LEXIFLUX_*.md` | LexiFlux-GRPO 的设计、协议、seed 事故审计 |
| `notes/*_PRIMARY_AUDIT_2026-10-20.md` | ProCredit、Tev/PPRS、Credit-Without-Ground-Truth、FACTOR、PGPO 的原文审计 |
| `notes/MATCHED_OUTCOME_STEP50_REWARD_HACKING_SYNTHESIS_2026-07-27.md` | 对 hacking 的综合判断 |
| `reports/` | 实验报告（md/json 小文件）：flux/lexiflux 全部、planner-free certificate 审计、GiGPO 复现报告 |

重要的既有数字（均为旧集群、Qwen2.5-3B、ALFWorld、veRL；**必须在 Babel 上重跑才能作为结果**）：

- sealed valid_unseen：FluxPO 122/268=45.5% vs matched outcome-only 86/268=32.1%；两个 seed 分别 +20.2、+6.7 pp。
- step-50 配对：FluxPO 67/128 对 outcome-only 56/128，区间 [−2.2, +18.9] pp 含 0；对 chronological-turn（57/128）区间也含 0；对 semantic shuffle（49/128）+14.1 pp [6.3, 21.9]。
- GiGPO 诊断：69.18% 的 state-group 回报全同；45.5% 的 step advantage 恰为 0；23.44% 的 anchor 观测是 “Nothing happens.”
- 离线审计：cycle-safe 度量的 arm 其 cycle 质量恰为 0；semantic shuffle placebo 有 66,011。
- planner-free certificate：对 exact h* 98% precision / 26% recall（4,032,989 转移）。
