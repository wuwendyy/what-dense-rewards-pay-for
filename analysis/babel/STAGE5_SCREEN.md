# Stage 5 wave 1 screen (auto-generated: `python -m analysis.stage5`)

12/13 new arms evaluated. Single seed (0), 30 steps, 1.5B, same settings as Stage 1; differences are vs Stage 1 seed-0 C0, game-paired bootstrap (valid_seen 140 games × 4 attempts; train-probe 128 × 2). Interval covers game sampling only, not seed variance. Data: `results/babel/stage5/screen_summary.json`.

| run | method | kind | dev@10 | dev@20 | dev@30 | valid_seen | vs C0 [95% CI] | train-probe | vs C0 | late invalid | late zero-adv | late neg-adv on progress | late cycle mass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `s1_01_C0` | C0 (GRPO) | reference (Stage 1) | 9.4 | 11.7 | 17.2 | 13.9 | — | 12.5 | — | 0.19 | 0.64 | 0.29 | 0.00 |
| `s1_04_E3C1` | E3·C1 (FluxPO) | reference (Stage 1) | 14.1 | 16.4 | 15.6 | 16.2 | +2.3 [-0.9, +5.5] | 11.7 | -0.8 | 0.22 | 0.65 | 0.25 | -0.56 |
| `s1_13_GiGPOw1` | GiGPO(1) | reference (Stage 1) | 13.3 | 21.1 | 22.7 | 20.5 | +6.6 [+2.7, +10.7] | 20.3 | +7.8 | 0.20 | 0.61 | 0.31 | — |
| `s1_09_E3C5c05` | E3·C5(.5) ProCredit-style | reference (Stage 1) | 16.4 | 14.1 | 16.4 | 16.2 | +2.3 [-1.2, +6.1] | 12.1 | -0.4 | 0.04 | 0.11 | — | -400.13 |
| `s1_11_E3C6l025` | E3·C6(.25) Tev-style | reference (Stage 1) | 10.2 | 18.8 | 22.7 | 15.5 | +1.6 [-2.3, +5.7] | 15.2 | +2.7 | 0.15 | 0.21 | 0.43 | -244.61 |
| `s5_B1_GRAFT_s0` | GRAFT | baseline | 14.1 | 18.8 | 32.0 | 26.8 | +12.9 [+7.5, +18.4] | 29.3 | +16.8 | 0.14 | 0.65 | 0.09 | 1535.84 |
| `s5_B2_GACA_s0` | GACA | baseline | 10.9 | 16.4 | 23.4 | 17.5 | +3.6 [+0.2, +7.0] | 21.9 | +9.4 | 0.26 | 0.63 | 0.30 | 584.32 |
| `s5_B3_MVPO_s0` | MVPO-style | baseline | 30.5 | 37.5 | 53.1 | 45.2 | +31.2 [+25.5, +36.8] | 47.7 | +35.2 | 0.19 | 0.04 | 0.49 | -250.29 |
| `s5_B4_TRCA_s0` | TRCA-style | baseline | 16.4 | 23.4 | 24.2 | 19.1 | +5.2 [+0.9, +9.3] | 19.1 | +6.6 | 0.00 | 0.06 | 0.38 | -396.28 |
| `s5_B5_GiGPOTMN_s0` | GiGPO + TMN | baseline | 14.8 | 18.0 | 30.5 | 30.0 | +16.1 [+12.0, +20.4] | 28.9 | +16.4 | 0.08 | 0.51 | 0.39 | — |
| `s5_B6_DAPO_s0` | DAPO-lite | baseline | 12.5 | 15.6 | 30.5 | 25.9 | +12.0 [+8.0, +15.9] | 27.3 | +14.8 | 0.46 | 0.67 | 0.27 | 0.00 |
| `s5_N1_GRAFTE3_s0` | GRAFT-E3 | fusion | 17.2 | 20.3 | 20.3 | 15.7 | +1.8 [-1.8, +5.4] | 16.0 | +3.5 | 0.11 | 0.71 | 0.08 | 1431.67 |
| `s5_N2_C1g_s0` | C1g (gated FluxPO) | fusion | 18.0 | 14.8 | 18.8 | 15.2 | +1.2 [-2.3, +4.6] | 14.1 | +1.6 | 0.26 | 0.61 | 0.28 | 0.00 |
| `s5_N3_GiGPOE3TMN_s0` | GiGPO + E3·C1 + TMN | fusion | 14.8 | 18.8 | 25.8 | 24.5 | +10.5 [+6.6, +14.6] | 25.0 | +12.5 | 0.10 | 0.58 | 0.33 | — |
| `s5_N4_C1L_s0` | C1L (FluxPO + anti-loop) | fusion | 33.6 | 48.4 | 46.1 | 42.9 | +28.9 [+23.4, +34.6] | 41.8 | +29.3 | 0.25 | 0.00 | 0.48 | -193.43 |
| `s5_N5_C6C1_s0` | C6 + C1 | fusion | 14.1 | 19.5 | 17.2 | 17.1 | +3.2 [-0.4, +6.6] | 14.1 | +1.6 | 0.22 | 0.17 | 0.45 | -232.89 |
| `s5_N6_E3maxC1_s0` | E3-max · C1 | fusion | 14.8 | 16.4 | — | — | — | — | — | 0.24 | 0.70 | 0.24 | 4.13 |
| `s5_N7_C0L_s0` | C0 + anti-loop only (control for N4) | control | 28.1 | 45.3 | 45.3 | 42.5 | +28.6 [+23.2, +34.1] | 38.3 | +25.8 | 0.14 | 0.00 | 0.45 | -185.53 |

