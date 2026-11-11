# Speaker script — Project Hours (target 6:30, hard range 6:00–7:00)

Read the English paragraph aloud. The Chinese paragraph is the same content, for checking. Pace: about 140 words per minute. Slide numbers match `project_hours_slides.pptx` / `.pdf`. Total English: about 846 words: 6:03 at 140 words per minute, 5:17 at 160 words per minute; the timing table at the end lists what to cut if behind.

Division of speaking (every member must participate): Wendy: slides 1–7 and 9; Hanyu may add the closing request on slide 9. Hanyu: slide 8 (environments, baselines, metrics). Hanyu's part is about 106 words; Wendy can hand over with "Hanyu will describe the tasks and metrics."

---

## Slide 1 — Title (0:00–0:10, ~25 words)

**EN:** Hello, we are Team 30, Wendy Wu and Hanyu Zhou. Our project asks whether a better reward can make small language-model agents learn better, stably and in a way that generalizes, and how to tell that the gain is not reward hacking.

**中:** 大家好，我们是第 30 组。项目要问的是：更好的 reward 能否让小模型 agent 稳定地学得更好、并且能泛化，以及如何确认这个提升不是 reward hacking。

---

## Slide 2 — 1. Research topic (0:10–0:55, ~100 words)

**EN:** Our topic is credit assignment and reward design in agentic RL. An agent acts for tens to hundreds of turns and receives one reward at the end, so it is hard to tell which turns helped. We want to know whether a better reward can really give a small model a better learning process and better performance, rather than a score that can be hacked or that does not generalize. Many papers add dense progress credit, but they are hard to compare and hacking is rarely tested. So we study a candidate reward and ask five questions about it.

**中:** 研究主题是 agentic RL 里的 credit assignment 与 reward design。agent 走几十到上百轮，只在结尾拿一个奖励，很难知道哪几轮有用。我们想知道：更好的 reward 能否真的让小模型有更好的学习过程和表现，而不是一个可被 hack、或无法泛化的分数。很多论文加了稠密进度信用，但环境、信号和 seed 各不相同，也很少检验 hacking。所以我们研究一个候选 reward，并问五个问题：有没有用、信号是否真实、有没有被 hack、学习过程是否改善、能否泛化。

## Slide 3 — 2. Related work: peer-reviewed (0:55–1:40, ~80 words)

**EN:** For related work, we start with how credit is assigned today. The first approach groups steps by the state they reach, so similar states share a baseline; this is our main baseline. Its weakness is that many groups have one member and give no signal, so later work matches states more softly. Other work uses structure instead: plan hierarchies, milestones, or information gained per turn. All of them still derive credit from the outcome, not from an exact measure of progress.

**中:** 相关工作先看现在怎么分配 credit。第一类按所到达的状态给 step 分组，相似状态共享基线，这是我们的主要基线；它的弱点是许多组只有一个成员、没有信号，所以后来的工作用更柔和的方式匹配状态。另一类通过结构来给 credit：计划的层级、沿任务的 milestone、或每一轮获得的信息量。但它们的 credit 仍然来自结果，没有一个使用精确的外部进度度量。

## Slide 4 — 2. Related work: recent preprints (1:40–2:25, ~80 words)

**EN:** More recent preprints go one step further and add a progress signal. One rewards each turn by the change in a verifiable progress measure; another adds the oracle's progress at the end of the episode. These raise accuracy, but two studies warn that the signal itself may not be the reason: learned step credit does no better than a shuffled copy, and a dense prediction reward can collapse training while placebos match the real signal. So whether a progress signal truly helps is still open.

**中:** 近期的预印本更进一步，加入了进度信号：有的按每轮可验证进度的变化给奖励，有的在回合末加入 oracle 的进度。它们提高了准确率，但有两项研究提醒，起作用的可能不是信号本身：学出来的 step credit 不比打乱的副本更好，稠密的预测奖励可能让训练崩溃，而安慰剂与真实信号相当。所以进度信号是否真的有效，仍是开放问题。

## Slide 5 — 2. Related work: the gap (2:25–3:00)

**EN:** This leaves a gap. Each of these methods is tested in its own environment, with its own signal and seeds, so we cannot tell whether a progress reward truly helps. No one has held the oracle fixed and changed only how it enters training, and placebo controls exist for learned or prediction-based signals, not for an exact planner signal. So our contribution is a more effective measurement: placebo signals, guard ablations, and held-out and cross-environment tests, applied to our candidate reward and to the closest designs. We will test that collapse directly, because our term is added after normalization. A null result is also informative.

**中:** 缺口：这些方法各自在自己的环境、信号和 seed 下测试，所以无法判断进度奖励是否真的有效。没有人固定 oracle、只改变它进入训练的方式，安慰剂对照也只用在学出来的或预测类信号上，没有用在精确 planner 信号上。所以我们的贡献是更有效的衡量：安慰剂信号、护栏消融、以及 held-out 与跨环境测试，用在我们的候选 reward 和最接近的设计上。我们会直接检验那种崩溃，因为我们的项加在归一化之后。空结果同样有信息量。

---

## Slide 6 — 3. Proposed approach (3:00–3:50)

**EN:** Our current candidate reward adds a bounded progress term to the outcome advantage: beta times progress, with beta below one half. It may change as we learn. The progress term is the change in planner distance to the goal. Three testable properties follow. First, a success in a group stays above any failure, so the outcome ordering is never reversed. Second, progress summed over a closed state cycle is zero, so looping earns nothing. Third, if any label is missing, the trajectory falls back to outcome-only training. The credit rule is shared with two recent published designs; what is new is a more effective way to measure whether such a reward really works. We ablate content, placement, coupling, guard and optimizer.

