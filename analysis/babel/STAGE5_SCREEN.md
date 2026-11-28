# Stage 5 wave 1 screen (auto-generated: `python -m analysis.stage5`)

0/12 new arms evaluated. Single seed (0), 30 steps, 1.5B, same settings as Stage 1; differences are vs Stage 1 seed-0 C0, game-paired bootstrap (valid_seen 140 games × 4 attempts; train-probe 128 × 2). Interval covers game sampling only, not seed variance. Data: `results/babel/stage5/screen_summary.json`.

| run | method | kind | dev@10 | dev@20 | dev@30 | valid_seen | vs C0 [95% CI] | train-probe | vs C0 | late invalid | late zero-adv | late neg-adv on progress | late cycle mass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `s1_01_C0` | C0 (GRPO) | reference (Stage 1) | 9.4 | 11.7 | 17.2 | 13.9 | — | 12.5 | — | 0.19 | 0.64 | 0.29 | 0.00 |
| `s1_04_E3C1` | E3·C1 (FluxPO) | reference (Stage 1) | 14.1 | 16.4 | 15.6 | 16.2 | +2.3 [-0.9, +5.5] | 11.7 | -0.8 | 0.22 | 0.65 | 0.25 | -0.56 |
| `s1_13_GiGPOw1` | GiGPO(1) | reference (Stage 1) | 13.3 | 21.1 | 22.7 | 20.5 | +6.6 [+2.7, +10.7] | 20.3 | +7.8 | 0.20 | 0.61 | 0.31 | — |
| `s1_09_E3C5c05` | E3·C5(.5) ProCredit-style | reference (Stage 1) | 16.4 | 14.1 | 16.4 | 16.2 | +2.3 [-1.2, +6.1] | 12.1 | -0.4 | 0.04 | 0.11 | — | -400.13 |
| `s1_11_E3C6l025` | E3·C6(.25) Tev-style | reference (Stage 1) | 10.2 | 18.8 | 22.7 | 15.5 | +1.6 [-2.3, +5.7] | 15.2 | +2.7 | 0.15 | 0.21 | 0.43 | -244.61 |
| `s5_B1_GRAFT_s0` | GRAFT | baseline | — | — | — | — | — | — | — | — | — | — | — |
| `s5_B2_GACA_s0` | GACA | baseline | — | — | — | — | — | — | — | — | — | — | — |
| `s5_B3_MVPO_s0` | MVPO-style | baseline | — | — | — | — | — | — | — | — | — | — | — |
| `s5_B4_TRCA_s0` | TRCA-style | baseline | — | — | — | — | — | — | — | — | — | — | — |
| `s5_B5_GiGPOTMN_s0` | GiGPO + TMN | baseline | — | — | — | — | — | — | — | — | — | — | — |
| `s5_B6_DAPO_s0` | DAPO-lite | baseline | — | — | — | — | — | — | — | — | — | — | — |
| `s5_N1_GRAFTE3_s0` | GRAFT-E3 | fusion | — | — | — | — | — | — | — | — | — | — | — |
| `s5_N2_C1g_s0` | C1g (gated FluxPO) | fusion | — | — | — | — | — | — | — | — | — | — | — |
| `s5_N3_GiGPOE3TMN_s0` | GiGPO + E3·C1 + TMN | fusion | — | — | — | — | — | — | — | — | — | — | — |
| `s5_N4_C1L_s0` | C1L (FluxPO + anti-loop) | fusion | — | — | — | — | — | — | — | — | — | — | — |
| `s5_N5_C6C1_s0` | C6 + C1 | fusion | — | — | — | — | — | — | — | — | — | — | — |
| `s5_N6_E3maxC1_s0` | E3-max · C1 | fusion | — | — | — | — | — | — | — | — | — | — | — |

Selection for wave 2 (plan §4: top 3 by valid_seen vs C0, plus fusions within 1 SE of the best): pending (screen incomplete), provisional []
