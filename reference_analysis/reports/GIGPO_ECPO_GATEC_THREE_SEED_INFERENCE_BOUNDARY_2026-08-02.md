# Gate-C three-seed inference boundary

Status: **prospective, result-agnostic design audit; no outcome read and no
execution authorized**.

The Gate-C grid has 1,206 paired checkpoint-150 cells, but only three
independent training-seed blocks. A crossed bootstrap cannot turn those three
training runs into population-level replication:

- training-seed resampling has 27 ordered draws but only 10 unique multiset
  compositions;
- inference-seed resampling has the same support;
- their joint block-count support has only 100 combinations before game
  resampling;
- 10,000 Monte Carlo draws make percentile estimates smoother, not the
  training-seed information richer.

All three training-seed point estimates being positive has exact null sign-test
p=0.125 one-sided and p=0.25 two-sided. At least six all-positive independent
training seeds would be needed for p≤0.025 one-sided or p≤0.05 two-sided. This
does not mean six seeds are generally sufficient for a population claim; it is
only the smallest exact-sign combinatorial support.

Illustrative Gaussian variance-component calculations put the effect required
for 80% probability that the normal-approximation CI lower bound exceeds zero
at 3.20, 5.23, and 8.66 percentage points under low, moderate, and high
heterogeneity examples. These are sensitivity examples, not achieved power or
bootstrap coverage guarantees.

## Corrected claim

`THREE_SEED_GATEC_SUPPORT_IS_REGISTERED_FINITE_GRID_ONLY`.

A Level-1 pass may support preregistered SG-on-GiGPO evidence for the exact
model, benchmark, seeds, checkpoints, inference seeds, and games. It does not
support a claim over the population of training seeds. The crossed interval is
a finite-grid stability summary, not proof of population coverage.

No seeds may be added after observing Gate-C results. A population-level claim
requires a new protocol with its seed count and inference method frozen before
any of those new runs begin.

Artifacts:

- `harness/audit_gatec_three_seed_inference_limits.py`
- `reports/gatec_three_seed_inference_limit_audit_2026-08-02.json`
- `tests/test_audit_gatec_three_seed_inference_limits.py`
