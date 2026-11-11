# NeurIPS 2026 check: credit assignment / reward design for multi-turn LLM agents

Checked 2026-11-05. Our plan (for verdicts): a reward that adds a bounded, outcome-first progress term (potential difference from an exact planner distance) to GRPO advantage, validated with placebo (shuffled) signals, guard ablations, proxy-vs-true hacking checks, and generalization across environments, model sizes and optimizers (GRPO/DAPO/GSPO).

Method limits (read first):
- Venue "VERIFIED" = a neurips.cc/virtual/2026 page was fetched. "arXiv-comment only" = the arXiv abs page says NeurIPS 2026 but no neurips.cc page was found. All others are UNVERIFIED (no NeurIPS 2026 evidence).
- openreview.net returned only a browser-verification screen, so no OpenReview page, reviews or PDF was read. Abstracts came through WebFetch, which summarizes pages (paraphrase, not verbatim).
- Full text was read only for Progress Advantage (PDF downloaded, tables cited). For all other papers only the abstract/abs page was read; "key result" is then from the abstract and is marked as such.
- Seeds/ablation/code: "unknown" means not stated on the page I read.

## A. Verified on neurips.cc/virtual/2026

### 1. What Makes Two States the Same? Value-Aware State Matching for Multi-Turn Agent Credit Assignment (SSA)
- Links: https://neurips.cc/virtual/2026/poster/152187 ; OpenReview forum UutWRcG1RQ (not readable)
- Venue: VERIFIED poster, neurips.cc page (Thu Dec 10 2026, Hall 1-4). No arXiv id on the page.
- Method: Structured State Abstraction splits observations into typed fields from env metadata, learns per-field importance from return variance, and replaces GiGPO hard state grouping with kernel-smoothed step baselines.
- Key result (abstract, neurips.cc page; no table read): beats GiGPO and HGPO on ALFWorld and WebShop across model scales; removes the singleton problem that leaves 30-36% of steps without step-level credit. No numbers beyond that were available.
- Seeds/ablations/code: unknown / unknown / code in supplementary, "open-sourced upon acceptance" (so not public).
- Collision: partial overlap. Overlap: step-level credit on ALFWorld/WebShop on top of group advantage, same GiGPO baseline family. Differs: SSA is outcome-derived state grouping with no external progress/potential signal, no placebo or hacking study. Complementary to our term (their baseline could be combined with it).

### 2. Selective Rollout: Mid-Trajectory Termination for Multi-Sample Agent RL
- Links: https://neurips.cc/virtual/2026/poster/151195 ; https://arxiv.org/abs/2605.05802 ; code https://github.com/zhiyuanZhai20/selective-rollout ; OpenReview cFDtppAAdg
- Venue: VERIFIED poster, neurips.cc page.
- Method: stop a GRPO group early when mean pairwise prefix edit distance of partial action sequences falls below a threshold (predicts zero-variance group).
- Key result (neurips.cc page / arXiv abs): 60-iteration GRPO on ALFWorld, Qwen2.5-7B, four seeds: 10.7% faster wall-clock (bootstrap 95% CI excludes 0), +2.5 pp held-out success on 50 unseen tasks.
- Seeds/ablations/code: 4 seeds yes / unknown / code yes.
- Collision: unrelated to reward design (efficiency). Only relevant fact: about 40% of groups are zero-variance in agentic GRPO, which is the regime where an outcome-first progress term gives signal. Useful as a supporting citation, not a competitor.

### 3. Neglected Free Lunch from Post-training: Progress Advantage for LLM Agents
- Links: https://neurips.cc/virtual/2026/poster/153134 ; https://arxiv.org/abs/2606.26080 ; project https://changdaeoh.github.io/progress-advantage/ ; OpenReview Nd0oMzLk1y. Also listed at ICML 2026 (icml.cc/virtual/2026/78111).
- Venue: VERIFIED poster, neurips.cc page (Sat Dec 12 2026, Hall C1); arXiv comment also says NeurIPS 2026.
- Method: "progress advantage" = log pi_RL(a|s) - log pi_ref(a|s), shown to recover the optimal advantage; used at inference only (best-of-N reranking, uncertainty quantification, failure attribution), not as a training reward.
- Key result (PDF, Table 2): best-of-8 success on WebShop, Progress Advantage 45.0 (Gemma4-4B) and 42.0 (Qwen3.5-9B) vs greedy 32.0 / 21.0; average over 4 benchmarks 38.8 / 62.1 vs greedy 33.4 / 54.6. Table 13 (WebShop, Qwen2.5-7B): Progress Advantage 35.0, with GRPO-fine-tuned pair 38.0, AgentPRM-7B 33.0, oracle 45.0.
- Seeds/ablations/code: Table 15 bootstrap CIs (paper itself says no general significance claim); component ablations (Tables 5, 11); code unknown (sources conflict).
- Collision: partial overlap (concept only). Both call a step-level progress signal derived from policy/reference or distance; theirs is a learned, inference-time scorer on WebShop/tau2-bench, ours is an exact-planner potential used inside GRPO training. No placebo, no training-time hacking study. Cite as related "progress" naming.

