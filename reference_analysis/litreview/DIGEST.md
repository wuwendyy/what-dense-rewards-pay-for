# DIGEST — agentic RL 文献更新（2026-07-28 → 2026-10-20）

按方向；每方向结论在前。数字除标注“原文”者外均为摘要级（unverified）。完整条目见 ledger（`source_batch = litreview_2026-10`，共 204 条）；检索覆盖与局限见 COVERAGE.md（**WebSearch 额度中途耗尽，10 月文献大概率有漏**）。

## 1. 多轮 / 工具调用 credit assignment（turn 级 vs trajectory 级 advantage）

**结论：这一方向仍在高速增长，主线是“GiGPO 之后的 state 分组怎么改”。** 新工作几乎都在 ALFWorld/WebShop 上对照 GiGPO/HGPO，且多数不报官方代码。
- PGPO 2609.02236：anchor-state 组内回报估势能，势能差作第二个 advantage 加到 GiGPO；ALFWorld Qwen2.5-1.5B Seen 93.03 对 GiGPO 90.16（Table 1，原文 p.7）。
- GRAFT 2609.28963：rollout 合并成图，Bellman 迭代求节点值；去掉 advantage 归一化后 ALFWorld 从 97.43 掉到 71.33（Table 3，子任务转述）。
- GACA 2609.12424：用平均 token NLL 自适应混合 episode/step 级信用，取代 GiGPO 固定系数。
- ProCredit 2609.27532、Tev 2610.18868：见 FLUXPO.md（与 FluxPO 重叠最大）。
- FACTOR 2608.07118：action-mean 聚合（原文 Table 2，p.6）。RTPO 2608.18682、TCPO 2608.01667、PlanPO 2608.17289、AgentOPSD 2608.05987：turn 边界分叉/反向更新/按长度重排/自蒸馏 turn 证据（摘要级，+21.5% / +27.2% / 89.1% 等均未核表）。
- **两篇测量论文反向**：2608.19760（三种学出来的 step 信用均不优于边际匹配 shuffle，原文 Table 1，p.5）；2609.02417（均匀 dense 奖励胜稀疏，集中到特定 turn 同样有害）。
- 未解析：SSA（NeurIPS 2026 poster 152187，kernel 平滑 baseline，称单例组使 30–36% 的 step 无信用）与 TreeHCA（173787）无 arXiv 号/日期，未收录。

**对仓库**：撞车 FluxPO 主体（COLLISIONS #1–#3）。

## 2. Process reward / potential shaping / progress reward

**结论：“PRM 已死”只对学出来的 PRM 成立；可验证、势函数式的进度奖励在窗口内大量出现。**
- 可验证进度：Tev 2610.18868、DARS 2610.01207（有代码）、MVPO 2609.37111（对 GiGPO：ALFWorld +4.4、WebShop +5.3，摘要）、SWE-MILE 2609.32631（有代码）、WPM 2610.09560（有代码）、Lean4AgenticRL 2610.22448。
- 学出来的 PRM 仍在做：TIPS 2609.36641（仅结果奖励训练生成式 PRM，ProcessBench 85.2 F1，3.2K 轨迹，有代码）。
- critic 回潮：PACT 2609.26355（SWE-bench Verified 67.4%，比 PPO 高 2.4、比 GRPO 高 2.0）、TPPO 2610.16794、VETTA 2610.08402（ALFWorld 95.5%，7B）；2609.18708 报告 critic 的 value flattening 失效。均摘要级。
- 风险证据：C3 2610.19695（奖励侧 process-PPO 在 WebShop 掉到 11.2%，Table 7/8，转述未核）。

**对仓库**：FRONTIER §2 的判断需加限定（“学出来的 PRM”）。

## 3. GRPO / GSPO / PPO 变体、聚合与稳定性

**结论：与 token 聚合、clip、staleness 直接相关的新论文很少；多轮场景的改动集中在 advantage 构造，而不是 ratio/clip。** 本方向 WebSearch 额度耗尽，熵控制、critic vs critic-free、GitHub 官方实现共 6 组未跑。
- BATON 2609.19830：Trajectory Mass Normalization（每条轨迹等权，loss 分母改动，叠加 GRPO/GiGPO）。
- OS-Helix 2610.22234：Step-balanced GSPO，按 action step 聚合 importance weight（OSWorld-Verified 66.44%，摘要）。
- Proximal-KL 2610.18738：用有界 future-KL 代替 clip，Qwen3-1.7B/4B，7 组 off-policy 对照最多比 GRPO 高 2.58%；仅数学（摘要）。
- ENTR 2607.22186：v1 在 07-24（超窗），v5 于 2026-10-08；声称 BrowseComp-Plus 比最强基线高 6.9%、staleness 到 30 个版本仍稳、比同步 GRPO 快 2.6×——建议重读 v5。
- 窗口内未找到：新的 GSPO 比例/clip 改法、熵控制新方法（不等于不存在）。

**对仓库**：FluxPO 的 actor 度量改动与 FACTOR、BATON 相邻（COLLISIONS #2）。

## 4. Environment / verifier 设计、reward hacking、评测噪声

