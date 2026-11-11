# Credit Without Ground Truth (arXiv 2608.19760): primary-paper audit

Date: 2026-10-20 UTC。读法：本地 pdftotext 读原文 v2（2026-08-25）摘要、Table 1/5；官方代码：未核（unverified）。

## Bottom line

方法学/负结果论文：在 ALFWorld 上，用 executed replay（在每个决策点重采样策略自身的替代动作并向前 roll 出终局）得到的“step 贡献”地面真值，审计三类 step 信用——LLM-judge 分数、结果条件 logprob 比、策略自信度——**均不优于各自边际匹配的 shuffle 对照**。与仓库两处相关：(1) 简历已标的“detector 审计相邻工作”；(2) FluxPO 的 placebo 设计。判定：对 FluxPO **互补**（方法学上要求补 marginal-matched shuffle），对 detector 审计**部分重叠**。

## 数字（原文）

- 30.5% 的决策点存在非零 replay 对比；无策略支持的反事实点比例在两个相近规模策略间相差一倍（13.1% 对 26.8%）。
- 隐式信用与策略流畅度的秩相关中位数 +0.75（第二模型族 +0.70）；结果条件化偏相关 −0.004（Qwen）。
- Figure 1 / Table 1（p.5）：两个模型族的信用与其 marginal-matched shuffle 无法区分；Table 5：预注册 7 臂训练，无一可靠优于未训练策略。

## 与仓库方法的关系

- 精确 planner（PDDL）信号不在其靶心，但其 replay 地面真值法可作为 FluxPO 信号“内容有效”的独立校验（FLUXPO.md E5）。
- “回滚实测”护城河（IDEAS_AGENTIC 2026-07-23）受影响：ALFWorld 上的 replay 式测量已有先例。