**中:** 方法：我们当前的候选 reward 是在结果 advantage 上加一个有界进度项（β 乘进度，β 小于 1/2），研究中可能会改变；进度项是 planner 到目标距离的精确变化。由此得到三个可检验的性质：一，同组内成功始终高于失败，结果排序不会被颠倒；二，沿封闭状态环路求和为零，绕圈拿不到奖励；三，任何标签缺失，整条轨迹退回只用结果训练。credit 规则与两个近期已发表的设计共有；新的是一套更有效的衡量方式，判断这类 reward 是否真的有效。我们消融五个因素：内容、位置、耦合方式、护栏、优化器。

---

## Slide 7 — 3. The experiment (3:50–4:40)

**EN:** Our experiment runs one reward idea against a series of controls, with the same model and setup. First the floor: RL with only the outcome reward. Then our candidate reward. To check that the signal itself matters, two placebos: the same progress values shuffled, and a version that uses only the turn index. Then two recent published reward designs, re-implemented on the same oracle, plus a state-grouped baseline. We judge by success on held-out games, with bootstrap intervals and the test fixed in advance. The gain counts as real only if the candidate beats the floor and the placebos and shows no hacking; beyond prior work only if it also beats the published designs. For hacking, we remove each guard in turn and measure loops and detours. Then we revise the reward and repeat.

**中:** 实验是把一个 reward 想法和一系列对照放在同样的模型和设置下比较。先是底线：只用结果奖励的 RL。然后是我们的候选 reward。为了检验信号本身是否重要，加两个安慰剂：把同样的进度数值打乱，以及只用回合序号的版本。再加两个近期已发表的 reward 设计，在同一个 oracle 上重新实现，外加一个按状态分组的基线。评判标准是 held-out 游戏上的成功率，用 bootstrap 区间，并且事先定好。只有候选 reward 胜过底线和安慰剂、且没有 hacking，改进才算真；还要胜过已发表的设计，才算超出前人。研究 hacking 时，逐个去掉护栏，测量绕圈和绕路。然后修订 reward 再重复。

---

## Slide 8 — 4. Experimental plan: tasks, baselines, metrics (4:40–5:30) — Hanyu

**EN:** For the experimental plan, our main task is ALFWorld, where a planner gives the exact distance to the goal. We will add a second environment, and a cheap one for hacking tests. We start with exact progress from a planner, and try estimated progress if compute allows. We start with a 3B model, and use a smaller one for quick sweeps. We will try different training methods, and both the methods and the baselines are prone to change as we learn more. We use at least three seeds. We measure held-out success, signs of hacking, and how training behaves over time.

**中:** 实验计划：主任务是 ALFWorld，planner 能给出到目标的精确距离。我们会再加一个环境，以及一个便宜的环境做 hacking 测试。先用 planner 给出的精确进度，算力允许再试估计的进度。先用 3B 模型，小一点的模型用来快速扫参。我们会试不同的训练方法，方法和 baseline 都可能随着了解加深而变化。至少用三个 seed。我们测量 held-out 成功率、hacking 迹象，以及训练过程随时间的表现。

---

## Slide 9 — 4. Budget and timeline (5:30–6:30) — Wendy

**EN:** On budget, we count cost in runs. The first priority is a core of twelve runs; the rest are added only if time allows. Cost per run is unknown, so a first-week smoke test sets the cut-off. We already train 3B to 30B models with automatic restart, and training uses no API. We would like your feedback on two things: whether this scope suits a workshop-level project, and whether three seeds on small models are enough. Thank you.

**中:** 预算：以 run 为单位计成本。第一优先级是核心的 12 个 run，其余的只在时间允许时再加。每个 run 的成本还未知，所以第一周的冒烟测试会定下取舍线。我们已经能自动重启地训练 3B 到 30B 的模型，训练不用 API。想请您反馈两件事：这个范围对 workshop 水平的项目是否合适，小模型上 3 个 seed 够不够。谢谢。

---

## Timing checkpoints

| Slide | Ends at | If behind |
|---|---|---|
| 2 | 0:55 | Drop the hacking sentence |
| 4 | 2:25 | Skip the last two sentences |
| 5 | 3:00 | Skip the "null result" sentence |
| 7 | 4:40 | Shorten the arm list to A0, A1, A5, A7, "and rivals A2, A3, A4" |
| 9 | 6:15 | Skip the tier details |

## If the TA interrupts with likely questions

- **"Isn't this already done by ProCredit/Tev?"** Yes for the credit rule, and we say so on slide 6. The credit rule is shared; our contribution is the measurement: matched comparison, placebos, hacking arms and generalization tests, which none of them report together.
- **"Will it fit on Babel?"** We already train 3B–30B models with automatic restart on Babel; the week-1 smoke test confirms GRPO memory, with LoRA and 1.5B as fallbacks.
- **"What if nothing separates?"** That is a reportable result: we document why the hypothesis was plausible and analyze why it failed.
- **"Why ALFWorld?"** Exact planner distance, standard benchmark for GiGPO, PGPO, FACTOR and DARS, no sandbox.
- **"What did Hanyu contribute?"** Second environments, evaluation harness, hacking casebook; both rerun the full pipeline.
