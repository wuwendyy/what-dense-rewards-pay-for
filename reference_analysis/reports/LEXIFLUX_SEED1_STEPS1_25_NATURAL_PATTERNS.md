# Natural-rollout success/failure trajectory-pattern audit

This report tests whether successful and failed natural LLM trajectories differ in action frequency or order. Every contrast is success minus failure inside the same update × prompt group; it is an association diagnostic, not a learned reward or a causal claim.

Early features use exactly the first 5 actions and exclude shorter trajectories. Exact-regret features use only whole-trajectory oracle-complete cases. Intervals are the conservative envelope of update-clustered and task-instruction-clustered bootstraps; they do not include training-seed or model-family variance.

## Coverage

| arm | updates | trajectories | success | mixed prompt groups | early-prefix eligible | exact complete success/failure |
|---|---:|---:|---:|---:|---:|---:|
| seed1_candidate | 25 | 3200 | 0.2831 | 201 | 0.9906 | 0.9437/0.6757 |

## Cross-arm stable full-trajectory associations

These may be consequences of succeeding (especially episode length), so they must not be promoted directly to reward.

| feature | seed1_candidate Δ [envelope] |
|---|---:|
| episode_length | -22.2359 [-23.6300,-20.8167] |
| exact_mean_regret | -0.2634 [-0.2840,-0.2430] |
| exact_optimal_action_rate | 0.2287 [0.2097,0.2478] |
| repeated_action_rate | -0.1949 [-0.2134,-0.1768] |
| unique_action_rate | 0.1949 [0.1769,0.2134] |
| core_state_revisit_rate | -0.1926 [-0.2137,-0.1725] |
| state_revisit_rate | -0.1832 [-0.2034,-0.1642] |
| state_self_loop_rate | -0.1153 [-0.1341,-0.0979] |
| transformation_action_rate | 0.0934 [0.0797,0.1076] |
| observation_action_rate | -0.0726 [-0.0864,-0.0600] |
| admissible_action_rate | 0.0435 [0.0306,0.0570] |
| verb_rate:inventory | -0.0380 [-0.0479,-0.0284] |
| verb_rate:move | 0.0357 [0.0272,0.0444] |
| exact_regret_ge2_rate | -0.0345 [-0.0417,-0.0272] |
| verb_rate:take | 0.0265 [0.0210,0.0320] |
| go_action_rate | -0.0238 [-0.0400,-0.0065] |

## Cross-arm stable early-prefix associations

These use a fixed observation window and are less mechanically confounded by the 50-turn failure horizon, but remain correlational.

| feature | seed1_candidate Δ [envelope] |
|---|---:|
| early_transformation_action_rate | 0.0352 [0.0181,0.0522] |
| early_observation_action_rate | -0.0306 [-0.0533,-0.0081] |
| early_verb_rate:take | 0.0220 [0.0107,0.0339] |
| early_state_revisit_rate | -0.0201 [-0.0401,-0.0002] |
| early_unique_action_rate | 0.0198 [0.0044,0.0355] |
| early_verb_rate:look | -0.0164 [-0.0270,-0.0062] |
| early_verb_rate:move | 0.0103 [0.0008,0.0200] |
| early_verb_rate:clean | 0.0030 [0.0010,0.0053] |

## Stable early action-order motifs

A motif is binary presence in the fixed early prefix. Only verb bigrams with global support above the predeclared floor enter the screen.

| motif | support | seed1_candidate Δ [envelope] |
|---|---:|---:|
| take>go | 568 | 0.1083 [0.0600,0.1573] |
| go>take | 868 | 0.0966 [0.0424,0.1512] |
| go>examine | 586 | -0.0505 [-0.0944,-0.0052] |
| go>look | 298 | -0.0407 [-0.0651,-0.0177] |
| open>take | 140 | 0.0308 [0.0021,0.0647] |
| examine>look | 47 | -0.0126 [-0.0265,-0.0014] |
| look>open | 47 | -0.0103 [-0.0191,-0.0023] |

## Exact-regret check of stable motifs

This checks the first motif occurrence in each eligible trajectory. A verb sequence can correlate with success while still containing wrong-object or wrong-location actions; exact regret prevents that surface grammar from being mistaken for a reward target.

| motif / arm | success/failure trajectories | exact-pair coverage S/F | both transitions optimal S/F | second transition optimal S/F | both actions admissible S/F |
|---|---:|---:|---:|---:|---:|
| take>go / seed1_candidate | 231/337 | 0.9524/0.7804 | 0.6136/0.2319 | 0.6545/0.2624 | 0.8701/0.7418 |
| go>take / seed1_candidate | 354/514 | 0.9576/0.7938 | 0.8879/0.6618 | 0.8997/0.7181 | 0.9633/0.8852 |
| go>examine / seed1_candidate | 131/455 | 0.9618/0.8022 | 0.0000/0.0000 | 0.0000/0.0000 | 0.6718/0.6374 |
| go>look / seed1_candidate | 64/234 | 0.9844/0.8632 | 0.0000/0.0000 | 0.0000/0.0000 | 0.6094/0.5641 |
| open>take / seed1_candidate | 43/97 | 0.9070/0.6186 | 0.7436/0.3667 | 0.7436/0.3667 | 0.8372/0.8247 |
| examine>look / seed1_candidate | 10/37 | 1.0000/0.9459 | 0.0000/0.0000 | 0.0000/0.0000 | 0.3000/0.3784 |
| look>open / seed1_candidate | 8/39 | 0.8750/0.6410 | 0.0000/0.0000 | 0.4286/0.0800 | 0.7500/0.4359 |

## Interpretation gate

A surface pattern is not a new process reward merely because it predicts success. Full-trajectory differences can be post-outcome consequences; early differences can reflect task difficulty, policy phase, or pretrained behavior. A candidate must additionally survive goal-shuffle/semantic placebos, exact-regret alignment, outcome-regression tests, and matched online treatment-vs-placebo training.

The four arms share one training seed and one model family. Cross-arm stability is a robustness screen across objectives, not four independent replications.
