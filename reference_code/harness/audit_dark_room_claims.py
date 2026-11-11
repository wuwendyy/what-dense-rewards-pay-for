#!/usr/bin/env python3
"""Executable boundary audit for arXiv:2607.21273v1.

The paper's scale-cancellation mechanism is correct. This audit separates it
from stronger wording about "unbounded advantages" and from the empirical
claims, which are not yet backed by released code or multi-seed endpoints.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path


def population_zscore(values: list[float], epsilon: float = 0.0) -> list[float]:
    mean_value = sum(values) / len(values)
    variance = sum(
        (value - mean_value) ** 2 for value in values
    ) / len(values)
    scale = math.sqrt(variance) + epsilon
    if scale == 0.0:
        return [0.0 for _ in values]
    return [(value - mean_value) / scale for value in values]


def all_fail_advantages(
    potentials: list[float], shaping_scale: float, epsilon: float
) -> list[float]:
    returns = [shaping_scale * value for value in potentials]
    return population_zscore(returns, epsilon)


def audit() -> dict:
    group_size = 4
    theoretical_population_z_bound = math.sqrt(group_size - 1)
    examples = {
        "single_outlier": [1.0, 0.0, 0.0, 0.0],
        "two_sided": [-1.0, -0.2, 0.3, 0.9],
        "tiny_spread": [0.0, 1e-9, 2e-9, 3e-9],
    }
    example_zscores = {
        name: population_zscore(values)
        for name, values in examples.items()
    }
    observed_max = max(
        abs(value)
        for values in example_zscores.values()
        for value in values
    )

    potentials = [-0.7, -0.1, 0.2, 0.9]
    epsilon = 1e-6
    scale_sweep = {
        str(scale): all_fail_advantages(potentials, scale, epsilon)
        for scale in (0.1, 0.03, 0.01, 1e-8)
    }
    large_scale_difference = max(
        abs(left - right)
        for left, right in zip(scale_sweep["0.1"], scale_sweep["0.01"])
    )
    epsilon_floor_max = max(abs(value) for value in scale_sweep["1e-08"])

    # Mean-only centering preserves the actual shaping dose exactly.
    mean_potential = sum(potentials) / len(potentials)
    mean_only_scale_01 = [
        0.1 * (value - mean_potential) for value in potentials
    ]
    mean_only_scale_001 = [
        0.01 * (value - mean_potential) for value in potentials
    ]
    dose_ratio = max(abs(value) for value in mean_only_scale_01) / max(
        abs(value) for value in mean_only_scale_001
    )

    result = {
        "schema_version": 1,
        "paper": "arXiv:2607.21273v1",
        "published_group_size": group_size,
        "scalar_population_zscore_bound": (
            theoretical_population_z_bound
        ),
        "claimed_fingerprint_absolute_range": [5.0, 7.0],
        "claimed_range_compatible_with_published_equation_and_group_size": (
            7.0 <= theoretical_population_z_bound
        ),
        "example_zscores": example_zscores,
        "example_max_absolute_z": observed_max,
        "lambda_invariance_check": {
            "potentials": potentials,
            "epsilon": epsilon,
            "advantages_by_scale": scale_sweep,
            "max_difference_scale_0.1_vs_0.01": large_scale_difference,
            "epsilon_floor_max_at_scale_1e-8": epsilon_floor_max,
        },
        "mean_only_dose_check": {
            "advantages_scale_0.1": mean_only_scale_01,
            "advantages_scale_0.01": mean_only_scale_001,
            "max_magnitude_ratio": dose_ratio,
        },
        "evidence_limits_from_v1_source": {
            "training_seeds_per_arm": 1,
            "development_validation_games": 32,
            "endpoint": "last-six development-validation mean",
            "unified_140_game_endpoint_complete": False,
            "seed_replication_complete": False,
            "code_released": False,
        },
    }

    assert observed_max <= theoretical_population_z_bound + 1e-12
    assert not result[
        "claimed_range_compatible_with_published_equation_and_group_size"
    ]
    assert large_scale_difference < 1e-3
    assert epsilon_floor_max < 0.02
    assert math.isclose(dose_ratio, 10.0)
    return result


def markdown(result: dict) -> str:
    invariance = result["lambda_invariance_check"]
    evidence = result["evidence_limits_from_v1_source"]
    return f"""# Dark Room exact-claim and design audit

