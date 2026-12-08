# 给 Wendy：final 版本初稿（report/final/），怎么整合的、改了什么、还要你确认什么（12-07）

接着 `2026-12-07_report_structure_for_wendy.md`。我把两个版本逐节对比过了（你的 `wendy/v2_1207/` 和我的 `hanyu/v2/`），
在 `report/final/` 起了一个最终版的初稿。你的两个文件夹和顶层工作副本我都没有动。

## 0. 怎么看

Overleaf：Menu → Main document 选 `final/main.tex`。本地：`cd report/final && latexmk -pdf main.tex`。
正文（摘要到 Team Member Contributions，含 Limitations 和 Ethics）在第 9 页结束，References 从第 10 页开始，
全文 17 页。从文件夹编译和从 `report/` 根目录编译（模拟 Overleaf）结果逐字相同。

## 1. 基础：你的 v2

对比下来，你的框架更好，所以以你的 v2 为底：

- 标题和"每次只变一个性质的受控研究"的框架；摘要和引言里"progress reward 通常按准确度评价"的 gap、
  placebo 研究作为对照（我们做同样的控制，结论相反）；
- Related Work 里把 revisit penalty 定位成符号相反的 count-based bonus，Dupty et al. 作为 baseline 来拆解；
- Method 里关于什么算 revisit 的解释（需要的返回会到达新状态、远离目标不罚、clean/cool 的缺陷）和明确写出的 pre-registration；
- Results 里正文的置信区间、带 trained Δ 的离线评估表、"为什么 agreement 不行（87.3% 的步不改变距离）"、
  MVPO 和 progress+penalty 没有可靠差别（+3.7 [−1.4, 8.6]）、WebShop 上 revisit penalty 的结果；
- Discussion 的 properties 表、"为什么这里内容有用而 placebo 研究里没用"、"Beyond ALFWorld" 那段。

## 2. 从我的 v2 移过来的

- **150 步的结果**（你的 v2 里还没有）：错误奖励（付 30% 无进展步的 planner）30 步时没被利用，150 步时被利用了
  （第 85–119 步之间 no-op 从 47% 升到 89%，最后 seen 上成功率为 0）；同样训 150 步的 GRPO 没有崩
  （到第 143 步训练成功率仍在 15–17%）。放进了 RQ2、RQ3、Robustness、Discussion、Limitations 和附录 A.7。
- RQ2 里一个紧凑的定性例子（Figure 3，"put a candle in cart"，revisit penalty 8 步成功 vs GRPO 50 步失败，动作逐字取自评估日志），
  满足 spec 对正文"concrete examples"的要求；完整轨迹仍在附录图里。
- Dupty et al. 的具体信息（PPO、300 步、ALFWorld 94.0%）。
- Discussion 里一句"研究 agent 时应该和环境对应的 uninformative baseline 以及 revisit penalty 比较"。
- Team Member Contributions 用的是我之前定的措辞（见第 5 节，需要你确认）。

## 3. 对你 v2 的修正

1. 三处被 150 步结果推翻的说法：Discussion 说错误奖励"没有让 agent 更多地绕圈"；Limitations 说"唯一的长跑没有 GRPO 对照"；
   Robustness 说"没有同样长度的 GRPO 就不能判断"。
2. 估计器清单：Method 里漏了 group Monte Carlo、hindsight 算成了两个；统一成"七个估计器，hindsight 一个、两种变体"。
   另外"只训练了前三个"不对：learned regressor 也训练过（exploratory），所以是四个。RQ3 的"five of the eight"改成"five of the seven"。
3. 按任务类型的分析（clean/cool/heat）来自 seen split，不是 held-out。
4. 引言里"92 of 128 groups"后面引用了 Figure 1，但图里没有这个；引用移到了 revisit penalty 那句。
5. 单位："points / percentage points"统一成 %（成功率的绝对差，Method 的 Metrics 里写明了）。

## 4. 因为没有已提交的数据而拿掉的（数据提交后可以加回）

按我们"数字只取自结果文件或证据页"的规则，这几处在仓库里找不到来源：

- 离线表里 30%-inert planner 的 loop credit 3.16（没有 source 注释，`results/` 里也找不到）。正文改用训练日志里可查的
  "about 300 times the clean planner's"（`win(fx:cycle_mass, steps 0-4)`：157.8 vs 0.49）。
- revisit penalty 150 步跑在 dev 上的 44.5/57.8/64.8/64.1%（来自 cluster 上的 `val_step*.jsonl`，不在仓库里）。
- Limitations 里部分长跑的数字（`analysis/babel/LONG_HORIZON_PARTIAL.md`）。
- seed 1 的 injected-error 对比 +4.6（`analysis/babel/STAGE3_SEED1.md`；seed 1 的 backward-paying 评估不在 `results/` 里，
  `results/babel/stage3/summary.json` 里也只有 seed 0）。

如果你把对应的 run 文件提交到 `results/`，这些都可以加回去（`final/README.md` 里也记了）。

## 5. 请你确认

1. **Team Member Contributions**：现在用的是我定的版本（写明谁写了哪些节）。你的 v2 写的是"各自起草了完整版本，最终版合并两者"，
   也没有列谁写哪节。`sections/10_contributions.tex` 开头有注释写了两种说法。请定一个。
2. **`wang2026darkroom`（arXiv 2607.21273）**：引言和 Related Work 里"content-free placebos 在 ALFWorld/WebShop 上和 dense
   next-observation-prediction reward 一样好"这句话靠它。这是你加的，我这边核实不了，请确认引用和描述都准确。
3. **谁来最后组装 `final/`**：之前说好定下来再动，我先起了这个初稿，方便我们在同一个基础上改。如果你更想用别的方式组装，告诉我。
4. 几个我替我们做的选择（都可以改）：单位用 %；正文用一个主表（factorial 图和离线图在附录）；不放 RQ takeaway 框，
   用 Discussion 的 properties 表做总结；Ethics 用你的单段版本。

## 6. 注意

- **页数很紧**：第 9 页大约只剩一行余量。加任何内容都要同时删同样多的字；从本地编译检查第 9 页最后一行和第 10 页第一行（References）。
- **改 `final/` 前先 pull，改完马上同步**，避免我们两个人同时改同一节。同步还是按之前的做法：先只拉
  （`shared/sync_overleaf.sh pull`），核对 `report/` 没被意外改动，再推。
- 每个数字旁边都有 `% src:` 注释；你的几节原来缺的我补上了（Data、Method、Discussion 等）。
