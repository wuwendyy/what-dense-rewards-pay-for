#!/usr/bin/env python3
"""Localize LexiFlux planner coverage and process credit by ALFWorld task.

This is a descriptive audit of training rollouts.  It is intentionally not a
held-out performance test: trajectories are sampled from each arm's changing
policy, so between-arm success differences are not paired causal effects.
"""

from __future__ import annotations

import argparse
import collections
import glob
import json
import math
import random
import statistics
from pathlib import Path
from typing import Any

from analyze_alfworld_development_pair import TASKS, task_type


METRICS = (
    "success_rate",
    "episode_length",
    "oracle_row_coverage",
    "oracle_complete_trajectory_rate",
    "planner_timeout_trajectory_rate",
    "process_eligible_row_rate",
    "process_nonzero_row_rate",
)


def quantile(values: list[float], probability: float) -> float:
    ordered = sorted(values)
    position = probability * (len(ordered) - 1)
    low = int(math.floor(position))
    high = int(math.ceil(position))
    fraction = position - low
    return ordered[low] * (1.0 - fraction) + ordered[high] * fraction


def circular_block_interval(
    values: list[float],
    *,
    samples: int,
    block_length: int,
    seed: int,
) -> list[float]:
    if not values:
        raise ValueError("cannot bootstrap an empty series")
    rng = random.Random(seed)
    block_count = math.ceil(len(values) / block_length)
    draws = []
    for _ in range(samples):
        draw = []
        for _ in range(block_count):
            start = rng.randrange(len(values))
            draw.extend(
                values[(start + offset) % len(values)]
                for offset in range(block_length)
            )
        draws.append(statistics.fmean(draw[: len(values)]))
    return [quantile(draws, 0.025), quantile(draws, 0.975)]


def load_run(run_dir: Path, *, max_step: int) -> dict[str, Any]:
    paths = sorted(
        (
            Path(path)
            for path in glob.glob(str(run_dir / "rollouts" / "*.jsonl"))
            if Path(path).stem.isdigit() and int(Path(path).stem) <= max_step
        ),
        key=lambda path: int(path.stem),
    )
    observed_steps = sorted({int(path.stem) for path in paths})
    if observed_steps != list(range(1, max_step + 1)):
        raise ValueError(
            f"{run_dir}: expected steps 1..{max_step}, found {observed_steps}"
        )

    seen: dict[tuple[int, str, int], dict[str, Any]] = {}
    duplicate_loss_rows = 0
    trajectories: dict[
        tuple[int, str], list[dict[str, Any]]
    ] = collections.defaultdict(list)
    for path in paths:
        step = int(path.stem)
        with path.open(encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, 1):
                if not line.strip():
                    continue
                row = json.loads(line)
                required = (
                    "audit_trajectory_uid",
                    "audit_turn",
                    "audit_episode_reward",
                    "audit_episode_length",
                    "audit_exact_regret",
                    "audit_process_eligible",
                    "audit_process_advantage",
                    "input",
                )
                missing = [name for name in required if name not in row]
                if missing:
                    raise ValueError(
                        f"{path}:{line_number} missing fields {missing}"
                    )
                key = (
                    step,
                    str(row["audit_trajectory_uid"]),
                    int(row["audit_turn"]),
                )
                if key in seen:
                    # Actor-loss padding may copy an action row into another
                    # microbatch.  Only ignore a byte-equivalent audit row
                    # after removing its microbatch-local denominator.
                    excluded = {
                        "audit_loss_microbatch_token_denominator",
                    }
                    previous = {
                        name: value
                        for name, value in seen[key].items()
                        if name not in excluded
                    }
                    current = {
                        name: value
                        for name, value in row.items()
                        if name not in excluded
                    }
                    if previous != current:
                        raise ValueError(
                            f"{path}:{line_number} conflicting duplicate {key}"
                        )
                    duplicate_loss_rows += 1
                    continue
                seen[key] = row
                trajectories[(step, key[1])].append(row)

    records = []
    for (step, uid), rows in trajectories.items():
        rows = sorted(rows, key=lambda row: int(row["audit_turn"]))
        turns = [int(row["audit_turn"]) for row in rows]
        if turns != list(range(len(rows))):
            raise ValueError(
                f"{run_dir}: non-contiguous turns for {(step, uid)}: {turns}"
            )
        outcomes = {
            float(row["audit_episode_reward"]) > 0 for row in rows
        }
        lengths = {
            int(float(row["audit_episode_length"])) for row in rows
        }
        if len(outcomes) != 1 or len(lengths) != 1:
            raise ValueError(
                f"{run_dir}: inconsistent endpoint fields for {(step, uid)}"
            )
        oracle = [
            row["audit_exact_regret"] is not None for row in rows
        ]
        timeout = any(
            row.get("audit_exact_planner_status_before") == "timeout"
            or row.get("audit_exact_planner_status_after") == "timeout"
            for row in rows
        )
        records.append(
            {
                "step": step,
                "uid": uid,
                "task": task_type(str(rows[0]["input"])),
                "success": float(next(iter(outcomes))),
                "episode_length": float(next(iter(lengths))),
                "oracle_rows": sum(oracle),
                "rows": len(rows),
                "oracle_complete": float(all(oracle)),
                "planner_timeout": float(timeout),
                "process_eligible_rows": sum(
                    bool(row["audit_process_eligible"]) for row in rows
                ),
                "process_nonzero_rows": sum(
                    abs(float(row["audit_process_advantage"])) > 1e-12
                    for row in rows
                ),
            }
        )

    return {
        "run_dir": str(run_dir.resolve()),
        "source_files": [
            {"path": str(path.resolve()), "bytes": path.stat().st_size}
            for path in paths
        ],
        "duplicate_loss_rows": duplicate_loss_rows,
        "records": records,
    }