## B. NeurIPS 2026 status only via arXiv comment, or workshop

### 4. Dr. MAS: Stable Reinforcement Learning for Multi-Agent LLM Systems
- Links: https://arxiv.org/abs/2602.08847 (also listed at ICLR 2026, iclr.cc/virtual/2026/10018452)
- Venue: arXiv comment says "NeurIPS 2026" (v2, 27 Sep 2026); NO neurips.cc page found. Treat as UNVERIFIED-leaning-yes.
- Method: per-agent advantage normalization using each agent's own reward statistics, in GRPO for multi-agent LLM systems.
- Key result (abstract; third-party summary reported +5.6% avg@16 math, +15.2% avg@16 multi-turn search over GRPO; not from a table I read): fewer gradient spikes.
- Seeds/ablations/code: unknown / unknown / code linked on ICLR page (anonymous), none on arXiv.
- Collision: partial overlap on the advantage-normalization axis (GRPO std normalization). Different setting (multi-agent, math/search, not text-env progress reward). Complementary. Its normalization concern ties to the Dark Room paper's z-scoring finding.

### 5. How Data Scales in Agentic Reinforcement Learning: Laws and Synthesis Strategies (arXiv 2610.23946)
- Link: https://arxiv.org/abs/2610.23946
- Venue: arXiv comment "Accepted to NeurIPS 2026"; neurips.cc page not found.
- Method: scaling laws over tasks/environments/trajectories for agentic RL with PPO and GRPO.
- Key result (abstract): environment scaling has the largest exponent; recipe gives up to 1.7x compute efficiency over scaling trajectories alone.
- Seeds/ablations/code: unknown / unknown / no code link.
- Collision: unrelated to reward design; relevant only to our "generalization across environments" claim as context.

### 6. TreeHCA: Tree-Based Hindsight Credit Assignment for Multi-Turn LLM Agents
- Links: https://neurips.cc/virtual/2026/poster/173787 ; OpenReview Sb8DvPI18m (not readable)
- Venue: neurips.cc page verified, but it is listed as a poster under "Third Workshop on Long-Context Foundation Models" (workshop, NOT main track).
- Method: tree-structured rollouts sharing prefixes, branching where an agent strays, back-propagating leaf advantages along the trajectory.
- Key result (abstract): Qwen3-4B/8B on seven open-domain QA/search benchmarks beats tree-based RL baselines under matched expansion; no numbers read.
- Seeds/ablations/code: unknown for all.
- Collision: unrelated to our environments (search QA, not ALFWorld/WebShop); partial conceptual overlap on step credit. Not worth citing as NeurIPS main track.

## C. Highly relevant but NO NeurIPS 2026 evidence (UNVERIFIED venue)

### 7. The Dark Room in the Reward Channel: Dense Prediction Rewards Collapse GRPO-Trained LLM Agents
- Link: https://arxiv.org/abs/2607.21273 (Yu Wang, v2 4 Aug 2026; Zenodo DOI 10.5281/zenodo.21505228)
- Venue: UNVERIFIED (arXiv comments empty; the search tool did not confirm NeurIPS).
- Method: 74 preregistered arms on ALFWorld, WebShop, a synthetic POMDP with Qwen3 1.7B/4B/8B, varying only how a dense next-observation-prediction reward is delivered.
- Key result (abstract): under GRPO with std normalization, every difference-form reward run collapsed on ALFWorld (prediction accuracy 1.0, success 0); mechanism is z-scoring cancelling the shaping coefficient in all-fail groups; removing std normalization restores baseline parity; placebo vs gold at matched seeds 78.8 vs 68.6 (s0) and 67.9 vs 57.9 (s42); at 8B gold locked 2 of 3 seeds. (Numbers from abstract page, not tables.)
- Seeds/ablations/code: seeds yes (3 seeds mentioned) / yes / no repo.
- Collision: HIGHEST threat on the validation side. Overlap: placebo (content-free) signals, potential-style dense reward in GRPO on ALFWorld/WebShop, hacking/collapse diagnosis, model-size dependence. Differs: their signal is next-observation prediction, not a bounded planner-distance potential; no outcome-first bounding. Our design must show that bounding plus outcome-first avoids the z-score cancellation failure (all-fail groups). Partial overlap.

