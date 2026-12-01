# Stage 2 report — pre-registered confirmation (1.5B, 50 steps, seeds 1–3)

Status: **primary endpoint unsealed (2026-11-27).**
- All 18 primary runs (6 arms × seeds 1–3) reached step 50.
- Sealing followed PREREG_v1 §5:
  - the sealed valid_unseen evals ran only after every primary run reached step 50 (autopilot, D15);
  - sha256 manifest committed in `2168c67`;
  - one-shot unsealing by `analysis.unseal` (hashes re-verified) committed in `f8fde10`.
- No valid_unseen number was read before that commit.
- Secondary arms (D13/D14) were unsealed on 2026-11-28 with a second manifest; see §4.

Evidence:

| what | where |
|---|---|
| primary endpoint | `results/babel/stage2/primary_endpoint.json` |
| manifest | `results/babel/stage2/sealed_manifest.json` |
| unsealed splits | `results/babel/stage2/unsealed_summary.json`, `STAGE2_TABLES.md` (`analysis.stage2`) |
| per task type, retention/acquisition | `results/babel/stage2/secondary.json`, `STAGE2_SECONDARY.md` (`analysis.stage2_secondary`) |
| dynamics | `DYNAMICS_s2.md`, `results/babel/dynamics/runs/s2_*.json` |

**Primary arms** (Stage 1 selection, PREREG §3 applied mechanically, D13):
- C0
- E3·C1(β = .25)
- E3~shuffle·C1(.25)
- E3·C2(η = .25)
- E3·C5(c = .5)
- E3·C6(λ = .25)

**Endpoint:** valid_unseen, all 134 games × 4 attempts, T = .4, merged step-50 actor. Per-game success is averaged over attempts, then over seeds.
Intervals are 95% game-paired bootstrap (10k). Holm correction is over H1a/H1b/H2.

## 1. Primary endpoint (sealed valid_unseen)

| arm | seed 1 | seed 2 | seed 3 | pooled |
|---|---|---|---|---|
| C0 | .119 | .146 | .168 | **.144** |
| E3·C1(.25) | .269 | .181 | .196 | **.215** |
| E3~shuffle·C1 | .099 | .125 | .140 | **.121** |
| E3·C2(.25) | .157 | .209 | .114 | .160 |
| E3·C5(.5) | .166 | .205 | .205 | .192 |
| E3·C6(.25) | .172 | .267 | .239 | .226 |

| hypothesis | diff (pooled) | 95% CI | Holm lower bound | seed-level diffs [95% CI] | pre-registered verdict |
|---|---|---|---|---|---|
| **H1a** E3·C1 − C0 | **+.071** | [+.046, +.096] | **+.040** | +.149 [+.106, +.196]; +.035 [−.007, +.082]; +.028 [−.011, +.069] | **beneficial** |
| **H1b** E3·C1 − E3~shuffle·C1 | **+.094** | [+.067, +.121] | **+.063** | +.170 [+.121, +.222]; +.056 [+.022, +.091]; +.056 [+.013, +.101] | **beneficial** |
| **H2** E3·C1 − best baseline (E3·C6(.25)) | −.011 | [−.034, +.013] | −.034 | +.097; −.086; −.043 | **null** |

Applying the PREREG §4 decision rules:
- **H1a: beneficial** (the Holm-adjusted lower bound is > 0).
  - All three seeds are positive, but only seed 1 is individually clear of zero (+.149). Seeds 2 and 3 are +.035 and +.028, with intervals touching zero.
  - The pooled effect is real at the game level, but much of its size comes from one seed. The honest summary: E3·C1 improves over C0 by +.03 to +.15 depending on the seed, with pooled +.07.
