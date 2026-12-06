# 给 Wendy：报告的方向（12-06 更新：回到原来的问题，仍在讨论，请你确认）

谢谢你的快速回复和 seed-1 的导出。下面第 1 节是 12-06 改过的方向，**还在讨论中，请你看过后确认或提修改**；
第 2、3 节和昨天一样。

## 1. 报告方向：回到我们原来的问题（提议，待你确认）

昨天定的版本（`REVIEW_2026-12-03.md` §7.1：以"浪费行为是第一瓶颈"作主线、四个 RQ）**先撤回**。
新的提议和理由写在 `analysis/babel_prm/REVIEW_2026-12-06_framing.md`（§3 文献、§5 方向）。

**为什么改：**
- **重访惩罚本身不是新方法。** Dupty et al.（arXiv 2610.25957，2026-10，尚无会议）几乎做了同一件事：
  在 ALFWorld 和 WebShop 上、Qwen2.5-1.5B、verl-agent、PPO 300 步，惩罚"本 episode 已出现过的观察"，
  消融里 39.1% → 57.8%，重复动作 45% → 12%。经典 RL 里这就是 episodic novelty / count bonus
  （Henaff et al., ICML 2023：episode 之间共享结构少时 episodic bonus 最有效，ALFWorld 正是这样）。
  所以我们不能把它当成自己的方法，只能说我们在受控条件下检验了它。
- **"第一瓶颈"超出了证据**：1.5B、ALFWorld、50 步；GiGPO 论文里 GRPO 150 步能到 56.8%。
- **会丢掉我们预注册的研究本身**：H2 的 null、coupling fidelity 不预测训练效果，这些负结果都没了位置，而课程明确看重负结果。

**提议的主线：** 我们原本想设计能帮小模型 agent 在 GRPO 下学得更好的 progress reward，并在训练前判断哪些会失败。
- **正面：** task-stage progress 在封存集上有帮助，而且是内容在起作用（对 GRPO +7.1，对打乱的 placebo +9.4，预注册）。
- **负面：** 我们的 coupling 不比现有的好（H2 null），对 planner 的准确度也预测不了哪个 reward 有用。
- **决定性的因素：** reward 是否为浪费的步骤扣分。一个不带任何进度信号的重访惩罚就拿到最好方法的大部分增益；
  同样大小的惩罚打在随机步上毫无作用；只堵一条浪费的路，agent 就学会走另一条。进度信号在此之上仍有增量（+9.3）。

**RQ：** RQ1 Better（内容是否有用、我们的 coupling 是否更好）· RQ2 什么让 dense reward 有效或失败
（重访惩罚的分解、placebo、拆分、学出来的钻空子、注入实验的剂量结果、critic 那几个 rung）· RQ3 Measurable
（训练前能否判断）· 外加一个 Robustness 小节（标准基线对照、seed 噪声、训练预算、150 步）。
昨天的写法规则继续有效（"revisit penalty" 的叫法、单 seed 标注和 10 分门槛、GiGPO 在 RQ1、critic rung 放附录）。

**对你那几节的影响：**
- **Intro** 从原来的问题开头（progress reward 对小模型 agent 有没有用、什么让它有效或失败、训练前能否判断），
  重访惩罚作为我们的发现出现，而不是作为方法。
- **Related Work** 需要覆盖：Dupty et al. 2026 和 episodic novelty（Henaff et al. 2023）；
  agent 的 process reward（Setlur et al. ICLR 2025、ReasonRAG NeurIPS 2025、RLVMR ICLR 2026、GiGPO NeurIPS 2025）；
  PRM hacking（Gao et al. 2024、Cheng et al. NeurIPS 2025 "Stop Summation"）；potential-based shaping（Ng et al. 1999）；
  内容 vs 密度（"Spurious Rewards" ICML 2026 和质疑它的 "Reasoning or Memorization?"）。

所有数字仍然在自动生成的证据页里：`analysis/babel_prm/overview/index.html`（本地浏览器打开；已按新方向更新）。

**请你确认这个方向，或者告诉我要改哪里。**

**另外，我会另写一版 Introduction**（`report/sections/01_introduction_rqs.tex`），这样我后面写的几节（RQ2、RQ3、
Robustness、Discussion、Limitations）能和同一个叙事保持一致。这不是要替换你的版本：`main.tex` 里有一个开关。
现在默认（包括 Overleaf）编译按 RQ 组织的这一版；你的 `01_introduction.tex` 原样保留，在 `main.tex` 第一行加
`\def\IntroOriginal{}` 就会编译你的版本。两版都写完后我们再一起比较，选更好的那版，或者合并。

## 2. 关于同步（Babel 的 git 没有 subtree）

我核对过：你手动推到 Overleaf 的内容和 repo 的 `report/` 完全一致（tree `45dc8b7`），所以这次没有问题。
但手动复制有一个风险：如果 Overleaf 上已经有人改过、还没拉回 repo，复制过去会把那些改动覆盖掉。
以后请从有 `git subtree` 的机器（比如你的 Mac，Apple 自带的 git 就有）跑 `shared/sync_overleaf.sh`，
或者只在 repo 里提交，由我来同步。

## 3. 1.9% inert 的 seed 1 结果（用了你导出的 `fpi30_s1`）

1.9% inert − 30% inert（都是 seed 1）：valid_seen +2.7 [−0.2, +5.5]，probe +4.7 [+0.4, +9.0]。
方向和 seed 0 一致（+10.9 / +2.0），但更小；seed 1 的 30% inert 臂本身比 seed 0 好（.157 对 .125），
说明它的"失败"部分取决于 seed。`fpb30_s1` 的评测出来后再补上和后退臂的比较。

我的 Andrew ID（`hanyuzho`）已经写进 `main.tex` 了。