### 8. Coverage, Not Targeting: A Structural Regime in Multi-Turn Agent Credit Assignment
- Link: https://arxiv.org/abs/2609.02417 (2 Sep 2026; 22 pages, 8 tables)
- Venue: UNVERIFIED.
- Method: defines verifier information density V_d = k/C; shows dense uniform reward beats sparse outcome and that targeting the same advantage on specific turns is about as harmful as sparse; proposes a matched-concentration shuffled control.
- Key result (abs page): V_d about 0.15 on tau^2-bench; dense uniform reward is net-harmful on 4/5 seeds (tau^2-bench); shuffled control negative on 8/8 seeds (BFCL); ToolACE-2-8B Delta = -0.048 over 32 pre-registered seeds. (Mixed statements in abstract; read the paper before quoting.)
- Seeds/ablations/code: seeds yes / shuffled control yes / no code.
- Collision: partial overlap on the shuffled-control methodology and on turn-level credit measurement in tool-use envs; claims against "targeting", which our planner-distance progress term is a form of. Must be addressed.

### 9. ProCredit: From Outcome Rewards to Progress Credit in Agentic RL
- Link: https://arxiv.org/abs/2609.27532 (v3 19 Oct 2026)
- Venue: UNVERIFIED.
- Method: re-run task acceptance checks after each turn to measure progress; use change in progress as reward, across attempts and across turns.
- Key result (abstract): AppWorld, Qwen3.5 at three scales; +4.1 pp over strongest outcome baseline at 4B; ablation says gain is from crediting progress to the turn where it occurs.
- Seeds/ablations/code: unknown / yes / no.
- Collision: partial overlap, closest on the reward form (progress difference as reward, outcome rewards retained). Differs: progress from acceptance checks (AppWorld), not an exact planner distance; no placebo/hacking study visible; no multi-optimizer study visible.

### 10. PGPO: Potential-Guided Policy Optimization for Multi-Turn Agentic Tasks
- Link: https://arxiv.org/abs/2609.02236 (2 Sep 2026)
- Venue: UNVERIFIED.
- Method: estimate state potentials from anchor-state group return statistics, advantages from potential differences between adjacent states, sharper credit inside failed trajectories.
- Key result: abstract only, ALFWorld and WebShop, "strong overall performance"; no numbers.
- Seeds/ablations/code: unknown / unknown / no.
- Collision: partial overlap, same words (potential difference in group advantage). Differs: potential is estimated from rollout statistics rather than an exact planner distance; no placebo/hacking evidence visible.

### 11. GraphGPO: Beyond Trajectory-Level Attribution (Graph-Based Credit Assignment)
- Link: https://arxiv.org/abs/2605.26684
- Venue: arXiv comment "Accepted by ICML 2026" (so not NeurIPS 2026).
- Method: merge rollouts into one state graph, estimate distance-to-goal from graph, credit each transition by distance reduction.
- Key result: no numbers on page. Search tool says ALFWorld, WebShop, Sokoban.
- Collision: partial overlap, closest on "credit by distance reduction"; their distance is graph-estimated from rollouts, ours is an exact planner distance. Cite as nearest prior art for distance-based credit.

### 12. Back to the Definition: GRAFT (trajectory-graph step advantages, Graph GAE)
- Link: https://arxiv.org/abs/2609.28963 (24 Sep 2026). Venue UNVERIFIED. Code "will be available".
- Method: Bellman-iteration node values on a rollout graph; edge credit = endpoint value difference.
- Result: abstract only, gains over GRPO on multi-turn benchmarks, no numbers.
- Collision: partial overlap (potential difference credit, learned from rollouts, outcome-derived).

### 13. Gated-BEPO: Confidence-Gated Bellman Credit Assignment
- Link: https://arxiv.org/abs/2608.06861 (7 Aug 2026). Venue UNVERIFIED.
- Method: Bellman values on rollout graph + GAE, confidence gate falls back to episode-level credit where states lack multiple successors.
- Result: WebShop, ALFWorld, visual Sokoban; no numbers on page.
- Collision: partial overlap with GiGPO-family; the fallback-to-outcome gate resembles an outcome-first guard.

