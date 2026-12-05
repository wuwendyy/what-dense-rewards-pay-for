# Stage 3 tables (auto-generated: `python -m analysis.stage3`)

C0 dev@30 0.172, dev score 0.144 (seed 0). Gain = dev@30 − C0 (pre-registered); Δscore = dev-score difference (mean of steps 20/30). Single seed, dev = 128 games, 1 attempt: one game = .008, binomial SE of a difference ≈ .045. Data: `results/babel/stage3/summary.json`.

## Quality → gain (β = .25 points)

| run | arm | partial corr | precision | recall | all-fail τ | C1 sign | dev@30 | gain | Δscore | seen vs C0 [95% CI] | cycle mass (late) | proxy−true gap (late) | fail +credit share (late) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| s1_02_E1C1 | E1 (exact) | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.188 | +0.016 | +0.059 | +0.045 [+0.011, +0.080] | 1.075 | 0.000 | 0.034 |
| s3_E1err_fn75 | E1 misses 75% | 0.773 | 1.000 | 0.242 | 0.371 | 0.946 | 0.109 | -0.063 | -0.062 | -0.021 [-0.057, +0.013] | -12.429 | -0.407 | 0.011 |
| s3_E1err_fpi30 | E1 pays 30% inert | 0.616 | 0.214 | 1.000 | 0.200 | 0.737 | 0.172 | +0.000 | +0.012 | -0.014 [-0.045, +0.016] | 72.188 | 2.217 | 0.113 |
| s3_E1err_fpb30 | E1 pays 30% backward | 0.746 | 0.817 | 1.000 | 0.406 | 0.984 | 0.195 | +0.023 | +0.063 | +0.066 [+0.027, +0.107] | 16.472 | 0.374 | 0.045 |
| s3_E1state1 | E1 + state noise(1) | 0.275 | 0.139 | 0.730 | 0.603 | 0.358 | 0.125 | -0.047 | -0.008 | +0.007 [-0.023, +0.037] | -0.402 | -0.031 | — |
| s3_E1flip95_25 | E1 flip(.95/.25) | 0.769 | 0.939 | 0.254 | 0.314 | 0.945 | 0.125 | -0.047 | -0.031 | -0.025 [-0.057, +0.005] | -13.105 | -0.392 | 0.015 |
| s1_03_E1shufC1 | E1~shuffle (placebo) | 0.007 | 0.125 | 0.125 | 0.028 | 0.784 | 0.125 | -0.047 | -0.011 | -0.043 [-0.079, -0.007] | 4.719 | 0.000 | 0.036 |
| s1_04_E3C1 | E3 | 0.556 | 0.784 | 0.595 | 0.752 | 0.909 | 0.156 | -0.016 | +0.016 | +0.023 [-0.009, +0.055] | -0.557 | 0.053 | 0.010 |
| s1_05_E3shufC1 | E3~shuffle (placebo) | 0.008 | 0.117 | 0.089 | -0.041 | 0.809 | 0.164 | -0.008 | +0.012 | -0.032 [-0.068, +0.002] | 3.146 | 0.049 | — |
| s1_08_E2C1 | E2 | 0.264 | 0.987 | 0.146 | 0.682 | 0.884 | 0.117 | -0.055 | -0.012 | -0.023 [-0.059, +0.011] | 1.344 | 0.078 | — |

Spearman (offline metric vs gain, β = .25 points):

- partial_corr_given_outcome: ρ = +0.20 (dev-score version +0.12; n = 10)
- event_precision: ρ = -0.18 (dev-score version -0.15; n = 10)
- event_recall: ρ = +0.61 (dev-score version +0.63; n = 10)
- allfail_rank_tau: ρ = +0.07 (dev-score version +0.32; n = 10)
- coupled_sign_C1: ρ = +0.24 (dev-score version +0.21; n = 10)
- sign_agreement: ρ = +0.24 (dev-score version +0.21; n = 10)
- event_backpay: ρ = +0.22 (dev-score version +0.25; n = 10)
- event_inertpay: ρ = -0.09 (dev-score version -0.09; n = 10)

## β sweep (E3·C1)

| β | run | dev@10 | dev@20 | dev@30 | dev score | gain@30 | seen vs C0 [95% CI] | cycle mass (late) | proxy−true gap (late) | train success (late) |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.1 | s3_E3C1b010 | 0.109 | 0.117 | 0.188 | 0.152 | +0.016 | +0.004 [-0.027, +0.034] | -0.293 | 0.045 | 0.111 |
| 0.25 | s1_04_E3C1 | 0.141 | 0.164 | 0.156 | 0.160 | -0.016 | +0.023 [-0.009, +0.055] | -0.557 | 0.053 | 0.101 |
| 0.5 | s3_E3C1b050 | 0.125 | 0.141 | 0.172 | 0.156 | +0.000 | +0.048 [+0.011, +0.089] | -1.594 | 0.071 | 0.121 |
| 0.75 | s3_E3C1b075 | 0.117 | 0.180 | 0.219 | 0.200 | +0.047 | +0.027 [-0.013, +0.066] | -1.760 | 0.077 | 0.149 |
