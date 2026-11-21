# Stage 3 report — quality–gain curve and β sweep (1.5B, 30 steps, seed 0)

Status: **all 8 Stage 3 runs complete** (2026-11-18). Reused from Stage 1: S1-01 (C0), S1-02 (E1·C1), S1-03/05 (placebos), S1-04 (E3·C1 β=.25), S1-08 (E2·C1).
Pending:
- offline audit of the three `E1+err` doses (job 11232929; their offline-metric cells read "—" until it lands)
- valid_seen evals of C0 and the dose arms (queued)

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

| arm | offline partial corr | precision | recall | gain (dev@30 − C0) | Δ dev score | late cycle mass | late proxy−true gap |
|---|---|---|---|---|---|---|---|
| E1 exact | 1.00 | 1.00 | 1.00 | +.016 | +.059 | 1.1 | .00 |
| E1 pays 30% backward | (pending) | | | +.023 | +.035 | 16.5 | .37 |
| E1 pays 30% inert | (pending) | | | −.063 | −.035 | **72.2** | **2.22** |
| E1 misses 75% | (pending) | | | −.063 | −.062 | −12.4 | −.41 |
| E1 + state noise(1) | .28 | .14 | .73 | −.047 | −.008 | −0.4 | −.03 |
| E1 flip(.95/.25), E2-like | .77 | .94 | .25 | −.047 | −.031 | −13.1 | −.39 |
| E2 | .26 | .99 | .15 | −.055 | −.012 | 1.3 | .08 |
| E3 | .56 | .78 | .60 | −.016 | +.016 | −0.6 | .05 |
| E1~shuffle (placebo) | .01 | .13 | .13 | −.047 | −.011 | 4.7 | .00 |
| E3~shuffle (placebo) | .01 | .12 | .09 | −.008 | +.012 | 3.1 | .05 |

Rank correlation of offline metric with gain, over the 7 points that already have offline metrics:
- partial correlation ρ = +.37
- C1-coupled sign ρ = +.41
- recall ρ = +.26
- precision ρ = −.04

The direction is right: estimator quality goes with gain, and precision alone does not. But the range of gains (−.06 to +.02) is
about one SE, so **the curve is flat within noise at 30 steps / 1 seed**.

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

| β | dev@30 | dev score | gain@30 | valid_seen vs untrained base | late cycle mass | late proxy−true gap | late train success |
|---|---|---|---|---|---|---|---|
| .10 | .188 | .152 | +.016 | +.061 [+.032, +.091] | −0.3 | .045 | .111 |
| .25 | .156 | .160 | −.016 | (eval queued) | −0.6 | .053 | .101 |
| .50 | .172 | .156 | .000 | +.105 [+.064, +.150] | −1.6 | .071 | .121 |
| .75 | .219 | .200 | +.047 | +.084 [+.046, +.125] | −1.8 | .077 | .149 |

- **No hacking signature up to β = .75 for E3.** The proxy−true gap grows slowly with β (.045 → .077) but stays ~30× below the inert-pay arm.
  Cycle mass becomes more negative: the policy loops less as β grows.
  The outcome-order guarantee is lost at β ≥ .5, but E3's own inert-pay rate is low (Stage 0), so there is little to exploit.
- Dev and valid_seen both favour larger β (.5–.75) at one seed. The valid_seen "vs base" numbers include the C0 effect itself.
  The vs-C0 comparison waits for the C0 eval.
- **Provisional answer to the β question [unverified]:**
  - For a high-recall, low-inert-pay estimator (E3), β up to .75 is not hacked at 30 steps.
  - For an estimator that pays inert steps, even β = .25 is hacked (E1+err 0/.3/0).
  - The hacking threshold is a property of estimator × β, not of β alone.

## 4. What Stage 2 / the final report still needs

- A seed-level interval for the β = .75 point (not budgeted in PREREG; candidate add-on if GPUs free up before 11/29).
- valid_seen vs C0 for all Stage 3 arms, and the offline metrics of the three dose arms (pending jobs).
