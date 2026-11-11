# Loss-measure-conservative potential-flux audit

Offline re-estimation on fixed rollouts. This tests scalar advantage mass under the configured per-microbatch token-mean loss; it is not a trained-policy result, a policy-invariance theorem, or a claim that parameter-gradient vectors cancel.

Candidate: `w_a = sum_copy(action_tokens / microbatch_response_tokens)` and `p_a = prompt_min(w) × (h_before - h_after) / (prompt_linear_scale × w_a)`.

Actor layout: `world_size=8`, `mini=256`, `micro=32`, `loss_agg_mode=token-mean`, `dynamic_bsz=false`.

| run | steps | complete trajectories (success/failure) | eligible rows | prompt scale max | loss-measure reference min–max | microbatch token denominator min–max | stored→flux corr |
|---|---:|---:|---:|---:|---:|---:|---:|
| progress | 50 | 0.7423 (0.9107/0.6728) | 0.7054 | 3.0000 | 0.0082–0.0197 | 3348.0000–5929.0000 | 0.6602 |
| shuffled | 50 | 0.7323 (0.9133/0.6634) | 0.6970 | 3.0000 | 0.0058–0.0201 | 3505.0000–6153.0000 | -0.0367 |

| run | channel | nonzero rows | positive/negative rows | mean loss-measure-weighted \|beta p\| | full cycles nonzero (positive failure) | max \|cycle mass\| |
|---|---|---:|---:|---:|---:|---:|
| progress | real_flux | 0.1630 | 0.1034/0.0596 | 0.0181 | 0 (0) | 0.00000000 |
| progress | prior_global_token_copy_formula | 0.1630 | 0.1034/0.0596 | 0.0181 | 7632 (3339) | 0.00160996 |
| progress | shuffled_flux | 0.1631 | 0.1035/0.0596 | 0.0181 | 23692 (10165) | 0.03182461 |
| shuffled | real_flux | 0.1552 | 0.0982/0.0570 | 0.0169 | 0 (0) | 0.00000000 |
| shuffled | prior_global_token_copy_formula | 0.1552 | 0.0982/0.0570 | 0.0167 | 7273 (3098) | 0.00158845 |
| shuffled | shuffled_flux | 0.1552 | 0.0982/0.0570 | 0.0169 | 23437 (10168) | 0.02949341 |

| run | channel | all-fail groups with signal | all-fail mean loss-measure-weighted \|beta p\| | minimum mixed outcome margin |
|---|---|---:|---:|---:|
| progress | real | 188/293 | 0.0119 | 0.5202 |
| progress | shuffled | 188/293 | 0.0119 | 0.5137 |
| shuffled | real | 218/329 | 0.0118 | 0.5129 |
| shuffled | shuffled | 218/329 | 0.0118 | 0.5225 |

The previous global-token formula is retained as an explicit falsification control. Because veRL divides each microbatch by its own token count, global action tokens × copy multiplicity is not the actor's measure and can leave nonzero cycle mass. The shuffled channel preserves the within-stratum delta multiset but breaks action/state alignment.
