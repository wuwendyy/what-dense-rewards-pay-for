# Research Plan — Dense Credit in Small-Model Agentic RL

**Working title:** *Can a Better Reward Make Small Agents Learn Better? Developing and Validating a Credit-Assignment Reward for Agentic RL on 1.5–8B Models*

**Course:** 11-768 AI Agents (CMU, Fall 2026) · **Team 30:** Wendy Wu, Hanyu Zhou · **TA:** Aditya Soni
**Plan date:** 2026-11-05 (Project Hours) · **Poster:** Dec 1 (planning date) · **Compute:** CMU Babel

Evidence tags used throughout: **[read]** = primary text read; **[abs]** = abstract-level only; **[own]** = our earlier measurement (to be re-run on Babel, see §6); **[unverified]** = needs confirmation before it enters the report.

---

## 0. Summary (one paragraph)

The goal is a **better credit-assignment and reward design for agentic RL on small models**, together with evidence that the improvement is real. Agentic RL with only a terminal outcome reward gives sparse, delayed credit across tens to hundreds of turns. We develop **FluxPO**, an outcome-first, cycle-safe advantage-space progress reward, and iterate it (v1, then v2 informed by the first results). Every version must pass a validity protocol before any claim: (1) it beats outcome-only GRPO and the closest published dense designs on held-out games under the same oracle and budget; (2) it beats placebo signals (shuffled progress, turn index), so the *content* of the signal matters; (3) it shows no hacking (loops, detours, invalid actions; true success rises with the proxy reward); (4) learning is genuinely better (speed, stability, zero-advantage fraction, seed variance); (5) it generalizes (unseen games, a second environment, another model size, a noisier signal). A clean negative result is an acceptable outcome and is part of the plan (§8).

---

## 1. Research topic

### 1.1 Question
For a 1.5–8B LLM agent trained with critic-free RL (GRPO family) on multi-turn text environments, **what determines whether a dense progress signal helps, and when does it cause harm?**

### 1.2 Why it matters
1. **Credit assignment is the central bottleneck of agentic RL.** One scalar outcome must be split over dozens to hundreds of turns; groups of rollouts frequently share the same return and carry no signal. In our own GiGPO analysis [own], 69.18% of state-groups have all members sharing one return and 45.5% of step advantages are exactly zero.
2. **The literature is inconsistent.** Verifiable progress rewards report gains (ProCredit, Tev, PGPO, MVPO), while *learned* step credit fails a shuffle test (2608.19760 [read]), uniform dense reward beats targeted dense reward (2609.02417 [abs]), and a reward-side process-PPO collapses on WebShop (C3, 2610.19695 [unverified]). Comparisons are confounded by environment, signal source, normalization, and seeds.
3. **Small models are where dense credit should matter most and where hacking is cheapest to observe.** A 3B policy has little capacity to recover from a misleading signal; runs are cheap enough to repeat over seeds, which most agentic-RL papers do not do.
4. **Reward hacking in process rewards is under-measured for multi-turn text agents.** Existing hacking measurements target coding/SWE agents (2609.34262, TestJack 2610.10619, BAITBENCH 2608.30724 [abs]); progress-shaping hacks (loops, detours, state-cycle farming) have no matched controlled study at this scale.

### 1.3 Research questions and falsifiable hypotheses

| RQ | Question | Hypothesis | Falsified if |
|---|---|---|---|
| **RQ1 Credit** | Does outcome-first advantage-space progress credit beat outcome-only GRPO, and beat the closest published dense designs when the *same oracle* is used? | FluxPO > outcome-only; FluxPO ≈ ProCredit-turn (same h*). | 95% paired CI of FluxPO − outcome-only includes 0 over ≥3 seeds. |
| **RQ2 Content vs placement** | Is the gain due to *what* the signal says or merely *where/how much* it adds? | Real signal > sum-preserving shuffle and > marginal-matched shuffle; real ≈ chronological-turn would mean position-only effect. | Real − shuffle CI includes 0 (content irrelevant) or real − chronological-turn CI includes 0 (our pilot already shows this interval crosses 0). |
| **RQ3 Hacking** | When does progress credit get exploited (cycles, detours, invalid-but-rewarded actions), and does the cycle-safe design prevent it? | Hacking appears when the guard is removed (LOO / β ≥ ½ / non-telescoping reward-space), and not under the guard. | Unguarded arms show no more cycle/backtrack mass than guarded arms. |
| **RQ4 Dynamics** | How does the signal change learning speed, collapse risk, entropy, length, invalid-action rate, and the fraction of zero-advantage turns? | Dense credit speeds early learning and shrinks the zero-advantage fraction; late-training gap to outcome-only narrows. | Curves of steps-to-threshold and plateau height are indistinguishable across arms. |
| **RQ6 Optimizer / granularity** | Does the effect of the progress reward depend on the base optimizer and the granularity at which advantage is applied (GRPO, DAPO, GSPO; trajectory, turn or token level)? | The process term helps more where the optimizer can express turn-level differences; sequence-level ratios (GSPO) dilute it. (Hypothesis to test, not assumed.) | Same ordering of arms under all three optimizers (the effect is optimizer-independent). |
| **RQ5 Signal quality** | How accurate must the progress signal be? Exact planner vs planner-free certificate vs noisy/LLM-scored signal. | Gain degrades smoothly with precision/recall; below some precision the signal is worse than none. | Gain is flat in injected noise (signal content irrelevant, same conclusion as RQ2) or collapses abruptly (identifies a threshold). |

