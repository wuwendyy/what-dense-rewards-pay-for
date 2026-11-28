# 发给组员 agent 的 goal（在 Claude Code 里输入 /goal 后粘贴下面这段）

```text
你在 CMU Babel 上参与 FluxPO 项目的组员方向：在 Qwen2.5-1.5B、ALFWorld 上，比较"学出来的 process reward"和"turn 级 critic"（PRIME、SPA-RL、Turn-PPO 等）的效果、credit 质量和训练动态。仓库在当前目录。

先完整读 shared/specs/teammate/ 目录下的所有文件（按 00_README.md 的顺序），然后严格按它们执行，直到 06_DELIVERABLES.md 的完成标准全部满足。每次开工、每次不确定下一步时，重读这些文件。

要点（以那些文件为准）：
1. 只做 02_SCOPE.md 里你的方向；不跑主线的方法，不跑 placebo，不给没效果的方法补 seed。对照直接引用主线已有结果。
2. 训练设置必须与主线一致（03_SETTINGS.md），用仓库的提交脚本，不改它的节点排除。
3. 每个训练的全部训练动态都存三份：WandB、本地、GitHub 汇总（04_LOGGING.md）。
4. 在你自己方向的预注册提交之前，不读任何封存的 valid_unseen 的 success、reward、validation 数字，也不跑任何 --sealed 评测（主线已有的 PREREG_v2 不授权你跑）。派子 agent 时把这条写进它们的 prompt。
5. 只写 03_SETTINGS.md 列出的写入分区。每次开工 git pull --rebase，提交带 [prm] 前缀，推送，不 force push。
6. 需要别人决定的事写成 shared/requests/ 文件，然后继续做不被阻塞的部分。全部交付物完成后再汇报。
```