- **H1b: beneficial.** All three seeds are positive with intervals above zero. This is the most robust result of the study: the same estimator with its values shuffled within each trajectory is clearly worse, and in fact *below* C0 (−.023 [−.044, −.003]).
- **"Signal content effective"** (PREREG §4) needs H1b and also a lower bound > 0 against the E1~shuffle-matched placebo, at the level H1b received.
  - **Met** (2026-11-28, second manifest `45bebf5`): +.063 for H1b and +.040 against E1~shuffle at the same adjusted level. Numbers and the declared deviation are in §4 below — the E1~shuffle arm has seeds 1–2, not 1–3, because its third seed was cancelled under D20 when the study stopped running placebos.
  - H1b alone already shows that the gain depends on the content of the E3 signal, not on its density; the E1~shuffle half adds that this holds against a placebo matched on a different estimator.
- **H2: null.** E3·C1 is not distinguishable from the best baseline, which is the Tev-style C6 coupling on the *same* E3 estimator.
  - The best baseline was picked on the sealed data itself, as pre-registered ("best of {C5, C6, GiGPO}"). That favours the baseline, so the null is conservative for E3·C1.
  - GiGPO was not eligible: it was killed in Stage 1 by the invalid-action rule (D13).

## 2. Secondary endpoints (unsealed; same statistics)

| comparison | valid_seen (140 × 4) | train-probe (128 × 2) | valid_unseen (sealed, unadjusted) |
|---|---|---|---|
| E3·C1 − C0 | +.046 [+.025, +.067] | +.072 [+.042, +.102] | +.071 [+.046, +.096] |
| E3·C1 − E3~shuffle | +.089 [+.064, +.116] | +.079 [+.049, +.111] | +.094 [+.067, +.121] |
| E3·C6(.25) − C0 | +.074 [+.046, +.101] | +.102 [+.069, +.134] | +.081 [+.053, +.110] |
| E3·C5(.5) − C0 | +.051 [+.025, +.077] | +.066 [+.034, +.100] | +.048 [+.021, +.076] |
| E3·C2 − C0 | +.014 [−.006, +.033] | +.013 [−.012, +.036] | +.016 [−.007, +.039] |
| E3~shuffle − C0 | −.043 [−.064, −.023] | −.008 [−.035, +.018] | −.023 [−.044, −.003] |

- **The three splits agree in sign and ordering for every comparison.** As pre-registered, they are not treated as independent replications: the game templates overlap.
- **Dev curves** (mean over seeds, dev split, steps 10/20/30/40/50):

  | arm | step 10 | step 20 | step 30 | step 40 | step 50 |
  |---|---|---|---|---|---|
  | C0 | .136 | .128 | .149 | .161 | .200 |
  | E3·C1 | .151 | .185 | .175 | .250 | .234 |
  | E3~shuffle | .130 | .097 | .154 | .151 | .159 |
  | E3·C2 | .125 | .151 | .138 | .188 | .242 |
  | E3·C5(.5) | .117 | .164 | .213 | .219 | .294 |
  | E3·C6(.25) | .117 | .180 | .239 | .289 | .281 |

  E3·C1 separates from C0 by step 20. E3·C5/C6 start lower and overtake from step 30.
- **By task type** (sealed, `STAGE2_SECONDARY.md`): E3·C1's gain over C0 is largest on pick_and_place_simple (.438 vs .285) and pick_cool (.151 vs .056). It is smallest on pick_two (.054 vs .044), which is near the floor for every arm.
- **Q4, retention vs acquisition** (train-probe, vs the untrained base; base solved 18 of 128 games):
  - E3·C1 gains on **acquisition**, games the base could not solve: +.070 [+.027, +.115] vs C0.
  - Its retention difference is +.037 [−.093, +.167], uninformative with 18 games.
  - E3·C6(.25) acquisition is +.124 [+.076, +.176], and E3·C5 +.055 [+.009, +.100].
  - The shuffle placebo *loses* retention: −.093 [−.185, .000].
  - So at 1.5B on Babel, **the progress term helps by teaching new games, not (detectably) by protecting solved ones**. The "stabilisation, not credit" hypothesis (D6 N3) is not supported for E3·C1.

## 3. Training dynamics: what each coupling does (late = last 10 steps, mean over 3 seeds)

