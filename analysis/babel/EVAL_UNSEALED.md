# Unsealed end-of-run evaluation vs untrained 1.5B (auto-generated: `python -m analysis.eval_unsealed`)

One training seed per arm, so the interval covers game sampling only and **not** seed variance. Game-paired bootstrap, 10k. T=0.4. valid_seen: 4 attempts per game; train-probe: 128 fixed train games, 2 attempts. Retention/acquisition: share of games the base did / did not solve that the trained model solves at least once (noisy split, descriptive). Data: `results/babel/eval/unsealed_summary.json`.

## valid_seen

| run | games | base | trained | diff | 95% CI | retention | acquisition |
|---|---|---|---|---|---|---|---|
| s3_E3C1b050 | 140 | 0.082 | 0.188 | +0.105 | [+0.064, +0.150] | 0.96 | 0.20 |
| s3_E3C1b075 | 140 | 0.082 | 0.166 | +0.084 | [+0.046, +0.125] | 0.88 | 0.17 |
| s1_09_E3C5c05 | 140 | 0.082 | 0.163 | +0.080 | [+0.039, +0.123] | 0.85 | 0.20 |
| s3_E1state1 | 140 | 0.082 | 0.146 | +0.064 | [+0.030, +0.098] | 0.73 | 0.18 |
| s3_E3C1b010 | 140 | 0.082 | 0.143 | +0.061 | [+0.032, +0.091] | 0.92 | 0.16 |
| s1_08_E2C1 | 140 | 0.082 | 0.116 | +0.034 | [+0.007, +0.061] | 0.85 | 0.16 |
| s1_05_E3shufC1 | 140 | 0.082 | 0.107 | +0.025 | [+0.000, +0.052] | 0.77 | 0.13 |

## train-probe

| run | games | base | trained | diff | 95% CI | retention | acquisition |
|---|---|---|---|---|---|---|---|
| s3_E3C1b075 | 128 | 0.082 | 0.211 | +0.129 | [+0.078, +0.184] | 0.83 | 0.22 |
| s3_E3C1b050 | 128 | 0.082 | 0.168 | +0.086 | [+0.035, +0.141] | 0.61 | 0.19 |
| s3_E1state1 | 128 | 0.082 | 0.152 | +0.070 | [+0.020, +0.121] | 0.67 | 0.13 |
| s3_E3C1b010 | 128 | 0.082 | 0.125 | +0.043 | [+0.000, +0.086] | 0.61 | 0.13 |
| s1_08_E2C1 | 128 | 0.082 | 0.121 | +0.039 | [-0.004, +0.082] | 0.61 | 0.10 |
| s1_09_E3C5c05 | 128 | 0.082 | 0.121 | +0.039 | [-0.012, +0.094] | 0.39 | 0.16 |
| s1_05_E3shufC1 | 128 | 0.082 | 0.094 | +0.012 | [-0.027, +0.051] | 0.56 | 0.11 |
