# SCOPE — agentic RL 文献更新（2026-10）

执行日期：2026-10-20。

## 截止点推断（依据）

| 证据 | 值 |
|---|---|
| ledger/rl_llm_dataset.json（727 条）最大 `arxiv_published` | 2026-07-29 |
| 索引最大 arXiv id | 2607.27203（2026-07 月已收 70 条） |
| notes/ 最新文件名日期 | LATEST_ARXIV_DELTA_2026-07-30.md、*_2026-07-28.md 审计/协议 |
| reports/ 最新文件名日期 | 2026-08-13（实验/复现报告，非文献扫描） |

**文献截止点：2026-07-28（按任务设定）。** 索引实际已含至 07-29/07-30 的少量条目，因此去重以 arXiv id 为准，
不以日期为准：凡 id 已在 ledger 中的论文不重复收录。处理范围 = 提交日期 > 2026-07-28 且 id 不在 ledger 中的论文，
外加对已收录论文的版本/代码/勘误/撤稿复查。

## 已收录基线

- 索引 727 条；精读笔记 `harness/paper_notes.json` 76 条；复现条目见 `reports/` 与 `reports/gigpo_reproduction_assignments.tsv`。
- 审计格式参照 `notes/*_PRIMARY_*AUDIT_2026-07-27.md`（Bottom line / Sources and artifact identity / 核心更新式 / 反例或精确核查 / 与仓库方法的关系）。

## 纪律

- 只写实验与测量视角，不写理论推导。
- 不读任何 sealed 实验的 success/reward/validation。
- 无法验证的标 unverified，不补全。
- 撞车一律按「已被做过」处理。
