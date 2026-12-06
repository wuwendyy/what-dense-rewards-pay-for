# 给 Wendy：报告的方向（12-06 更新：回到原来的问题，仍在讨论，请你确认）

谢谢你的快速回复和 seed-1 的导出。下面第 1 节是 12-06 改过的方向，**还在讨论中，请你看过后确认或提修改**；
第 2、3 节和昨天一样。**第 4 节是 12-06 晚上新加的：报告分成了两个互不冲突的版本，并请你看看我的 Introduction 和术语。**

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

**另外，我会另写一版 Introduction**，这样我后面写的几节（RQ2、RQ3、Robustness、Discussion、Limitations）能和同一个
叙事保持一致。（12-06 晚上更新：之前 `main.tex` 里的 Introduction/Results 开关已经去掉，改成两个完整、互不冲突的版本，
见第 4 节。）两版都写完后我们再一起比较，选更好的那版，或者合并。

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

## 4. 12-06 晚上：报告分成两个互不冲突的版本；请你看看我的 Introduction 和术语

**为什么分。** 今天我们两边改了同一批文件（`main.tex`、`custom.bib`、`sections/03_data.tex`），每次同步 Overleaf 都会冲突。
所以 `report/` 里现在有两个完整的版本，彼此不共用任何要改的文件（commit `c301cef`）：

| | 你的版本 | 我的版本 |
|---|---|---|
| 主文件 | `main.tex` | `main_hanyu.tex` |
| 各节 | `sections/` | `sections_hanyu/` |
| 参考文献 | `custom.bib` | `custom_hanyu.bib` |

- **你的版本就是你的内容**：`main.tex` 恢复成你原来的样子（你的标题、`\nocite{*}`，去掉了我加的 Introduction/Results 开关，
  作者信息用现在的邮箱写法）；`sections/03_data.tex` 恢复成你写的 Data（和 `analysis/babel/report_drafts/03_data.tex` 一样）；
  `custom.bib` 恢复成我加文献之前的样子。你的其它各节没有动。
- **我的版本**在 `sections_hanyu/` 里继续写：按 RQ 组织的 Introduction 和 Results、我的 Data，其余各节目前是空的占位。
  我不会再改 `main.tex`、`sections/` 和 `custom.bib`；也请你只改你那三处，这样就不会再冲突。
- **怎么切换**：本地编译 `main.tex` 或 `main_hanyu.tex`（`latexmk -pdf main.tex` / `latexmk -pdf main_hanyu.tex`）。
  在 Overleaf 上是 Menu → Main document 选哪个文件。这个设置是整个项目共用的，所以编译前选你自己的那个就行；它只决定编译
  哪个文件，不会改动任何内容。
- **同步**：照常用 `shared/sync_overleaf.sh`。如果它报冲突，但 Overleaf 上其实没人改过，那是脚本把上一次的推送又合并了一遍：
  先确认 `overleaf/main` 和上次同步时的 `report/` 一样，然后保留自己这边（`git checkout --ours`）即可。

**请你看看我的 Introduction 和术语。** 我的 Introduction 在 `report/sections_hanyu/01_introduction.tex`（编译 `main_hanyu.tex`
就能看到），标题是 *Progress Rewards for Small LLM Agents: What Helps, What Fails, and What You Can Tell Before Training*。
请你读一遍；如果你同意下面的用词，也请按它改你负责的几节（Related Work、Method、RQ1 和 sealed 结果），这样两版比较或合并时
用词一致。

正文术语（按 ALFWorld 文献的叫法，例如 GiGPO、Dupty et al.）：
- game → **task**；attempt → **episode**；六类任务 → **task types**。
- `valid_seen` / `valid_unseen` → **seen / unseen split**。正文不用 "sealed"：在 Method 里平实地说 unseen split 只在训练结束后
  评测一次。
- 我们自己的 split：`rl_train` → **train**（ALFWorld 原来的 split 写成 `\texttt{train}`）；`dev` → **dev**；train probe →
  **train-eval**。
- 指标 → **success rate**；训练长度 → **training steps**。
- arm → method 或 variant；placebo → **uninformative baseline**（shuffled、turn-number）；重访惩罚的几个变体（罚随机动作、
  只罚状态不变、只罚回到旧状态）→ **ablations**；screen → exploratory experiments。
- anti-loop / wasted moves → **revisit penalty**；它罚的是 **redundant actions**，分两类：让状态不变的动作，和回到已访问
  状态的动作。
- "pre-registered" 不放在 Introduction；在 Method 里用一两句平实地说明哪些是事先定好的（假设、指标、多重比较校正）。
- 正文里不把我们的 coupling 叫 "FluxPO"（那是之前项目的名字，而且 coupling 不是贡献），写 **a bounded additive coupling**。
- 美式拼写（penalize、normalize、centered、behavior）。

**引用。** 我的 Introduction 不点名 Dupty et al.，但 Related Work 里必须引用它并说明区别（同一个 benchmark 的同期工作：
他们用 PPO，没有 placebo、没有拆分、没有和 progress reward 的比较）。我新加的文献在 `custom_hanyu.bib`，需要的话可以复制到
你的 `custom.bib`：`henaff2023study`、`setlur2025rewarding`、`shao2025spurious`、`cheng2025stop`、`ai2026shape`（SHAPE，
ACL 2026）、`forbes2026preventing`（AAMAS 2026）、`dupty2026productive`、`shridhar2020alfred`、`cote2018textworld`、
`helmert2006fast`。关于"非 potential 的 process reward 会被钻空子"，我的 Introduction 用的是 2025–26 的论文；
Ng et al. 1999 和 Randløv & Alstrøm 1998 留给 Related Work 讲理论来源。
