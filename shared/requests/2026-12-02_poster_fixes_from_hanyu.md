# 给 Wendy：海报的几处小改建议（Hanyu）

**2026-12-02 23:00 ET 更新，对照 `93ce579`（D147）之后的 `analysis/babel/poster/Main.dc.html`（= artifact 上线版）。**
新加的 Problem 框和"How each reward reads one episode"那张表很好——那是两张海报里把 inert-pay 讲得最清楚的东西；
页脚的代号串删掉、"Also measured"删掉也都对。下面是还剩的几处，第 1 条是结构上的，其余都是改字级别的：

1. **"做法与实验设置"仍只在页脚一句 Approach。** 课程要求原文：
   > Your poster should make three things easy to understand: the problem and why it matters; your approach and
   > experimental setup; your results and the main lessons from them.

   问题和结果现在都清楚了，但读者还看不到"进度奖励怎么接进 advantage"和"实验分几层、各在什么数据上"。
   建议一个以图为主的小格子（约 90 词）：
   - 一条流程：Rollouts → 进度估计 Φ(s) → coupling 进 advantage → GRPO 更新；
   - 三层实验，三个小框：◼ 离线审计（1,024 条，不训练）→ ○ 探索性（dev，1 seed × 30 步）→
     ● 预注册确认（134 个 held-out 游戏，3 seeds × 50 步）。**这条同时当作各格证据等级的图例**，第 2 条也就有了着落。
   我们的版本（`analysis/babel_prm/poster/v4_e2/`）第 2 格就是这样做的，可以直接参考。

   **D147 的新标签反而让这一点更明显：**
   - 左上那格标成 "2 · Approach · the test we built"，但它展示的是**结果**（+6.6 / −1.4、cycle 72、gap 2.22）；
     真正的做法（estimator × coupling、三层实验）仍只在页脚。建议它标成 "3 · Result"，再补一个真正的 Approach 格子。
   - 按阅读顺序（左→右、上→下），编号是 **1 → 2 → 3 → 3 → 3 → 2 → 3 → 4 → 3**：
     "2 · Approach · what a reward must score" 那张表排在三个结果格之后。编号不按顺序，就起不到"按三段读"的作用。
     建议把那张表挪到上排、紧挨 Problem（它正好是"先看懂 reward 读轨迹的方式"），让编号从左上到右下单调递增。

2. **第 1 格（Experiment）和第 3 格（gate 散点）没标单 seed，第 1 格也没有区间。** 两格的增益都来自
   **1 seed × 30 步 × dev 集**；而页脚 Setup 仍写"50 steps, 3 seeds"，读者会以为这两格也是。
   建议各加一行"Single seed, 30 steps, dev games"，第 1 格给出区间：back-pay **+6.6 [+2.7, +10.7]**，
   inert **−1.4 [−4.5, +1.6]**（跨 0）。出处：`FINAL_REPORT.md` Headline 3；`analysis/babel/site/data.json` 的 `s3`。

3. **第 2 格这句和本格自己的数字矛盾：** "It predicted two estimators we never trained, including a teammate's learned value."
   E6（learned value）**训练过**——它正是下面"8 / 10 … Two exceptions sit in hacked and do not hack"里的两个例外之一
   （另一个是 E1+state1；见 `FINAL_REPORT.md` Headline 3 第 5 条）。真正没训练过的只有 E7。建议改成
   "It also predicts the frozen LLM judge, which we never trained: weak but harmless." 顺带也去掉了"a teammate's"这个人称。

4. **"两个"还是"三个"不一致。** 页眉是 *Measure these three*，首句仍是 *Two numbers … predicted which*，
   第 2 格标题仍是 *Two offline numbers predict the outcome*。既然 10/10 要靠 loop-closure，建议统一成"three"。

5. **散点里的代号仍没解释。** `E2`、`E3`、`E1+noise`、`E1 exact` 建议直接用名字
   （subgoal certificate / task-stage rules / noisy planner / exact planner）。页脚那串已经删了，很好。

6. **页脚 "H. Zhou’s track." 这个署名请去掉。** 整张海报只有这一处挂个人名字，读起来有点怪。
   建议写成 "A learned value refit online trains level with outcome-only (+0.9 pts)."——
   顺带把 `+.009` 改成百分点，和全图其他数字一致。

7. **第 5 格表格的两处措辞。**
   - 表里 open drawer 1 已标成 **inert**，很好；但下面的说明仍是 "pays the step where **nothing changed**"。
     审计里 inert 的定义是**真实距离不变**（`src/stage0/metrics.py:127`，`dt == 0`），抽屉其实是打开了的，
     建议改成 "pays the step that makes no progress"。
   - "pays inert" 那一列每步都付 +1，是一种示意设计（D146 也这么写），**不是**第 1 格那个"30% 注入"的 arm。
     建议列名或说明里加 "(illustrative)"，免得读者把 6 / 4 当成实测。

8. **页眉 "Measure these three, on logs you already have" 说得太便宜了。** inert-pay、recall、loop-closure
   都是对着**真实进度**算的（`src/stage0/metrics.py` 里的 `dt` 来自精确规划器 h*），所以光有日志不够，
   还得有一份真实进度的参照（我们这里是 exact planner，在一批 rollout 上）。没有 planner 的环境里这一步本身就是难点。
   建议改成 "Measure these three on a sample of logs, against a reference for true progress"，
   或在 Limits 里加一句。我们自己的版本也漏了这一点，会一起补上。

不需要答复，按你判断取舍即可。