---

## 2. Related work and the gap

### 2.1 Landscape (closest work first)

| Cluster | Work | What it does | Closest relation to us | Evidence |
|---|---|---|---|---|
| Potential-difference credit, verifiable signal | **ProCredit** (2609.27532) | Trajectory score `S = R + c(Φ_T − Φ_0)`, turn reward `r_t = c(Φ_t − Φ_{t−1})`, return-to-go; AppWorld, 3 seeds; Test-Normal 4B TGC 71.53±0.48 vs GRPO 66.32±1.27, GRPO-Φ 65.40±4.12, GiGPO 64.53±3.78 | Same goal (outcome first, telescoping). Dense term lives in *reward space* with std-normalization; no advantage-space bound; no placebo | [read] Eq.4–11, Table 1/3 |
| | **Tev / PPRS** (2610.18868) | `R = 1[pass] + λΦ(s_T)`, λ = 0.25, exact hidden-oracle potential, path-independent | Same signal type (exact, deterministic). Terminal-only potential, no per-turn term | [read] Eq.4, §3.2, Table 5 |
| | **DARS** (2610.01207) | ALFWorld/WebShop on top of GiGPO; κ=1 telescoping; LLM-annotated predicate graph | Same environments; signal is annotated, not exact | [read] excerpt + code |
| Peer-reviewed credit assignment | **HiPER** (2602.16165, ICML 2026) | Hierarchical policy with explicit credit assignment for sparse-reward long-horizon agents | Reproduced [own]; flat-policy vs hierarchical credit | [abs] + reproduction |
| | **BEACON / Milestone-Guided Policy Learning** (2605.06078, ICML 2026) | Milestones against credit misattribution (early correct actions penalized after a late failure) and signal loss | Closest peer-reviewed use of intermediate progress; our earlier work audited its detector [own] | [abs] |
| | **IGPO** (2510.14967, ICLR 2026) | Turn-level information-gain reward for multi-turn search agents | Dense turn reward from model-based gain | [abs] |
| | **Tree-GRPO** (2509.21240, ICLR 2026) | Tree-structured rollouts; tree-relative advantages give step supervision | Credit from rollout structure | [abs] |
| | Graph-based credit assignment (2605.26684, "ICML", year not recorded) | Graph-based step-level attribution from group rollouts | Venue year to be verified before citing | [abs] [unverified] |
| Measurement, peer-reviewed | **Horizon-length study** (2605.02572, ICML 2026 Workshop) | Controlled tasks varying horizon; training dynamics | Closest in style (controlled dynamics study) | [abs] |
| | **Reward Hacking Benchmark** (2605.02964, ICML 2026) | Exploit events in tool-using agents; hardening reduces exploits | Hacking in tool/code agents, not progress shaping | [abs] |
| State-grouped advantage | **GiGPO** (2505.10978) | Episode + step-level (anchor-state) group advantages | Main published baseline on ALFWorld/WebShop | [read] + reproduced [own] |
| | **PGPO** (2609.02236) | Potential from anchor-state group returns added to GiGPO; ALFWorld 1.5B Seen 93.03 vs GiGPO 90.16 | Empirical potential vs our exact potential | [read] Table 1/2 |
| Aggregation / actor measure | **FACTOR** (2608.07118) | Action-mean surrogate equals assigned credit; ALFWorld 92.0±0.5 vs token-mean 90.3±0.9; has CreditShuffled control | Overlaps our actor-measure claim; we must test it as an ablation, not assert it | [read] Table 2/4 |
| | BATON (2609.19830) | Trajectory-mass normalization | Adjacent | [abs] |
| Measurement / counter-evidence | **The Dark Room in the Reward Channel** (2607.21273, v2 2026-08-04; venue unverified) | 74 preregistered arms on ALFWorld/WebShop/synthetic POMDP, Qwen3 1.7B/4B/8B, one fixed dense next-observation-prediction signal, varying only how it is delivered. Under GRPO with std normalization every difference-form run collapses on ALFWorld; mechanism: in all-fail groups the shaping term is the only within-group variation and z-scoring cancels its coefficient; removing only std normalization restores baseline parity. As an auxiliary loss, content-free placebos match or beat the real signal (seed 0: 78.8 vs 68.6) | **Highest threat on the validation side.** Same questions (placebo, dense reward in GRPO, collapse) but a different signal class: a policy-dependent prediction reward, not an exact external planner distance, and no outcome-first bound. Our term is added in advantage space after outcome normalization, so the cancellation argument does not directly apply; this is a hypothesis to test (E-norm), not a claim | [read] abstract, §1, §3.2 (extracted PDF) |
| **SSA** (NeurIPS 2026 poster 152187, verified on neurips.cc) | Value-aware state matching, kernel-smoothed step baselines; beats GiGPO/HGPO on ALFWorld/WebShop; singleton groups leave 30–36% of steps without credit | Complementary: baseline-side credit with no external progress signal | [abs] (no tables read; code not public) |
| Measurement / counter-evidence | **Credit Without Ground Truth** (2608.19760) | On ALFWorld, three learned step credits do not beat a marginal-matched shuffle | Gives us the right control; targets *learned* credit, not exact planner signals | [read] Table 1 |
| | Coverage, Not Targeting (2609.02417) | Uniform dense reward beats sparse; concentrating on selected turns hurts | Placement matters; different environment | [abs] |
| Hacking / evaluation noise | TRACE (2610.11678): 15–36% of tasks flip on rerun; 2609.25173: 58% of papers omit variance | Motivates ≥3 seeds and paired tests | [abs] / [unverified] |
| Reward-side risk | C3 (2610.19695): process-PPO on WebShop 69.0% → 11.2% | Dense reward can destroy a policy | [unverified] — read the original before citing |