| arm | train succ | invalid | neg. adv. on true-progress steps | pos. adv. on backward steps | +credit share in failed traj | zero-adv. rate | cycle mass | proxy−true gap | entropy |
|---|---|---|---|---|---|---|---|---|---|
| C0 | .128 | .257 | .270 | .064 | 0 | .647 | 0 | 0 | 1510 |
| E3·C1 | .158 | .323 | .302 | .092 | .009 | .518 | −0.6 | .052 | 1550 |
| E3~shuffle·C1 | .102 | .264 | .271 | .099 | .017 | .628 | 3.7 | .040 | 1570 |
| E3·C2 | .146 | .215 | .431 | .284 | .199 | .200 | −18.6 | .052 | 1360 |
| E3·C5(.5) | .221 | .193 | .458 | .337 | .250 | .090 | −369 | .050 | 834 |
| E3·C6(.25) | .219 | .208 | .464 | .292 | .279 | .150 | −78 | .048 | 914 |

1. **C1 is a light touch, and it is the only coupling whose credit stays sign-faithful.**
   - It barely changes the share of mis-signed steps vs C0 (.302 vs .270). Its effect comes from giving signal to otherwise flat groups: zero-advantage rate .52 vs .65.
   - Its gain over the shuffle placebo, which has the same density and coupling, shows that *where* the signal points matters.
2. **C5/C6 mis-sign ~46% of true-progress steps in vivo, yet train best.** They:
   - nearly eliminate zero-advantage groups (.09–.15);
   - halve policy entropy (830–910 vs 1510);
   - cut invalid actions;
   - make cycle mass strongly negative, i.e. they punish loops.

   Their gain over C0 on valid_unseen (+.05 to +.08) is therefore **not credit assignment in the h* sense**. It is consistent with a dense, sharpening regulariser plus anti-looping pressure [hypothesis; the decisive E3~shuffle·C5/C6 control was not in the design].
