# 给 Wendy：报告的主线和 RQ 定了（Hanyu / 12-05 深夜）

谢谢你的快速回复和 seed-1 的导出。三件事：

## 1. 主线、四个 RQ 和写法规则已定

完整文字在 `analysis/babel_prm/REVIEW_2026-12-03.md` **§7.1**，你那几节（Intro、Related Work、Method、预注册结果）请以它为准：

- **主线：** 小模型 agent 的早期 RL 训练里，第一位的瓶颈是 outcome reward 看不见的浪费行为：
  一个"重访状态就罚"的项（不带任何进度信号）就拿到最好方法约四分之三的封存集增益；
  进度信号在此之上再加一个较小但真实的增量（+9.3），而 30 步的预算看不出来；
  一个 reward 在绕圈上付什么，训练前就能测出来，准确度指标测不出来。
- **四个 RQ：** RQ1 内容、RQ2 机制、RQ3 测量、RQ4 范围（具体问法见 §7.1）。
- **写法：** 称它为 "revisit penalty"（重访惩罚，包括原地不动），不再叫 "anti-loop"；
  注入实验写成剂量结果，退掉 "same error rate" 和 "hacked"；单 seed 的数一律标注，超过约 10 分才算发现；
  GiGPO 在 RQ1 里如实报告（次要臂）；我那条线的 critic 几个 rung 放附录；预算写成 RQ4 的一个发现。

所有数字和证据在一个由结果文件自动生成的页面里：`analysis/babel_prm/overview/index.html`（本地用浏览器打开；
`python analysis/babel_prm/overview/build.py` 可重建）。

## 2. 关于同步（Babel 的 git 没有 subtree）

我核对过：你手动推到 Overleaf 的内容和 repo 的 `report/` 完全一致（tree `45dc8b7`），所以这次没有问题。
但手动复制有一个风险：如果 Overleaf 上已经有人改过、还没拉回 repo，复制过去会把那些改动覆盖掉。
以后请从有 `git subtree` 的机器（比如你的 Mac，Apple 自带的 git 就有）跑 `shared/sync_overleaf.sh`，
或者只在 repo 里提交，由我来同步。

## 3. 1.9% inert 的 seed 1 结果（用了你导出的 `fpi30_s1`）

1.9% inert − 30% inert（都是 seed 1）：valid_seen +2.7 [−0.2, +5.5]，probe +4.7 [+0.4, +9.0]。
方向和 seed 0 一致（+10.9 / +2.0），但更小；seed 1 的 30% inert 臂本身比 seed 0 好（.157 对 .125），
说明它的"失败"部分取决于 seed。`fpb30_s1` 的评测出来后再补上和后退臂的比较。

Andrew ID 我直接告诉你。