## valid_seen by task type (PREREG_v2 §4 secondary)

Per-game success averaged over its 4 attempts, then averaged inside each ALFWorld task type; the difference is game-paired against Stage 1 seed-0 C0 over the games of that type only. Single seed, step 30 — a type holds 17–31 games, so these intervals are wide and are read as direction, not size.

| task type | games | C0 | B3_MVPO_s0 | N4_C1L_s0 | N7_C0L_s0 | 04_E3C1 |
|---|---|---|---|---|---|---|
| `look_at_obj_in_light` | 13 | 23.1 | 48.1 (+25.0 [+13.5, +38.5]) | 55.8 (+32.7 [+17.3, +50.0]) | 51.9 (+28.8 [+15.4, +44.2]) | 30.8 (+7.7 [+0.0, +17.3]) |
| `pick_and_place_simple` | 35 | 25.7 | 70.0 (+44.3 [+32.1, +56.4]) | 75.7 (+50.0 [+37.1, +62.1]) | 70.7 (+45.0 [+32.9, +56.4]) | 27.9 (+2.1 [-7.9, +12.1]) |
| `pick_clean_then_place_in_recep` | 27 | 14.8 | 56.5 (+41.7 [+29.6, +54.6]) | 50.0 (+35.2 [+22.2, +49.1]) | 48.1 (+33.3 [+20.4, +46.3]) | 16.7 (+1.9 [-2.8, +6.5]) |
| `pick_cool_then_place_in_recep` | 25 | 5.0 | 26.0 (+21.0 [+12.0, +31.0]) | 17.0 (+12.0 [+5.0, +20.0]) | 27.0 (+22.0 [+11.0, +34.0]) | 9.0 (+4.0 [-3.0, +11.0]) |
| `pick_heat_then_place_in_recep` | 16 | 6.2 | 23.4 (+17.2 [+4.7, +32.8]) | 10.9 (+4.7 [-1.6, +12.5]) | 17.2 (+10.9 [+3.1, +20.3]) | 3.1 (-3.1 [-10.9, +3.1]) |
| `pick_two_obj_and_place` | 24 | 5.2 | 29.2 (+24.0 [+9.4, +39.6]) | 28.1 (+22.9 [+12.5, +34.4]) | 22.9 (+17.7 [+8.3, +29.2]) | 7.3 (+2.1 [-2.1, +7.3]) |