3. **No hacking signature in any primary arm.**
   - The proxy−true gap is .04–.05 everywhere (vs 2.2 for the Stage 3 inert-pay arm).
   - Cycle mass is ≤ 0 for every real-signal arm, and only the shuffle placebo pays loops (3.7).
   - E3·C1 has the highest late invalid-action rate (.323, the mean over seeds of each seed's late-window mean). Applying the Stage 1 kill rule as written — three consecutive steps above .30 — it would have killed **two of its three seeds**: seed 1 ran 14 consecutive steps above .30 (late mean .443) and seed 2 ran 10 (.303), while seed 3 never had three in a row (.222, one step over in 50). So the rule that Stage 2 dropped would have removed the arm PREREG_v1 went on to confirm, on a majority of its seeds — and whether it fires is itself seed-dependent, which is the calibration problem in one sentence.
   - Its success rose anyway, so invalid actions here are not a sign of collapse.

## 4. Secondary arms, unsealed (second manifest `45bebf5`, `analysis.unseal secondary`)

All sealed secondary-arm files were hashed into `results/babel/stage2/sealed_manifest_v2.json` and committed before
any of them was opened. Results: `results/babel/stage2/secondary_endpoint.json`. These arms are outside the Holm
family: intervals are unadjusted and each comparison uses only the seeds both arms have.

| comparison | seeds | diff [95% CI] | seed-level |
|---|---|---|---|
| **GiGPO(ω=.5) − C0** | 1–3 | **+.109 [+.081, +.139]** | +.127, +.116, +.086 |
| **GiGPO(ω=1) − C0** | 1–3 | **+.098 [+.072, +.126]** | +.103, +.103, +.088 |
| E3·C1 − E1~shuffle·C1 | 1, 2 | **+.077 [+.045, +.110]** | +.119, +.035 |
| **E1·C1 (exact planner) − C0** | 1–3 | **+.052 [+.026, +.078]** | +.078, +.017, +.060 |
| E3·C5(.25) − C0 | 1, 3 | +.041 [+.007, +.075] | +.063, +.019 |
| GiGPO(.5) − E3·C1 | 1–3 | +.039 [+.012, +.066] | −.022, +.080, +.058 |
| E1·C1 − E1~shuffle·C1 | 1, 2 | +.033 [+.004, +.062] | +.049, +.017 |
| GiGPO(1) − E3·C1 | 1–3 | +.027 [+.001, +.054] | −.047, +.067, +.060 |
| E3·C1 − E1·C1 | 1–3 | +.019 [−.004, +.042] | +.071, +.019, −.032 |
| E1~shuffle·C1 − C0 | 1, 2 | +.015 [−.007, +.036] | +.030, .000 |
| E3·C8 − C0 | 3 | −.017 [−.052, +.019] | −.017 |

1. **Native GiGPO is the strongest arm in the study.** Both strengths beat C0 by about 10 points with every seed
   positive, and they beat the pre-registered primary arm E3·C1 (GiGPO(.5) +.039 [+.012, +.066]).
   - But both GiGPO-vs-E3·C1 comparisons flip sign on seed 1 (−.022 and −.047), so "GiGPO > E3·C1" rests on seeds 2–3.
   - **The Stage 1 kill rule removed the best method.** Both GiGPO strengths were excluded from the primary family by
     the invalid-action rule (D13), which also fired on C0 itself. Keeping them as secondary arms (D13) is what makes
     this measurable at all. The honest framing for the write-up: our pre-registered primary comparison does not
     include the strongest baseline, and the rule that removed it was mis-calibrated for 1.5B.
2. **The planner-free E3 is not below the exact planner.** E3·C1 − E1·C1 is +.019 [−.004, +.042], i.e. indistinguishable,
   and E1·C1 − C0 (+.052) is smaller than E3·C1 − C0 (+.071). Exact shortest-path distance is not the better training
   signal here, which is the central claim the planner-free line needed.
3. **The two placebos behave differently.** E3~shuffle is *below* C0 (−.023, primary table), but E1~shuffle is
   indistinguishable from C0 (+.015 [−.007, +.036]). So a content-free dense signal is not automatically harmful; it
   depends on where the shuffled increments land. Both real estimators still beat their own placebo.

### PREREG §4 "signal content effective"

The rule needs H1b's lower bound > 0 **and** a lower bound > 0 for E3·C1 against the E1~shuffle-matched placebo, at the
same adjusted level H1b received.

| quantity | value |
|---|---|
| H1b (vs E3~shuffle) Holm lower bound | **+.063** |
| vs E1~shuffle, unadjusted lower bound | +.045 |
| vs E1~shuffle, at H1b's adjusted level | **+.040** |
| **verdict** | **met** |

**Deviation (D20):** the E1~shuffle arm has seeds 1–2, not 1–3, because its third seed was cancelled when the study
stopped running placebos. The condition is therefore met on two seeds for that half of the rule. Both seeds are positive.

## 5. Deviations and caveats

- **Code version mix (D16).** The h* search cap landed while some runs were mid-training. h* enters training only through E1 (secondary arms); for E3 and C0 arms it is an instrument only. So the primary-arm training signal is unaffected; only some instrument rows may be missing.
- **Hardware.** Seeds ran on a mix of A100-80GB, L40, L40S, RTX 6000 Ada and RTX A6000 (`runs/*/launches.log`). Seed effects include hardware effects.
- **Requeues.**
  - Every run resumed from checkpoints after preemption (80 preemptions over all stages) or after resubmission (D17).
  - Checkpoint resume restores model and optimiser state, and the game schedule continues deterministically from the restored step (`fluxpo_verl/envs.py`).
  - Whether rollout sampling after a resume is bit-identical to an uninterrupted run was not tested [unverified]. Every arm was resumed many times.
- **Scale.** 1.5B only, 50 steps, 3 seeds. The 3B confirmation (PREREG §3, budget permitting) was cancelled (D20) to free GPUs for the Stage 5 method screen.
- **Selection.** E3·C1 was in Stage 2 by rule, not by winning Stage 1 (it ranked 2nd among planner-free arms on dev). The H2 baseline was chosen on the sealed data.
