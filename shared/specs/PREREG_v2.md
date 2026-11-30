# PREREG_v2 — Stage 5: 2025–26 credit-assignment methods and our fusions

Status: **frozen on commit for everything except the arm list**, which is filled by the pre-specified selection rule in §3 once the wave-1 screen is complete. Changes after that need a new version (`PREREG_v3.md`).
Supersedes nothing: PREREG_v1 governs Stages 1–3 and is unchanged. This document governs Stage 5 only.

At the time of this commit, **no sealed `valid_unseen` number for any Stage 5 arm exists or has been read.** Wave-1 selection uses only `dev`, `valid_seen` and the train-probe.

Design rationale and the method descriptions are in `shared/specs/STAGE5_PLAN_v1.md`; implementations in `src/couplings/stage5.py`, `src/estimators/perturb.py` (`RunningMax`) and `src/fluxpo_verl/patches.py` (`_post_adjust`).

## 1. Question

Among 2025–26 credit-assignment methods for multi-turn agent RL, which train a 1.5B agent best on ALFWorld at an equal small budget, and do our fusions beat the published methods they are built on?

Unlike PREREG_v1, this is a **screen-then-confirm** design, not a single pre-specified contrast: the wave-1 ranking is exploratory, and only the confirmation in wave 2 is pre-registered.

## 2. Arms and budget

Model Qwen2.5-1.5B-Instruct; ALFWorld; verl-agent; 16 prompts × 8 rollouts per step; ≤ 50 turns; lr 1e-6; KL 0.01; 2 GPUs per run. Identical to Stage 1/2 so earlier runs are valid references.

**Wave 1 (screen, exploratory):** the 12 arms in `STAGE5_PLAN_v1.md` §3, seed 0, 30 steps, dev at steps 10/20/30, then valid_seen and train-probe at step 30. Stage 1's seed-0 runs (C0, E3·C1, GiGPO(1), E3·C5(.5), E3·C6(.25)) are the references and are **not** re-run.

**Wave 2 (confirmation, pre-registered):** the arms selected by §3, plus **C0** and **E3·C1** as references, at seeds 1, 2, 3 and 50 steps. Stage 2's existing seed-1–3 runs of C0, E3·C1, GiGPO(1), GiGPO(.5), E3·C5(.5) and E3·C6(.25) are reused rather than re-run.

## 3. Selection rule (fixed now; applied once, to wave-1 data)

Screen metric: **valid_seen success at step 30**, 140 games × 4 attempts, T = 0.4, merged step-30 actor; per-game success averaged over attempts; game-paired difference against the Stage 1 seed-0 C0 run.

Selected for wave 2:
1. the **top 3** arms by that difference; plus
2. any **fusion arm (N\*)** whose difference is within **one bootstrap SE** of the best arm's.

Computed by `python -m analysis.stage5`, which writes `results/babel/stage5/screen_summary.json` and `analysis/babel/STAGE5_SCREEN.md`. Arms that crashed or did not reach step 30 are reported as incomplete and are not selected.

## 4. Endpoints and analysis

**Primary endpoint:** sealed `valid_unseen` success after step 50, all 134 games in the manifest at run time, 4 sampled attempts per game at T = 0.4, merged step-50 actor (`stage0/collect_rollouts.py --split valid_unseen --all-games --group 4 --sealed`). Per-game success = mean of its 4 attempts.

**Primary comparisons** (each selected arm X, in this order):
- **P1:** X − C0 — does the method beat outcome-only GRPO?
- **P2:** X − E3·C1 — does it beat the arm PREREG_v1 confirmed?

**Statistic:** difference in mean per-game success; seeds pooled by averaging per-game success over seeds; 95% CI from a 10,000-replicate game-paired bootstrap; seed-level differences reported beside the pooled number; **Holm correction over the full set of P1 and P2 comparisons** (2 × number of selected arms).

**Decision rule:**
- "Beneficial over outcome-only": P1's Holm-adjusted 95% lower bound > 0.
- "Improves on the confirmed arm": P2's Holm-adjusted 95% lower bound > 0.
- Otherwise null, reported with its interval. Negative results get equal space.
- A pooled effect whose seeds disagree in sign is reported as **seed-dependent** and is not claimed as a method effect, whatever the pooled interval says.

The three evaluation sets overlap 97.9–99.1% in game templates and are **not** independent replications.

**Secondary (unsealed, no correction):** dev at steps 10/20/30/40/50; valid_seen and train-probe at step 50; per task type; retention/acquisition vs the untrained base; the behaviour-pattern families of `analysis/babel/PATTERNS_STAGE2.md` re-run on the winners.

