# 05 · 规则

## 封存规则（必须遵守；派子 agent 时把下面这段原文写进它们的 prompt）

> 新的预注册（`shared/specs/PREREG_v2.md`）提交之前，不读任何封存的 `valid_unseen` 的 success、reward、validation 数字；设计选择只能用 dev、`valid_seen` 或 train-probe。封存评测只按 PREREG_v2 的流程（先提交 sha256 manifest，再一次性解封）进行。

## 协作

- 每次开工先 `git pull --rebase`；提交前缀 `[prm] ...`；推送；不 force push。
- 只写 `02/03` 里列的写入分区。不改 `docs/`，不改主线的 `analysis/babel/`、`results/babel/`、`shared/specs/` 里已有的文件。
- 需要主线或 Wendy 决定的事，写成 `shared/requests/<日期>_<主题>.md`，然后继续做不被阻塞的部分。
- 提交里不放密钥、wandb key 或个人信息。
- 不得把没跑过的东西写成结果；没验证的写 `[unverified]`；负结果与正结果同等对待。

## Babel 上已知的坑（主线踩过）

- 作业里不要 `ray stop --force`，会杀掉同节点上别的 run。
- Slurm `MaxBatchRequeue=5`：第 6 次被抢占重排后，作业会被永久挂起（`REQUEUE_HOLD`）。需要 `scontrol release <id>` 或重新提交，从 checkpoint 继续。
- 课程汇报只用非 H100 的结果：`submit_arm.sh` 默认已排除 H100 和已知的慢节点、坏节点。
- 宿主机内存：每个训练记录 `fx/mem.jsonl`；PRM / critic 会多占内存，必要时调大 `--mem`。
