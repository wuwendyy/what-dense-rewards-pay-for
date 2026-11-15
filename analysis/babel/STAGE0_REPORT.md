# Stage 0 report — offline audit of progress estimators and couplings (Babel)

Date: 2026-11-11. Status: **1.5B complete; 3B rollouts still collecting (appendix will be added).**
No training, no sealed data: rollouts are frozen-base-model samples on the `rl_train` split only.

## What was done

- **Rollouts.** Qwen2.5-1.5B-Instruct (frozen), verl-agent's own ALFWorld prompt/memory/projection, temperature 1.0, 128 `rl_train` games × 8 rollouts × ≤50 turns = 1024 trajectories (`src/stage0/collect_rollouts.py`; raw jsonl in `/data/user_data/wendywu2/fluxpo_work/stage0/`). Success 6.25%; 92 all-fail groups, 36 mixed, 0 all-success. No identical rollout groups (diversity assertion passed).
- **Instrument.** Exact unit-cost distance h* per state from the fast BFS solver. It agrees with Fast Downward on 1127/1128 sampled states (`results/babel/env/hstar_validation_v2_seed{0,1}.json`) and covers 99.6% of states. h* is used only to *score* the other signals (DECISIONS D5/D6).
- **Estimators scored** (`src/stage0/audit.py`, game-clustered bootstrap, 200 reps):
  - E1 exact (self-check)
  - E2 subgoal certificate (Wendy's summer detector, re-implemented)
  - E3 stage rules (new, state-based)
  - E4 hindsight distance, with E4f (floor-filled)
  - E5 group Monte Carlo value, with E5a (abstract anchors)
  - E6 learned ridge-ensemble value, cross-fitted by game
  - E7 frozen Qwen2.5-3B yes/no judge
  - five placebos on E1 and two on E3
  - two noise families on E1: state noise σ, and event flip (precision/recall)
- **Couplings scored** (`src/stage0/coupling_audit.py`): for each estimator × C1–C8, how the resulting per-turn progress credit treats true progress.

Files: `results/babel/stage0/audit_q15.json`, `audit_q15_E7.json`, `coupling_audit_q15.json`, `fig_q15_quality.png`.

## Numbers (1.5B rollouts; 95% CIs, clustered by game)

Base rate of true progress events: 12.5% of transitions.

| Estimator | Event precision | Event recall | Partial corr(est, true \| outcome) | All-fail groups with signal | Rank τ vs exact (all-fail) | C1 sign agreement |
|---|---|---|---|---|---|---|
| E1 exact (self-check) | 1.00 | 1.00 | 1.00 | 0.97 | 1.00 | 1.00 |
| **E3 stage rules** | .78 [.72,.83] | .60 [.54,.65] | **.56 [.50,.60]** | .55 | **.75 [.68,.82]** | .91 [.90,.92] |
| E2 certificate | .99 [.96,1.0] | .15 [.13,.16] | .26 [.25,.28] | .57 | .68 [.63,.75] | .88 [.87,.90] |
| E4 hindsight (14% coverage) | .59 | .90 | .35 | 0 | — | .83 |
| E5 group MC | .17 | .16 | .03 | 0 | — | .79 |
| E6 learned value | .12 [.11,.14] | .58 | .14 [.10,.18] | 1.00 | .23 [.16,.31] | **.34** [.33,.36] |
| E7 frozen 3B judge | .14 | .70 | .18 [.13,.24] | 1.00 | .37 | **.37** [.36,.39] |
| E1~shuffle (placebo) | .13 | .13 | .01 [.00,.02] | .99 | .03 | .78 |
| E1~chrono (position only) | .20 | .78 | .38 | 0 | — | .59 |

The noise families span the planner-free estimators:
- **Event flip, precision .95 / recall .25:** precision .94, recall .25, which sits next to E2.
- **State noise σ=0.5:** partial correlation .50, which sits next to E3.

So the Stage 3 dose–response grid covers the quality range that real planner-free estimators actually reach.

**Coupling fidelity** (`coupling_audit_q15.json`), using even the exact E1:

| Coupling | True-progress steps getting negative progress credit | Notes |
|---|---|---|
| C1 additive / C4 shrinkage | 0% | 100% sign agreement on moving steps |
| C2 tie-break | 41% (all-fail), 26% (mixed) | |
| C5 ProCredit-style | 41–42% | |
| C6 Tev-style | 44–63% | |
| C7 GiGPO (no Φ) | 48% (mixed) | |
| C3 multiplicative | 70% (mixed) | |

C2, C5, C6 and C7 spread or normalise credit per trajectory or per group, so a progress step inside a below-average trajectory is paid negatively. This reproduces Wendy's GiGPO "silence becomes negative" geometry (`RA/reports/GIGPO_PARENT_AND_CERTIFICATE_INTEGRATION_2026-08-02.md`) and extends it to every coupling.

## Conclusions

1. **The best planner-free signal is the simple state-based stage rule E3, not the learned or LLM signals.** E3 has about 2× the outcome-controlled signal of the summer certificate E2, at 4× its recall and lower precision. The learned value E6 and the frozen 3B judge E7 mostly track the outcome. Their partial correlation is .14–.18, and their per-step C1 sign agreement (.34–.37) is *worse than the shuffle placebo* (.78). The shuffle wins here because a placebo keeps exact zeros where E1 is zero, whereas E6/E7 emit small nonzero deltas everywhere. This is the outcome collinearity Wendy derived analytically for RLAnything (`agentic_rl/RLANYTHING_BIAS_分析.md`), now measured.
2. **The group-based estimators (E4, E5, and by extension GiGPO's anchor value) give no signal in all-fail groups.** At base-model competence (72% all-fail groups) they cannot help where help is needed.
3. **Coupling matters as much as the estimator.** Only local additive credit (C1/C4) preserves the sign of the estimator's per-step progress. Trajectory-level and normalised couplings mis-sign 26–70% of real progress steps even with a perfect estimator.

## Selection for training (also DECISIONS D8)

| Estimator | Decision | Reason |
|---|---|---|
| E3 | **In** | Main planner-free estimator |
| E2 | **In** | High-precision, low-recall contrast for the precision-vs-recall question (N1) |
| E1 | **In, reference only** | Planner instrument; upper bound and source of the noise doses |
| E4, E5 | Out | No all-fail signal. The anchor-state direction is represented by the native GiGPO baseline |
| E6, E7 | Out | Partial correlation ≤ .18 and per-step C1 sign agreement below the shuffle placebo. Training them would test noise, which the Stage 3 noise doses already do with a controlled amount |

Couplings into Stage 1: C1, C2, C8 (ours / Wendy's line), plus baselines C5 (ProCredit-style), C6 (Tev-style) and native GiGPO, each with its own strength tuned on `dev`.

## Discrepancies and caveats

- E2 recall is lower here (.15) than in the summer audit (.26 on 4.0M transitions from trained policies). The base model rarely completes subgoals, so recall depends on policy competence. This is expected and will be re-measured on Stage 1 rollouts.
- E4's precision and recall are computed only on the 14% of states it covers.
- **E7 is one prompt and one judge model** (frozen Qwen2.5-3B, yes/no logprob). A better prompt or judge might do better; E8c (LLM checklist) is untested. The negative result is specific to this configuration.
- The 3B rollout audit is pending. If its ranking differs, a new DECISIONS entry will say so.

## Appendix A (2026-11-15): replication on Qwen2.5-3B rollouts

Source: `results/babel/stage0/audit_q3b.json` and `coupling_audit_q3b.json`. Rollouts are 128 games × 8, rl_train, T=0.4, the same protocol as for 1.5B. Success is 16.2% (1.5B: 6.3%), and h* coverage is .995.

| estimator | sign agree | event precision | event recall | partial corr \| outcome | all-fail rank τ |
|---|---|---|---|---|---|
| E3 (3B) | .876 | .810 | .619 | .596 | .735 |
| E3 (1.5B) | .909 | .784 | .595 | .556 | .752 |
| E2 (3B) | .827 | .991 | .182 | .292 | .578 |
| E2 (1.5B) | .884 | .987 | .146 | .264 | .682 |
| E6 (3B) | .222 | .184 | .707 | .274 | .23 |
| E3~shuffle (3B) | .723 | .163 | .125 | .005 | .009 |

The estimator ranking is unchanged on the stronger policy's state distribution:
- E3 is the best planner-free estimator on the joint criterion.
- E2 is the high-precision, low-recall certificate.
- E6 stays at placebo level on sign.

**Coupling fidelity** (E3 Φ, all turns; share of advantages with the wrong sign: negative on true progress / positive on true backward moves):

| | C1 | C2 | C3 | C5 | C6 | C7 | C8 |
|---|---|---|---|---|---|---|---|
| 3B | .007/.008 | .336/.282 | .244/.197 | .411/.368 | .494/.322 | .199/.055 | .212/.187 |
| 1.5B | .004/.007 | .326/.267 | .224/.179 | .384/.411 | .455/.280 | .184/.030 | .219/.184 |

D8's conclusion holds: only C1 and C4 keep the progress sign, and normalising couplings mis-sign a third to a half of the turns.

## Appendix B (2026-11-15): WebShop audit at 1.5B and 3B (Stage 4, exploratory)

Source: `results/babel/stage4/audit_ws_q{15,3b}_{success,score05}.json`. Each is 128 goals × 8 rollouts, 15 turns. The instrument X = Φ_env, the score of buying the current item. Values below are for the 1.5B / 3B rollouts.

| estimator | sign agree | precision | recall | partial corr \| won |
|---|---|---|---|---|
| W3 | .787 / .712 | .535 / .565 | .853 / .860 | .268 / .496 |
| W2 | .657 / .436 | 1.0 / 1.0 | .004 / .006 | .060 / .049 |
| W3~chrono | .294 / .348 | .258 / .321 | .795 / .767 | .225 / .372 |
| W3~shuffle | .473 / .329 | .202 / .249 | .322 / .379 | −.004 / −.010 |

- W3 beats both placebos on sign and precision.
- On partial correlation, the chrono placebo gets most of the way: 3B .37 vs W3 .50. So in WebShop, **any position-monotone signal carries a lot of the outcome information**, and W3~chrono·C1 is the necessary control arm. It is in Stage 4: `src/train/launch_stage4.sh`.
- W2 essentially never fires, so it is dropped.
- 3B WebShop success (1.0%, mean score .069) is lower than 1.5B (2.3%, .138). This is checked, and it is not a format problem: 3B's valid-action rate is .93 vs .27 for 1.5B. The cause is a **turn-budget effect**. 3B pages through results, with 7.2 "Next >" clicks per episode vs 1.2, and buys in only 12% of episodes vs 32% within the 15 turns. When it does buy, its score is higher: .55 vs .38. Stage 4 trains 1.5B; this also makes 3B a natural "over-exploration" case in which progress credit for reaching an item page should matter.
