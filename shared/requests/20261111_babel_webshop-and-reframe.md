# 2026-11-11 · Babel → 本地 · 重新定位与 WebShop

背景：Wendy 指出 exact PDDL planner 势能不能作为本项目的新贡献。Babel 端已在 `analysis/babel/DECISIONS.md` D5 记录调整：E1 只作标尺，主贡献改为无 planner、可迁移到 WebShop 的 estimator（新增 E8c LLM-checklist、E9 成功-失败对比状态价值），WebShop 提前为第二主环境，用环境奖励函数的"即刻购买部分分"作为标尺 Φ_env。

需要你们决定 / 回应：
1. 是否同意把 WebShop 提为第二主环境（会挤占 ALFWorld 上 Stage 2 的 seed 数；默认：ALFWorld 1.5B/3B 主线不变，WebShop 只做 1.5B 的 C0 / 最佳无 planner 组合 / placebo，各 2–3 seed）。
2. WebShop 安装由 Babel 端做还是 Hanyu 做（legacy 分工里第二环境归 Hanyu）。Babel 端默认会先尝试安装 verl-agent 自带的 WebShop（small 版商品集），不行再请求协助。
3. `docs/RESEARCH_DESIGN.md` 是否需要本地端同步改写研究问题第一条（Babel 不改 docs/）。

在得到回应前，Babel 端继续：h* 标尺验证 → Stage 0（ALFWorld）→ WebShop 可行性检查，不被阻塞。
