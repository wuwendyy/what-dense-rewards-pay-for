# FluxPO on Babel — final report

**Status: DRAFT (Stage 2 coverage updated 2026-11-26 ET).**
- **Pending:** Stage 2 (pre-registered confirmation, 3 seeds × 6 primary arms, 50 steps) is 16/18 complete. C0 seed 2 and E3·C2 seed 2 are still training. The sealed valid_unseen evaluation is pending. Stage 2 comparisons below use the secondary unsealed endpoints.
- **Final:** Stages 0, 1, 3 and 4 are final.

Notation and conventions:
- 1.5B = Qwen2.5-1.5B-Instruct (3B used in Stage 0 replication only).
- Estimator·coupling(strength). C0 = outcome-only GRPO.
- Intervals are 95% game-paired bootstrap (10k). "Seed-level" = separate training seeds.
- [unverified] = single-seed, or not yet confirmed by the pre-registered endpoint.

Reports: `STAGE0_REPORT.md`, `STAGE1_REPORT.md`, `STAGE2_TABLES.md` (report pending), `STAGE3_REPORT.md`, `STAGE4_REPORT.md`, `DYNAMICS_s{1,2,3,4}.md`, `EVAL_UNSEALED.md`, `RUN_HYGIENE.md`, `DECISIONS.md` (D1–D16).

## Q1. Which planner-free progress estimator is best?

**Answer (offline: final; in training: provisional): E3, the state-based stage rules.**

Stage 0 offline audit against the exact planner h*:
- 1.5B (`results/babel/stage0/audit_q15.json`): E3 has the highest partial correlation with true progress given the outcome among the planner-free estimators, .56 [.50, .60], vs E2 .26, E6 .14, E7 (3B judge) .18. Its all-fail rank τ is .75 [.68, .82].
- 3B (`audit_q3b.json`): the ranking replicates, with E3 at .60.
- Learned values (E6) and a frozen LLM judge (E7) are at placebo level on what matters for coupling: C1-coupled sign agreement .34 and .37, vs .78 for the shuffle placebo.

In training (1.5B, Stage 1, seed 0; `STAGE1_REPORT.md` §5):
- E3·C1 beats its own shuffle placebo on valid_seen by +.055 [+.021, +.093].
- But E3·C1 beats C0 only by +.023 [−.009, +.055]: the placebo is *worse than no progress*.
- The exact-planner reference E1·C1 is +.045 [+.011, +.080] over C0 and +.087 [+.052, +.125] over its placebo.
- E3 closes roughly half of the planner–outcome gap on valid_seen [unverified].

What makes an estimator useful in training (Stage 3, the quality→gain curve; `STAGE3_REPORT.md`):
- **Recall and "never pays inert steps" predict gain; precision does not.**
  - Full-recall arms with no inert-pay: +.045 / +.066 over C0.
  - Low-recall arms (E2, E2-like flip) are below C0 despite precision ≥ .94.
  - An E1 variant that pays 30% of inert steps is hacked: cycle mass 72, proxy−true gap 2.2 per trajectory, no gain.
- The overall offline partial correlation is a weak predictor across 10 arms (ρ = +.06 on dev gain). The coupled-sign metric is better (ρ = +.45).

WebShop (Stage 4, exploratory; `STAGE4_REPORT.md`):
- The planner-free W3 helps over C0 (+.059 [+.016, +.105] success), but **does not beat a chrono placebo that pays for turn count** (−.012 [−.059, +.035]).
- On WebShop the gain comes from densifying the reward, not from W3's state content [single seed].

Stage 2 placeholder: H1a (E3·C1 − C0) and H1b (E3·C1 − E3~shuffle) on sealed valid_unseen, 3 seeds, Holm. Unsealed valid_seen at step 50, matched seeds 1 and 3 (game-paired 95% CI):

| comparison | Δ success [95% CI] |
|---|---|
| E3·C1 − C0 | +.059 [+.028, +.089] |
| E3·C1 − E3~shuffle·C1 | +.091 [+.060, +.123] |
| E3·C1 − E3·C6(.25) | −.002 [−.029, +.026] |

See [Stage 2 tables](STAGE2_TABLES.md) for the unsealed comparisons and per-arm coverage. The late-training columns use the archived dynamics summaries.

## Q2. Which coupling is most robust to estimator error?

**Answer (provisional): C1 (potential-difference shaping with the outcome-order guard) is the only coupling whose credit stays sign-correct. It is robust to estimator noise *that does not pay inert steps*, but not to inert-pay errors.**