### 2.2 Gap / opportunity
1. **No matched comparison.** ProCredit, Tev, DARS, PGPO, FACTOR each use different environments, signal sources, normalization, and seed counts. No study holds the *oracle* fixed and varies only the coupling (reward-space return-to-go vs terminal potential vs advantage-space bounded term).
2. **Placebo controls exist only for learned credit.** 2608.19760 and FACTOR test shuffles on learned signals. Nobody applies sum-preserving and marginal-matched shuffles to an *exact* planner signal while holding the actor's loss measure fixed.
3. **Hacking is measured for code agents, not for progress shaping in text agents.** Cycle farming, detours, and rewarded-but-invalid actions have no controlled dose–response study.
4. **Training dynamics are reported as endpoints.** Few papers report entropy, response length, invalid-action rate, and zero-advantage fraction over the whole run for several seeds on small models.

### 2.3 Collision discipline (what we do **not** claim; what is new)
New: **a more effective way to measure whether a progress reward really improves learning** (placebo signals on an exact oracle, guard ablations, proxy-vs-true checks, cross-environment and cross-scale generalization), applied to FluxPO and to matched re-implementations of the closest designs.

FluxPO's core idea (outcome + potential difference, success strictly above failure, per-turn, exact signal, telescoping) was anticipated by ProCredit, Tev, and DARS. We therefore do **not** claim a new credit algorithm. The surviving, testable contributions are: (a) the *measurement* design (RQ1–RQ5); (b) the advantage-space cycle-zero identity under the actor's synchronized global-minibatch token measure and its consequence for hacking; (c) the whole-trajectory fallback when the oracle is missing; (d) exact-planner signals paired with sum-preserving shuffle placebos. Overlap with FACTOR on (b) is turned into ablation E4.

---

## 3. Proposed approach

### 3.1 Treatment: FluxPO (our operator)
Critic-free GRPO with an advantage-space progress term:

```
A_a  = A_outcome + β · p_a ,              0 ≤ β < 1/2
d_a  = h*(s_a) − h*(s'_a)                  # exact shortest-path progress of transition a
p_a  = L_x · d_a / (H_x · w_a)             # bounded, |p_a| ≤ 1
```

- `h*` is the exact planner distance to the goal (PDDL/BFS) and `w_a` is the action's mass in the actor's loss (global-minibatch token denominator, padding copies folded in).
- Because `|p_a| ≤ 1` and β < ½, any success in a group has advantage at least `1 − 2β` above any failure in the same group: **outcome ordering is never inverted by the process term**.
- Over a closed state cycle the process mass sums to zero under the actor's measure, so a loop cannot earn net credit.
- A trajectory with any missing oracle label falls back entirely to outcome-only GRPO (no partial credit; prevents availability hacking).

