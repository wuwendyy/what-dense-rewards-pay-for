# COLLISIONS — 新文献与仓库已有方法/想法的撞车清单

日期：2026-10-20。撞车一律按“已被做过”处理，并写明撞在哪。判定词：**完全撞车 / 部分重叠 / 互补 / 无关**。
“读到”：原文＝本地 pdftotext 读过（页码为 PDF 页）；摘要＝只读摘要页；unverified＝仅子任务转述。

## 一、汇总

| # | 仓库方法/想法 | 撞车论文 | 判定 | 撞在哪 | 已回头修订 |
|---|---|---|---|---|---|
| 1 | FluxPO（＝LexiFlux-GRPO）主体 | ProCredit 2609.27532；Tev 2610.18868；DARS 2610.01207 | 部分重叠（目标/粒度/信号/机制按“已被做过”） | outcome＋potential 差分、成功严格高于失败、turn 级、精确/可验证进度、telescoping | IDEAS_AGENTIC.md 末尾 2026-10-20 节 |
| 2 | FluxPO 的 actor 度量/守恒 | FACTOR 2608.07118；BATON 2609.19830 | 部分重叠 | action-mean surrogate＝分配 credit（Eq.5/6/10，p.3–4）；trajectory mass normalization | 同上 |
| 3 | FluxPO 的 semantic-shuffle 控制 | 2608.19760；FACTOR Table 4 | 部分重叠 | marginal-matched shuffle（Table 1，p.5）；CreditShuffled（Table 4，p.7） | 同上 |
| 4 | IDEAS_AGENTIC W-01 “ablation 确认这一步有没有用”／回滚实测护城河 | 2608.19760；2609.33875（Counterfactual Rollout Replay，摘要） | 部分重叠 | executed-replay / 状态恢复后分支，用终局减反事实回报作 step advantage | IDEAS_AGENTIC.md 末尾节 |
| 5 | planner-free subgoal certificate（简历第四条，offline 4,032,989 transitions） | VICT 2608.28128；ProCredit §3.2；Tev §3.2；SWE-MILE 2609.32631；DARS | 部分重叠 | “由任务目标与环境反馈构造的中间进度信号”这一思路已有多篇；精度/召回对 exact planner 的校准测量仍未见同类（unverified） | 同上 |
| 6 | FRONTIER Move 2：warm-start 臂“无人做过” | Simple-OPD 2608.06802；Semi-OPD 2610.11291；2609.28145 | 部分重叠 | 同学生/同数据的 warm-up 研究已有（见下） | FRONTIER.md 末尾节 |
| 7 | FRONTIER Move 1：credit-placement 置换对照 | 2608.31046；2608.18271（相邻，非同构） | 互补，未被做过 | 未见 sum-preserving 逐序列奖励置换 | FRONTIER.md 末尾节 |
| 8 | FRONTIER Move 3：OPD 家族噪声审计／评测噪声 | 2609.25173；TRACE 2610.11678；2608.18066 | 部分重叠（方法学） | 方差/重复报告的元分析与重跑翻转率已测 | FRONTIER.md 末尾节 |
| 9 | “不要做 dense credit for long-horizon agents”（FRONTIER DO NOT DO） | 本次 credit/PRM 两方向共 ~30 篇 | 确认 | 该方向在窗口内继续大量涌现（GiGPO 后继：PGPO、GRAFT、GACA、MileGPO…） | 无需改 |

## 二、逐条证据

### 1. FluxPO 主体 ← ProCredit / Tev / DARS
详见 `FLUXPO.md` §3、§5。要点：ProCredit Eq.5/11（p.5–6）、Table 1（p.7）：4B TGC 71.53±0.48 对 GRPO 66.32±1.27，GRPO-Φ 65.40±4.12，GiGPO 64.53±3.78；Tev Eq.4（p.6）、附录 B（p.32）、Table 5（p.9）；DARS κ=1 telescoping（p.6）、Table 1（p.7）。三者均为窗口内（2026-10 前后）发表。

### 2. 度量 / 守恒 ← FACTOR、BATON
FACTOR：action-mean 比 token-mean 高（Table 2，p.6，ALFWorld 92.0±0.5 对 90.3±0.9，3 seed）；其 value head 为学习得到，非精确 oracle。BATON：Trajectory Mass Normalization，摘要级。

### 4. 回滚实测 ← 2608.19760 / 2609.33875
`IDEAS_AGENTIC.md` 2026-07-23 记“唯一的护城河是回滚实测”（该节已写 4 篇已有，非 0 篇）。2608.19760 在 ALFWorld 上以 executed replay 重采样每个决策点的替代动作并向前 roll 出终局（Table 3、Table 4），发现 30.5% 的决策点存在非零 replay 对比（摘要）；2609.33875 在 SWE-bench Verified 上用可分叉环境做反事实回报，报告 41.7% 对 36.7%（延长 GRPO，等 wall-clock；abstract only，unverified）。判定：回滚/重放式 step 贡献测量在 ALFWorld（2608.19760）与 SWE（2609.33875）均已有；T-1 的差别仅在“可证明最优 h*（PDDL）作 V*、精确最优优势”这一信号，不是“测量方式”。

### 6. Move 2 ← Simple-OPD 等
- **Simple-OPD 2608.06802**（原文，§Experimental Setup，p.2）：学生 Qwen3-1.7B-Base；教师为 **Qwen3-8B-Base 经 DAPO-Math-17K 训练**；每个 warm-up 检查点后接 **75 步** OPD；以 MATH-500 等平均。与 Move 2 的差别：教师 8B（不是 4B-Base-GRPO）、OPD 仅 75 步（不是 279 步）。因此“compatible-teacher、DAPO-17k、1.7B-Base 学生的 warm-up vs base-init 无人做过”这一句**不再成立**，应改为“同学生/同数据已有短程（75 步）研究；279 步长程与 n=500 基准、多 seed 对照仍可做”。
- Semi-OPD 2610.11291（摘要级）：离线学生 rollout 在 17 组师生对中 14 组优于 OPD（学生含 Qwen3-1.7B/4B）。
- 2609.28145（摘要级）：OPD 作为 RL 之前的阶段；DAPO-Math 17K 的文本 RL（页码未核）。
- 更正（子任务转述有误）：子任务称 Simple-OPD 用“4B 教师”，原文为 8B-Base。

### 7. Move 1（未被做过）
2608.31046（摘要，v2 2026-09-24）：教师信号含噪，固定单一负 advantage 与教师 advantage 效果相当；OPSA 在 AIME24 +35.41 Avg@32（abstract only）。2608.18271：另一道题的解答作特权信息有时优于正确解答。二者支持“信号位置/内容的作用被高估”，与 Move 1 同方向，但**不是** sum-preserving 逐序列置换；Move 1 仍开放。注意 2608.04408 的 v2、v3 已被作者撤稿（"false information"），不引用。

### 8. Move 3 ← 评测噪声
2609.25173：259 篇 agent 安全论文中 58% 未报方差，n=100 时最小可检出差 18.2 pp（摘要，unverified）；TRACE 2610.11678：τ²-bench 同 agent 重跑 15–36% 任务结果翻转（摘要，unverified）。

## 三、不撞车但需处理（新增必读）
- 2608.19760、2609.02417：对 dense 步骤信用的有效性给出反证（见 FLUXPO.md §1.5）。
- C3 2610.19695：奖励侧 process-PPO 在 WebShop 上 69.0%→11.2%、截断率 86.2%（子任务转述 Table 7/8，**我未核原文**，unverified）。
