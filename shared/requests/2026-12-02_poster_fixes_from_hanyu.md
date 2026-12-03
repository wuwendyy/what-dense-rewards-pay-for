# 给 Wendy：海报的几处小改建议（Hanyu）

**2026-12-02 22:00 ET。** 读的是 `cbae118`（D145）之后的 `analysis/babel/poster/Main.dc.html`。
新加的 Problem 框和那段真实轨迹（"What the reward must score"）很好——那是两张海报里把 inert-pay 讲得最清楚的东西。
"Also measured" 删掉也对。下面是还剩的几处，第 1 条是结构上的，其余都是改字级别的：

1. **"做法与实验设置"仍只在页脚一段。** 课程要求原文：
   > Your poster should make three things easy to understand: the problem and why it matters; your approach and
   > experimental setup; your results and the main lessons from them.

   问题和结果现在都清楚了，但读者还看不到"进度奖励怎么接进 advantage"和"实验分几层、各在什么数据上"。
   建议一个以图为主的小格子（约 90 词）：
   - 一条流程：Rollouts → 进度估计 Φ(s) → coupling 进 advantage → GRPO 更新；
   - 三层实验，三个小框：◼ 离线审计（1,024 条，不训练）→ ○ 探索性（dev，1 seed × 30 步）→
     ● 预注册确认（134 个 held-out 游戏，3 seeds × 50 步）。**这条同时当作各格证据等级的图例**，第 2 条也就有了着落。

2. **第 1 格（Experiment）和第 3 格（gate 散点）没标单 seed，第 1 格也没有区间。** 两格的增益都来自
   **1 seed × 30 步 × dev 集**；而页脚 Setup 写的是"50 steps, 3 seeds"，读者会以为这两格也是。
   建议各加一行"Single seed, 30 steps, dev games"，第 1 格给出区间：back-pay **+6.6 [+2.7, +10.7]**，
   inert **−1.4 [−4.5, +1.6]**（跨 0）。出处：`FINAL_REPORT.md` Headline 3；`analysis/babel/site/data.json` 的 `s3`。

3. **"两个"还是"三个"不一致。** 页眉是 *Measure these three*，首句仍是 *Two numbers … predicted which*，
   第 2 格标题仍是 *Two offline numbers predict the outcome*。既然 10/10 要靠 loop-closure，建议统一成"three"。

4. **代号仍没解释。** 散点里的 `E2`、`E3`、`E1+noise`、`E1 exact`，页脚 Setup 的 `E1–E7 × C1/C2/C5/C6/GiGPO`。
   散点建议直接用名字（subgoal certificate / task-stage rules / noisy planner / exact planner）；
   页脚已经有"Seven progress estimators × six couplings"，代号那串可以删。

5. **"H. Zhou’s track." 现在成了页脚的粗体小标题，比之前更显眼。** 整张海报只有这一处挂个人名字，读起来有点怪。
   建议去掉署名，写成"A learned value refit online trains level with outcome-only (+0.9 pts)."——
   顺带把 `+.009` 改成百分点，和全图其他数字一致。

6. **例子轨迹里 "open drawer 1 · nothing changed" 的措辞。** 审计里的 inert 定义是**真实距离不变**
   （`src/stage0/metrics.py:127`，`dt == 0`），而开抽屉其实改变了世界状态，只是没让目标更近（h* 8→8）。
   站在海报前一定有人会指出"抽屉明明打开了"。建议改成 "no progress"（或 "distance unchanged"）。

不需要答复，按你判断取舍即可。
