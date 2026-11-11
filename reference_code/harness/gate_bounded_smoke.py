#!/usr/bin/env python3
"""Fail-fast gate before expanding a bounded-oracle smoke to formal arms."""

from __future__ import annotations

import argparse
import json
import os


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-dir", required=True)
    parser.add_argument("--planner-budget", type=float, required=True)
    parser.add_argument("--min-oracle-coverage", type=float, default=0.75)
    parser.add_argument("--min-peer-coverage", type=float, default=0.40)
    args = parser.parse_args()

    path = os.path.join(args.run_dir, "evidence_audit.json")
    with open(path, encoding="utf-8") as source:
        audit = json.load(source)

    failures = list(audit.get("failures", []))
    if not audit.get("passed", False):
        failures.append("evidence audit did not pass")
    if len(audit.get("rollout_files", [])) < 2:
        failures.append("fewer than two completed training rollout files")
    coverage = audit.get("oracle_coverage")
    if coverage is None or coverage < args.min_oracle_coverage:
        failures.append(
            f"oracle coverage {coverage} < {args.min_oracle_coverage}"
        )
    variants = audit.get("train_variants", [])
    flux_variant = bool(variants) and all(
        "progress_flux" in variant for variant in variants
    )
    peer_coverage = audit.get("external_peer_coverage")
    if not flux_variant and (
        peer_coverage is None
        or peer_coverage < args.min_peer_coverage
    ):
        failures.append(
            f"external peer coverage {peer_coverage} "
            f"< {args.min_peer_coverage}"
        )
    process_rate = audit.get("process_nonzero_rate")
    if process_rate is None or process_rate <= 0:
        failures.append("bounded oracle produced no nonzero process credit")
    process_eligible_coverage = audit.get(
        "process_eligible_coverage"
    )
    complete_rate = audit.get("complete_label_trajectory_rate")
    if flux_variant:
        if audit.get("process_eligible_field_coverage") != 1.0:
            failures.append(
                "flux evidence lacks row-complete process eligibility"
            )
        if (
            process_eligible_coverage is None
            or process_eligible_coverage < 0.50
        ):
            failures.append(
                "flux process-eligible coverage "
                f"{process_eligible_coverage} < 0.50"
            )
        if complete_rate is None or complete_rate < 0.50:
            failures.append(
                f"flux complete-trajectory rate {complete_rate} < 0.50"
            )
        for key in (
            "process_ineligible_nonzero_rows",
            "process_eligible_missing_oracle_rows",
            "complete_eligibility_failures",
            "flux_process_algebra_failures",
            "flux_raw_potential_delta_failures",
            "flux_exact_copy_multiplicity_failures",
            "flux_microbatch_denominator_failures",
            "flux_loss_measure_weight_failures",
            "flux_loss_measure_reference_failures",
            "flux_unit_bound_failures",
        ):
            if audit.get(key) != 0:
                failures.append(f"{key}={audit.get(key)}")
        if (
            variants
            in (
                ["progress_flux_complete"],
                ["progress_flux_global_complete"],
            )
            and audit.get("full_state_cycles", {}).get(
                "nonzero_process_mass_cycles",
                0,
            )
            != 0
        ):
            failures.append(
                "real flux has nonzero full-state cycle mass"
            )
    max_seconds = audit.get("planner_seconds_max")
    if (
        max_seconds is None
        or max_seconds > args.planner_budget + 1.0
    ):
        failures.append(
            f"planner wall time {max_seconds} exceeds budget+tolerance"
        )

    result = {
        "passed": not failures,
        "run_dir": os.path.abspath(args.run_dir),
        "oracle_coverage": coverage,
        "external_peer_coverage": peer_coverage,
        "process_eligible_coverage": process_eligible_coverage,
        "complete_label_trajectory_rate": complete_rate,
        "train_variants": variants,
        "process_nonzero_rate": process_rate,
        "planner_seconds_max": max_seconds,
        "failures": failures,
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
