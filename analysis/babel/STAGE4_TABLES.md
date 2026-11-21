# Stage 4 tables — WebShop 1.5B, exploratory (auto-generated: `python -m analysis.stage4`)

Seeds per arm: {'C0': 1, 'C0graded': 1, 'W3C1': 1, 'W3chronoC1': 1, 'W3shufC1': 1, 'GiGPOw1': 1}. Dev = 128 goals (sessions 500–627), one attempt each; per goal the step-30 and step-40 evaluations are averaged, seeds averaged per goal. Game-paired bootstrap 10k. Interval covers goal sampling only when there is a single seed.

## Dev curves (success / score)

| run | step 10 | step 20 | step 30 | step 40 |
|---|---|---|---|---|
| s4_C0_s0 | 0.070 / 0.236 | 0.086 / 0.285 | 0.078 / 0.327 | 0.062 / 0.357 |
| s4_C0graded_s0 | 0.031 / 0.460 | 0.039 / 0.598 | 0.047 / 0.593 | 0.062 / 0.578 |
| s4_W3C1_s0 | 0.055 / 0.276 | 0.117 / 0.404 | 0.102 / 0.439 | 0.156 / 0.539 |
| s4_W3chronoC1_s0 | 0.031 / 0.222 | 0.070 / 0.379 | 0.141 / 0.479 | 0.141 / 0.550 |
| s4_W3shufC1_s0 | 0.047 / 0.179 | 0.062 / 0.307 | 0.102 / 0.409 | 0.141 / 0.457 |
| s4_GiGPOw1_s0 | 0.031 / 0.296 | 0.102 / 0.417 | 0.094 / 0.456 | 0.117 / 0.531 |

## Paired comparisons (steps 30+40 averaged)

| outcome | comparison | A | B | A − B | 95% CI |
|---|---|---|---|---|---|
| success | W3C1-C0 | 0.129 | 0.070 | +0.059 | [+0.016, +0.105] |
| success | W3C1-W3chronoC1 | 0.129 | 0.141 | -0.012 | [-0.059, +0.035] |
| success | W3C1-W3shufC1 | 0.129 | 0.121 | +0.008 | [-0.039, +0.059] |
| success | W3chronoC1-C0 | 0.141 | 0.070 | +0.070 | [+0.023, +0.121] |
| success | W3shufC1-C0 | 0.121 | 0.070 | +0.051 | [+0.008, +0.094] |
| success | GiGPOw1-C0 | 0.105 | 0.070 | +0.035 | [-0.008, +0.082] |
| success | W3C1-GiGPOw1 | 0.129 | 0.105 | +0.023 | [-0.023, +0.074] |
| success | C0graded-C0 | 0.055 | 0.070 | -0.016 | [-0.051, +0.020] |
| score | W3C1-C0 | 0.489 | 0.342 | +0.147 | [+0.091, +0.201] |
| score | W3C1-W3chronoC1 | 0.489 | 0.515 | -0.026 | [-0.082, +0.029] |
| score | W3C1-W3shufC1 | 0.489 | 0.433 | +0.056 | [+0.006, +0.104] |
| score | W3chronoC1-C0 | 0.515 | 0.342 | +0.173 | [+0.110, +0.237] |
| score | W3shufC1-C0 | 0.433 | 0.342 | +0.091 | [+0.029, +0.151] |
| score | GiGPOw1-C0 | 0.494 | 0.342 | +0.152 | [+0.096, +0.207] |
| score | W3C1-GiGPOw1 | 0.489 | 0.494 | -0.005 | [-0.059, +0.049] |
| score | C0graded-C0 | 0.585 | 0.342 | +0.244 | [+0.192, +0.296] |
