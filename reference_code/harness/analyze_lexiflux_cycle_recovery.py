#!/usr/bin/env python3
"""Diagnose whether extra latent-state cycles are stalling or later recovery.

This is a behavioral diagnostic, not a causal decomposition.  It reconstructs
the same full/core latent-state revisit events as the reward-channel auditor,
then asks whether multistep revisits occur on eventual successes and whether an
exact lower-h* state is reached later in the same trajectory.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import random
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
AUDITOR_PATH = ROOT / "harness/audit_online_reward_channels.py"


def load_auditor():
    spec = importlib.util.spec_from_file_location(
        "reward_channel_auditor", AUDITOR_PATH
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def reconstruct_events(
    rows: list[dict[str, Any]],
    *,
    before_key: str,
    after_key: str,
    actor_measure_weight,
) -> list[dict[str, Any]]:
    ordered = sorted(rows, key=lambda row: int(row["audit_turn"]))
    seen: dict[str, int] = {}
    events = []
    for position, row in enumerate(ordered):
        before = str(row[before_key])
        after = str(row[after_key])
        if position == 0:
            seen[before] = 0
        if after in seen:
            start = seen[after]
            segment = ordered[start : position + 1]
            if len(segment) > 1:
                hstar_after = row.get("audit_exact_hstar_after")
                future_hstar = [
                    float(future["audit_exact_hstar_after"])
                    for future in ordered[position + 1 :]
                    if future.get("audit_exact_hstar_after") is not None
                ]
                later_lower_hstar = (
                    hstar_after is not None
                    and any(value < float(hstar_after) for value in future_hstar)
                )
                raw_mass = sum(
                    float(item["audit_process_advantage"])
                    * actor_measure_weight(item)
                    for item in segment
                )
                effective_mass = sum(
                    float(item["audit_beta"])
                    * float(item["audit_process_advantage"])
                    * actor_measure_weight(item)
                    for item in segment
                )
                events.append(
                    {
                        "length": len(segment),
                        "outcome": float(row["audit_outcome"]),
                        "later_lower_exact_hstar": later_lower_hstar,
                        "hstar_recovery_observable": hstar_after is not None,
                        "raw_process_actor_mass": raw_mass,
                        "effective_process_actor_mass": effective_mass,
                    }
                )
        seen[after] = position + 1
    return events


def safe_mean(values: list[float]) -> float | None:
    return statistics.fmean(values) if values else None


def summarize_step(
    rows: list[dict[str, Any]], *, actor_measure_weight
) -> dict[str, Any]:
    trajectories: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        trajectories[str(row["audit_trajectory_uid"])].append(row)
    result: dict[str, Any] = {
        "trajectories": len(trajectories),
        "actions": len(rows),
    }
    for state_name, before_key, after_key in (
        ("full", "audit_state_hash_before", "audit_state_hash_after"),
        (
            "core",
            "audit_core_state_hash_before",
            "audit_core_state_hash_after",
        ),
    ):
        all_events = []
        trajectory_records = []
        for trajectory_rows in trajectories.values():
            events = reconstruct_events(
                trajectory_rows,
                before_key=before_key,
                after_key=after_key,
                actor_measure_weight=actor_measure_weight,
            )
            all_events.extend(events)
            trajectory_records.append(
                {
                    "has_event": bool(events),
                    "outcome": float(trajectory_rows[0]["audit_outcome"]),
                    "length": float(trajectory_rows[0]["audit_episode_length"]),
                }
            )
        affected = [record for record in trajectory_records if record["has_event"]]
        observable = [
            event for event in all_events if event["hstar_recovery_observable"]
        ]
        success_events = [event for event in all_events if event["outcome"] == 1.0]
        failure_events = [event for event in all_events if event["outcome"] == 0.0]
        success_actions = sum(
            len(trajectory_rows)
            for trajectory_rows in trajectories.values()
            if float(trajectory_rows[0]["audit_outcome"]) == 1.0
        )
        failure_actions = len(rows) - success_actions
        result[state_name] = {
            "multistep_cycles": len(all_events),
            "multistep_cycles_per_100_actions": (
                100.0 * len(all_events) / len(rows) if rows else None
            ),
            "success_multistep_cycles_per_100_success_actions": (
                100.0 * len(success_events) / success_actions
                if success_actions
                else None
            ),
            "failure_multistep_cycles_per_100_failure_actions": (
                100.0 * len(failure_events) / failure_actions
                if failure_actions
                else None
            ),
            "trajectory_any_multistep_cycle_rate": (
                len(affected) / len(trajectory_records)
                if trajectory_records
                else None
            ),
            "success_rate_among_cycle_trajectories": safe_mean(
                [record["outcome"] for record in affected]
            ),
            "mean_length_among_cycle_trajectories": safe_mean(
                [record["length"] for record in affected]
            ),
            "event_eventual_success_rate": safe_mean(
                [event["outcome"] for event in all_events]
            ),
            "event_later_lower_exact_hstar_rate": safe_mean(
                [
                    float(event["later_lower_exact_hstar"])
                    for event in observable
                ]
            ),
            "hstar_recovery_observable_events": len(observable),
            "positive_raw_process_actor_mass_events": sum(
                event["raw_process_actor_mass"] > 1e-8
                for event in all_events
            ),
            "positive_effective_process_actor_mass_events": sum(
                event["effective_process_actor_mass"] > 1e-8
                for event in all_events
            ),
            "max_abs_raw_process_actor_mass": (
                max(
                    abs(event["raw_process_actor_mass"])
                    for event in all_events
                )
                if all_events
                else None
            ),
            "max_abs_effective_process_actor_mass": (
                max(
                    abs(event["effective_process_actor_mass"])
                    for event in all_events
                )
                if all_events
                else None
            ),
        }
    return result


def circular_block_ci(
    values: list[float],
    *,
    block_length: int,
    samples: int,
    seed: int,
) -> list[float]:
    rng = random.Random(seed)
    n = len(values)
    blocks = math.ceil(n / block_length)
    estimates = []
    for _ in range(samples):
        draw = []
        for _ in range(blocks):
            start = rng.randrange(n)
            draw.extend(values[(start + offset) % n] for offset in range(block_length))
        estimates.append(statistics.fmean(draw[:n]))
    estimates.sort()
    return [
        estimates[int(0.025 * samples)],
        estimates[min(samples - 1, int(0.975 * samples))],
    ]


def flatten_metric(step: dict[str, Any], path: str) -> float | None:
    current: Any = step
    for key in path.split("."):
        current = current[key]
    return None if current is None else float(current)


def analyze(
    run_dirs: dict[str, Path],
    *,
    treatment: str,
    control: str,
    max_step: int,
    bootstrap: int,
    block_length: int,
    seed: int,
) -> dict[str, Any]:
    auditor = load_auditor()
    per_arm = {}
    for label, run_dir in run_dirs.items():
        _, rows, _, _, failures = auditor.load_rows(str(run_dir), max_step)
        if failures:
            raise ValueError(f"{label} row failures: {failures[:3]}")
        by_step: dict[int, list[dict[str, Any]]] = defaultdict(list)
        for row in rows:
            by_step[int(row["step"])].append(row)
        per_arm[label] = {
            str(step): summarize_step(
                step_rows, actor_measure_weight=auditor.actor_measure_weight
            )
            for step, step_rows in sorted(by_step.items())
        }

    treatment_steps = set(per_arm[treatment])
    control_steps = set(per_arm[control])
    common_steps = sorted(treatment_steps.intersection(control_steps), key=int)
    if common_steps != [str(step) for step in range(1, max_step + 1)]:
        raise ValueError(
            f"common steps are incomplete: observed={common_steps} max={max_step}"
        )
    metrics = [
        f"{state}.{metric}"
        for state in ("full", "core")
        for metric in (
            "multistep_cycles_per_100_actions",
            "success_multistep_cycles_per_100_success_actions",
            "failure_multistep_cycles_per_100_failure_actions",
            "trajectory_any_multistep_cycle_rate",
            "success_rate_among_cycle_trajectories",
            "mean_length_among_cycle_trajectories",
            "event_eventual_success_rate",
            "event_later_lower_exact_hstar_rate",
        )
    ]
    paired = {}
    for metric in metrics:
        differences = []
        used_steps = []
        for step in common_steps:
            treatment_value = flatten_metric(per_arm[treatment][step], metric)
            control_value = flatten_metric(per_arm[control][step], metric)
            if treatment_value is None or control_value is None:
                continue
            differences.append(treatment_value - control_value)
            used_steps.append(int(step))
        paired[metric] = {
            "steps": used_steps,
            "mean_treatment_minus_control": (
                statistics.fmean(differences) if differences else None
            ),
            "circular_block_bootstrap_95": (
                circular_block_ci(
                    differences,
                    block_length=min(block_length, len(differences)),
                    samples=bootstrap,
                    seed=seed,
                )
                if differences
                else None
            ),
            "per_step_differences": differences,
        }

    cumulative = {}
    for label, run_dir in run_dirs.items():
        _, rows, _, _, failures = auditor.load_rows(str(run_dir), max_step)
        if failures:
            raise ValueError(f"{label} row failures: {failures[:3]}")
        cumulative[label] = summarize_step(
            rows, actor_measure_weight=auditor.actor_measure_weight
        )
    return {
        "analysis": "latent_state_multistep_cycle_recovery_diagnostic",
        "scope": (
            "Matched training-step behavioral diagnostic. Reaching a lower "
            "exact h* after a revisit is compatible with recovery but does not "
            "prove the revisit caused success."
        ),
        "treatment": treatment,
        "control": control,
        "max_step": max_step,
        "bootstrap": {
            "samples": bootstrap,
            "circular_block_length": block_length,
            "seed": seed,
        },
        "cumulative": cumulative,
        "paired_step_differences": paired,
    }


def render_markdown(result: dict[str, Any]) -> str:
    treatment = result["treatment"]
    control = result["control"]
    lines = [
        "# LexiFlux matched multistep-cycle recovery audit",
        "",
        result["scope"],
        "",
        "| state | arm | cycles/100 actions | cycle-trajectory success | later lower h* | cycle-trajectory length | positive effective cycle mass |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for state in ("full", "core"):
        for arm in (treatment, control):
            metrics = result["cumulative"][arm][state]
            lines.append(
                f"| {state} | {arm} | "
                f"{metrics['multistep_cycles_per_100_actions']:.4f} | "
                f"{metrics['success_rate_among_cycle_trajectories']:.4f} | "
                f"{metrics['event_later_lower_exact_hstar_rate']:.4f} | "
                f"{metrics['mean_length_among_cycle_trajectories']:.2f} | "
                f"{metrics['positive_effective_process_actor_mass_events']} |"
            )
    lines.extend(["", "## Paired training-step differences", ""])
    for metric, summary in result["paired_step_differences"].items():
        value = summary["mean_treatment_minus_control"]
        interval = summary["circular_block_bootstrap_95"]
        if value is None:
            continue
        lines.append(
            f"- `{metric}`: `{value:+.6f}`, block-CI95 "
            f"`[{interval[0]:+.6f},{interval[1]:+.6f}]`"
        )
    lines.extend(
        [
            "",
            "Positive effective cycle mass must remain zero. More revisits together "
            "with shorter episodes, higher success and later lower h* is evidence "
            "against a simple stalling explanation, but not proof that cycling is "
            "causally useful.",
            "",
        ]
    )
    return "\n".join(lines)


def parse_run(value: str) -> tuple[str, Path]:
    if "=" not in value:
        raise argparse.ArgumentTypeError("--run must be LABEL=RUN_DIR")
    label, path = value.split("=", 1)
    if not label or not path:
        raise argparse.ArgumentTypeError("--run must be LABEL=RUN_DIR")
    return label, Path(path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="append", required=True, type=parse_run)
    parser.add_argument("--treatment", required=True)
    parser.add_argument("--control", required=True)
    parser.add_argument("--max-step", required=True, type=int)
    parser.add_argument("--bootstrap", type=int, default=100_000)
    parser.add_argument("--block-length", type=int, default=3)
    parser.add_argument("--seed", type=int, default=20_260_728)
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--output-md", required=True, type=Path)
    args = parser.parse_args()
    run_dirs = dict(args.run)
    if set(run_dirs) != {args.treatment, args.control}:
        raise SystemExit("run labels must exactly match treatment and control")
    result = analyze(
        run_dirs,
        treatment=args.treatment,
        control=args.control,
        max_step=args.max_step,
        bootstrap=args.bootstrap,
        block_length=args.block_length,
        seed=args.seed,
    )
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_md.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2) + "\n")
    args.output_md.write_text(render_markdown(result))
    print(json.dumps({"max_step": args.max_step, "status": "completed"}))


if __name__ == "__main__":
    main()
