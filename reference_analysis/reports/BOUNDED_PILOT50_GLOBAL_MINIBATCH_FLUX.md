# Loss-measure-conservative potential-flux audit

Offline re-estimation on fixed rollouts. This tests scalar advantage mass under the corrected synchronized optimizer-mini-batch token mean; it is not a trained-policy result, a policy-invariance theorem, or a claim that parameter-gradient vectors cancel.

Candidate: `w_a = sum_copy(action_tokens / actor_measure_denominator)` and `p_a = prompt_min(w) × (h_before - h_after) / (prompt_linear_scale × w_a)`.

Actor layout: `world_size=8`, `global_mini=256`, `runtime_local_mini=32`, `micro=32`, `loss_agg_mode=token-mean`, `dynamic_bsz=false`.

| run | steps | complete trajectories (success/failure) | eligible rows | prompt scale max | loss-measure reference min–max | actor-measure token denominator min–max | stored→flux corr |
|---|---:|---:|---:|---:|---:|---:|---:|
| progress | 50 | 0.7423 (0.9107/0.6728) | 0.7054 | 3.0000 | 0.0012–0.0025 | 29726.0000–41082.0000 | 0.6592 |
| shuffled | 50 | 0.7323 (0.9133/0.6634) | 0.6970 | 3.0000 | 0.0007–0.0026 | 31628.0000–41976.0000 | -0.0368 |

| run | channel | nonzero rows | positive/negative rows | mean loss-measure-weighted \|beta p\| | full cycles nonzero (positive failure) | max \|cycle mass\| |
|---|---|---:|---:|---:|---:|---:|
| progress | real_flux | 0.1630 | 0.1034/0.0596 | 0.0182 | 0 (0) | 0.00000000 |
| progress | prior_global_token_copy_formula | 0.1630 | 0.1034/0.0596 | 0.0182 | 6422 (2827) | 0.00009313 |
| progress | shuffled_flux | 0.1631 | 0.1035/0.0596 | 0.0182 | 23692 (10165) | 0.00381603 |
| shuffled | real_flux | 0.1552 | 0.0982/0.0570 | 0.0169 | 0 (0) | 0.00000000 |
| shuffled | prior_global_token_copy_formula | 0.1552 | 0.0982/0.0570 | 0.0168 | 6089 (2619) | 0.00008094 |
| shuffled | shuffled_flux | 0.1552 | 0.0982/0.0570 | 0.0169 | 23437 (10168) | 0.00376317 |

| run | channel | all-fail groups with signal | all-fail mean loss-measure-weighted \|beta p\| | minimum mixed outcome margin |
|---|---|---:|---:|---:|
| progress | real | 188/293 | 0.0120 | 0.5170 |
| progress | shuffled | 188/293 | 0.0120 | 0.5154 |
| shuffled | real | 218/329 | 0.0118 | 0.5224 |
| shuffled | shuffled | 218/329 | 0.0118 | 0.5135 |

The whole-update global-token formula is retained as an explicit falsification control. Because the actor normalizes each synchronized global optimizer mini-step separately, whole-update action tokens × copy multiplicity are not the actor's measure and can leave nonzero cycle mass. The shuffled channel preserves the within-stratum delta multiset but breaks action/state alignment.
