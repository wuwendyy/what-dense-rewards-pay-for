# Held-out efficiency (POST HOC secondary analysis)

Not pre-registered and not an endpoint. Step-50 `valid_unseen` evaluations (134 tasks × 4 attempts per seed), the files already opened for the pre-registered endpoints, each sha256-checked against its manifest. Pooled over seeds by averaging per task. Source: `results/babel/stage5/heldout_efficiency.json` (`src/analysis/heldout_efficiency.py`).

| arm | seeds | success | T, all | T, solved | excess steps, solved | T / h*₀, solved | tokens / turn | tokens / solved episode |
|---|---|---|---|---|---|---|---|---|
| GRPO (C0) | 1,2,3 | 0.144 | 46.3 | 26.5 | 21.0 | 5.12 | 88 | 2281 |
| task-stage progress, our coupling (E3·C1) | 1,2,3 | 0.215 | 44.3 | 27.1 | 21.6 | 5.14 | 87 | 2227 |
| Tev-style (E3·C6 λ=.25) | 1,2,3 | 0.226 | 43.8 | 26.0 | 20.4 | 4.88 | 102 | 2521 |
| revisit penalty (N7) | 1,2,3 | 0.446 | 37.3 | 24.6 | 19.0 | 4.45 | 82 | 1979 |
| progress + revisit penalty (C1L) | 1,2,3 | 0.539 | 33.1 | 21.1 | 15.3 | 3.76 | 78 | 1632 |
| MVPO-style | 1,2,3 | 0.575 | 31.8 | 21.0 | 15.1 | 3.61 | 75 | 1603 |
| GiGPO ω=1 | 1,2,3 | 0.242 | 42.6 | 23.5 | 18.0 | 4.42 | 84 | 1975 |
| GiGPO ω=.5 | 1,2,3 | 0.254 | 42.8 | 25.5 | 20.0 | 4.80 | 88 | 2209 |

Paired difference in per-task mean excess steps over solved attempts, on tasks both arms solve at least once (10k bootstrap over tasks); negative = fewer wasted steps than the reference.

| arm | vs | shared tasks | difference [95% CI] | per seed |
|---|---|---|---|---|
| GRPO (C0) | s5_N7_C0L | 54 | +5.01 [+2.50, +7.59] | +6.2 (n=28) / +5.1 (n=38) / -0.1 (n=35) |
| task-stage progress, our coupling (E3·C1) | 01_C0 | 52 | -0.76 [-3.38, +1.93] | -4.7 (n=30) / -0.5 (n=29) / +0.1 (n=34) |
| task-stage progress, our coupling (E3·C1) | s5_N7_C0L | 68 | +4.31 [+2.40, +6.23] | +1.5 (n=45) / +8.1 (n=44) / +2.4 (n=38) |
| Tev-style (E3·C6 λ=.25) | 01_C0 | 53 | -3.53 [-6.32, -0.53] | +3.8 (n=25) / -5.9 (n=33) / -6.0 (n=33) |
| Tev-style (E3·C6 λ=.25) | s5_N7_C0L | 81 | +2.53 [-0.06, +5.01] | +6.6 (n=45) / +5.1 (n=50) / -2.4 (n=43) |
| revisit penalty (N7) | 01_C0 | 54 | -5.01 [-7.59, -2.50] | -6.2 (n=28) / -5.1 (n=38) / +0.1 (n=35) |
| progress + revisit penalty (C1L) | 01_C0 | 58 | -7.60 [-10.06, -5.02] | -8.0 (n=34) / -10.4 (n=38) / -7.2 (n=39) |
| progress + revisit penalty (C1L) | s5_N7_C0L | 109 | -3.95 [-5.47, -2.47] | -3.8 (n=81) / -2.0 (n=90) / -7.3 (n=68) |
| MVPO-style | 01_C0 | 58 | -10.38 [-13.07, -7.55] | -11.3 (n=33) / -12.1 (n=36) / -8.7 (n=40) |
| MVPO-style | s5_N7_C0L | 109 | -5.07 [-6.80, -3.38] | -5.3 (n=86) / -3.4 (n=87) / -5.6 (n=61) |
| GiGPO ω=1 | 01_C0 | 52 | -6.39 [-8.65, -3.98] | -6.6 (n=28) / -10.0 (n=31) / -4.4 (n=37) |
| GiGPO ω=1 | s5_N7_C0L | 80 | -0.25 [-2.42, +1.93] | -1.4 (n=48) / +2.0 (n=52) / -2.9 (n=45) |
| GiGPO ω=.5 | 01_C0 | 56 | -3.58 [-5.54, -1.58] | -5.0 (n=33) / -3.9 (n=35) / -2.8 (n=38) |
| GiGPO ω=.5 | s5_N7_C0L | 75 | +2.49 [+0.14, +4.91] | +0.2 (n=50) / +4.2 (n=58) / -0.3 (n=43) |

Solved episodes skipped for a missing h*₀: 0.