Paper: [The Dark Room in the Reward Channel](https://arxiv.org/abs/2607.21273),
v1 (23 July 2026).

The paper identifies a real and directly relevant failure mode. This audit
accepts its conditional scale-cancellation result, but separates that theorem
from stronger wording and from still-preliminary endpoint evidence.

## What is exact

In an all-fail group, standardizing returns of the form `lambda * s_i` cancels
`lambda` whenever `lambda * std(s)` dominates epsilon. In the executable
check, changing the scale from `.1` to `.01` changes normalized advantages by
at most `{invariance["max_difference_scale_0.1_vs_0.01"]:.6f}`. At `1e-8`,
the epsilon floor reactivates and the maximum advantage falls to
`{invariance["epsilon_floor_max_at_scale_1e-8"]:.6f}`. Thus "turn down the
shaping coefficient" is not a reliable mitigation over the broad regime
above the numerical floor.

Mean-only centering does preserve dose: a tenfold scale change gives an exact
`{result["mean_only_dose_check"]["max_magnitude_ratio"]:.1f}x` change in the
maximum auxiliary advantage. This supports using mean-only normalization for
sparse agent RL with dense process signals.

## Exact boundary the paper does not state cleanly

For the scalar z-score in its Eq. (1), population-standardized values in a
group of size `G` satisfy `max |z_i| <= sqrt(G-1)`. With the paper's published
`G=4`, the bound is
`{result["scalar_population_zscore_bound"]:.6f}`. Therefore its reported
"all-fail-group advantages reach +/-5--7" cannot be the scalar object defined
by Eq. (1) under the stated group size. It may be a different accumulated,
token-level, or implementation statistic, but v1 does not define that bridge.
Likewise, "unbounded advantages" is mathematically inaccurate for a fixed
finite-group z-score: the important pathology is **scale-invariant repeated
optimization pressure**, not an unbounded per-group scalar advantage.

This wording problem does not invalidate the lambda-cancellation mechanism or
the reported collapse curves. It does mean the fingerprint needs code-level
reconciliation before it can be treated as an exact mechanistic measurement.

## Evidence grade

- `{evidence["training_seeds_per_arm"]}` seed per arm;
- `{evidence["development_validation_games"]}` repeatedly observed validation
  games, endpoint chosen as the last-six mean;
- the promised unified 140-game evaluation and seed replication were still
  incomplete in the submitted source;
- code and recipes were promised only for a revised publication, so the
  registered hashes and +/-5--7 implementation statistic are not currently
  independently auditable.

The three-scale collapse is strong behavioral evidence, while cross-arm
endpoint differences remain descriptive in v1, as the authors themselves
acknowledge.

## Consequence for LexiFlux

This paper materially sharpens our design rationale rather than defeating
novelty:

1. LexiFlux already uses `norm_adv_by_std_in_grpo=False`, so exact potential
   credit retains its declared `.25` dose instead of being inflated to
   order-one pressure in all-fail groups.
2. Its potential is computed from the environment's exact planner state, not
   from a policy-authored prediction, and the evidence path fails closed.
3. Cycle circulation is exactly zero and outcome dominance is hard-bounded;
   our observed reward-channel audit found no positive process credit on
   full-state or core-state cycles.
4. The correct strong control is therefore the same mean-only GRPO with
   `beta=0`, which is exactly the matched arm now training. A comparison to
   std-GRPO alone would confound the algorithm with the Dark Room rescue.

The remaining risk is empirical: even a non-hackable exact signal may merely
speed early learning or later drag performance. The fixed step-50 matched
control and sealed `valid_unseen` pair, not this theory audit, decide that.
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-json", type=Path)
    parser.add_argument("--output-md", type=Path)
    args = parser.parse_args()
    result = audit()
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output_json:
        args.output_json.write_text(rendered + "\n", encoding="utf-8")
    if args.output_md:
        args.output_md.write_text(markdown(result), encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
