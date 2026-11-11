# Natural-rollout success/failure trajectory-pattern audit

This report tests whether successful and failed natural LLM trajectories differ in action frequency or order. Every contrast is success minus failure inside the same update × prompt group; it is an association diagnostic, not a learned reward or a causal claim.

Early features use exactly the first 5 actions and exclude shorter trajectories. Exact-regret features use only whole-trajectory oracle-complete cases. Intervals are the conservative envelope of update-clustered and task-instruction-clustered bootstraps; they do not include training-seed or model-family variance.

## Coverage

| arm | updates | trajectories | success | mixed prompt groups | early-prefix eligible | exact complete success/failure |
|---|---:|---:|---:|---:|---:|---:|
| seed1_candidate | 27 | 3456 | 0.2847 | 216 | 0.9899 | 0.9441/0.6594 |

## Cross-arm stable full-trajectory associations

These may be consequences of succeeding (especially episode length), so they must not be promoted directly to reward.

| feature | seed1_candidate Δ [envelope] |
|---|---:|
| episode_length | -22.6039 [-23.9431,-21.2811] |
| exact_mean_regret | -0.2683 [-0.2883,-0.2473] |
| exact_optimal_action_rate | 0.2338 [0.2148,0.2527] |
| repeated_action_rate | -0.1994 [-0.2173,-0.1811] |
| unique_action_rate | 0.1994 [0.1816,0.2172] |
| core_state_revisit_rate | -0.1976 [-0.2185,-0.1779] |
| state_revisit_rate | -0.1873 [-0.2069,-0.1687] |
| state_self_loop_rate | -0.1204 [-0.1390,-0.1033] |
| transformation_action_rate | 0.0947 [0.0817,0.1080] |
| observation_action_rate | -0.0755 [-0.0891,-0.0629] |
| admissible_action_rate | 0.0461 [0.0338,0.0588] |
| verb_rate:inventory | -0.0385 [-0.0476,-0.0295] |
| verb_rate:move | 0.0364 [0.0282,0.0447] |
| exact_regret_ge2_rate | -0.0343 [-0.0411,-0.0272] |
| verb_rate:take | 0.0274 [0.0220,0.0328] |
| go_action_rate | -0.0228 [-0.0387,-0.0068] |

## Cross-arm stable early-prefix associations

These use a fixed observation window and are less mechanically confounded by the 50-turn failure horizon, but remain correlational.

| feature | seed1_candidate Δ [envelope] |
|---|---:|
| early_transformation_action_rate | 0.0380 [0.0209,0.0553] |
| early_observation_action_rate | -0.0305 [-0.0516,-0.0092] |
| early_verb_rate:take | 0.0237 [0.0128,0.0350] |
| early_unique_action_rate | 0.0221 [0.0078,0.0370] |
| early_state_revisit_rate | -0.0213 [-0.0399,-0.0031] |
| early_state_self_loop_rate | -0.0191 [-0.0371,-0.0008] |
| early_admissible_action_rate | 0.0185 [0.0019,0.0359] |
| early_verb_rate:look | -0.0169 [-0.0268,-0.0076] |
| early_verb_rate:move | 0.0112 [0.0020,0.0206] |
| early_verb_rate:clean | 0.0028 [0.0009,0.0050] |

## Stable early action-order motifs

A motif is binary presence in the fixed early prefix. Only verb bigrams with global support above the predeclared floor enter the screen.

| motif | support | seed1_candidate Δ [envelope] |
|---|---:|---:|
| take>go | 616 | 0.1122 [0.0666,0.1585] |
| go>take | 926 | 0.1012 [0.0480,0.1545] |
| go>examine | 625 | -0.0500 [-0.0925,-0.0058] |
| go>look | 317 | -0.0406 [-0.0659,-0.0181] |
| open>take | 154 | 0.0325 [0.0035,0.0664] |
| examine>look | 50 | -0.0151 [-0.0284,-0.0042] |
| look>open | 50 | -0.0107 [-0.0191,-0.0030] |

## Exact-regret check of stable motifs

This checks the first motif occurrence in each eligible trajectory. A verb sequence can correlate with success while still containing wrong-object or wrong-location actions; exact regret prevents that surface grammar from being mistaken for a reward target.

| motif / arm | success/failure trajectories | exact-pair coverage S/F | both transitions optimal S/F | second transition optimal S/F | both actions admissible S/F |
|---|---:|---:|---:|---:|---:|
| take>go / seed1_candidate | 256/360 | 0.9531/0.7528 | 0.6352/0.2435 | 0.6803/0.2731 | 0.8789/0.7472 |
| go>take / seed1_candidate | 382/544 | 0.9581/0.7739 | 0.8880/0.6556 | 0.9016/0.7102 | 0.9607/0.8805 |
| go>examine / seed1_candidate | 144/481 | 0.9653/0.7963 | 0.0000/0.0000 | 0.0000/0.0000 | 0.6528/0.6341 |
| go>look / seed1_candidate | 72/245 | 0.9861/0.8612 | 0.0000/0.0000 | 0.0000/0.0000 | 0.5972/0.5592 |
| open>take / seed1_candidate | 50/104 | 0.9200/0.5962 | 0.7391/0.3710 | 0.7391/0.3710 | 0.8400/0.8269 |
| examine>look / seed1_candidate | 10/40 | 1.0000/0.9250 | 0.0000/0.0000 | 0.0000/0.0000 | 0.3000/0.3500 |
| look>open / seed1_candidate | 8/42 | 0.8750/0.6429 | 0.0000/0.0000 | 0.4286/0.0741 | 0.7500/0.4524 |

## Interpretation gate

A surface pattern is not a new process reward merely because it predicts success. Full-trajectory differences can be post-outcome consequences; early differences can reflect task difficulty, policy phase, or pretrained behavior. A candidate must additionally survive goal-shuffle/semantic placebos, exact-regret alignment, outcome-regression tests, and matched online treatment-vs-placebo training.

The four arms share one training seed and one model family. Cross-arm stability is a robustness screen across objectives, not four independent replications.