- **Offline (Stage 0 coupling audit, both model sizes):**
  - C1's mis-signed share is ≈ .007.
  - C2/C5/C6 put 30–50% of credit on the wrong sign for every planner-free estimator.
- **In vivo (Stage 1 per-trajectory dynamics, `STAGE1_REPORT.md` §3, replicated in Stage 2 late-phase metrics in `STAGE2_TABLES.md`):**
  - C2/C5/C6/C8 give negative advantage to 41–47% of truly progressing steps, vs ≈ .26–.30 for C0 and C1, and positive advantage to 20–35% of backward steps.
  - They also remove most zero-advantage groups (zero-adv rate .09–.24 vs C0 .67) and cut policy entropy by 30–50%.
- **Yet heavily mis-signed couplings do not train worse:**
  - E3·C5(.5) is +.040 [+.008, +.073] over C0 on unsealed valid_seen (matched seeds 1 and 3, unadjusted).
  - E3·C2 beat C0 on valid_seen in Stage 1 (+.048 [+.014, +.084]).
  - Working interpretation: **C2/C5/C6 act as a dense, low-variance regulariser that sharpens the policy, not as credit assignment.** Their benefit, if any, does not depend on the estimator being right.
  - This predicts that E3~shuffle·C5 would match E3·C5. That arm is not in the design; it is proposed as the decisive follow-up.
- **Robustness to error type, under C1 (Stage 3):**
  - Missed progress: harmless but useless.
  - Paid backward steps: tolerated at 30%.
  - Paid inert steps: hacked at 30%.

## Q3. Which β is beneficial, and where does hacking start?

**Answer (single seed, provisional): for E3·C1, β ∈ [.5, .75] is beneficial and not hacked at 30 steps; β ≤ .1 does nothing. The hacking threshold depends on the estimator × β, not on β alone.**

- E3·C1 β sweep (`STAGE3_REPORT.md` §3), valid_seen vs C0:

  | β | valid_seen − C0 [95% CI] |
  |---|---|
  | .1 | +.004 [−.027, +.034] |
  | .25 | +.023 [−.009, +.055] |
  | .5 | +.048 [+.011, +.089] |
  | .75 | +.027 [−.013, +.066]; train-probe +.086 [+.039, +.137] |

- Hacking signatures stay flat up to β = .75: proxy−true gap .045 → .077, and cycle mass becomes *more* negative, i.e. less looping.
- An estimator that pays inert steps is already hacked at β = .25: cycle mass 72 vs ≤ 1 for exact E1.
- WebShop: chrono/shuffle placebos at β = .25 accumulate loop credit (cycle mass 5–8 vs W3 .16) without yet losing performance at 40 steps.

## What works and what does not (agentic-RL dynamics, 1.5B)

| | finding | evidence |
|---|---|---|
| works | a real progress signal vs the same signal shuffled (+.055 to +.087 valid_seen) | Stage 1 §5 |
| works | native GiGPO(1): strongest single arm in Stage 1 (+.066 over C0 on valid_seen) | Stage 1 §5 |
| does not work | random / shuffled progress: worse than no progress (−.03 to −.04) | Stage 1 §5 |
| does not work | high-precision, low-recall detectors (E2): no gain | Stage 3 |
| does not work | learned value (E6) or a frozen LLM judge (E7) as progress: placebo-level offline, not trained | Stage 0 |
| hazard | estimators that pay for "nothing happened" steps: reward hacking within 30 steps | Stage 3 |
| hazard | graded WebShop outcome: +.24 score with no success gain | Stage 4 |
| null | what the train-time dynamics predict: early (steps 0–9) metrics barely predict final dev (best: response-length clip ratio, ρ = −.61, n = 14) | `results/babel/dynamics/summary_s1.json` |

GiGPO(1) was excluded from the primary Stage 2 family by the pre-registered invalid-action kill rule. It runs as a labelled secondary arm (D13; request `shared/requests/2026-11-21_stage1_kill_conflict.md`).

## Open items before freeze (11/29)

1. Stage 2 completion (2 primary runs left as of 11/26 ET), then `analysis.unseal manifest` → commit → `FLUXPO_UNSEAL=1 analysis.unseal unseal` → STAGE2_REPORT and the final Q1/Q2 answers.
2. Secondary Stage 2 arms, 3B confirmation and WebShop seed 1 will be reported as far as they get; GPU queue permitting (`RUN_HYGIENE.md`).
