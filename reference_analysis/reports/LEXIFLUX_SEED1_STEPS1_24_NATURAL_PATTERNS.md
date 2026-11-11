# Natural-rollout success/failure trajectory-pattern audit

This report tests whether successful and failed natural LLM trajectories differ in action frequency or order. Every contrast is success minus failure inside the same update × prompt group; it is an association diagnostic, not a learned reward or a causal claim.

Early features use exactly the first 8 actions and exclude shorter trajectories. Exact-regret features use only whole-trajectory oracle-complete cases. Intervals are the conservative envelope of update-clustered and task-instruction-clustered bootstraps; they do not include training-seed or model-family variance.

## Coverage

| arm | updates | trajectories | success | mixed prompt groups | early-prefix eligible | exact complete success/failure |
|---|---:|---:|---:|---:|---:|---:|
| seed1 | 24 | 3072 | 0.2809 | 193 | 0.9619 | 0.9444/0.6845 |

## Cross-arm stable full-trajectory associations

These may be consequences of succeeding (especially episode length), so they must not be promoted directly to reward.

| feature | seed1 Δ [envelope] |
|---|---:|
| episode_length | -22.1170 [-23.5434,-20.6961] |
| exact_mean_regret | -0.2615 [-0.2822,-0.2413] |
| exact_optimal_action_rate | 0.2275 [0.2089,0.2466] |
| repeated_action_rate | -0.1948 [-0.2138,-0.1766] |
| unique_action_rate | 0.1948 [0.1761,0.2134] |
| core_state_revisit_rate | -0.1919 [-0.2133,-0.1714] |
| state_revisit_rate | -0.1842 [-0.2048,-0.1641] |
| state_self_loop_rate | -0.1161 [-0.1356,-0.0983] |
| transformation_action_rate | 0.0936 [0.0795,0.1086] |
| observation_action_rate | -0.0726 [-0.0873,-0.0598] |
| admissible_action_rate | 0.0430 [0.0299,0.0567] |
| verb_rate:inventory | -0.0393 [-0.0494,-0.0297] |
| verb_rate:move | 0.0361 [0.0275,0.0450] |
| exact_regret_ge2_rate | -0.0338 [-0.0415,-0.0261] |
| verb_rate:take | 0.0259 [0.0204,0.0313] |
| go_action_rate | -0.0242 [-0.0411,-0.0061] |

## Cross-arm stable early-prefix associations

These use a fixed observation window and are less mechanically confounded by the 50-turn failure horizon, but remain correlational.

| feature | seed1 Δ [envelope] |
|---|---:|
| early_transformation_action_rate | 0.0308 [0.0152,0.0463] |
| early_observation_action_rate | -0.0207 [-0.0378,-0.0039] |
| early_verb_rate:take | 0.0172 [0.0082,0.0257] |
| early_verb_rate:move | 0.0147 [0.0048,0.0247] |
| early_verb_rate:look | -0.0131 [-0.0219,-0.0046] |
| early_verb_rate:clean | 0.0020 [0.0005,0.0037] |

## Stable early action-order motifs

A motif is binary presence in the fixed early prefix. Only verb bigrams with global support above the predeclared floor enter the screen.

| motif | support | seed1 Δ [envelope] |
|---|---:|---:|
| go>take | 1047 | 0.1185 [0.0481,0.1866] |
| take>go | 739 | 0.1057 [0.0544,0.1573] |
| go>inventory | 810 | -0.0690 [-0.1229,-0.0122] |
| go>look | 405 | -0.0384 [-0.0719,-0.0055] |
| look>examine | 145 | -0.0361 [-0.0613,-0.0136] |
| open>take | 188 | 0.0360 [0.0037,0.0709] |
| examine>move | 108 | 0.0303 [0.0042,0.0599] |
| look>take | 57 | -0.0181 [-0.0337,-0.0040] |
| look>open | 62 | -0.0103 [-0.0194,-0.0015] |

## Exact-regret check of stable motifs

This checks the first motif occurrence in each eligible trajectory. A verb sequence can correlate with success while still containing wrong-object or wrong-location actions; exact regret prevents that surface grammar from being mistaken for a reward target.

| motif / arm | success/failure trajectories | exact-pair coverage S/F | both transitions optimal S/F | second transition optimal S/F | both actions admissible S/F |
|---|---:|---:|---:|---:|---:|
| go>take / seed1 | 374/673 | 0.9626/0.7949 | 0.8500/0.6168 | 0.8611/0.6710 | 0.9465/0.8633 |
| take>go / seed1 | 253/486 | 0.9526/0.7942 | 0.5062/0.2073 | 0.5768/0.2435 | 0.8340/0.7284 |
| go>inventory / seed1 | 180/630 | 0.9611/0.7540 | 0.0000/0.0000 | 0.0000/0.0000 | 0.8444/0.8397 |
| go>look / seed1 | 95/310 | 0.9789/0.8387 | 0.0000/0.0000 | 0.0000/0.0000 | 0.5579/0.5258 |
| look>examine / seed1 | 32/113 | 0.9688/0.9115 | 0.0000/0.0000 | 0.0000/0.0000 | 0.2812/0.3805 |
| open>take / seed1 | 47/141 | 0.9149/0.6383 | 0.6279/0.3889 | 0.6279/0.4000 | 0.7872/0.8298 |
| examine>move / seed1 | 40/68 | 1.0000/0.9412 | 0.0000/0.0000 | 0.2000/0.0781 | 0.3250/0.6324 |
| look>take / seed1 | 10/47 | 1.0000/0.9149 | 0.0000/0.0000 | 0.4000/0.4419 | 0.6000/0.2766 |
| look>open / seed1 | 10/52 | 0.9000/0.6538 | 0.0000/0.0000 | 0.2222/0.1176 | 0.7000/0.4615 |

## Interpretation gate

A surface pattern is not a new process reward merely because it predicts success. Full-trajectory differences can be post-outcome consequences; early differences can reflect task difficulty, policy phase, or pretrained behavior. A candidate must additionally survive goal-shuffle/semantic placebos, exact-regret alignment, outcome-regression tests, and matched online treatment-vs-placebo training.

The four arms share one training seed and one model family. Cross-arm stability is a robustness screen across objectives, not four independent replications.