### 3.2 Why a *factorial* design
The research object is the **reward-design space**, so each design decision becomes a controlled factor, all computed from the *same* `h*`:

| Factor | Levels |
|---|---|
| **Signal content** | none · exact planner `h*` · planner-free subgoal certificate (98% precision / 26% recall offline, 4.03M transitions [own]) · exact + injected noise (3 levels) · LLM-scored progress (small API budget) |
| **Placement** | real · sum-preserving semantic shuffle (keeps the multiset of deltas, breaks action/state alignment) · marginal-matched shuffle (2608.19760 style) · chronological-turn (position only) |
| **Coupling** | advantage-space bounded (FluxPO) · reward-space return-to-go (ProCredit-style) · terminal potential `λΦ(s_T)` (Tev-style) · state-grouped (GiGPO) |
| **Aggregation** | token-mean · action-mean (FACTOR) · global-minibatch (ours) |
| **Optimizer / granularity** | GRPO (trajectory-level advantage, token-mean loss) · DAPO (token-level loss normalization, clip-higher, dynamic sampling) · GSPO (sequence-level importance ratio); advantage applied at trajectory, turn or token level |
| **Guard** | cycle-safe + gap bound · LOO/no cycle guard · β ≥ ½ (gap bound off) |

We do not run the full cross product; §4.3 selects the cells that answer RQ1–RQ5 (tiers P0/P1/P2).

### 3.3 The specific experiments that test the idea
1. **E-main (RQ1, RQ2).** Matched step budget, same model/harness/seeds: outcome-only GRPO vs FluxPO vs real/shuffled/matched-shuffled/chronological-turn variants. Primary endpoint: held-out (`valid_unseen`) success at the preregistered step. **Decision rule:** call the signal content effective only if FluxPO beats *both* shuffles and the turn control by a paired 95% CI lower bound > 0.
2. **E-coupling (RQ1).** ProCredit-turn (same `h*`, c ∈ {0.5, plus one more value}) and Tev-PPRS (λ = 0.25) against FluxPO. If FluxPO does not clear ProCredit-turn, we report that the gain is explained by the earlier design.
3. **E-hack (RQ3).** Remove each guard in turn (LOO, β ≥ ½, non-telescoping reward-space) on a cheap model/environment and measure cycle mass, backtracking, repeated-state rate, trajectory-length inflation, and the proxy-vs-true-success gap.
4. **E-noise (RQ5).** Inject controlled false-positive/false-negative progress labels at 3 noise levels; plot gain vs precision/recall; find the break-even where the signal becomes worse than none.
5. **E-dynamics (RQ4).** Same logged metrics in every run (§4.5); analysis is a by-product, not extra training.
6. **E-optimizer (RQ6).** The same arms A0 and A1 under GRPO, DAPO and GSPO, with advantage applied at trajectory, turn and token level where the optimizer allows it; 3B, 2 seeds. Check that the veRL version in use supports DAPO (dynamic sampling, clip-higher, token-level loss) and GSPO (sequence-level ratio) before planning; we already hold DAPO dynamics reports from earlier work [own, to be re-run].
7. **E-norm (RQ3, answers the Dark Room failure).** Reward-space difference-form shaping (ProCredit-style, std-normalized) vs advantage-space bounded coupling (ours) vs outcome-only, on 1.5B and 3B; log the all-fail group fraction, advantage scale in all-fail groups, success and prediction/progress behavior over the whole run; add the Dark Room controls (std normalization removed; all-fail groups filtered). Expected under the Dark Room account: reward-space collapses, advantage-space does not. Hypothesis, not assumed.
8. **E-second-env (generality).** Strongest two arms on ScienceWorld (native score gives a built-in progress signal) and, if budget allows, WebShop.

---

### 3.4 Order of work: exact progress first, then estimation, then new ideas

Decision (Nov 5): the study is built on **exact progress from a planner**. The order of work is:

1. **Core (must finish):** exact planner progress; arms and controls as in §3.3 (E-main, E-coupling, E-hack, E-dynamics) with the validity checks.
2. **Extension A (compute permitting): estimated progress.** Replace the exact planner distance with an estimate: the planner-free subgoal certificate (98% precision, 26% recall offline against the exact distance [own]), noise injected at controlled precision and recall (E-noise), and, if time allows, a learned or LLM-scored estimate (small API budget). Question: how much of the gain survives when exact progress is not available (for example WebShop)?
3. **Extension B (only if the core analysis is complete): new ideas.** Starts only when the core arms have finished with their preregistered analysis (held-out comparison, placebos, hacking checks, dynamics). New reward variants (v2 and beyond) are then tested against the same checks. Nothing in Extension B is promised.