Each cell is the arm's success on that type, with its game-paired difference vs C0 in brackets.


## Each method's internal quantities

PREREG_v2 §4 requires every coupling's own internal quantities beside the shared dynamics. Mean over the last 10 logged steps. Keys come from `fx:coupling_diag/*` and, for the post-advantage add-ons, the flat `fx:*` keys written by `fluxpo_verl.patches._post_adjust`.

| run | quantity | value | what it is |
|---|---|---|---|
| `s5_B1_GRAFT_s0` | `graft_nodes` | 50.956 | distinct graph nodes per group |
| `s5_B1_GRAFT_s0` | `graft_value_coverage` | 0.364 | share of states the graph Bellman pass gives a value to |
| `s5_B2_GACA_s0` | `gaca_lambda_mean` | 0.744 | mean granularity gate λ (1 = all step credit) |
| `s5_B2_GACA_s0` | `gaca_lambda_at_cap` | 0.048 | share of steps with λ at its cap |
| `s5_B3_MVPO_s0` | `mvpo_route_anchor` | 0.500 | share of steps routed to the anchor (GiGPO) credit |
| `s5_B3_MVPO_s0` | `mvpo_route_potential` | 0.405 | share routed to the milestone potential (degenerate anchor group) |
| `s5_B3_MVPO_s0` | `mvpo_route_singleton` | 0.095 | share with a singleton anchor group, credited 0 by design |
| `s5_B3_MVPO_s0` | `mvpo_kappa` | 0.844 | potential attenuation, falls as success rises |
| `s5_B5_GiGPOTMN_s0` | `fx:tmn_weight_cv` | 1.008 | spread of the trajectory-mass weights (0 = token weighting unchanged) |
| `s5_B6_DAPO_s0` | `fx:dapo_factor` | 3.373 | advantage rescale factor compensating zero-variance groups |
| `s5_N1_GRAFTE3_s0` | `graft_nodes` | 34.069 | distinct graph nodes per group |
| `s5_N1_GRAFTE3_s0` | `graft_value_coverage` | 0.307 | share of states the graph Bellman pass gives a value to |
| `s5_N2_C1g_s0` | `gate_mean` | 0.972 | mean uncertainty gate on the progress term |
| `s5_N2_C1g_s0` | `gate_at_cap` | 0.051 | share of steps with the gate at its cap |
| `s5_N3_GiGPOE3TMN_s0` | `fx:tmn_weight_cv` | 1.121 | spread of the trajectory-mass weights (0 = token weighting unchanged) |
| `s5_N3_GiGPOE3TMN_s0` | `fx:native_plus_beta` | 0.250 | progress weight added on top of the native step advantage |
| `s5_N4_C1L_s0` | `loop_rate` | 0.216 | group mean revisit rate the anti-loop term is centred on |
| `s5_N7_C0L_s0` | `loop_rate` | 0.218 | group mean revisit rate the anti-loop term is centred on |


**Selection for wave 2** (PREREG_v2 §3: top 3 by valid_seen vs C0, plus any fusion within one bootstrap SE of the best): `['s5_B3_MVPO_s0', 's5_N4_C1L_s0', 's5_N7_C0L_s0']`.

Best arm's bootstrap SE is 2.9 points, so the one-SE window reaches down to +28.4; the best non-selected fusion is +10.5, far outside it, so no fusion is added by clause 2.

**Incomplete arms** (PREREG_v2 §3: reported, not selected):

- `s5_N6_E3maxC1_s0` reached step 25 of 30 — not selected. Its best dev was 16.4, against 37.5 for the weakest selected arm at dev@20, so completing it could not plausibly have entered it into the top 3; that is context, not proof, and the shortfall is reported as a deviation.