### 14. AgentOPSD: Recursive Self-Distillation for Agentic RL
- Link: https://arxiv.org/abs/2608.05987 ; code https://github.com/ZethWang/AgentOPSD. Venue UNVERIFIED.
- Method: teacher-student log-prob differences become turn-level evidence, Bayesian log-odds belief update gives turn credit.
- Result (abstract): 89.1% ALFWorld success, Qwen2.5-7B; ALFWorld, WebShop, Search-QA at 3B and 7B; ablations on turn aggregation.
- Collision: complementary/partial (different signal source, no planner, no placebo).

### 15. TCPO: Turn-Level Credit Policy Optimization
- Link: https://arxiv.org/abs/2608.01667. Venue UNVERIFIED.
- Method: verifier scores to turn credit (retrospective, hindsight-delayed, counterfactual). Math, code, AppWorld.
- Collision: partial overlap (progress/regression vs best prior state), different setting, no numbers on page.

### 16. Spurious Advantage Hidden in GRPO (SignBalance)
- Link: https://arxiv.org/abs/2609.04063. Venue UNVERIFIED. Code "will be released".
- Method: rescales GRPO advantages to restore zero-mean balance when guessed answers get high advantage.
- Collision: complementary (advantage estimator flaw, search agents; no process reward).

### 17. Optimizing the Score, Losing Sight of the Task: Reward Hacking Across Weights, Selection, and Prompts
- Link: https://arxiv.org/abs/2609.25848. Venue UNVERIFIED. Theory-style, no benchmark numbers (19 pages, 1 figure, 2 tables).
- Collision: unrelated to agent envs; only a generic citation for proxy-vs-true hacking.

### 18. Other leads I did not open (search snippets only, venue unknown, do not cite without reading)
- HCAPO arXiv 2603.08754 (hindsight credit, ALFWorld/WebShop); SALT (EACL 2026 Findings); HISR arXiv 2603.18683; T2PO arXiv 2605.02178; SCPO arXiv 2606.25852; TIPS arXiv 2603.22293; Co-Evolution of Policy and Internal Reward arXiv 2604.03098; GLARE (ICML 2026 poster, icml.cc/virtual/2026/poster/66450).
- NeurIPS 2026 schedule shows reward-hacking posters ("Designing Effective Monitor-Based Interventions for Mitigating Reward Hacking During RL" also at ICML 2026; neurips.cc/virtual/2026/164450 "A Near-Zero Monitor Readout Is Not Evidence of Behavioral Control"); these are coding/monitor settings, not read.

## Ranked: worth citing on a slide
1. The Dark Room in the Reward Channel (arXiv 2607.21273): closest on placebo + dense reward + GRPO collapse on ALFWorld/WebShop; must be contrasted directly. Venue unverified: cite as arXiv.
2. ProCredit (arXiv 2609.27532) and GraphGPO (arXiv 2605.26684, ICML 2026): nearest prior art for progress-difference and distance-reduction credit. Say how an exact planner distance, bounding and outcome-first differ.
3. SSA (NeurIPS 2026 poster 152187): the only verified NeurIPS 2026 step-credit method on ALFWorld/WebShop; baseline-side, complementary.
4. Progress Advantage (NeurIPS 2026 poster 153134): verified NeurIPS, shares the "progress" term but inference-time only.
5. Coverage, Not Targeting (arXiv 2609.02417): shuffled-control methodology and a claim against targeted credit; pre-empt it.

## Could not verify
- Any OpenReview page content (all blocked): SSA reviews/decision/results tables, TreeHCA workshop name from the OpenReview side.
- NeurIPS 2026 status of Dr. MAS and arXiv 2610.23946 (arXiv comment only, no neurips.cc page found), and of the Dark Room, ProCredit, PGPO, GRAFT, Gated-BEPO, AgentOPSD, TCPO, Coverage papers (no evidence of NeurIPS 2026).
- "Privileged, but Biased" and "Seq-RL": not found by any search.
- Main-track vs poster-only distinction beyond what the neurips.cc pages state; no acceptance-decision text appeared on the pages.
- No page found that compares GRPO/DAPO/GSPO advantage granularity for agents at NeurIPS 2026; no NeurIPS 2026 ScienceWorld or tau-bench process-reward paper found. The search was via web search, so absence is not proof; the neurips.cc papers index could not be searched (listing truncated).
- Numbers for SSA, PGPO, GraphGPO, GRAFT, Gated-BEPO, ProCredit (beyond the one figure), Dark Room tables: from abstracts only; no tables read.
