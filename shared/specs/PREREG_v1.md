# PREREG v1 — progress estimators × advantage couplings, ALFWorld, ≤4B (Babel)

Frozen at commit time (2026-11-11). Any change → `PREREG_v2.md` with a diff and reason; v1 stays.
At the time of commit **no sealed `valid_unseen` success/reward/validation number from this study exists or has been read** (the only `valid_unseen` numbers anyone has seen are the old-cluster summer results in `reference_analysis/`, a different stack, used as motivation only).

Design basis: `docs/RESEARCH_DESIGN.md`; selection evidence: `analysis/babel/STAGE0_REPORT.md`; positioning: `analysis/babel/DECISIONS.md` D5–D8.

## 1. Questions and hypotheses

- **Q1 (estimator):** without a planner, which estimator gets closest to the exact potential, and does offline closeness predict training gain?
  - H1a: E3·C1 > C0.
  - H1b: E3·C1 > E3~shuffle·C1 (signal content, not magnitude or position).
- **Q2 (coupling):** which coupling is most robust to estimator error?
  - H2: with E3, local additive C1 ≥ tie-break C2 / hybrid C8 ≥ ProCredit-style C5 / Tev-style C6. This is predicted by the Stage 0 coupling fidelity: 0% vs 26–63% mis-signed progress steps.
