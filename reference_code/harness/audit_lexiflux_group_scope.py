#!/usr/bin/env python3
"""Audit where LexiFlux changes mean-only GRPO coefficients.

This is a coefficient-space diagnostic, not a model-gradient estimator.  It
uses the scalar measure recorded by the actor loss, including exact padding
multiplicity reconstructed by ``load_rows``.
"""

from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict

from audit_online_reward_channels import actor_measure_weight, load_rows


KINDS = ("all_fail", "mixed", "all_pass")


def group_kinds(rows: list[dict]) -> dict[tuple[int, str], str]:
    outcomes: dict[tuple[int, str], dict[str, float]] = defaultdict(dict)
    for row in rows:
        key = (int(row["step"]), str(row["audit_prompt_uid"]))
        trajectory = str(row["audit_trajectory_uid"])
        outcome = float(row["audit_outcome"])
        previous = outcomes[key].get(trajectory)
        if previous is not None and previous != outcome:
            raise ValueError(f"outcome changes within trajectory {trajectory}")
        outcomes[key][trajectory] = outcome

    kinds = {}
    for key, trajectory_outcomes in outcomes.items():
        values = list(trajectory_outcomes.values())
        if all(value == 0.0 for value in values):
            kinds[key] = "all_fail"
        elif all(value == 1.0 for value in values):
            kinds[key] = "all_pass"
        else:
            kinds[key] = "mixed"
    return kinds


def weighted_cosine(
    left: list[float], right: list[float], weights: list[float]
) -> float | None:
    dot = sum(w * a * b for a, b, w in zip(left, right, weights))
    left_norm = math.sqrt(
        sum(w * value * value for value, w in zip(left, weights))
    )
    right_norm = math.sqrt(
        sum(w * value * value for value, w in zip(right, weights))
    )
    if left_norm == 0.0 or right_norm == 0.0:
        return None
    return dot / (left_norm * right_norm)


def summarize(rows: list[dict]) -> dict:
    kinds = group_kinds(rows)
    records = []
    for row in rows:
        group_key = (int(row["step"]), str(row["audit_prompt_uid"]))
        kind = kinds[group_key]
        weight = actor_measure_weight(row)
        outcome = float(row["audit_outcome_advantage"])
        process = float(row["audit_beta"]) * float(
            row["audit_process_advantage"]
        )
        full = float(row["audit_sequence_advantage"])
        if not math.isclose(
            full, outcome + process, rel_tol=1e-7, abs_tol=1e-7
        ):
            raise ValueError(
                f"sequence coefficient mismatch at "
                f"{row['audit_trajectory_uid']}:{row['audit_turn']}"
            )
        scoped = outcome + (process if kind == "all_fail" else 0.0)
        records.append(
            {
                "kind": kind,
                "weight": weight,
                "outcome_label": float(row["audit_outcome"]),
                "outcome": outcome,
                "process": process,
                "full": full,
                "scoped": scoped,
            }
        )

    total_weight = sum(record["weight"] for record in records)
    total_process_l1 = sum(
        record["weight"] * abs(record["process"]) for record in records
    )
    by_kind = {}
    for kind in KINDS:
        selected = [record for record in records if record["kind"] == kind]
        weight = sum(record["weight"] for record in selected)
        process_l1 = sum(
            record["weight"] * abs(record["process"])
            for record in selected
        )
        nonzero_outcome = [
            record
            for record in selected
            if abs(record["outcome"]) > 1e-12
        ]
        sign_flipped = [
            record
            for record in nonzero_outcome
            if record["outcome"] * record["full"] < 0.0
        ]
        sign_zeroed = [
            record
            for record in nonzero_outcome
            if abs(record["full"]) <= 1e-12
        ]
        outcome_means = {}
        for outcome_label in (0.0, 1.0):
            outcome_rows = [
                record
                for record in selected
                if record["outcome_label"] == outcome_label
            ]
            outcome_weight = sum(
                record["weight"] for record in outcome_rows
            )
            outcome_means[str(int(outcome_label))] = (
                sum(
                    record["weight"] * record["process"]
                    for record in outcome_rows
                )
                / outcome_weight
                if outcome_weight
                else None
            )
        nonzero_weight = sum(record["weight"] for record in nonzero_outcome)
        by_kind[kind] = {
            "rows": len(selected),
            "actor_measure_rate": weight / total_weight,
            "process_l1_mass": process_l1,
            "process_l1_share": (
                process_l1 / total_process_l1
                if total_process_l1
                else None
            ),
            "mean_abs_process_coefficient": (
                process_l1 / weight if weight else None
            ),
            "outcome_nonzero_sign_flip_actor_rate": (
                sum(record["weight"] for record in sign_flipped)
                / nonzero_weight
                if nonzero_weight
                else None
            ),
            "outcome_nonzero_sign_zero_actor_rate": (
                sum(record["weight"] for record in sign_zeroed)
                / nonzero_weight
                if nonzero_weight
                else None
            ),
            "mean_process_coefficient_by_outcome": outcome_means,
        }

    weights = [record["weight"] for record in records]
    full = [record["full"] for record in records]
    scoped = [record["scoped"] for record in records]
    outcome = [record["outcome"] for record in records]
    all_fail_l1 = by_kind["all_fail"]["process_l1_mass"]
    return {
        "rows": len(records),
        "actor_measure": total_weight,
        "process_l1_mass": total_process_l1,
        "all_fail_only_process_l1_retained": (
            all_fail_l1 / total_process_l1
            if total_process_l1
            else None
        ),
        "all_fail_only_process_l1_removed": (
            1.0 - all_fail_l1 / total_process_l1
            if total_process_l1
            else None
        ),
        "coefficient_weighted_cosine_full_vs_all_fail_only": (
            weighted_cosine(full, scoped, weights)
        ),
        "coefficient_weighted_cosine_full_vs_outcome_only": (
            weighted_cosine(full, outcome, weights)
        ),
        "coefficient_weighted_cosine_all_fail_only_vs_outcome_only": (
            weighted_cosine(scoped, outcome, weights)
        ),
        "by_group_kind": by_kind,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-dir", required=True)
    parser.add_argument("--max-step", type=int)
    args = parser.parse_args()

    paths, rows, _, _, failures = load_rows(
        args.run_dir, max_step=args.max_step
    )
    if not paths:
        failures.append("no rollout JSONL files")
    if failures:
        raise SystemExit("\n".join(failures))

    steps = sorted({int(row["step"]) for row in rows})
    output = {
        "run_dir": args.run_dir,
        "steps": steps,
        "overall": summarize(rows),
        "per_step": {
            str(step): summarize(
                [row for row in rows if int(row["step"]) == step]
            )
            for step in steps
        },
        "interpretation": (
            "Scalar coefficient geometry under the recorded actor measure; "
            "not a neural-network gradient or performance estimate."
        ),
    }
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
