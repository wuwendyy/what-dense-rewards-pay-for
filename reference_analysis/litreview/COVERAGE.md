# COVERAGE — 各方向检索覆盖证明

执行日期 2026-10-20；截止点 2026-07-28（见 SCOPE.md）。下表数字来自各子任务写下的原始记录（`queries`、`sources_checked`）；“命中”= 该方向核实后进入范围的论文条数（跨方向重复在合并时去重，总入库数见 ledger 追加记录）。

## 重要局限（先读）

- WebSearch 的会话级额度（约 200 次）被各子任务共享，**在多数方向中途耗尽**。耗尽后改用 arxiv.org/abs 逐页核实、papers.cool 语义检索、arXiv API（对 FLUXPO-A 有效）。arxiv.org/search 与 export.arxiv.org 在多处返回 429。
- **未检查**：OpenReview ICLR 2027 投稿列表（搜索引擎未索引）、GitHub 直搜（仅看了论文页写明的仓库链接）、extended 模式基本未用。2610 月的论文索引在搜索引擎里很薄，**10 月份文献大概率有漏**。
- 多数论文只读到摘要页；表号/页码仅在“精读审计”的论文上给出（见 FLUXPO.md、COLLISIONS.md）。其余数字均标 unverified（abstract only）。

## 汇总

| 方向 | 查询数 | 论文条数(原始) | relevance≥4 | 备注 |
|---|---:|---:|---:|---|
| 多轮/工具调用 credit assignment；turn/trajectory 级 advantage；GiGPO 后继 | 27（extended 0） | 13 | 10 | 见下 |
| PRM / 可验证 process reward / potential shaping / progress reward | 49（extended 1） | 61 | 15 | 见下 |
| GRPO/GSPO/PPO 变体；归一化、聚合、clip、staleness | 26（extended 4） | 11 | 7 | 见下 |
| environment / verifier 设计；reward hacking；评测噪声 | 41（extended 0） | 81 | 37 | 见下 |
| OPD / OPSD / 自蒸馏；warm-up / J-curve / privileged context | 27（extended 2） | 31 | 16 | 见下 |
| long-horizon memory / context 管理 agent | 31（extended 3） | 8 | 3 | 见下 |
| SWE / web / GUI agent 训练 | 24（extended 6） | 11 | 10 | 见下 |
| FLUXPO 近邻 A：potential/priority/cycle/oracle shaping | 39（extended 1） | 23 | 12 | 见下 |
| FLUXPO 近邻 B：loss 度量/守恒重分配/placebo/命名 | 16（extended 2） | 16 | 6 | 见下 |
| 已收录论文版本、代码、勘误、撤稿复查 | 0（extended 0） | 0 | 0 | 见下 |


## 多轮/工具调用 credit assignment；turn/trajectory 级 advantage；GiGPO 后继

来源：
- WebSearch standard (26 queries run; shared web-search budget then exhausted)
- arxiv.org/abs pages fetched for 15 ids (v-history, dates, abstracts)
- neurips.cc/virtual/2026 listing pages seen only in search snippets (fetch failed: socket hang up)
- local: notes/FRONTIER.md section 5 DO NOT DO; IDEAS_AGENTIC.md W-01..W-06; scratchpad/existing_ids.tsv
- NOT checked: openreview ICLR 2027 (not indexed), GitHub, arXiv listing pages, PDFs (no tables read)

关键词（逐条）：

- `GiGPO anchor state grouping step-level advantage multi-turn agent arXiv 2026` — standard; 命中 9; 范围内新增 1; found State2State only
- `turn-level advantage multi-turn tool-use agent reinforcement learning credit assignment August 2026` — standard; 命中 9; 范围内新增 0; TRACE 2607.13988 is 2026-07-15 -> old
- `state-grouped advantage estimation LLM agent critic-free repeated states` — standard; 命中 10; 范围内新增 0; only GiGPO mirrors
- `tree-based rollout credit assignment agentic RL step-level advantage prefix sharing 2026` — standard; 命中 9; 范围内新增 0; RTMC/PORTool/TreeHCA/TRACE(2606.11119); none in scope except TreeHCA unverified
- `arxiv 2608 multi-turn agent policy optimization fine-grained credit assignment` — standard; 命中 9; 范围内新增 1; PGPO
- `arxiv 2609 agentic reinforcement learning turn-level credit` — standard; 命中 9; 范围内新增 2; AgentOPSD, RTPO
- `hindsight credit assignment tree multi-turn LLM agents TREEHCA` — standard; 命中 10; 范围内新增 0; TreeHCA NeurIPS 2026 listing, no arXiv id found
- `potential-guided policy optimization anchor state group multi-turn ALFWorld WebShop` — standard; 命中 9; 范围内新增 0; PGPO confirmed
- `GiGPO extension similar states clustering step-level grouping non-identical states agent RL` — standard; 命中 10; 范围内新增 0; nothing; led to later SSA query
- `ICLR 2027 submission multi-turn agent RL credit assignment OpenReview` — standard; 命中 9; 范围内新增 1; Coverage Not Targeting; no ICLR 2027 listings indexed
- `segment-level advantage multi-turn agent RL sparse reward Qwen3 ALFWorld WebShop 2026 new method outperforms GiGPO` — standard; 命中 10; 范围内新增 1; GRAFT, GAGPO(2605 old)
- `GiGPO baseline outperforms tool-use agent credit September 2026` — standard; 命中 9; 范围内新增 0; nothing new
- `tau-bench tau2-bench multi-turn RL per-turn credit assignment verifier` — standard; 命中 9; 范围内新增 3; TCPO, FACA, Coverage; 2604.02869 old
- `search agent reinforcement learning turn-level reward information gain follow-up IGPO 2026 new` — standard; 命中 10; 范围内新增 0; IGRPO 2607.06223 submitted 2026-07-07 (old; v2 2026-10-07)
- `hierarchical advantage trajectory-level and turn-level mixing coefficient multi-turn agents GRPO variance analysis` — standard; 命中 9; 范围内新增 0; Drowning in Routine 2606.22164 (June, old)
- `SWE agent RL step-level credit assignment long-horizon software engineering rollouts branching` — standard; 命中 9; 范围内新增 0; RTMC 2604 old; 2609.12424 surfaced via alphaxiv
- `counterfactual replay turn credit LLM agent resample from intermediate state advantage` — standard; 命中 9; 范围内新增 1; Credit Without Ground Truth
- `critic-free value estimation agent rollouts shared prefix MC state value turn-level GRPO 2608` — standard; 命中 9; 范围内新增 0; RTPO; ClawGym II 2608.16798 not credit-focused
- `arxiv 2610 agentic RL credit assignment turn-level October 2026` — standard; 命中 9; 范围内新增 0; no 2610 ids indexed
- `step-level advantage estimation agent RL graph merging identical states Bellman trajectory graph GraphGPO follow-up` — standard; 命中 10; 范围内新增 0; SALT 2510.20022, G2PO/GraphGPO already in ledger
- `multi-turn RL LLM agents advantage normalization turn-level bias length variance heterogeneous turns analysis 2026` — standard; 命中 9; 范围内新增 0; older only (Dr.MAMR 2511, SORL)
- `process reward model agent web navigation step reward tree search RL 2026 August September` — standard; 命中 10; 范围内新增 0; nothing in scope
- `state abstraction anchor grouping embedding similarity GUI agent step-level group relative advantage` — standard; 命中 10; 范围内新增 2; TRCA; SSA NeurIPS 2026 poster
- `benchmark study comparing credit assignment methods GRPO GiGPO turn-level multi-turn agents empirical seeds reproducibility` — standard; 命中 10; 范围内新增 1; ProCredit
- `Structured State Abstraction kernel-smoothed advantage estimator ALFWorld WebShop` — standard; 命中 9; 范围内新增 1; LSTAE; SSA only on neurips.cc
- `What Makes Two States the Same value-aware state matching arXiv` — standard; 命中 9; 范围内新增 0; no arXiv id found
- `HGPO hierarchy-of-groups ... (attempted)` — standard; 命中 0; 范围内新增 0; search budget exhausted; not run