**Dynamics and credit-fidelity (per step, every arm):** group composition, zero-advantage rate, in-vivo credit fidelity against the h\* instrument (share of true-progress steps given negative advantage, and of backward steps given positive advantage), cycle mass, proxy-vs-true progress gap, invalid-action rate, entropy, response length, KL, grad norm; plus each coupling's internal quantities (graph value coverage, GACA gate, MVPO routing shares, TMN weight spread, DAPO rescale factor). All of it goes to WandB project `fluxpo-babel` and to `results/babel/dynamics/`.

## 5. Sealing procedure

1. No Stage 5 `valid_unseen` evaluation runs before **every** wave-2 run of the selected arms has reached step 50 or been killed under §6.
2. Sealed eval jobs write jsonl plus a sha256 (`--sealed`: no success printed). Hashes are committed to `results/babel/stage5/sealed_manifest.json` **before any file is opened**.
3. All selected arms are unsealed together, by one script that computes the §4 statistics.
4. Sub-agents get this rule verbatim in their prompt.

Reused Stage 2 sealed files keep their original manifests (`sealed_manifest.json`, `sealed_manifest_v2.json`); they are not re-hashed or re-evaluated.

## 6. Kill and stopping rules

- **Invalid run:** the loss is NaN, the diversity assertion fails, or the job crashes 3 times at the same step. Rerun once with the same seed; if it fails again it is reported as failed.
- **No arm kill on invalid-action rate.** PREREG_v1's rule (>30% for 3 consecutive steps) is **not** applied in Stage 5: at 1.5B it fired on C0 itself and it excluded the strongest method from the primary family (DECISIONS D13, D23). The invalid-action rate is still reported for every arm.
- **Hacking flag (not a kill):** cycle mass or proxy-vs-true gap above 5× C0's at the same step for ≥ 5 steps. Reported with a casebook of ≥ 10 trajectories.
- **Stopping rule:** wave 2 ends at step 50; no extension.
- **Budget cut:** if the GPU queue makes the full wave 2 impossible, seeds are dropped from the lowest-ranked selected arm first, and the shortfall is reported per arm. The reference arms C0 and E3·C1 are never cut, since they come from Stage 2.

## 6a. Deadline cut (added 2026-11-30 04:18 ET, before any wave-2 run had produced a single step)

§6's budget cut says seeds are dropped from the lowest-ranked selected arm first. That rule was written for GPU
scarcity; it does not say what to do when the binding constraint is a **wall-clock deadline**, which it now is
(everything must be reported by 2026-12-02 noon ET). This clause makes the rule concrete **before any wave-2
number exists** — at the time of this commit all nine wave-2 runs are queued with zero step dumps on disk, which
is checkable from `runs/s5_*/fx/traj`.

1. **Cut time: 2026-12-02 00:00 ET.** A wave-2 run that has not reached step 50 by then cannot have its sealed
   eval finished in time and is **excluded from the primary comparisons**, whatever step it reached. Partial-step
   checkpoints are never evaluated as if they were step 50: the eval tag carries the real step count.
2. **The order of loss follows §6**: if some but not all seeds of an arm are excluded, the arm is reported with
   the seeds it has and the shortfall is stated per arm. If the lowest-ranked selected arm (N7_C0L, +28.6) is the
   one with spare capacity, its seeds are given up first.
3. **An arm that loses every seed is reported as not confirmed**, with its wave-1 number and the reason. It is
   **not** replaced by a different arm, and the wave-1 screen number is never promoted into the primary table.
4. **Holm scope is fixed by the arms that have at least one seed**, so dropping an arm entirely makes the
   correction less severe for the survivors. That is stated in the report whenever it happens, because it
   flatters the surviving arms relative to the pre-registered 2 × 3 scope.
5. **No extension and no step reduction.** §6's stopping rule stands: wave 2 ends at step 50. A run short of 50
   is excluded, not reported at a shorter horizon alongside runs that reached 50.

## 7. Known deviations from ideal practice (declared now)

1. **The screen is single-seed.** Wave-1 ranking carries seed noise; that is why wave 2 re-runs the winners with fresh seeds. A wave-1 ranking is never reported as a result on its own.
2. **Budget is 30/50 steps**, versus the 150–300 updates in the papers these baselines come from. Everything measured here is early-training efficiency, and the ranking may differ at convergence. Published numbers are quoted as context, never compared directly with ours.
3. **Baselines are our re-implementations** from the papers' equations, at this budget and on this stack. Constants the papers leave unspecified are kwargs recorded in `src/couplings/stage5.py`. Two deliberate simplifications: DAPO has no dynamic resampling (verl-agent's multi-turn trainer lacks it; we compensate the zero-variance-group dilution instead), and BATON contributes only its Trajectory Mass Normalization, not the counterfactual-sampling part.
4. **Wave 2 reuses Stage 2 runs** for the reference arms, so those seeds are not re-randomised.
