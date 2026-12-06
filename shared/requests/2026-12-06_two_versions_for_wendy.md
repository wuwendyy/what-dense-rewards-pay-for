# 给 Wendy：报告分成两个互不冲突的版本；请你看看我的 Introduction 和术语（12-06 晚上）

接着 `2026-12-06_decisions_for_wendy.md`。那份第 1 节里说的 Introduction 开关（`\IntroOriginal`）已经不用了，改成下面的两个版本。

## 1. 报告分成两个互不冲突的版本

**为什么分。** 今天我们两边改了同一批文件（`main.tex`、`custom.bib`、`sections/03_data.tex`），每次同步 Overleaf 都会冲突。
所以 `report/` 里现在有两个完整的版本，彼此不共用任何要改的文件（commit `c301cef`）：

| | 你的版本 | 我的版本 |
|---|---|---|
| 主文件 | `main.tex` | `main_hanyu.tex` |
| 各节 | `sections/` | `sections_hanyu/` |
| 参考文献 | `custom.bib` | `custom_hanyu.bib` |

- **你的版本就是你的内容**：`main.tex` 恢复成你原来的样子（你的标题、`\nocite{*}`，去掉了我加的 Introduction/Results 开关，
  作者信息用现在的邮箱写法）；`sections/03_data.tex` 恢复成你写的 Data（和 `analysis/babel/report_drafts/03_data.tex` 一样）；
  `custom.bib` 恢复成我加文献之前的样子。你的其它各节和你最新的提交（`4e895a6`）一样，没有动。
- **我的版本**在 `sections_hanyu/` 里继续写：按 RQ 组织的 Introduction 和 Results、我的 Data，其余各节目前是空的占位。
  我不会再改 `main.tex`、`sections/` 和 `custom.bib`；也请你只改你那三处，这样就不会再冲突。
- **怎么切换**：本地编译 `main.tex` 或 `main_hanyu.tex`（`latexmk -pdf main.tex` / `latexmk -pdf main_hanyu.tex`）。
  在 Overleaf 上是 Menu → Main document 选哪个文件。这个设置是整个项目共用的，所以编译前选你自己的那个就行；它只决定编译
  哪个文件，不会改动任何内容。
- **同步**：照常用 `shared/sync_overleaf.sh`。如果它报冲突，但 Overleaf 上其实没人改过，那是脚本把上一次的推送又合并了一遍：
  先确认 `overleaf/main` 和上次同步时的 `report/` 一样，然后保留自己这边（`git checkout --ours`）即可。

## 2. 请你看看我的 Introduction 和术语

我的 Introduction 在 `report/sections_hanyu/01_introduction.tex`（编译 `main_hanyu.tex` 就能看到），标题是
*Progress Rewards for Small LLM Agents: What Helps, What Fails, and What You Can Tell Before Training*。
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

## 3. 引用

我的 Introduction 不点名 Dupty et al.，但 Related Work 里必须引用它并说明区别（同一个 benchmark 的同期工作：
他们用 PPO，没有 placebo、没有拆分、没有和 progress reward 的比较）。我新加的文献在 `custom_hanyu.bib`，需要的话可以复制到
你的 `custom.bib`：`henaff2023study`、`setlur2025rewarding`、`shao2025spurious`、`cheng2025stop`、`ai2026shape`（SHAPE，
ACL 2026）、`forbes2026preventing`（AAMAS 2026）、`dupty2026productive`、`shridhar2020alfred`、`cote2018textworld`、
`helmert2006fast`。关于"非 potential 的 process reward 会被钻空子"，我的 Introduction 用的是 2025–26 的论文；
Ng et al. 1999 和 Randløv & Alstrøm 1998 留给 Related Work 讲理论来源。
