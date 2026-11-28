# 05 · 规则

## 封存规则（必须遵守；派子 agent 时把下面这段原文写进它们的 prompt）

> 在**你自己方向的预注册**（由主线加进 PREREG 的后续版本，或你另起的 `PREREG_v2_prm.md`）提交之前，不读任何封存的 `valid_unseen` 的 success、reward、validation 数字，也不提交任何 `--sealed` 评测。设计选择只能用 dev、`valid_seen` 或 train-probe。主线已有的 `PREREG_v2.md` 只管主线 Stage 5，不授权你跑封存评测。封存评测一律按"先提交 sha256 manifest，再一次性解封"的流程进行。

## 协作

- 每次开工先 `git pull --rebase`；提交前缀 `[prm] ...`；推送；不 force push。
- 只写 `02/03` 里列的写入分区。不改 `docs/`，不改主线的 `analysis/babel/`、`results/babel/`、`shared/specs/` 里已有的文件。
- 需要主线或 Wendy 决定的事，写成 `shared/requests/<日期>_<主题>.md`，然后继续做不被阻塞的部分。
- 提交里不放密钥、wandb key 或个人信息。
- 不得把没跑过的东西写成结果；没验证的写 `[unverified]`；负结果与正结果同等对待。

## Babel 上已知的坑（主线踩过）

- 作业里不要 `ray stop --force`，会杀掉同节点上别的 run。
- Slurm `MaxBatchRequeue=5`：第 6 次被抢占重排后，作业会被永久挂起（`REQUEUE_HOLD`）。需要 `scontrol release <id>` 或重新提交，从 checkpoint 继续。
- 用 `submit_arm.sh` 提交：它默认已排除已知的慢节点和坏节点，不要去掉 `--exclude`。
- 宿主机内存：每个训练记录 `fx/mem.jsonl`；PRM / critic 会多占内存，必要时调大 `--mem`。

## 关于 PREREG_v2

`shared/specs/PREREG_v2.md` 由主线在 Stage 5 第二波（多 seed 验证）之前写好并提交，列出进入封存评测的方法、终点和判定规则。
- 在它提交之前，**不跑任何封存（`--sealed` / `valid_unseen`）评测**。筛选和比较只用 dev、valid_seen 和 train-probe。
- 你的方法如果在 valid_seen 上明确优于 C0，想进入封存评测，写一个 `shared/requests/` 文件，请主线把它加进 PREREG_v2，或者由你另起 `PREREG_v2_prm.md` 并在 request 里说明。不要自己改主线的 PREREG 文件。

**更新（2026-11-28）：** `shared/specs/PREREG_v2.md` 已经提交，管的是主线 Stage 5。你的方法要做封存评测，仍然要先提一个 `shared/requests/` 文件，由主线把它加进 PREREG_v2 的后续版本，或者你另起 `PREREG_v2_prm.md` 并在 request 里说明。不要改已冻结的 PREREG 文件。
