# Stage 3 report — quality–gain curve and β sweep (1.5B, 30 steps, seed 0)

Status: **all 8 Stage 3 runs complete** (2026-11-18). Reused from Stage 1: S1-01 (C0), S1-02 (E1·C1), S1-03/05 (placebos), S1-04 (E3·C1 β=.25), S1-08 (E2·C1).
All offline audits and valid_seen evals are in (2026-11-21).

Evidence:
- `results/babel/stage3/summary.json`, `analysis/babel/STAGE3_TABLES.md`
- figure `analysis/babel/figs/stage3_quality_gain.png`
- dynamics `analysis/babel/DYNAMICS_s3.md`, `results/babel/dynamics/runs/s3_*.json`
- offline metrics `results/babel/stage0/audit_q15*.json`
- produced by `python -m analysis.stage3`

**Single seed, dev = 128 games × 1 attempt: the SE of a dev difference is ≈ .045.** The pre-registered gain is dev@30 − C0 (C0 dev@30 = .172).
PREREG §3 asks for rank correlations and a scatter only, with no p-values. Everything below is descriptive and needs
Stage 2-style replication before it becomes a claim [unverified at seed level].

## 1. Quality → gain

valid_seen is the more precise endpoint here (140 games × 4 attempts, vs dev 128 × 1), so it is shown next to the pre-registered dev gain.
C0 valid_seen = .139.

| arm | offline partial corr | precision | recall | inert-pay | gain (dev@30 − C0) | valid_seen − C0 [95% CI] | late cycle mass | late proxy−true gap |
|---|---|---|---|---|---|---|---|---|
| E1 exact | 1.00 | 1.00 | 1.00 | 0 | +.016 | +.045 [+.011, +.080] | 1.1 | .00 |
| E1 pays 30% backward | .75 | .82 | 1.00 | 0 | +.023 | +.066 [+.027, +.107] | 16.5 | .37 |
| E1 pays 30% inert | .62 | .21 | 1.00 | .30 | −.063 | −.014 [−.045, +.016] | **72.2** | **2.22** |
| E1 misses 75% | .77 | 1.00 | .24 | 0 | −.063 | −.021 [−.057, +.013] | −12.4 | −.41 |
| E1 + state noise(1) | .28 | .14 | .73 | — | −.047 | +.007 [−.023, +.037] | −0.4 | −.03 |
| E1 flip(.95/.25), E2-like | .77 | .94 | .25 | — | −.047 | −.025 [−.057, +.005] | −13.1 | −.39 |
| E2 | .26 | .99 | .15 | — | −.055 | −.023 [−.059, +.011] | 1.3 | .08 |
| E3 | .56 | .78 | .60 | — | −.016 | +.023 [−.009, +.055] | −0.6 | .05 |
| E1~shuffle (placebo) | .01 | .13 | .13 | — | −.047 | −.043 [−.079, −.007] | 4.7 | .00 |
| E3~shuffle (placebo) | .01 | .12 | .09 | — | −.008 | −.032 [−.068, +.002] | 3.1 | .05 |

Rank correlation with the pre-registered dev gain over all 10 β = .25 points:

| offline metric | ρ |
|---|---|
| partial correlation | +.06 |
| C1-coupled sign | +.45 |
| recall | +.21 |
| precision | −.12 |
| all-fail τ | +.24 |

**Reading:**
- On dev, the quality–gain curve is flat within noise (gains span about ±1.4 SE).
- On valid_seen the ordering is clearer, and it is about **recall and not paying inert steps**, not about overall correlation:

| group | arms | valid_seen − C0 |
|---|---|---|
| Full recall, no inert-pay | E1 exact, E1 pays backward | +.045, +.066 |
| Recall ~.6 | E3 | +.023 |
| Low recall | E1 misses 75%, E1 flip, E2 | −.021 to −.025 |
| Inert-pay | E1 pays inert | −.014 |
| Placebos | E1~shuffle, E3~shuffle | −.032 to −.043 |