def summarize_records(records: list[dict[str, Any]]) -> dict[str, float]:
    if not records:
        raise ValueError("cannot summarize empty records")
    row_count = sum(record["rows"] for record in records)
    return {
        "trajectories": len(records),
        "rows": row_count,
        "success_rate": statistics.fmean(
            record["success"] for record in records
        ),
        "episode_length": statistics.fmean(
            record["episode_length"] for record in records
        ),
        "oracle_row_coverage": (
            sum(record["oracle_rows"] for record in records) / row_count
        ),
        "oracle_complete_trajectory_rate": statistics.fmean(
            record["oracle_complete"] for record in records
        ),
        "planner_timeout_trajectory_rate": statistics.fmean(
            record["planner_timeout"] for record in records
        ),
        "process_eligible_row_rate": (
            sum(record["process_eligible_rows"] for record in records)
            / row_count
        ),
        "process_nonzero_row_rate": (
            sum(record["process_nonzero_rows"] for record in records)
            / row_count
        ),
    }


def analyze(
    treatment: dict[str, Any],
    control: dict[str, Any],
    *,
    max_step: int,
    bootstrap: int,
    block_length: int,
    seed: int,
) -> dict[str, Any]:
    by_arm = {}
    for label, payload in (
        ("treatment", treatment),
        ("control", control),
    ):
        records = payload["records"]
        by_arm[label] = {
            task: summarize_records(
                [record for record in records if record["task"] == task]
            )
            for task in TASKS
        }

    per_step_counts: dict[str, dict[str, list[int]]] = {}
    for task in TASKS:
        per_step_counts[task] = {}
        for label, payload in (
            ("treatment", treatment),
            ("control", control),
        ):
            per_step_counts[task][label] = [
                sum(
                    record["step"] == step and record["task"] == task
                    for record in payload["records"]
                )
                for step in range(1, max_step + 1)
            ]
        if (
            per_step_counts[task]["treatment"]
            != per_step_counts[task]["control"]
        ):
            raise ValueError(
                f"task schedule mismatch for {task}: "
                f"{per_step_counts[task]}"
            )

    comparisons = {}
    for task_index, task in enumerate(TASKS):
        active_steps = [
            step
            for step, count in enumerate(
                per_step_counts[task]["treatment"], start=1
            )
            if count > 0
        ]
        if len(active_steps) < 2:
            raise ValueError(
                f"task {task} needs at least two observed steps, "
                f"found {active_steps}"
            )
        task_result = {}
        for metric_index, metric in enumerate(METRICS):
            differences = []
            for step in active_steps:
                treatment_step = summarize_records(
                    [
                        record
                        for record in treatment["records"]
                        if record["task"] == task
                        and record["step"] == step
                    ]
                )
                control_step = summarize_records(
                    [
                        record
                        for record in control["records"]
                        if record["task"] == task
                        and record["step"] == step
                    ]
                )
                differences.append(
                    treatment_step[metric] - control_step[metric]
                )
            task_result[metric] = {
                "active_steps": active_steps,
                "treatment": by_arm["treatment"][task][metric],
                "control": by_arm["control"][task][metric],
                "treatment_minus_control": (
                    by_arm["treatment"][task][metric]
                    - by_arm["control"][task][metric]
                ),
                "paired_step_mean_difference": statistics.fmean(
                    differences
                ),
                "paired_step_circular_block_95": circular_block_interval(
                    differences,
                    samples=bootstrap,
                    block_length=block_length,
                    seed=seed + 100 * task_index + metric_index,
                ),
            }
        comparisons[task] = task_result

    average_coverage = {
        task: statistics.fmean(
            (
                by_arm["treatment"][task]["oracle_row_coverage"],
                by_arm["control"][task]["oracle_row_coverage"],
            )
        )
        for task in TASKS
    }
    return {
        "analysis": "task_stratified_training_planner_coverage",
        "evidence_boundary": (
            "Training-rollout localization only. Same-step task schedules are "
            "matched, but stochastic trajectories come from changing policies; "
            "success differences are descriptive and cannot replace held-out "
            "matched endpoint inference."
        ),
        "protocol": {
            "steps": list(range(1, max_step + 1)),
            "bootstrap_samples": bootstrap,
            "circular_block_length": block_length,
            "seed": seed,
        },
        "sources": {
            "treatment": {
                key: value
                for key, value in treatment.items()
                if key != "records"
            },
            "control": {
                key: value for key, value in control.items() if key != "records"
            },
        },
        "per_step_task_counts": per_step_counts,
        "average_oracle_row_coverage_across_arms": average_coverage,
        "arms": by_arm,
        "comparisons": comparisons,
    }