## PRM / 可验证 process reward / potential shaping / progress reward

来源：
- arxiv.org/abs/<id> pages (WebFetch) for every verified paper: title, authors, v1 date, versions, abstract, code link, comments
- papers.cool/arxiv/search (semantic search, 25 hits per query, 30+ queries)
- WebSearch standard/extended (arXiv, OpenReview, ICML/NeurIPS virtual pages, aclanthology)
- arxiv.org/search (HTTP 429, not usable)
- OpenReview ICLR 2027 (no submissions visible through the engine)
- GitHub: only code links stated on arXiv abs pages; no repository was opened

关键词（逐条）：

- `process reward model agentic arXiv 2608 OR 2609 OR 2610 step-level reward LLM agents` — standard; 命中 9; 范围内新增 0; only 2606.26080 (old) and known AgentPRM; web engine is weak at date filtering
- `potential-based reward shaping LLM agent reinforcement learning 2026 arXiv` — standard; 命中 10; 范围内新增 1; 2608.18008
- `information gain intrinsic reward multi-turn search agent RL arXiv September 2026` — standard; 命中 9; 范围内新增 0; only IGPO 2510.14967 (already indexed)
- `verifiable process rewards dense reward hacking agentic RL arXiv 2026` — standard; 命中 9; 范围内新增 0; VPR 2605.10325 (indexed), CVT-RL 2606.05263 (old)
- `progress reward long-horizon agent policy optimization step-level advantage 2026` — standard; 命中 10; 范围内新增 0; ProGPO indexed; Progress Advantage 2606.26080 is old
- `process advantage verifier PAV progress reward follow-up 2026` — standard; 命中 9; 范围内新增 0; no direct PAV follow-up found in range; PRIME (ACL 2026) is a benchmark not checked
- `"process reward" LLM agents arxiv.org 2609` — extended; 命中 9; 范围内新增 1; surfaced 2609.19101 (reward hacking monitor)
- `step-level reward model for web agents GUI agents trajectory reward model released September 2026` — standard; 命中 10; 范围内新增 0; nothing in range
- `PRM reward hacking process reward exploited policy RL October 2026` — standard; 命中 10; 范围内新增 0; Reward Under Attack 2603.06621 (old)
- `dense reward shaping GRPO multi-turn agent turn-level reward ALFWorld WebShop new method 2026 August` — standard; 命中 10; 范围内新增 0; RSPO 2607.04713 dated 2026-07-06 -> excluded_old
- `implicit process reward policy log-ratio step credit agents ICLR 2027 submission` — standard; 命中 10; 范围内新增 0; ICLR 2027 submissions not visible via engine
- `openreview ICLR 2027 process reward model reinforcement learning language model agents` — standard; 命中 9; 范围内新增 0; no ICLR 2027 OpenReview pages indexed
- `papers.cool: process reward agent` — standard; 命中 25; 范围内新增 0; semantic, not date sorted; no 2608+ hit
- `papers.cool: process reward model reinforcement learning credit assignment 2026` — standard; 命中 25; 范围内新增 2; 2608.27906, 2609.13425(diffusion, skipped)
- `papers.cool: potential-based reward shaping language model` — standard; 命中 25; 范围内新增 1; 2608.08158
- `papers.cool: information gain reward agent reinforcement learning` — standard; 命中 25; 范围内新增 0; nothing in range
- `papers.cool: dense reward hacking agentic RL step-level` — standard; 命中 25; 范围内新增 4; 2609.39533, 2608.17776, 2610.12822, 2610.22448
- `papers.cool: verifiable process rewards agentic RL` — standard; 命中 25; 范围内新增 2; 2610.22448, 2609.24071
- `papers.cool: progress reward long-horizon LLM agent policy optimization` — standard; 命中 25; 范围内新增 6; 2609.37111, 2610.18868, 2609.03383, 2610.13020, 2609.37119, 2608.05446
- `papers.cool: process reward model PRM reasoning` — standard; 命中 25; 范围内新增 0; all older
- `papers.cool: turn-level reward multi-turn agent credit search agent` — standard; 命中 25; 范围内新增 6; 2608.01667, 2610.08402, 2609.02417, 2608.24588, 2608.07118, 2610.12828
- `papers.cool: generative reward model step verification thinking PRM` — standard; 命中 25; 范围内新增 0; 2610.21125 is diffusion, skipped
- `papers.cool: intermediate reward exploited policy gaming process supervision` — standard; 命中 25; 范围内新增 2; 2610.23223, 2610.14022
- `papers.cool: agentic process reward model tool use step reward training` — standard; 命中 25; 范围内新增 1; 2610.01207 (also 2609.15066 Koa, not relevant)
- `papers.cool: milestone subgoal reward viability potential agent` — standard; 命中 25; 范围内新增 2; 2609.37111, 2609.32631
- `papers.cool: value of information reward belief change answer confidence RL` — standard; 命中 25; 范围内新增 2; 2608.24214, 2609.35074
- `papers.cool: PRM robustness hackability over-optimization process reward` — standard; 命中 25; 范围内新增 2; 2608.30051, 2610.23223
- `papers.cool: critic value model token-level advantage LLM PPO revival` — standard; 命中 25; 范围内新增 9; 2609.18708, 2610.16794, 2609.32791, 2609.26355, 2609.37825, 2610.15840, 2607.27631 and others
- `papers.cool: step-level advantage Monte Carlo rollout tree process supervision without reward model` — standard; 命中 25; 范围内新增 2; 2609.36641, 2608.27985(MCTS theory, skipped)
- `papers.cool: PRM is dead or alive do we need process reward model RLVR` — standard; 命中 25; 范围内新增 1; 2609.35472 (discrete diffusion PRM guidance, edge)
- `papers.cool: teacher dense token-level reward vs process reward model comparison` — standard; 命中 25; 范围内新增 9; mostly OPD papers (other direction's scope): 2608.11698, 2610.14572, 2608.24696, 2608.27960, 2609.34849, 2610.09804 etc.
- `papers.cool: reward hacking dense reward LLM RL mitigation monitor` — standard; 命中 25; 范围内新增 3; 2609.39533, 2609.19101, 2608.17776
- `papers.cool: search agent RL intermediate reward evidence retrieval quality information gain` — standard; 命中 25; 范围内新增 2; 2610.20664; 2608.07531 has ID 2608 but listed date 2026-07-24 (excluded)
- `papers.cool: step reward code agent SWE process reward verifiable test execution` — standard; 命中 25; 范围内新增 2; 2608.22103, 2608.24135
- `papers.cool: outcome reward implicitly induces process supervision GRPO step level` — standard; 命中 25; 范围内新增 6; 2610.25269, 2608.12764, 2609.01658, 2608.31077, 2609.36641, 2610.09804
- `papers.cool: policy-invariant reward shaping LLM potential function optimal policy preserved` — standard; 命中 25; 范围内新增 2; 2608.18008; 2609.34695 is control theory, skipped
- `papers.cool: benchmark for process reward models agents step verification evaluation` — standard; 命中 25; 范围内新增 0; no new PRM benchmark in range
- `papers.cool: self-rewarding intrinsic progress signal without verifier agent RL` — standard; 命中 25; 范围内新增 3; 2610.12598, 2610.00126, 2609.36750
- `papers.cool: rubric reward hacking checklist process rubric RL agents` — standard; 命中 25; 范围内新增 6; 2609.34296, 2609.38847, 2608.11669, 2608.27505, 2608.09123, 2610.26685
- `papers.cool: GUI agent computer use step reward progress estimator RL` — standard; 命中 25; 范围内新增 0; nothing PRM-relevant in range
- `papers.cool: advantage shaping hindsight counterfactual credit LLM agents` — standard; 命中 25; 范围内新增 6; 2609.35084, 2608.29605, 2610.07349, 2608.19760, 2609.32694, 2610.25693
- `papers.cool: PRM policy optimization online RL learned step verifier co-evolve` — standard; 命中 25; 范围内新增 3; 2608.18682, 2608.00220, 2609.22700
- `papers.cool: process reward tool-call reward agentic RL reward design study` — standard; 命中 25; 范围内新增 0; nothing new
- `papers.cool: empirical study dense vs sparse reward LLM agents when does process reward help` — standard; 命中 25; 范围内新增 2; 2609.23808 FLARE; 2607.21273 (dated 2026-07-23, excluded_old)
- `papers.cool: progress estimation value function LLM judge step progress reward terminal bench SWE` — standard; 命中 25; 范围内新增 5; 2610.09560, 2609.31995, 2609.36684, 2610.22056, 2610.14146
- `papers.cool: generative verifier reward model reasoning RL trained jointly policy` — standard; 命中 25; 范围内新增 3; 2610.20174, 2610.19298, 2609.27572 (not fetched)
- `papers.cool: reward hacking length bias process reward premature termination` — standard; 命中 25; 范围内新增 3; 2609.33221, 2610.26496 (preference RM, not fetched)
- `technical report 2026 process reward model not used outcome reward only agentic RL critic token-level advantage GLM Kimi Qwen DeepSeek` — standard; 命中 9; 范围内新增 0; no new lab statements found by engine; FRONTIER.md claims not re-verified here
- `PRM revisited 2026 do we still need process reward models RLVR critique position paper` — standard; 命中 9; 范围内新增 0; no position paper found; PRISM 2606.09078 and EST-PRM 2606.00437 are pre-cutoff

## GRPO/GSPO/PPO 变体；归一化、聚合、clip、staleness

来源：
- WebSearch (arXiv-biased queries)
- arxiv.org/abs pages fetched: 2609.02236 2607.22186 2608.01667 2608.28128 2609.36178 2607.07508 2608.17289 2609.19830 2609.15987 2610.18738 2608.13505 2609.22083 2607.22724 2607.04963 2607.27973 2607.16244
- NeurIPS 2026 virtual poster 151195 (fetch failed: socket hang up)
- No OpenReview/ICLR 2027/GitHub check: search budget exhausted

关键词（逐条）：

- `GRPO variant advantage normalization agentic RL multi-turn arXiv 2026` — standard; 命中 9; 范围内新增 0; returned only pre-window (2505-2604)
- `GSPO GiGPO DAPO successor group policy optimization long-horizon agent August 2026` — standard; 命中 9; 范围内新增 1; PGPO
- `arxiv 2608 GRPO policy optimization LLM agents advantage estimation` — standard; 命中 10; 范围内新增 0; 2605/2606 only
- `arxiv 2609 multi-turn agentic RL policy optimization critic-free` — standard; 命中 9; 范围内新增 0; GAGPO/SeeUPO/RSPO all old
- `token-level loss aggregation denominator length bias GRPO 2026 new` — standard; 命中 9; 范围内新增 0; 2605.04077, 2606.16733 old
- `asynchronous off-policy staleness importance sampling agentic RL training stability 2026` — standard; 命中 9; 范围内新增 0; SAO 2607.07508 (07-08), ENTR 2607.22186 (07-24) both old
- `entropy collapse clip ratio asymmetric clipping RLVR long-horizon agent` — standard; 命中 9; 范围内新增 0; all 2025-2026H1
- `PPO critic value model LLM agent long-horizon VAPO successor turn-level value` — standard; 命中 9; 范围内新增 0; Turn-PPO 2512.17008, ProAct old
- `sequence-level importance ratio GSPO variant MoE training stability agent` — standard; 命中 9; 范围内新增 0; old
- `group relative advantage zero-variance groups sparse reward agent multi-turn fix` — standard; 命中 9; 范围内新增 0; 2606.10709, CIGPO 2606 old; NeurIPS 2026 Selective Rollout poster seen but page fetch failed
- `policy optimization LLM agents ICLR 2027 submission openreview turn-level advantage` — standard; 命中 9; 范围内新增 0; no ICLR 2027 listing indexed
- `arxiv 2608 policy optimization agentic RL tool use credit` — extended; 命中 9; 范围内新增 3; TCPO, VICT, ProVer
- `arxiv 2608 GRPO length normalization advantage std normalization bias analysis` — standard; 命中 9; 范围内新增 0; old; impossibility paper dated 2026-07-25 via aggregator, not verified
- `arxiv 2608 asynchronous RL LLM off-policy staleness agent rollout` — standard; 命中 10; 范围内新增 0; old
- `arxiv 2609 entropy regularization exploration collapse RL LLM agent` — standard; 命中 9; 范围内新增 0; EPO 2509.22576 only
- `arxiv 2608 PPO critic LLM agents value function multi-turn` — standard; 命中 9; 范围内新增 0; old
- `arxiv 2609 GiGPO anchor state grouping improvement step-level group` — standard; 命中 9; 范围内新增 0; PGPO, TAPO
- `arxiv 2608 importance sampling ratio clipping training inference mismatch agent RL` — standard; 命中 10; 范围内新增 0; old
- `arxiv 2609 dynamic sampling DAPO improvement rollout budget allocation agentic` — standard; 命中 9; 范围内新增 0; old
- `arxiv 2608 long-horizon software engineering agent RL training algorithm GRPO SWE-bench stability` — standard; 命中 9; 范围内新增 0; old
- `arxiv 2609 variance reduction baseline leave-one-out advantage LLM multi-turn` — standard; 命中 9; 范围内新增 0; old
- `arxiv 2608 trust region policy optimization LLM reasoning KL clip new objective` — standard; 命中 9; 范围内新增 0; old
- `Policy Optimization LLM agents arXiv August 2026 RL multi-turn ALFWorld WebShop` — extended; 命中 9; 范围内新增 2; PlanPO, BATON
- `Policy Optimization reasoning RLVR arXiv September 2026 clipping advantage token weighting` — extended; 命中 9; 范围内新增 2; Bellman PO 2609.15987 (math, relevance 3), Proximal KL 2610.18738
- `asynchronous agentic RL framework partial rollout staleness 2608 OR 2609` — extended; 命中 9; 范围内新增 2; Intern-S2, MintAct
- `(6 further queries: entropy-aware agent exploration; seq-vs-token IS multi-turn; critic vs critic-free empirical; Selective Rollout; collapse diagnosis; github official impl)` — standard/extended; 命中 0; 范围内新增 0; NOT RUN: WebSearch session budget (200) exhausted

## environment / verifier 设计；reward hacking；评测噪声

来源：
- arxiv.org/abs fetches
- arxiv.org/search (announced_date order) via WebFetch
- WebSearch (budget exhausted at ~25 calls by shared quota)

关键词（逐条）：

- `synthetic environment scaling agentic RL tool-use` — standard; 命中 None; 范围内新增 None
- `reward hacking agentic RL benchmark detection` — standard; 命中 None; 范围内新增 None
- `LLM judge reliability verifier agent trajectories` — standard; 命中 None; 范围内新增 None
- `benchmark contamination agent evaluation seed variance CI` — standard; 命中 None; 范围内新增 None
- `LLM-simulated environment / world model tool responses` — standard; 命中 None; 范围内新增 None
- `specification gaming coding agent tests` — standard; 命中 None; 范围内新增 None
- `reward model agentic process reward tool-use verifier` — standard; 命中 None; 范围内新增 None
- `verifiable environments computer-use agents task synthesis` — standard; 命中 None; 范围内新增 None
- `rubric reward hacking LLM judge` — standard; 命中 None; 范围内新增 None
- `SWE-bench weak tests verifier hardening` — standard; 命中 None; 范围内新增 None
- `MCP tool-use RL environment synthesis` — standard; 命中 None; 范围内新增 None
- `statistical significance agent benchmark noise` — standard; 命中 None; 范围内新增 None
- `ICLR 2027 OpenReview agentic RL env/verifier (nothing indexed)` — standard; 命中 None; 范围内新增 None
- `verifier robustness adversarial false positive` — standard; 命中 None; 范围内新增 None
- `agentic reward model benchmark` — standard; 命中 None; 范围内新增 None
- `procedurally generated environments RL` — standard; 命中 None; 范围内新增 None
- `terminal agent RL environments Docker verifier` — standard; 命中 None; 范围内新增 None
- `search-time contamination leakage` — standard; 命中 None; 范围内新增 None
- `LLM-as-judge agreement human agent evaluation` — standard; 命中 None; 范围内新增 None
- `tool failures noisy tools robustness` — standard; 命中 None; 范围内新增 None
- `CoT monitor reward hacking` — standard; 命中 None; 范围内新增 None
- `web agent environment simulator self-evolving` — standard; 命中 None; 范围内新增 None
- `task validity benchmark audit` — standard; 命中 None; 范围内新增 None
- `rubric-based reward agentic open-ended` — standard; 命中 None; 范围内新增 None
- `user simulator tau-bench reliability` — standard; 命中 None; 范围内新增 None
- `verifier noise false negatives RLVR` — standard; 命中 None; 范围内新增 None
- `arxiv search: reward hacking agent` — arxiv-search; 命中 None; 范围内新增 None
- `arxiv search: environment synthesis agentic RL` — arxiv-search; 命中 None; 范围内新增 None
- `arxiv search: LLM judge agent trajectories` — arxiv-search; 命中 None; 范围内新增 None
- `arxiv search: verifier RL agents reliability` — arxiv-search; 命中 None; 范围内新增 None
- `arxiv search: benchmark contamination agent` — arxiv-search; 命中 None; 范围内新增 None
- `arxiv search: agent benchmark variance seeds CI` — arxiv-search; 命中 None; 范围内新增 None
- `arxiv search: tool-use env RL MCP` — arxiv-search; 命中 None; 范围内新增 None
- `arxiv search: environment simulator world model` — arxiv-search; 命中 None; 范围内新增 None
- `arxiv search: specification gaming agents` — arxiv-search; 命中 None; 范围内新增 None
- `arxiv search: reward model agentic tool use` — arxiv-search; 命中 None; 范围内新增 None
- `arxiv search: scaling environments agents RL` — arxiv-search; 命中 None; 范围内新增 None
- `arxiv search: executable environments verifiable tasks` — arxiv-search; 命中 None; 范围内新增 None
- `arxiv search: exploit verifier hardening (0 results)` — arxiv-search; 命中 None; 范围内新增 None
- `arxiv search: rubric reward agent RL` — arxiv-search; 命中 None; 范围内新增 None
- `arxiv search: run-to-run variance agent evaluation` — arxiv-search; 命中 None; 范围内新增 None

## OPD / OPSD / 自蒸馏；warm-up / J-curve / privileged context

来源：
- WebSearch (arXiv, hyper.ai, emergentmind, alphaxiv, NeurIPS/ICML virtual sites) - 25 queries ran, then shared budget exhausted
- arxiv.org/abs pages fetched for 35 candidate ids (title/date/versions/abstract/code verified from abs page)
- arxiv.org/pdf for 2608.06802, 2610.11291, 2609.28145: fetched but returned unreadable compressed PDF, so no table numbers read
- OpenReview / ICLR 2027 and GitHub direct search NOT done (budget)
- FRONTIER.md sections 0-6 and existing_ids.tsv read; no 2608/2609/2610 ids in existing_ids.tsv

关键词（逐条）：

- `on-policy distillation arXiv 2608 LLM` — standard; 命中 9; 范围内新增 0; only older ids returned; generic
- `on-policy self-distillation privileged context teacher conditioned arXiv 2609` — standard; 命中 9; 范围内新增 5; 2609.25623, 2608.26019, 2608.13040, 2608.18271, 2608.01735, 2608.08726
- `on-policy distillation cold-start warm-start SFT initialization student dip` — standard; 命中 9; 范围内新增 0; only 2604.13016 and DuDi 2606.04694 (before cutoff)
- `full-vocabulary versus sampled-token on-policy distillation reverse KL variance` — standard; 命中 10; 范围内新增 1; 2609.24432 found; others pre-cutoff (2605.07865 vOPD, 2606.06021 OPRD, 2606.22793 survey)
- `on-policy distillation multi-turn agent tool use teacher student trajectories` — standard; 命中 9; 范围内新增 0; 2607.04763 ReOPD is pre-cutoff
- `self-distillation reinforcement learning verifiable rewards hindsight feedback token-level credit September 2026` — standard; 命中 10; 范围内新增 0; H2SD 2607.18955, HSD 2606.15576 pre-cutoff
- `on-policy distillation entropy collapse instability fix 2026 student teacher` — standard; 命中 9; 范围内新增 0; 2607.10805, 2606.03532 pre-cutoff
- `"on-policy distillation" agentic SWE-bench OR ALFWorld OR WebShop OR tau-bench student` — standard; 命中 10; 范围内新增 2; 2609.20784 RetireOPD, 2608.01953 FTB; 2606.27814 ATOD, 2607.05804 TurnOPD pre-cutoff
- `OPSD self-teacher privilege gap leakage ground-truth solution conditioned self-distillation reasoning collapse` — standard; 命中 10; 范围内新增 1; 2608.01735 DAPD; 2607.02502 DemoPSD already in existing_ids
- `on-policy distillation teacher-student mismatch tokenizer OR vocabulary OR cross-architecture 2026` — standard; 命中 10; 范围内新增 1; 2610.08448
- `on-policy distillation versus RL GRPO comparison same compute sparse reward dense teacher signal` — standard; 命中 10; 范围内新增 1; 2608.00782 appeared; ShortOPD 2607.13124 pre-cutoff
- `on-policy distillation arXiv October 2026` — standard; 命中 9; 范围内新增 0; engine does not date-filter; July papers only
- `on-policy self-distillation agent multi-turn tool-use privileged information environment feedback` — standard; 命中 10; 范围内新增 1; LOPD 2608.13040; HERO 2606.11559 and pi-Distill 2602.04942 pre-cutoff
- `OPD J-curve initial performance drop recovery on-policy distillation base-initialized student` — extended; 命中 9; 范围内新增 6; 2610.11291, 2609.08798, 2609.02401, 2609.28145, 2610.11247; no paper uses the term J-curve
- `top-k logit on-policy distillation memory efficient full distribution teacher log-probs analysis` — standard; 命中 9; 范围内新增 1; 2608.03796 (offline top-K KD, not OPD proper)
- `on-policy distillation seed variance reproducibility benchmark audit` — standard; 命中 9; 范围内新增 4; 2608.04408 (withdrawn), 2609.11768, 2608.06243, 2609.01947; no dedicated OPD retraining-seed audit found
- `on-policy distillation token-level credit assignment position which tokens matter teacher reward shuffle ablation` — standard; 命中 10; 范围内新增 1; 2609.28385; no sum-preserving teacher-reward permutation control found
- `on-policy distillation reasoning model student arXiv 2609 teacher-guided` — standard; 命中 9; 范围内新增 0; all pre-cutoff (2605.13230, 2605.31159, 2606.00305)
- `self-distillation policy optimization SDPO follow-up 2608 OR 2609 OR 2610 rich feedback self-teacher` — standard; 命中 10; 范围内新增 0; only SDPO itself
- `on-policy distillation vanishing learning signal low overlap teacher student mutual overlap token` — standard; 命中 9; 范围内新增 1; 2610.11291 again; 2607.18293 and 2604.27083 pre-cutoff
- `OPD for coding agents SWE on-policy distillation long-horizon trajectories teacher logprob` — standard; 命中 10; 范围内新增 3; 2608.07068 MemOPD, 2608.27960 RA-OPD, 2609.33409 LENS-OPD; KAT-Coder 2607.05471, 2607.04037 RG-OPD pre-cutoff
- `on-policy distillation warm start cold start analysis student initialization Qwen3 MATH-500 GRPO baseline` — extended; 命中 10; 范围内新增 2; 2608.06802 Simple-OPD, 2608.31046
- `on-policy distillation theory sampled token estimator bias gradient variance full vocabulary KL ablation empirical 2609` — standard; 命中 10; 范围内新增 2; 2608.14728 TA-OPD; 2609.24432; 2606.17199 PowerOPD pre-cutoff
- `self-distillation teacher conditioned on solution hint rollouts OPSD generalization failure analysis arXiv 2610` — standard; 命中 9; 范围内新增 1; 2608.06296 U-OPSD; NeurIPS 2026 'Privileged, but Biased' (no arXiv id found); 2607.06855 GEOSD pre-cutoff
- `multi-teacher on-policy distillation consolidation specialists merge RL experts` — standard; 命中 10; 范围内新增 3; 2608.19098, 2608.27409, 2608.09119; MOPD 2606.30406 pre-cutoff
- `ICLR 2027 submission on-policy distillation OpenReview` — standard; 命中 0; 范围内新增 0; search budget exhausted (shared 200-call limit); not run
- `self-distillation agents skills experience internalization (4 more planned queries)` — standard; 命中 0; 范围内新增 0; search budget exhausted; 4 planned queries not run: skills self-distillation, teacher prefix mixing, entropy dynamics pass@k, github verl agentic OPD recipe

## long-horizon memory / context 管理 agent

来源：
- WebSearch (arXiv/alphaxiv/HF/ACL/ICML/NeurIPS pages)
- arxiv.org/abs fetch for 2608.28476, 2608.29363, 2609.29875, 2609.37725, 2608.06503, 2609.11951, 2609.20804, 2607.23809, 2607.05378
- existing_ids.tsv (no 2608+ entries; max 2607.27xxx)
- OpenReview ICLR 2027: not reachable via search; not checked
- Seq-RL neurips.cc page fetch failed (socket closed)
- WebSearch budget exhausted after ~31 queries

关键词（逐条）：

- `memory agent reinforcement learning context folding long-horizon arXiv 2026` — standard; 命中 10; 范围内新增 0; only old (Mem-T 2601, Context-Folding 2510)
- `MemAgent RL memory overwrite long-context agent training new paper September 2026` — standard; 命中 9; 范围内新增 0; only original MemAgent 2507/ICLR26; no follow-up
- `arXiv 2608 reinforcement learning agent memory management policy summarization context` — standard; 命中 10; 范围内新增 0; surfaced 2607.23809 (07-26, out of scope), CoMem 2605, MemPO 2603
- `arXiv 2609 context management RL agent hundreds of turns` — standard; 命中 9; 范围内新增 2; ContextPilot 2608.28476; Context Language Models 2609.37725
- `learning to summarize context agentic RL end-to-end summarization long-horizon search agent` — standard; 命中 10; 范围内新增 0; SUPO 2510.06727, AgentCPM-Explore 2602 (old)
- `notes-to-self scratchpad memory tool RL trained LLM agent write read memory` — standard; 命中 10; 范围内新增 0; only Self-Notes 2023
- `ICLR 2027 submission memory agent reinforcement learning openreview` — standard; 命中 9; 范围内新增 1; ICLR-style compression paper 2609.29875; no OpenReview page reachable
- `credit assignment across context resets compaction RL agent trajectory segmentation` — standard; 命中 9; 范围内新增 1; TRACER 2608.29363; CompactionRL 2607.05378 is 07-06 (old)
- `context folding RL sub-agent branch return summary FoldGRPO follow-up 2026` — standard; 命中 9; 范围内新增 0; no 2026-08+ follow-up found
- `memory-augmented agent RL memory construction reward LoCoMo GRPO August 2026` — standard; 命中 10; 范围内新增 0; Memory-R2, Mem-T, Memory-R1 all old/existing
- `recursive language model RL training context as environment REPL long context` — standard; 命中 9; 范围内新增 0; RLM 2512.24601 old
- `thousand-turn agent RL ultra-long horizon rollout context window limit` — standard; 命中 10; 范围内新增 0; SUPO only
- `agent forgets: learning what to keep in context pruning tool outputs RL reward` — standard; 命中 9; 范围内新增 0; SWE-Pruner Pro 2607.18213 (supervised, July, date unverified); ContextPilot
- `arxiv 2608 memory agent RL write read memory operations GRPO (extended)` — extended; 命中 10; 范围内新增 0; AgeMem, Learning to Remember 2602.18493, SWE-MeM 2606.28434 all old
- `arxiv 2609 long-horizon agent RL memory compression summary policy optimization (extended)` — extended; 命中 9; 范围内新增 0; HiMPO, MMPO 2605.30159 old
- `arxiv 2610 agent context management reinforcement learning` — standard; 命中 10; 范围内新增 1; Harness-design study 2609.20804 (not RL); no 2610 hits
- `self-managed context agent RL context editing tools credit assignment branch rollouts` — standard; 命中 10; 范围内新增 0; ContextPilot detail; AdaCoM 2605.30785 old
- `hierarchical subagent delegation RL context isolation orchestrator deep research 2026` — standard; 命中 9; 范围内新增 0; SearchSwarm 2606.09730 old (SFT)
- `episodic memory skill library RL agent lifelong learning memory update reward Aug 2026` — standard; 命中 9; 范围内新增 0; MemRL, ProactAgent, SkillRL all old
- `"Submitted" "Sep 2026" agent memory RL long-horizon context` — standard; 命中 10; 范围内新增 0; nothing dated Sep 2026
- `huggingface papers memory agent RL 2609 long-term memory RL` — standard; 命中 9; 范围内新增 0; mem-agent blog 2025, old
- `huggingface papers context compression agent RL 2608` — standard; 命中 9; 范围内新增 1; 2608.06503 TRACE-study
- `streaming long-context chunk-wise memory update RL multi-conversation DAPO MemAgent follow-up` — standard; 命中 10; 范围内新增 0; no follow-up
- `context rot agent RL reset handoff summary new context window` — standard; 命中 9; 范围内新增 1; Seq-RL NeurIPS 2026 page (no arXiv id found)
- `multi-session memory agent RL LongMemEval memory writer retriever joint` — standard; 命中 10; 范围内新增 1; MemRetriever 2609.11951
- `Seq-RL No Reset Emergent Behaviors Evaluating and Training Agents on Sequences of Tasks arXiv` — standard; 命中 9; 范围内新增 0; only NeurIPS virtual page; arXiv id not found
- `agentic RL turn-level advantage summary tokens credit memory update (extended)` — extended; 命中 9; 范围内新增 0; nothing new
- `learned memory agent fixed-size recurrent state MEM1 follow-up` — standard; 命中 9; 范围内新增 0; nothing new
- `experience memory self-evolving agent RL co-training memory and policy` — standard; 命中 9; 范围内新增 0; UI-Mem, SEARL, OPD-Evolver all old
- `OpenReview ICLR 2027 context folding / context management / memory agent` — standard; 命中 9; 范围内新增 0; no OpenReview pages found
- `long-horizon SWE agent RL context compaction tens of millions tokens` — standard; 命中 0; 范围内新增 0; search budget exhausted (200/session shared); not run

## SWE / web / GUI agent 训练

来源：
- arxiv.org/abs fetches for each listed id (title/date/versions/abstract)
- Microsoft debug-gym project page (FrogNano links)
- WebSearch results (secondary summaries; numbers flagged unverified)
- Not done: OpenReview/ICLR 2027 listing, GitHub direct, Hugging Face daily papers (search budget exhausted; coverage of this direction is incomplete)

关键词（逐条）：

- `SWE agent reinforcement learning arXiv 2608 SWE-bench Verified open-source RL training` — standard; 命中 8; 范围内新增 0; only older (DeepSWE, SkyRL, SWE-Master)
- `deep research agent reinforcement learning BrowseComp arXiv 2609` — standard; 命中 9; 范围内新增 0; old results
- `GUI agent reinforcement learning OSWorld arXiv 2608 computer-use` — standard; 命中 9; 范围内新增 0; surfaced 2607.28227 Qwen-UI-Agent (old); 2606.24515
- `"2608" arxiv SWE agent RL SWE-Gym SWE-smith verifier reward` — extended; 命中 9; 范围内新增 0; old
- `agentic RL web search agent credit assignment turn-level reward September 2026` — extended; 命中 9; 范围内新增 1; found RTPO 2608.18682; TRACE 2607.13988 is July (excluded)
- `OSWorld-Verified RL training GUI agent new paper August 2026` — extended; 命中 9; 范围内新增 3; MAI-Gym, OS-Helix, VeriCUA
- `SWE-bench Verified RL execution-free verifier 2609` — standard; 命中 10; 范围内新增 0; old (R2E-Gym, SWE-RM)
- `scaling executable environments SWE RL synthetic successor SWE-Gym SWE-smith R2E-Gym` — standard; 命中 9; 范围内新增 0; old
- `BrowseComp-Plus RL search agent GRPO 2610` — standard; 命中 10; 范围内新增 0; old; UNIBROWSE 2607.10557 July
- `AndroidWorld online RL mobile GUI agent 2610` — standard; 命中 10; 范围内新增 0; old (MobileRL etc.)
- `WebShop WebArena RL web agent arXiv 2609 2610 GRPO` — standard; 命中 9; 范围内新增 2; GACA 2609.12424, ADRS 2608.03223
- `arxiv 2609 agentic RL coding agent SWE` — standard; 命中 9; 范围内新增 0; old
- `SWE agent RL 2609 OR 2610 issue resolution long-horizon` — extended; 命中 9; 范围内新增 2; 2609.23377, Arctic-SWE 2610.24914
- `hf papers deep research agent open recipe agentic search RL Oct 2026` — extended; 命中 9; 范围内新增 0; old
- `computer-use agent RL verifier reward model judge OSWorld 2609` — extended; 命中 10; 范围内新增 1; VeriCUA; SeekJudge 2607.23263 is July (excluded)
- `FrogNano SWE-bench Verified 61.5% small model RL` — standard; 命中 10; 范围内新增 1; FrogNano 2609.07925 located via Microsoft debug-gym page
- `SWE-bench Pro RL reward hacking tests strengthening` — standard; 命中 9; 范围内新增 1; 2609.08149
- `SWE-rebench V2 Scale-SWE agentic RL Qwen3.5` — standard; 命中 9; 范围内新增 0; old (2602.23866)
- `search agent RL Qwen3.5 BrowseComp xbench GAIA Sept 2026` — standard; 命中 9; 范围内新增 1; IterSynth 2609.29444
- `rubric reward deep research policy optimization 2609` — standard; 命中 10; 范围内新增 0; old (2606.01091, 2605.10899)
- `GUI-R1 UI-TARS successor RL grounding 2609` — standard; 命中 9; 范围内新增 0; old
- `OSWorld-Verified open-source CUA RL Qwen3.5 2026` — standard; 命中 9; 范围内新增 0; ScaleCUA 2607.11185 (July 9, excluded); OpenForgeRL 2607.21557 (July)
- `VeriGen Frontier Sampling ScaleCUA online RL` — standard; 命中 0; 范围内新增 0; search budget exhausted; not run
- `Terminal-Bench RL training environments` — standard; 命中 0; 范围内新增 0; search budget exhausted; not run

## FLUXPO 近邻 A：potential/priority/cycle/oracle shaping

来源：
- WebSearch standard/extended (arXiv, alphaxiv, ICML virtual site)
- arXiv export API (export.arxiv.org/api/query, sortBy=submittedDate, filtered date>2026-07-28, 18 abs: queries; IDs cross-checked against existing_ids.tsv)
- arXiv abs pages for dates/versions (curl)
- arXiv PDFs read via pdftotext (ProCredit, PGPO, MileGPO, Tev, DARS, DeltaTTG, WPM, FACTOR, VICT, MVPO, SWE-MILE, GraphHCA, TRCA, AdaStep, C3, 2608.18008, ADRS, RLVP)
- GitHub clones (shallow): DARS 93c64f9, DeltaTTG a57d260, world-potential-model de83cbd, SWE-MILE 346d852, CCPO bb0aa52, rlvp 181c5e7
- OpenReview: no direct access; no ICLR 2027 OpenReview page located. Two arXiv papers carry the ICLR 2027 template (C3 2610.19695, Success Leaves Detours 2609.22120)

关键词（逐条）：

- `potential-based reward shaping GRPO LLM agent ALFWorld 2026` — standard; 命中 10; 范围内新增 3; MileGPO, 2608.18008, SCPO(known), GLARE(ICML, date unknown)
- `outcome-priority process reward cannot invert outcome ranking GRPO advantage agent` — standard; 命中 9; 范围内新增 0; thin; surfaced older Rethinking Reward Miscalibration
- `lexicographic reward outcome first dense process reward LLM agent reinforcement learning arXiv` — standard; 命中 9; 范围内新增 0; VPR known
- `order-preserving process reward dense credit assignment outcome ranking preserved LLM agent 2026` — standard; 命中 10; 范围内新增 0; HCAPO older; OPRL older
- `cycle farming loop detour reward hacking progress reward text-game agent GRPO` — standard; 命中 9; 范围内新增 0; off-topic; no relevant hit
- `exact planner oracle distance-to-goal progress reward BFS optimal distance LLM agent RL` — standard; 命中 9; 范围内新增 0; Stronger-MAS 2510 (old); 2608.12959 latent closeness (not LLM agent, read abstract: irrelevant)
- `ScienceWorld dense shaping reward GRPO agent 2026 potential difference` — standard; 命中 10; 范围内新增 2; PGPO 2609.02236, RLVP(old)
- `conservative advantage telescoping potential differences multi-turn agent policy optimization` — standard; 命中 9; 范围内新增 1; PGPO
- `TextWorld BabyAI dense reward shaping LLM RL group relative 2026 arXiv` — standard; 命中 9; 范围内新增 0; nothing in-scope
- `process reward must not override outcome reward guarantee success trajectory ranked above failure advantage bound beta agentic RL` — standard; 命中 10; 范围内新增 2; ProCredit 2609.27532, Intern-S2-Preview 2608.13505 (not read in depth; unrelated model report, excluded)
- `PGPO Potential-Guided Policy Optimization multi-turn agentic tasks` — standard; 命中 10; 范围内新增 1; confirm PGPO
- `RLVP Penalize the Path, Reward the Outcome` — standard; 命中 9; 范围内新增 0; 2607.07435 dated 2026-07-08 -> excluded_old
- `ProCredit progress credit agentic reinforcement learning outcome rewards` — standard; 命中 9; 范围内新增 1; confirm ProCredit; TRIAGE known
- `state-revisit penalty visited state cycle potential shaping ALFWorld GRPO reward hacking dense reward` — extended; 命中 9; 范围内新增 0; Dark Room 2607.21273 (2026-07-23, v2 2026-08-04) known/old
- `oracle-guided turn-level progress reward A* shortest path remaining steps LLM agent RL sparse reward September 2026` — standard; 命中 9; 范围内新增 0; ULPS 2606 old
- `hierarchical advantage outcome plus progress advantage ALFWorld WebShop ICLR 2027 submission` — standard; 命中 9; 范围内新增 0; HGPO/ProGPO/TRIAGE/SCPO all known
- `github potential-based shaping GRPO verl ALFWorld potential difference advantage implementation` — standard; 命中 10; 范围内新增 1; 2608.03223 ADRS
- `GLARE group-level automata reward shaping LLM agents ICML 2026` — standard; 命中 9; 范围内新增 0; date unverified -> excluded_old
- `dense progress reward from environment state oracle agentic RL follow-up VPR ... October 2026` — standard; 命中 9; 范围内新增 1; DiscoPO 2607.28990
- `Dark Room reward channel follow-up` — standard; 命中 8; 范围内新增 0; no follow-up found
- `OpenReview ICLR 2027 submission potential-based reward shaping LLM agents ALFWorld GRPO exact oracle progress` — standard; 命中 10; 范围内新增 0; nothing from OpenReview indexed
- `[arXiv API sorted by date] abs:"lexicographic" AND abs:reward AND abs:agent` — standard; 命中 11; 范围内新增 0
- `[arXiv API sorted by date] abs:potential AND abs:shaping AND abs:GRPO` — standard; 命中 12; 范围内新增 2; both irrelevant
- `[arXiv API sorted by date] abs:potential AND abs:shaping AND abs:agent AND abs:LLM` — standard; 命中 40; 范围内新增 9; MAGIC 2609.26667 not read
- `[arXiv API sorted by date] abs:progress AND abs:reward AND abs:ALFWorld` — standard; 命中 20; 范围内新增 9; yielded MVPO, WPM, DARS, DeltaTTG, CCPO, TRCA
- `[arXiv API sorted by date] abs:dense AND abs:reward AND abs:ALFWorld` — standard; 命中 29; 范围内新增 12; mostly distillation papers; VICT
- `[arXiv API sorted by date] abs:process AND abs:outcome AND abs:advantage AND abs:ALFWorld` — standard; 命中 7; 范围内新增 5; VICT, TRCA, PEARL
- `[arXiv API sorted by date] abs:telescoping AND abs:advantage` — standard; 命中 40; 范围内新增 14; FACTOR 2608.07118 only relevant
- `[arXiv API sorted by date] abs:potential AND abs:difference AND abs:advantage` — standard; 命中 40; 范围内新增 40; MVPO, SWE-MILE, ProVer
- `[arXiv API sorted by date] abs:ScienceWorld AND abs:GRPO` — standard; 命中 14; 范围内新增 7; WPM, AdaStep(via credit query), FACTOR
- `[arXiv API sorted by date] abs:ScienceWorld AND abs:credit` — standard; 命中 16; 范围内新增 9; AdaStep, FACTOR, WPM
- `[arXiv API sorted by date] abs:BabyAI AND abs:GRPO` — standard; 命中 3; 范围内新增 2; LVRL, VSR 2610.15888 (state resampling, not read in depth)
- `[arXiv API sorted by date] abs:TextWorld AND abs:agent AND abs:RL` — standard; 命中 9; 范围内新增 1; calibration paper, irrelevant
- `[arXiv API sorted by date] abs:"reward shaping" AND abs:agentic` — standard; 命中 40; 范围内新增 27; Tev 2610.18868, DARS
- `[arXiv API sorted by date] abs:"potential-based"` — standard; 命中 40; 范围内新增 29; mostly physics; PRM4RL 2610.22056 (classic RL) not relevant
- `[arXiv API sorted by date] abs:"progress reward" AND abs:agent` — standard; 命中 14; 范围内新增 7; Tev
- `[arXiv API sorted by date] abs:"detour" AND abs:agent AND abs:reinforcement` — standard; 命中 7; 范围内新增 2; CCPO; RMSWeb 2608.00335 not read
- `[arXiv API sorted by date] abs:ALFWorld AND abs:expert AND abs:planner AND abs:reward` — standard; 命中 0; 范围内新增 0
- `[arXiv API sorted by date] abs:PDDL AND abs:reward AND abs:LLM AND abs:reinforcement` — standard; 命中 4; 范围内新增 0; no in-scope PDDL-oracle reward paper

## FLUXPO 近邻 B：loss 度量/守恒重分配/placebo/命名

来源：
- arXiv abs pages via WebFetch (all listed papers)
- arXiv PDF text (2608.07118, 2608.31077, 2609.32577, 2609.02236) read locally via pdftotext
- arXiv HTML (2609.04094, 2610.03223, 2609.28963, 2610.25269, 2608.19803, 2608.03223, 2607.21273v2, 2610.19397) read via WebFetch summarizer, truncated at 100k chars
- GitHub top-level/README only: gitrxh/ADRS-arxiv, IBM/draco, xcyao00/GRAFT, AlibabaResearch/SignalCoverageRL (no source files opened)
- existing_ids.tsv for dedup (newest indexed id 2607.27203; all 2608+ ids are new)
- OpenReview/ICML pages: no ICLR 2027 hits; icml.cc GLARE poster fetch failed (socket hang up)

关键词（逐条）：

- `actor loss measure token denominator sequence-length aggregation dense credit GRPO 2026` — standard; 命中 5; 范围内新增 2; surfaced Balanced Aggregation 2605.04077 (already indexed), ARLArena 2602.21534 (old), led to FACTOR 2608.07118 via the follow-up
- `FluxPO policy optimization LLM agents advantage flux potential` — standard; 命中 10; 范围内新增 0; no paper named FluxPO; only AgentFlow/Flow-GRPO 2510.05592 (Oct 2025, old)
- `zero-sum credit redistribution advantage GRPO sum-preserving process reward agent` — standard; 命中 10; 范围内新增 4; TASPO 2608.31077, DRACO 2609.04094, RECAP 2609.27156, GAGAR 2609.32577
- `distributed padding copies advantage quality data-parallel global minibatch token denominator GRPO agent` — standard; 命中 10; 范围内新增 0; nothing on DP padding-copy denominators in LLM-RL papers; only framework docs. Gap: appears untreated in literature
- `outcome advantage plus process advantage additive bounded coefficient beta GRPO outcome priority 2026` — standard; 命中 10; 范围内新增 1; 2609.00833 new; GRPO-VPS 2604.20659 / PAPO 2603.26535 / Dark Room 2607.21273 older
- `process reward missing availability hacking fallback outcome-only GRPO trajectory` — standard; 命中 9; 范围内新增 0; PAPO 2603.26535 (March, old); no paper on availability hacking by that name
- `shuffled process reward placebo control semantic shuffle ablation step reward agentic RL` — standard; 命中 9; 范围内新增 0; iStar 2509.19199, AgentPRM old; no hits after cutoff; FACTOR (Table 4) and Dark Room (Table 2) found later
- `advantage hacking credit hacking GRPO dense process reward cycle farming detour potential-based shaping LLM agent` — standard; 命中 9; 范围内新增 0; no paper uses 'advantage hacking'/'cycle farming'; AAMAS-2026 PBRS length-exploit paper (pre-cutoff)
- `Flux-PO flow-based policy optimization LLM agent multi-turn credit` — standard; 命中 10; 范围内新增 0; only AgentFlow/Flow-GRPO again (2510.05592). No FluxPO/Flux-PO after cutoff found; no diffusion/flow-matching hits kept
- `hierarchical advantage episode-level step-level normalized advantage fusion trajectory turn GRPO agent September 2026` — standard; 命中 10; 范围内新增 0; GiGPO 2505.10978, HGPO 2602.22817 (old); no new hierarchical-advantage paper surfaced here, MileGPO/PGPO/AdaStep found via other queries
- `potential-based reward shaping GRPO LLM agent text environment oracle distance-to-goal advantage ALFWorld 2026` — standard; 命中 9; 范围内新增 3; MileGPO 2608.19803, ADRS 2608.03223, 2608.18008; GLARE (ICML 2026 poster) date unverified (fetch failed)
- `token-mean vs seq-mean loss aggregation multi-turn agent RL step-level advantage length bias study` — standard; 命中 9; 范围内新增 1; FACTOR 2608.07118 (action-mean vs token-mean 2x2); ARLArena 2602.21534 old
- `GRPO agent advantage conserving/conservation credit step-level redistribution trajectory advantage sum equals outcome August 2026` — extended; 命中 10; 范围内新增 4; DRACO 2609.04094, EG-GRPO 2610.25269, GRAFT 2609.28963, ProVer 2609.36178; AdaStep 2610.03223; STAMP 2607.11172 (July, likely <=cutoff, not checked)
- `process reward shuffled steps control experiment dense reward informative vs random ALFWorld WebShop GRPO 2026` — extended; 命中 9; 范围内新增 3; SERO 2610.19397, PGPO 2609.02236; Dark Room 2607.21273 (v1 2026-07-23, v2 2026-08-04)
- `openreview ICLR 2027 submission agentic RL dense credit outcome-preserving advantage process term bounded` — standard; 命中 10; 范围内新增 1; CANOPY 2609.01245; no ICLR 2027 OpenReview submission indexed
- `github GRPO global token normalization data parallel padding loss denominator verl agent step-level advantage` — standard; 命中 0; 范围内新增 0; not run: WebSearch session budget exhausted (200 calls shared). Compensated by reading GitHub repos of found papers

## 已收录论文版本、代码、勘误、撤稿复查

来源：
- arxiv.org/abs/<id> fetched via curl (WebFetch verified on 2605.06078 only; curl used for bulk, same page)
- GitHub REST API commits?per_page=1 and raw README for repos linked in abstract/comments only; repos not linked there were NOT searched
- spot-check criteria: 40 ids NOT in deepread list, chosen as widely cited method names in agentic RL/GRPO-variants (DAPO, R1, Search-R1, GiGPO, RAGEN, GSPO, VAPO, SWE-RL, Kimi k1.5, ...) plus recent venue-accepted ones

关键词（逐条）：