## 4. Experimental plan

### 4.1 Tasks, environments, data

| Env | Role | Progress signal | Why this one | Sandbox/Docker? |
|---|---|---|---|---|
| **ALFWorld** (text, 6 task types; `train` / `valid_seen` / `valid_unseen`) | Primary | Exact PDDL-planner shortest-path distance `h*` | Standard benchmark for GiGPO/PGPO/FACTOR/DARS, so baselines are comparable; we already have the pipeline and pilot results | No |
| **ScienceWorld** | Second env (P1) | Environment's native cumulative score (subtask progress) as `Φ` | Longer horizon; exact built-in progress; our harness already has rollout and detector-audit scripts [own] | No |
| **WebShop** | Second env / stretch (P2) | No planner. Candidates: partial-match score of the item currently on screen (computable from the environment's reward function) — **needs a feasibility check** | Direct comparison with GiGPO/DARS/MVPO on WebShop; local Lucene index (≈3.7 GB), no Docker sandbox; our setup scripts and smoke test exist [own] | No |
| **Sokoban / FrozenLake** (RAGEN-style grids) | Cheap hacking testbed (P1) | BFS distance (exact) | Seconds per episode; ideal for cycle/detour farming and noise sweeps at 1.5B | No |

**Other non-sandbox agentic-RL environments considered and not selected:** TextWorld/BabyAI (BFS oracles available; would add little beyond ALFWorld), TextCraft (needs verification), Search-R1-style retrieval QA (64 GB retriever index, heavy), and τ-bench (needs an LLM user simulator ⇒ API-expensive and the simulator is itself a confound, cf. 2609.38043 [abs]). We exclude all code-execution/Docker environments (SWE-style) by design.

**Data.** ALFWorld: training games from the standard train split; evaluate on `valid_seen` and `valid_unseen` (the latter is the primary endpoint; ≈268 games in our pilot protocol). Splits, game files, and seeds are fixed in a manifest before any training. No new data collection or annotation.

### 4.2 Models and training stack
- **Main:** Qwen2.5-3B-Instruct (matches our pilot; baseline numbers in ALFWorld papers exist at 1.5B/3B/7B).
- **Cheap sweeps:** Qwen2.5-1.5B-Instruct (hacking-induction, noise dose, Sokoban).
- **Scale check (P2, optional, dropped if the queue is slow):** one 7–8B model (e.g., Qwen2.5-7B-Instruct) for the strongest two arms, to test whether the benefit of dense credit shrinks with scale (ProCredit reports at 4B). Larger models (up to 30B) are possible for SFT/OPSD-style training on this team's setup, but GRPO also holds a reference model and a rollout engine, so only 7–8B is planned for RL, pending the smoke test.
- **Stack:** veRL + vLLM rollouts, GRPO-family; 8 rollouts per prompt in a group; identical hyperparameters across arms except the studied factor.
- **Babel feasibility gate (week 1):** a 5-step smoke test of the 3B GRPO stack (actor + reference + vLLM rollouts) on the allocated GPUs. The team already trains 3B–30B models with SFT/OPSD on this kind of cluster with automatic restart after interruption, so a 3B RL run is expected to fit; the smoke test confirms it and measures cost per run. Fallbacks if it does not: LoRA on 3B, or the whole study at 1.5B.

### 4.3 Arms, baselines, and priority tiers

Cost unit: **1 run = one single-arm training to the preregistered step (≈50 steps on ALFWorld 3B).** *GPU-hours per run are not yet known on Babel; they are measured in week 1 and the tiers below are cut accordingly.*

| Tier | Arms (all ≥3 seeds unless noted) | Answers | Runs |
|---|---|---|---|
| **P0 — must finish by ~Nov 22** | A0 outcome-only GRPO · A1 FluxPO · A5 sum-preserving semantic shuffle · A2 ProCredit-turn (same `h*`) | RQ1, RQ2 (core), RQ4 | 4 × 3 = **12** |
| **P1** | A3 Tev-PPRS · A4 GiGPO (matched budget) · A6 marginal-matched shuffle · A7 chronological-turn · E-hack (3 unguarded arms, 1.5B, 2 seeds) · ScienceWorld (A0, A1, best baseline; 2 seeds) · E-optimizer (A0, A1 × DAPO, GSPO; 2 seeds) | RQ1–RQ3 and RQ6, second env | 4×3 + 3×2 + 3×2 + 2×2×2 = **32** |
| **P2 (cut first)** | E-noise (3 levels, 1.5B, 2 seeds) · E4 aggregation ablation (3 measures × 3 seeds) · WebShop (A0, A1; 2 seeds) · 7–8B check (2 arms × 2 seeds) | RQ5, aggregation, generality | 6 + 9 + 4 + 4 = **23** |

Total if everything runs: ≈67 runs. Shorter runs on 1.5B and Sokoban make P1/P2 cheaper per run than P0. Decision gate on Nov 12 (after measuring run cost): fix the tier cut-off, record it in this file.

### 4.4 Metrics

**Primary:** held-out (`valid_unseen`) success rate at the preregistered step; paired by game, bootstrap CI clustered by game; seed mean ± std reported next to the pooled number.

**Secondary (all logged for all arms):**
- `valid_seen` success; per-task-type success (6 ALFWorld types); mean episode length on successes; steps-to-X% success.
- Exact-oracle replay quality on held-out episodes: net progress, backtracking, optimal-action rate, negative regret.
- Training-set success vs held-out success (overfitting).

**Hacking metrics (RQ3):**
- State-cycle mass (sum of process credit over closed cycles); repeated-state rate; backtrack fraction; trajectory-length inflation at equal success.
- Proxy-vs-true gap: change in mean progress reward vs change in held-out success.
- Protocol-invalid action rate (our pilot saw 6.9% invalid turns in one arm vs 0.18% in another, mostly wrong-language output) [own].
- Qualitative casebook: ≥10 sampled trajectories per arm with cycle/detour annotation.

**Dynamics metrics (RQ4), per step:** train success, entropy, response length, invalid-action rate, fraction of all-fail and all-success groups, fraction of exactly-zero advantages, success–failure advantage gap (min), KL to reference, gradient norm.

### 4.5 Statistics and integrity protocol
- ≥3 training seeds for every arm in the main comparison; 2 seeds for exploratory arms (labelled as such).
- Preregister before launching: primary endpoint, step, split, and kill criteria (what result retires an arm). Sealed held-out results are not inspected during hyperparameter choice.
- **Seed hygiene:** our earlier seed-1 run was invalid because a per-request vLLM sampler seed made 8 rollouts of a prompt identical (800/800 diverse in seed 0 vs 0/686 in seed 1) [own]. Every run starts with an automatic rollout-diversity assertion.
- Three evaluation sets overlap 97.9–99.1% in our earlier protocol, so they are never counted as independent replications [own].
- Report negative and null results with the same prominence (course FAQ explicitly values them).

### 4.6 Compute and API budget check
- **Babel facts (CMU HPC wiki, page edited 2026-10-19):** SSH to `login.babel.cs.cmu.edu`; no training on login nodes. The default Slurm partition is `preempt` (all nodes; jobs may be requeued; **no array jobs**; GPU jobs use QoS `preempt_qos`). `general` is for faculty/PhD/staff, so a master's student should plan on `preempt`; our account's QoS list also includes a lab QoS (`lilab_qos`), so a lab partition may be usable (confirm with a test submission). Containers are Apptainer, not Docker. Storage: `/home` 100 GB; `/data/user_data/<user>` 500 GB (mounted on compute nodes while a job runs); `/scratch` is local and cleared when the job ends.
- **Measured on 2026-11-05 (`sinfo`, `scontrol show partition preempt`, `sacctmgr`):** `preempt` has 130 nodes and 993 GPUs, maximum time 31 days, `PreemptMode=REQUEUE`, default 4 CPUs and 32 GB RAM per GPU. Node types include 8×H100 (3 nodes), 4×H200, 8×A100-80GB (6+ nodes), 8×A100-40GB, 8×RTX PRO 6000 (19 nodes), 8×L40S (50 nodes), 8×L40, and 4–10×A6000 / 6000Ada nodes; node RAM is 224 GB to 2 TB. `general` has a 2-day limit. Our association row shows no explicit `MaxTRES` or `MaxWall`, so no per-user GPU cap is visible; the effective limit will be queue priority and fairshare, to be observed in week 1. Per-card memory is not printed by `sinfo`; nominal figures from vendor specs (A6000/L40S 48 GB, A100 40/80 GB, H100 80 GB, H200 141 GB) are used for planning only. Planning unit: one run on 4 GPUs of ≥48 GB; the number of concurrent runs is decided by the queue, not by hardware.
- **Still unknown:** actual queue wait on `preempt`; API credit; report deadline. Feasibility claims stay conditional on the week-1 smoke test. Mitigations: 1.5B for sweeps, LoRA fallback, tier cut-off by measured cost.
- **Consequences of preemption:** every run writes a resumable checkpoint (actor, optimizer, step, RNG state, rollout log) to `/data/user_data` at a fixed interval and resumes on requeue; arms and seeds are submitted as separate jobs by a driver script (no arrays); a resumed run must reproduce the same step count and pass the rollout-diversity assertion; preemption counts are logged per run.
- **API:** training uses no API. API use is limited to (i) the optional LLM-scored-progress arm (P2) and (ii) at most a small reference evaluation of a hosted model on a subset of ALFWorld/WebShop episodes. Budget: a few hundred episodes' worth of tokens; to be quoted exactly once the model choice is fixed. Nothing in P0/P1 depends on an API.
- **Storage (500 GB quota):** keep weights only at preregistered steps plus one rolling resume checkpoint per run (deleted when the run finishes); keep rollouts and logs (small, non-regenerable). A full-fine-tune 3B resume checkpoint with optimizer state can be tens of GB, so ≈67 runs cannot all keep it; LoRA shrinks this by orders of magnitude. Use full `/data/...` paths (AutoFS).

### 4.6a Day-1 infrastructure tests (decide the plan from measurements)

The study is mainly 1.5B and 3B on 48 GB cards. Three tests run before any arm is launched; thresholds are proposals, fixed before the tests are read.

| Test | Procedure | Decision rule |
|---|---|---|
| T1 Queue wait | Submit 10-minute probe jobs requesting 1 GPU, 4×48 GB (L40S/A6000), and 8×H100 or 8×A100-80GB; read `Submit` and `Start` from `sacct` | If median wait for 4×48 GB is under about 2 h, P0 proceeds as planned; if far longer, shrink to 1.5B and fewer seeds. 8-GPU nodes wait over about 24 h: drop the 7–8B check |
| T2 Interruption | Run the 5-step smoke; `scontrol requeue` it mid-run; inspect the resumed job | Pass only if the step counter continues, RNG state and optimizer state are restored, the rollout-diversity assertion holds, and the loss is continuous; otherwise fix resume before launching |
| T3 Cost | Record seconds per step and peak memory for 1.5B and 3B | Sets GPU-hours per run and the P0/P1/P2 cut-off on Nov 12 |

### 4.7 Timeline (≈ one month; US Thanksgiving Nov 26)

| Dates | Milestones |
|---|---|
| Nov 5–11 | Babel environment, veRL + ALFWorld smoke test, measure run cost; reproduce A0 and A1 once; teammate sets up ScienceWorld/WebShop and the shared evaluation harness. Preregistration file frozen. Submit the 7–8B scale-check jobs on Nov 6 as requeue-safe jobs with short `--time` (6–12 h) so they queue in parallel; they use full 8-GPU nodes and wait longer. |
| Nov 12–18 | P0 runs (3 seeds); logging and analysis scripts running on partial data; tier cut-off decided Nov 12. |
| Nov 19–25 | Finish P0; start P1 (hacking arms, placebos, Tev, GiGPO); first figures. |
| Nov 26–Dec 1 | Second environment; freeze results; poster. **Poster: plan for Dec 1 as the final date.** |
| After poster | Report in ACL format, 6–9 pages. **Report deadline is not stated on the project page — confirm on Canvas.** |

### 4.8 Team split (proposal, to confirm with teammate)
- **Wendy Wu:** algorithm and training stack (FluxPO, shuffles, ProCredit/Tev arms), preregistration, statistics, hacking and dynamics analysis, related work.
- **Hanyu Zhou:** second environments (ScienceWorld/WebShop/Sokoban) end to end, evaluation harness and the hacking casebook, plotting of dynamics, Data and Ethics sections.
- Both read and rerun the full pipeline once (course rule: every member understands the whole project); weekly 30-minute pairing session.

---

## 5. Preliminary evidence (motivation only; the study itself starts from zero)

Framing for the course: this is a new study. Every result in the report is produced from scratch on Babel with the preregistered protocol; nothing below is carried over as a result. The earlier pilot only motivates the hypotheses and shows the pipeline is feasible. It is mentioned in one slide and can be dropped without changing the plan.

All numbers below are from earlier runs on a different cluster, **[own]**, and will be **re-run on Babel** before they appear in the report as results; here they justify feasibility and set expectations.

- **Setting:** Qwen2.5-3B-Instruct, ALFWorld, veRL; FluxPO is the renamed LexiFlux-GRPO.
- **Held-out success:** sealed `valid_unseen` 122/268 = 45.5% (FluxPO) vs 86/268 = 32.1% (matched outcome-only); two seeds, +20.2 and +6.7 pp.
- **Honest caveats:** single environment, single model, two seeds; at the step-50 endpoint FluxPO 67/128 vs matched outcome-only 56/128 has a paired interval [−2.2, +18.9] pp that includes 0; against the *chronological-turn* control the interval also includes 0 (−0.8 to +16.4 pp). Against the semantic shuffle (49/128) the advantage is +14.1 pp [6.3, 21.9]. So the first gate (content > shuffle) passed in one seed; the second (> position-only control) did not.
- **Mechanism checks:** offline audit over 47 arms and ≈6 million state cycles: arms using the cycle-safe measure have exactly zero cycle mass, while the semantic-shuffle placebo has 66,011 [own].
- **No evidence of hacking in the pilot:** among both-fail pairs, six progress proxies showed no systematic inflation; over complete outcome-regression cases, progress proxies showed 0% inversion (small n) [own].
- **GiGPO diagnosis:** coverage 94.77%, but 45.5% step advantages exactly zero and 69.18% of groups with identical returns; 23.44% of anchor observations are "Nothing happens." [own].
- **Planner-free certificate:** 98% precision / 26% recall against exact `h*` over 4,032,989 transitions [own].
- **Baselines already built:** GiGPO, HiPER, Search-R1, ReTool, SDAR-RLSD reproductions; BEACON is an audit, not a training reproduction.

## 6. Contribution claims we are prepared to defend

1. A controlled measurement of dense progress credit with an exact oracle, placebo signals, and matched published designs, on small models with ≥3 seeds.
2. A hacking dose–response for progress shaping in text agents, with guard-ablation arms.
3. Training-dynamics evidence (zero-advantage fraction, entropy, length, invalid actions) explaining *when* dense credit helps.
4. A reproducible pipeline and preregistered protocol; negative results reported as such.

## 7. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Babel GPUs too small for 3B GRPO | Smoke test in week 1; LoRA fallback; 1.5B; tiers cut by measured cost |
| 7–8B runs need full 8-GPU ≥80 GB nodes and queue longer | P0 uses 4×48 GB nodes only; 7–8B submitted on Nov 6 and dropped on Nov 22 if not started (P2 only; Limitations notes scale ≤3B) |
| Preemption kills long runs or long queue waits on `preempt` | Resumable checkpoints; short runs (≈50 steps); one job per arm-seed; queue check on Nov 12 sets the tier cut-off |
| FluxPO ≈ ProCredit-turn or ≈ chronological-turn | This is a reportable finding (RQ1/RQ2); the paper becomes "what explains the gains" |
| Seed variance swamps effects at 3 seeds | Paired-by-game CIs; extra seeds on P0 arms before adding new arms |
| Pilot results do not reproduce on Babel | Report as is; analysis of the discrepancy becomes a finding (stack sensitivity) |
| Teammate has no agentic-RL experience | Modular second-environment workstream with a defined interface; pairing sessions; both rerun the pipeline once |
| Literature moves during the month | Weekly arXiv check; unverified citations are read in full before use |
| Time (≈9 h/week/person) | P0 locked first; P2 is optional by design |

## 8. Planned negative-result framing
If content, placement, and coupling all fail to separate (all CIs include 0), the report states the hypothesis, why it was plausible (pilot: +13 pp over outcome-only), documents the matched experiments, and analyzes why (zero-advantage fractions, group-return sharing, outcome-only baseline already strong at this horizon).

## 9. Mapping to the report (ACL, 6–9 pages)

| Report section | Source in this plan |
|---|---|
| Abstract / Introduction | §0, §1 |
| Related Work | §2 |
| Data | §4.1 |
| Method | §3, §4.2–4.5 |
| Results | E-main, E-coupling, E-hack, E-noise, E-dynamics |
| Discussion / Conclusion | §6, §8 |
| Limitations | single family of models, text environments, 1–3 envs, ≤8B |
| Ethical considerations | reward hacking as a safety-relevant failure; no personal data; simulated environments |
| Team contributions | §4.8 |

## 10. Open items to verify before the report

- Cost per run and queue wait on `preempt` (week 1); whether `lilab` or `rl` partitions are accessible to us (test submission, or ask the sponsor).
- Report deadline (Canvas).
- Read in full before citing: C3 2610.19695 (v4 revised), 2609.02417, TRACE 2610.11678, MVPO 2609.37111.
- WebShop partial-match progress signal: confirm it can be computed per turn without leaking the target.
- Whether the course offers an API credit and its size.
