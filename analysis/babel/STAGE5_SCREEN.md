# Stage 5 wave 1 screen (auto-generated: `python -m analysis.stage5`)

1/13 new arms evaluated. Single seed (0), 30 steps, 1.5B, same settings as Stage 1; differences are vs Stage 1 seed-0 C0, game-paired bootstrap (valid_seen 140 games × 4 attempts; train-probe 128 × 2). Interval covers game sampling only, not seed variance. Data: `results/babel/stage5/screen_summary.json`.

| run | method | kind | dev@10 | dev@20 | dev@30 | valid_seen | vs C0 [95% CI] | train-probe | vs C0 | late invalid | late zero-adv | late neg-adv on progress | late cycle mass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `s1_01_C0` | C0 (GRPO) | reference (Stage 1) | 9.4 | 11.7 | 17.2 | 13.9 | — | 12.5 | — | 0.19 | 0.64 | 0.29 | 0.00 |
| `s1_04_E3C1` | E3·C1 (FluxPO) | reference (Stage 1) | 14.1 | 16.4 | 15.6 | 16.2 | +2.3 [-0.9, +5.5] | 11.7 | -0.8 | 0.22 | 0.65 | 0.25 | -0.56 |
| `s1_13_GiGPOw1` | GiGPO(1) | reference (Stage 1) | 13.3 | 21.1 | 22.7 | 20.5 | +6.6 [+2.7, +10.7] | 20.3 | +7.8 | 0.20 | 0.61 | 0.31 | — |
| `s1_09_E3C5c05` | E3·C5(.5) ProCredit-style | reference (Stage 1) | 16.4 | 14.1 | 16.4 | 16.2 | +2.3 [-1.2, +6.1] | 12.1 | -0.4 | 0.04 | 0.11 | — | -400.13 |
| `s1_11_E3C6l025` | E3·C6(.25) Tev-style | reference (Stage 1) | 10.2 | 18.8 | 22.7 | 15.5 | +1.6 [-2.3, +5.7] | 15.2 | +2.7 | 0.15 | 0.21 | 0.43 | -244.61 |
| `s5_B1_GRAFT_s0` | GRAFT | baseline | 14.1 | 18.8 | — | — | — | — | — | 0.17 | 0.75 | 0.09 | 1142.17 |
| `s5_B2_GACA_s0` | GACA | baseline | 10.9 | 16.4 | — | — | — | — | — | 0.27 | 0.63 | 0.31 | 594.37 |
| `s5_B3_MVPO_s0` | MVPO-style | baseline | 30.5 | — | — | — | — | — | — | 0.30 | 0.04 | 0.42 | -310.18 |
| `s5_B4_TRCA_s0` | TRCA-style | baseline | 16.4 | 23.4 | 24.2 | 19.1 | +5.2 [+0.9, +9.3] | 19.1 | +6.6 | 0.00 | 0.06 | 0.38 | -396.28 |
| `s5_B5_GiGPOTMN_s0` | GiGPO + TMN | baseline | 14.8 | 18.0 | — | — | — | — | — | 0.08 | 0.50 | 0.39 | — |
| `s5_B6_DAPO_s0` | DAPO-lite | baseline | 12.5 | — | — | — | — | — | — | 0.14 | 0.70 | 0.23 | 0.00 |
| `s5_N1_GRAFTE3_s0` | GRAFT-E3 | fusion | 17.2 | 20.3 | — | — | — | — | — | 0.10 | 0.70 | 0.09 | 1457.99 |
| `s5_N2_C1g_s0` | C1g (gated FluxPO) | fusion | 18.0 | 14.8 | 18.8 | — | — | — | — | 0.26 | 0.61 | 0.28 | 0.00 |
| `s5_N3_GiGPOE3TMN_s0` | GiGPO + E3·C1 + TMN | fusion | 14.8 | 18.8 | — | — | — | — | — | 0.10 | 0.55 | 0.37 | — |
| `s5_N4_C1L_s0` | C1L (FluxPO + anti-loop) | fusion | 33.6 | 48.4 | — | — | — | — | — | 0.24 | 0.00 | 0.49 | -197.39 |
| `s5_N5_C6C1_s0` | C6 + C1 | fusion | 14.1 | — | — | — | — | — | — | 0.19 | 0.23 | 0.44 | -87.32 |
| `s5_N6_E3maxC1_s0` | E3-max · C1 | fusion | 14.8 | 16.4 | — | — | — | — | — | 0.25 | 0.71 | 0.22 | 3.93 |
| `s5_N7_C0L_s0` | C0 + anti-loop only (control for N4) | control | — | — | — | — | — | — | — | — | — | — | — |

Selection for wave 2 (plan §4: top 3 by valid_seen vs C0, plus fusions within 1 SE of the best): pending (screen incomplete), provisional ['s5_B4_TRCA_s0']