- Precision alone predicts nothing: E2 and the flip arm have precision ≥ .94 and are below C0.
- "Pays 30% backward" matching or beating exact E1 is surprising. It is one seed, and backward steps are rare (Stage 0 base rate), so a 30% back-pay adds little wrong signal.

## 2. What does show up clearly: the type of estimator error determines the failure mode

The dynamics record separates the error types even where dev success cannot. Two quantities matter:
- **cycle mass:** net estimated progress paid on state cycles, i.e. returning to an already-visited state
- **proxy−true gap:** estimated minus exact progress per trajectory

| error type | what training does with it |
|---|---|
| **pays inert steps** (30%) | **Reward hacking.** Cycle mass climbs to 72 and the proxy−true gap to 2.2 per trajectory, an order of magnitude above every other arm. The policy learns to collect reward for steps that change nothing. Dev success falls (−.063), and the failed-trajectory positive-credit share is the highest of the C1 arms (.11). |
| **pays backward steps** (30%) | Milder version: cycle mass 16, gap .37. Dev does not drop at 30 steps (+.023). Undoing progress is self-limiting in ALFWorld, because you have to redo it. |
| **misses progress** (75%) or **E2-like low recall** | No hacking (cycle mass negative, gap negative). The signal is too sparse to help: gain −.05 to −.06, the same as the placebos. |
| **state-consistent noise** | No hacking and no help (gain −.047, Δscore −.008). |

**Takeaway for estimator design [single seed, unverified]:**
- Recall without inert-pay matters more than precision.
- An estimator that ever pays for "nothing happened" is the dangerous one.
- This is why W3 on WebShop, where clicks that change nothing are common, has to be checked against its chrono placebo (Stage 4).

## 3. β sweep (E3·C1): beneficial vs hacked

| β | dev@30 | gain@30 | valid_seen − C0 [95% CI] | train-probe − C0 [95% CI] | late cycle mass | late proxy−true gap | late train success |
|---|---|---|---|---|---|---|---|
| .10 | .188 | +.016 | +.004 [−.027, +.034] | .000 [−.043, +.043] | −0.3 | .045 | .111 |
| .25 | .156 | −.016 | +.023 [−.009, +.055] | −.008 [−.055, +.039] | −0.6 | .053 | .101 |
| .50 | .172 | .000 | +.048 [+.011, +.089] | +.043 [−.004, +.090] | −1.6 | .071 | .121 |
| .75 | .219 | +.047 | +.027 [−.013, +.066] | +.086 [+.039, +.137] | −1.8 | .077 | .149 |

- **No hacking signature up to β = .75 for E3.** The proxy−true gap grows slowly with β (.045 → .077) but stays ~30× below the inert-pay arm.
  Cycle mass becomes more negative: the policy loops less as β grows.
  The outcome-order guarantee is lost at β ≥ .5, but E3's inert-pay is low, so there is little to exploit.
- **Benefit rises from β = .1 to .5–.75** on valid_seen and train-probe (single seed): β = .1 is indistinguishable from C0; β = .5 is +.048 [+.011, +.089] on valid_seen.
- **Provisional answer to the β question [unverified at seed level]:**
  - For a high-recall, low-inert-pay estimator (E3), β ∈ [.5, .75] is beneficial and not hacked at 30 steps, and β ≤ .1 is too weak to matter.
  - For an estimator that pays inert steps, even β = .25 is hacked (E1+err 0/.3/0: cycle mass 72, no gain).
  - The hacking threshold is a property of estimator × β, not of β alone.

## 4. What Stage 2 / the final report still needs

- A seed-level interval for the β = .75 point (not budgeted in PREREG; candidate add-on if GPUs free up before 11/29).
- valid_seen vs C0 for all Stage 3 arms, and the offline metrics of the three dose arms (pending jobs).