def render_markdown(
    result: dict[str, Any], *, treatment_label: str, control_label: str
) -> str:
    lines = [
        "# LexiFlux task × exact-planner coverage audit",
        "",
        f"Comparison: `{treatment_label} − {control_label}` over training "
        f"steps 1–{result['protocol']['steps'][-1]}.",
        "",
        "| task | trajectories/arm | avg exact-row coverage | "
        "treatment/control train success | success delta | "
        "complete-oracle treatment/control | timeout treatment/control |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for task in TASKS:
        treatment = result["arms"]["treatment"][task]
        control = result["arms"]["control"][task]
        comparison = result["comparisons"][task]
        lines.append(
            f"| {task} | {treatment['trajectories']} | "
            f"{100 * result['average_oracle_row_coverage_across_arms'][task]:.2f}% | "
            f"{100 * treatment['success_rate']:.2f}%/"
            f"{100 * control['success_rate']:.2f}% | "
            f"{100 * comparison['success_rate']['treatment_minus_control']:+.2f} pp | "
            f"{100 * treatment['oracle_complete_trajectory_rate']:.2f}%/"
            f"{100 * control['oracle_complete_trajectory_rate']:.2f}% | "
            f"{100 * treatment['planner_timeout_trajectory_rate']:.2f}%/"
            f"{100 * control['planner_timeout_trajectory_rate']:.2f}% |"
        )
    lines.extend(
        [
            "",
            "The exact potential is almost universally available for place/look "
            "but substantially less available for clean/heat/cool/two. This "
            "localizes a mechanism-coverage limitation; it does not prove that "
            "coverage alone causes the held-out task-effect pattern.",
            "",
            result["evidence_boundary"],
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--treatment-run", required=True, type=Path)
    parser.add_argument("--control-run", required=True, type=Path)
    parser.add_argument("--treatment-label", default="LexiFlux")
    parser.add_argument("--control-label", default="beta0")
    parser.add_argument("--max-step", type=int, default=15)
    parser.add_argument("--bootstrap", type=int, default=100_000)
    parser.add_argument("--block-length", type=int, default=3)
    parser.add_argument("--seed", type=int, default=20_260_728)
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--output-md", required=True, type=Path)
    args = parser.parse_args()
    result = analyze(
        load_run(args.treatment_run, max_step=args.max_step),
        load_run(args.control_run, max_step=args.max_step),
        max_step=args.max_step,
        bootstrap=args.bootstrap,
        block_length=args.block_length,
        seed=args.seed,
    )
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_md.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2) + "\n")
    args.output_md.write_text(
        render_markdown(
            result,
            treatment_label=args.treatment_label,
            control_label=args.control_label,
        )
    )
    print(
        json.dumps(
            {
                "status": "completed",
                "steps": len(result["protocol"]["steps"]),
                "task_schedule_matched": True,
            }
        )
    )


if __name__ == "__main__":
    main()
