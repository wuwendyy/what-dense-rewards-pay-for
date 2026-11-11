# ALFWorld reasoning input-dependence diagnostic

Method: RAGEN-2 first-turn in-batch cross-scoring on real validation reasoning. Higher Retrieval-Acc / MI means the reasoning identifies its source prompt more strongly.

Shared exact initial states: `60`; chance Retrieval-Acc: `1.67%`.

| checkpoint | Retrieval-Acc | R@2 | R@4 | R@8 | MI/token | H(Z|X) proxy | reasoning tokens |
|---|---:|---:|---:|---:|---:|---:|---:|
| step0 | 98.33% | 100.00% | 100.00% | 100.00% | 0.04359 | 0.5465 | 100.4 |
| step50 | 98.33% | 100.00% | 100.00% | 100.00% | 0.05242 | 0.5220 | 85.2 |

Paired change: `step50 − step0`.

| metric | delta | paired prompt bootstrap CI95 |
|---|---:|---:|
| retrieval_accuracy | +0.0000 pp | [-5.0000, +5.0000] pp |
| mi_est_per_token | +0.0088 | [+0.0043, +0.0134] |

Evidence boundary: this is a development diagnostic with one sample per prompt (G=1), not the paper's online multi-sample monitor and not a sealed endpoint. A decline localizes possible template collapse; it does not by itself prove why reward moved.

Only first turns are compared so every checkpoint sees the same environment state. Reasoning excludes `<think>` boundaries and all action tokens, matching the paper's definition of Z.
