#!/usr/bin/env python3
"""Pre-specified decision gate for a RegretShield/LexiFlux formal pair."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ZERO_TOLERANCE = 1e-12


def _load(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} is not a JSON object")
    return value


def _fallback_audit(run_dir: Path) -> dict[str, Any]:
    files = sorted(
        (run_dir / "rollouts").glob("*.jsonl"),
        key=lambda path: int(path.stem),
    )
    rows = 0
    fallback_rows = 0
    fallback_nonnegative_rows = 0
    fallback_positive_rows = 0
    missing_metadata_rows = 0
    for path in files:
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                rows += 1
                row = json.loads(line)
                if "audit_regretshield_fallback" not in row:
                    missing_metadata_rows += 1
                    continue
                if not bool(row["audit_regretshield_fallback"]):
                    continue
                fallback_rows += 1
                process = float(row.get("audit_process_advantage", 0.0))
                if process >= -ZERO_TOLERANCE:
                    fallback_nonnegative_rows += 1
                if process > ZERO_TOLERANCE:
                    fallback_positive_rows += 1
    return {
        "rollout_files": len(files),
        "rows": rows,
        "fallback_rows": fallback_rows,
        "fallback_nonnegative_rows": fallback_nonnegative_rows,
        "fallback_positive_rows": fallback_positive_rows,
        "missing_metadata_rows": missing_metadata_rows,
    }


def evaluate(
    *,
    validation: dict[str, Any],
    pairing: dict[str, Any],
    support: dict[str, Any],
    reward: dict[str, Any],
    candidate_audit: dict[str, Any],
    fallback: dict[str, Any],
    candidate_label: str,
    control_label: str,
    fixed_step: int,
    noninferiority_margin: float,
) -> dict[str, Any]:
    failures: list[str] = []
    for name, artifact in (
        ("validation", validation),
        ("pairing", pairing),
        ("sampling support", support),
        ("reward channel", reward),
        ("candidate evidence", candidate_audit),
    ):
        if not artifact.get("passed", False):
            failures.append(f"{name} artifact did not pass")

    step = validation.get("steps", {}).get(str(fixed_step))
    if not isinstance(step, dict):
        failures.append(f"validation lacks fixed step {fixed_step}")
        step = {}
    comparison_name = f"{candidate_label} - {control_label}"
    comparison = step.get("comparisons", {}).get(comparison_name)
    if not isinstance(comparison, dict):
        failures.append(f"missing comparison {comparison_name}")
        comparison = {}
    arms = step.get("arms", {})
    candidate_arm = arms.get(candidate_label, {})
    control_arm = arms.get(control_label, {})

    difference = comparison.get("difference")
    cluster_ci = comparison.get("unique_task_bootstrap_95ci")
    if difference is None:
        failures.append("fixed-step paired difference is missing")
    if not isinstance(cluster_ci, list) or len(cluster_ci) != 2:
        failures.append("fixed-step unique-task cluster CI is missing")
        cluster_ci = [None, None]
    point_nonworse = difference is not None and float(difference) >= 0.0
    ci_noninferior = (
        cluster_ci[0] is not None
        and float(cluster_ci[0]) >= -float(noninferiority_margin)
    )
    if not point_nonworse:
        failures.append("candidate fixed-step point estimate is below control")
    if not ci_noninferior:
        failures.append("cluster-CI lower bound fails non-inferiority margin")

    evidence_zero_fields = (
        "missing_oracle_nonzero_process",
        "process_ineligible_nonzero_rows",
        "process_eligible_missing_oracle_rows",
        "regretshield_missing_metadata",
        "regretshield_incomplete_positive_rows",
        "regretshield_fallback_mismatches",
    )
    for field in evidence_zero_fields:
        if candidate_audit.get(field) != 0:
            failures.append(f"candidate evidence {field}={candidate_audit.get(field)}")
    for cycle_name in ("full_state_cycles", "core_state_cycles"):
        if (
            candidate_audit.get(cycle_name, {}).get(
                "positive_process_mass_cycles", 0
            )
            != 0
        ):
            failures.append(f"{cycle_name} has positive process-mass cycles")

    if fallback.get("fallback_rows", 0) <= 0:
        failures.append("RegretShield fallback was never exercised")
    if fallback.get("fallback_nonnegative_rows", 0) != 0:
        failures.append(
            "fallback contains a nonnegative process coefficient"
        )
    if fallback.get("fallback_positive_rows", 0) != 0:
        failures.append("fallback contains a positive process coefficient")
    if fallback.get("missing_metadata_rows", 0) != 0:
        failures.append("rollout rows are missing RegretShield metadata")

    hard_gates = {
        "fixed_step_present": bool(step),
        "candidate_point_estimate_not_below_control": point_nonworse,
        "cluster_ci_noninferior_at_margin": ci_noninferior,
        "preupdate_behavior_pairing_passed": bool(pairing.get("passed")),
        "sampling_support_passed": bool(support.get("passed")),
        "reward_channel_passed": bool(reward.get("passed")),
        "candidate_evidence_passed": bool(candidate_audit.get("passed")),
        "fallback_exercised": fallback.get("fallback_rows", 0) > 0,
        "fallback_strictly_negative": (
            fallback.get("fallback_nonnegative_rows", 0) == 0
        ),
        "no_positive_process_cycle": all(
            candidate_audit.get(name, {}).get(
                "positive_process_mass_cycles", 0
            )
            == 0
            for name in ("full_state_cycles", "core_state_cycles")
        ),
    }
    pilot_promising = not failures
    return {
        "schema_version": 1,
        "scope": (
            "one-seed matched pilot decision; cannot establish algorithm "
            "acceptance or SOTA"
        ),
        "labels": {
            "candidate": candidate_label,
            "control": control_label,
        },
        "fixed_step": fixed_step,
        "noninferiority_margin": noninferiority_margin,
        "endpoint": {
            "candidate_success_rate": candidate_arm.get("success_rate"),
            "control_success_rate": control_arm.get("success_rate"),
            "paired_difference": difference,
            "unique_task_cluster_bootstrap_95ci": cluster_ci,
            "point_nonworse": point_nonworse,
            "ci_noninferior": ci_noninferior,
        },
        "fallback": fallback,
        "hard_gates": hard_gates,
        "failures": failures,
        "pilot_promising": pilot_promising,
        "accepted_algorithm": False,
        "decision": (
            "advance_to_independent_seeds_and_sealed_ood"
            if pilot_promising
            else "do_not_advance"
        ),
        "acceptance_remaining": (
            "independent matched seeds, sealed OOD non-worse result, and "
            "direct comparison to the strongest reproducible parent"
        ),
    }


def _markdown(result: dict[str, Any]) -> str:
    endpoint = result["endpoint"]
    lines = [
        "# RegretShield–LexiFlux formal decision gate",
        "",
        f"- scope: {result['scope']}",
        f"- fixed step: `{result['fixed_step']}`",
        f"- candidate/control success: "
        f"`{endpoint['candidate_success_rate']}` / "
        f"`{endpoint['control_success_rate']}`",
        f"- paired difference: `{endpoint['paired_difference']}`",
        f"- unique-task cluster CI95: "
        f"`{endpoint['unique_task_cluster_bootstrap_95ci']}`",
        f"- point estimate not below control: `{endpoint['point_nonworse']}`",
        f"- CI non-inferior: `{endpoint['ci_noninferior']}`",
        f"- fallback rows: `{result['fallback']['fallback_rows']}`",
        f"- pilot-promising: `{result['pilot_promising']}`",
        f"- accepted algorithm: `{result['accepted_algorithm']}`",
        f"- decision: **{result['decision']}**",
        "",
    ]
    if result["failures"]:
        lines.extend(
            ["## Failed gates", ""]
            + [f"- {failure}" for failure in result["failures"]]
            + [""]
        )
    lines.extend(
        [
            "## Acceptance boundary",
            "",
            result["acceptance_remaining"],
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--validation", required=True, type=Path)
    parser.add_argument("--pairing", required=True, type=Path)
    parser.add_argument("--support", required=True, type=Path)
    parser.add_argument("--reward", required=True, type=Path)
    parser.add_argument("--candidate-run", required=True, type=Path)
    parser.add_argument("--candidate-label", required=True)
    parser.add_argument("--control-label", required=True)
    parser.add_argument("--fixed-step", type=int, default=50)
    parser.add_argument("--noninferiority-margin", type=float, default=0.025)
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--output-md", required=True, type=Path)
    args = parser.parse_args()

    result = evaluate(
        validation=_load(args.validation),
        pairing=_load(args.pairing),
        support=_load(args.support),
        reward=_load(args.reward),
        candidate_audit=_load(args.candidate_run / "evidence_audit.json"),
        fallback=_fallback_audit(args.candidate_run),
        candidate_label=args.candidate_label,
        control_label=args.control_label,
        fixed_step=args.fixed_step,
        noninferiority_margin=args.noninferiority_margin,
    )
    args.output_json.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    args.output_md.write_text(_markdown(result), encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    if not result["pilot_promising"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