- **Q3 (strength and hacking):** in what range is the progress term beneficial, and when does it get hacked? Test: a β sweep and error-type doses (Stage 3).
- **Q4 (mechanism, from Wendy's summer data):** is the gain *retention / stabilisation* rather than credit? Test: retention, acquisition and invalid-action/language drift of C0, E3·C1 and E3~shuffle·C1 on a fixed train-probe set.

## 2. Fixed setup (all arms)

| Item | Setting |
|---|---|
| Training stack | verl-agent @20bd331 + `src/fluxpo_verl` |
| Environment | ALFWorld TW, `rl_train` split (3346 games; manifest `src/envs/alfworld_env.py:game_manifest`) |
| Batch | 16 games × 8 rollouts per step, ≤50 turns, history 2, max response 512 |
| Optimiser | lr 1e-6, KL loss 0.01 (low_var_kl), no KL in reward, no invalid-action penalty |
| Loss | loss_agg `seq-mean-token-sum-norm`, dynamic batch size |
| Outcome | o = won; outcome advantage one vote per trajectory, mean-centred (`norm=mean`). Exception: C5/C6/native GiGPO use their published std normalisation |
| Sampling | temperature 1.0 for rollouts (no per-request seed), 0.4 for evaluation |
| Hardware | any ≥48 GB GPU, 2 GPUs per 1.5B run (type logged) |
| Diversity assertion | a run is invalid if more than half its groups are identical at step 1 |

Each arm's game sequence is deterministic in (seed, step), so arms with the same seed see the same games.

## 3. Arms

Notation: estimator·coupling(strength).

### Stage 1 — screening

1.5B (Qwen2.5-1.5B-Instruct), 30 steps, seed 0, 1 run per arm.

| ID | Arm | Role |
|---|---|---|
| S1-01 | C0 | floor |
| S1-02 | E1·C1(β=.25) | planner reference (summer FluxPO reproduction) |
| S1-03 | E1~shuffle·C1(.25) | placebo for E1 |
| S1-04 | **E3·C1(.25)** | main planner-free |
| S1-05 | E3~shuffle·C1(.25) | placebo for E3 |
| S1-06 | E3·C2(η=.25) | tie-break |
| S1-07 | E3·C8(η=.25, β_mixed=.1) | hybrid |
| S1-08 | E2·C1(.25) | high-precision, low-recall estimator |
| S1-09 / S1-10 | E3·C5(c=.5) / E3·C5(c=.25) | ProCredit-style, two strengths |
| S1-11 / S1-12 | E3·C6(λ=.25) / E3·C6(λ=.1) | Tev-style, two strengths |
| S1-13 / S1-14 | native GiGPO (ω=1) / (ω=.5) | GiGPO, two strengths |

**Stage 1 selection rule** (dev only: the `dev` split, 207 held-out train-task games, fixed first 128, 1 attempt each, temperature 0.4, evaluated at steps 10/20/30; score = mean of the step-20 and step-30 evaluations):
- **Baselines:** for each baseline family, the strength with the higher dev score goes to Stage 2.
- **Planner-free survivors:** the two non-placebo, non-E1 arms among S1-04/06/07/08 with the highest dev score.
- **Always in Stage 2:** S1-04 (E3·C1) and its placebo.
- **Tie rule:** if S1-04 is not in the top two, Stage 2 has three planner-free arms. Fallback: if budget forces a cut, use the top two.

### Stage 2 — confirmation

1.5B, 50 steps, seeds 1, 2, 3 (Stage 1's seed 0 is not reused).

Arms:
- C0
- E1·C1(.25) (reference)
- E3·C1(.25)
- E3~shuffle·C1(.25)
- the other planner-free survivor(s)
- best C5
- best C6
- best native GiGPO

That is 8–9 arms × 3 seeds.

**3B confirmation (secondary, budget permitting):** Qwen2.5-3B-Instruct, 50 steps, seeds 1–2, on 2 or 4 GPUs. Arms: C0, E3·C1, and the best baseline.

### Stage 3 — dose–response and guards

1.5B, 30 steps, seed 0. Stage 1 points S1-01/02/04 are reused.

Error-type doses on E1·C1(.25), which map offline quality to training gain:

| Arm | What it changes |
|---|---|
| E1+err(.75/0/0) | misses 75% of progress |
| E1+err(0/.3/0) | pays 30% of inert steps |
| E1+err(0/0/.3) | pays 30% of backward steps |
| E1+state(1) | state-consistent noise |
| E1+flip(.95/.25) | E2-like detector |

β sweep / guard removal on E3·C1: β ∈ {.1, .5, .75}. β ≥ .5 removes the outcome-order guarantee.

Stage 3 regression: training gain (dev success at step 30 minus C0) against the Stage 0 offline metrics (partial correlation, precision, recall, all-fail τ, coupled sign) across all E1-family and E3-family arms. Report rank correlation and a scatter plot; no p-value claims (n ≈ 10).

## 4. Endpoints and analysis

**Primary endpoint:** sealed `valid_unseen` success rate after step 50 of Stage 2.
- Protocol: all 134 games (in the manifest at run time), 4 sampled attempts per game at temperature 0.4, the merged step-50 actor, vLLM (`stage0/collect_rollouts.py --split valid_unseen --all-games --group 4 --sealed`).
- Per-game success = mean of its 4 attempts.

**Primary comparisons (pre-specified):**
- H1a: E3·C1 − C0
- H1b: E3·C1 − E3~shuffle·C1
- H2/H3: E3·C1 − best of {C5, C6, GiGPO}

**Statistic:** difference in mean per-game success.
- Seeds are pooled by averaging per-game success over seeds.
- 95% CI from a 10,000-replicate bootstrap that resamples games (paired: the same games for both arms).
- Seed-level differences are reported next to the pooled number.
- Holm correction over the three primary comparisons is reported alongside the unadjusted intervals.

**Decision rule:**
- "Beneficial": the Holm-adjusted 95% lower bound is > 0.
- "Signal content effective": H1b's lower bound > 0 **and** the lower bound vs E1~shuffle-matched placebo > 0, following RESEARCH_DESIGN §6.
- Otherwise the result is reported as null, with its interval. Negative results are given equal space.

The three evaluation sets overlap 97.9–99.1% in game templates (summer audit) and are **not** treated as independent replications.

**Secondary (unsealed):**
- dev and valid_seen success at steps 10/20/30/40/50
- per task type
- train-probe retention/acquisition (Q4): a fixed 128 `rl_train` games, 2 attempts at temperature 0.4, at step 0 and step 50
  - retention = solved at step 0 and still solved at step 50
  - acquisition = unsolved at step 0 and solved at step 50

**Dynamics (per step, logged in `fx_steps.jsonl`):**
- group composition (all-fail / mixed / all-success)
- zero-advantage rate
- progress-to-outcome magnitude ratio
- minimum success–failure margin
- entropy
- response length
- invalid-action rate
- KL
- grad norm

**Hacking metrics (per step and at endpoints):**
- repeated-state rate
- backtrack rate (Δh* < 0)
- cycle mass (progress credit over closed true-state cycles)
- length of successful episodes at equal success
- proxy-vs-true gap: estimator net progress minus h* net progress
- invalid-action / non-English action rate

## 5. Sealing procedure

1. No `valid_unseen` evaluation runs before **every** Stage 2 run of the primary arms has reached step 50 or been killed under §6.
2. Sealed eval jobs write jsonl plus a sha256 (`--sealed`: no success printed). Hashes are committed to `results/babel/stage2/sealed_manifest.json` before any file is opened.
3. All primary arms are unsealed together, by one script that computes the §4 statistics.
4. Sub-agents get this rule verbatim in their prompt.

## 6. Kill and stopping rules

- **Invalid run:** the diversity assertion fails, the loss is NaN, or the job crashes 3 times at the same step. It is rerun once with the same seed. If it fails again, it is reported as failed.
- **Arm kill (Stage 1):** invalid-action rate > 30% for 3 consecutive steps, or train success at step 20 below 50% of C0's at step 20. The arm is excluded from Stage 2 and reported.
- **Hacking flag (not a kill):** repeated-state rate or backtrack rate > 1.5× C0 at the same step for ≥ 5 steps. Reported, with a casebook of ≥ 10 trajectories.
- **Stopping rule:** Stage 2 ends at step 50; no extension. Results freeze 2026-11-29.
- **Budget cut order** if runs cannot finish:
  1. the 3B confirmation
  2. the third seed of the GiGPO, C6 and C5 arms
  3. the second planner-free survivor
  4. the E1 reference

  C0, E3·C1 and E3~shuffle·C1 keep 3 seeds as long as anything runs. Every cut is logged in DECISIONS.

## 7. Second environment (conditional, Stage 4)

WebShop (installed in `src/env/install_webshop.sh`). Plan: build Φ_env from the environment's reward function on the item currently on screen, as an instrument. Then audit E3-like stage rules and E2-like certificates against it, and run C0 vs E3-analogue·C1 vs placebo at 1.5B with 2 seeds.

This stage is **not preregistered for confirmatory claims**. Anything from it is labelled exploratory.