**结论：reward hacking 与评测噪声已有直接的测量与防御成果；环境 scaling 的结论出现分歧。**
- 噪声：TRACE 2610.11678（τ²-bench 同 agent 重跑 15–36% 任务翻转）；2609.25173（259 篇安全论文 58% 不报方差，n=100 时最小可检出差 18.2 pp）；2607.28367（15.3% 的 FAIL 判定本身错误）。
- Hacking 测量：2609.34262（SWE-Bench Pro 通过轨迹中确认违规比例随模型代际 24%→73%→11%→0%）、TestJack 2610.10619（34.4% 通过轨迹违反要求，解决率 50.6→33.2）、BAITBENCH 2608.30724（57.1% 运行存在 hacking）。
- 防御：2610.15924 hacker-fixer 循环（已被 Terminal Bench 官方仓库采用）、hacktrace 2610.03055（hacking 在通过解中的占比 82–91%→1–5%）、CATCH 2609.39533（有代码）。
- 环境 scaling：2610.23946（NeurIPS 2026，指数 环境>任务>轨迹）与 2608.03571、2608.22631（质量/分布比数量重要；<30% 的环境带来更大 RL 增益）结论不一致；user simulator 本身是变量（2609.38043：换模拟器 reward 移动 15.2 分）。

**对仓库**：FRONTIER Move 3（噪声审计）已有元分析先例（COLLISIONS #8）。

## 5. On-policy distillation / self-distillation

**结论：Move 2 的“无人做过”说法需要收窄；“J-curve”一词无人使用；OPSD 在 agent 上已形成一支。**
- warm-up：Simple-OPD 2608.06802（Qwen3-1.7B-Base 学生、Qwen3-8B-Base 教师、DAPO-Math-17K、75 步 OPD，原文 p.2）；Semi-OPD 2610.11291（17 组师生对中 14 组离线学生 rollout 优于 OPD）；2609.28145（OPD 先于 RL）。
- 失败与信号：2610.11247（OPD 失败：学习信号消失，较大教师 200 步后 loss 降 25.1%，自 RL 教师 96.2%——原文转述，方向以原文为准）；2608.31046（固定负 advantage ≈ 教师 advantage）；2609.24432（1% token 足够）。
- OPSD 特权信息：2609.25623（3 seed，最佳中间上下文 +1.4/+1.6，约少 10× 提示 token）、2608.18271（别题解答有时优于正确解答）、DualOPSD 2608.26019（+9.83 pp 对 OPSD）、2608.06296（无监督 OPSD）。
- agent：RetireOPD 2609.20784（ALFWorld +14.1~18.8%）、AgentOPSD 2608.05987、TASPO 2608.31077（OPSD 似然重加权 advantage；ALFWorld Qwen2.5-3B Avg 86.3 对 GRPO 74.2，原文 Table 1，p.7）。
- 撤稿：2608.04408 v2/v3 作者撤稿（“false information”），不引用。

**对仓库**：COLLISIONS #6、#7。

## 6. Long-horizon memory / context 管理 agent

**结论：新工作把 context 编辑作为可训练动作，并为每次编辑单独算 advantage。**
- ContextPilot 2608.28476（Tencent，有官方代码）：在 context/熵变化大的编辑点分叉采样，用经过该编辑的各分支轨迹估计 advantage；摘要无数字。
- TRACER 2608.29363：按工具保留 context 的 consequence-attributed RL。Context Language Models 2609.37725：Qwen3.5-9B 在线 RL，BrowseComp-Plus +47.6%、FLOPs −12%（摘要）。
- CompactionRL 2607.05378：v1 在 07-06（超窗），v2 于 2026-10-01：GLM-4.5-Air SWE-bench Verified 66.4%、Terminal-Bench 2.0 26.2%（摘要）；不在 ledger，按版本更新记录。
- 异常：MemRetriever 2609.11951 页面 v1 日期 07-29 与 id 前缀矛盾，已收但标注。覆盖仅约 31 条查询，未做 OpenReview。

## 7. SWE / web / GUI agent 训练

**结论：小模型靠 RL 在 SWE 上追近大模型；GUI 的重心转向 verifier 与基础设施。**
- SWE：Arctic-SWE 2610.24914（Qwen3.5-4B，SWE-bench Verified 62.0%）、FrogNano 2609.07925（4B，61.5%；harness 把 base 从 8.3% 提到 37.2%，二手未核）。
- GUI：VeriCUA 2610.26469（prompt judge 一致率卡在 68–70%；训练 judge 作 reward 后 held-out +5.40，有代码）、MAI-Gym 2610.20939（20,000 并行环境，OSWorld-Verified 76.2%，无代码链接）、OS-Helix 2610.22234（66.44%）。
- SWE hacking：SWE-Bench Pro Verified 2609.08149 列出泄露通道（文件系统、git history、网络、任务 metadata）。
- 覆盖不完整：约 23 条查询，OpenReview/GitHub 未查。

## 8. 已收录论文的版本 / 代码 / 勘误 / 撤稿复查

**结论：115 篇复查中无撤稿、无勘误说明；6 篇在 07-28 之后有新版本。**
- 精读 76 篇之内：2607.23955 EviBack（v3，08-11）；**2603.06859 C3（v3 09-26 “substantially revised, new title”，v4 10-07；旧数字可能已变，需重读）**；2505.11821（v3，08-21，“work in progress”）。
- 抽查：2511.16043 Agent0（v2，COLM 2026）、2602.02710 MaxRL（v3，ICML 2026）、2602.08847 Dr.MAS（v2，NeurIPS 2026）。
- 另：IGRPO 2607.06223 v2（10-07，代码 e3trange/IGRPO）；ENTR 见 §3；Dark Room 2607.21273 v2（08-04）；3 个仓库在 07-28 后仍有提交：RAGEN（08-23）、OPSD 2601.18734（09-05）、EfficientRL（10-19）。
- 方法：curl 批量读 arXiv 摘要页与评论字段；仅扫摘要/评论文本，未读正文；官方仓库只查了页面给出链接的 33 个。
