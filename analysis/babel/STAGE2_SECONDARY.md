# Stage 2 secondary analyses (auto-generated: `python -m analysis.stage2_secondary`)

Seeds 1–3 pooled per game. Run after the primary endpoint was unsealed (commit f8fde10). Data: `results/babel/stage2/secondary.json`.

## valid_unseen (sealed) by task type

| task (n games) | C0 | E3·C1 | E3~shuffle·C1 | E3·C2 | E3·C5(.5) | E3·C6(.25) |
|---|---|---|---|---|---|---|
| look_at_obj_in_light (18) | 0.148 | 0.218 | 0.102 | 0.176 | 0.194 | 0.245 |
| pick_and_place_simple (24) | 0.285 | 0.438 | 0.229 | 0.337 | 0.427 | 0.465 |
| pick_clean_then_place_in_recep (31) | 0.132 | 0.169 | 0.145 | 0.161 | 0.177 | 0.140 |
| pick_cool_then_place_in_recep (21) | 0.056 | 0.151 | 0.056 | 0.087 | 0.071 | 0.167 |
| pick_heat_then_place_in_recep (23) | 0.167 | 0.221 | 0.127 | 0.123 | 0.145 | 0.232 |
| pick_two_obj_and_place (17) | 0.044 | 0.054 | 0.020 | 0.029 | 0.098 | 0.088 |

## valid_seen by task type

| task (n games) | C0 | E3·C1 | E3~shuffle·C1 | E3·C2 | E3·C5(.5) | E3·C6(.25) |
|---|---|---|---|---|---|---|
| look_at_obj_in_light (13) | 0.231 | 0.301 | 0.160 | 0.237 | 0.282 | 0.301 |
| pick_and_place_simple (35) | 0.355 | 0.479 | 0.271 | 0.371 | 0.440 | 0.505 |
| pick_clean_then_place_in_recep (27) | 0.228 | 0.231 | 0.198 | 0.244 | 0.278 | 0.198 |
| pick_cool_then_place_in_recep (25) | 0.120 | 0.140 | 0.083 | 0.140 | 0.147 | 0.227 |
| pick_heat_then_place_in_recep (16) | 0.073 | 0.104 | 0.068 | 0.073 | 0.062 | 0.125 |
| pick_two_obj_and_place (24) | 0.076 | 0.083 | 0.062 | 0.090 | 0.142 | 0.139 |

## Train-probe retention / acquisition vs the untrained base (Q4)

Base solved 18 of 128 probe games (any of 2 attempts). Solved at step 50 = any of 2 attempts; averaged over 3 seeds. This split carries regression to the mean (2 attempts per game), equally for every arm, so compare arms against C0, not against 1.0.

| arm | retention | Δ vs C0 [95% CI] | acquisition | Δ vs C0 [95% CI] |
|---|---|---|---|---|
| C0 | 0.722 | — | 0.191 | — |
| E3·C1 | 0.759 | +0.037 [-0.093, +0.167] | 0.261 | +0.070 [+0.027, +0.115] |
| E3~shuffle·C1 | 0.630 | -0.093 [-0.185, +0.000] | 0.167 | -0.024 [-0.070, +0.018] |
| E3·C2 | 0.648 | -0.074 [-0.167, +0.019] | 0.221 | +0.030 [-0.009, +0.070] |
| E3·C5(.5) | 0.722 | +0.000 [-0.093, +0.093] | 0.245 | +0.055 [+0.009, +0.100] |
| E3·C6(.25) | 0.741 | +0.019 [-0.093, +0.148] | 0.315 | +0.124 [+0.076, +0.176] |
