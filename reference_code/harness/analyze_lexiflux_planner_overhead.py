#!/usr/bin/env python3
"""Bound LexiFlux exact-planner work and synchronous rollout critical path."""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import re
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
AUDITOR_PATH = ROOT / "harness/audit_online_reward_channels.py"
STEP_RE = re.compile(r"step:(\d+)\s+-\s+.*?timing_s/gen:([0-9.]+)")
STEP_TIME_RE = re.compile(r"timing_s/step:([0-9.]+)")
REWARD_TIME_RE = re.compile(r"timing_s/reward:([0-9.]+)")


def load_auditor():
    spec = importlib.util.spec_from_file_location(
        "reward_channel_auditor", AUDITOR_PATH
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def quantile(values: list[float], probability: float) -> float:
    ordered = sorted(values)
    position = probability * (len(ordered) - 1)
    lower = int(math.floor(position))
    upper = int(math.ceil(position))
    fraction = position - lower
    return ordered[lower] * (1.0 - fraction) + ordered[upper] * fraction


def parse_log_times(path: Path) -> dict[int, dict[str, float]]:
    result = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        match = STEP_RE.search(line)
        if not match:
            continue
        step = int(match.group(1))
        row = {"generation_seconds": float(match.group(2))}
        step_match = STEP_TIME_RE.search(line)
        reward_match = REWARD_TIME_RE.search(line)
        if step_match:
            row["step_seconds"] = float(step_match.group(1))
        if reward_match:
            row["reward_seconds"] = float(reward_match.group(1))
        result[step] = row
    return result


def summarize_step(
    rows: list[dict[str, Any]],
    *,
    world_size: int,
    logged: dict[str, float] | None,
) -> dict[str, Any]:
    planner_seconds = [
        float(row["audit_exact_planner_seconds"])
        for row in rows
        if row.get("audit_exact_planner_seconds") is not None
    ]
    if not planner_seconds:
        raise ValueError("planner seconds are absent")
    by_turn = defaultdict(list)
    for row in rows:
        seconds = row.get("audit_exact_planner_seconds")
        if seconds is not None:
            by_turn[int(row["audit_turn"])].append(float(seconds))
    synchronous_critical_path = sum(max(values) for values in by_turn.values())
    ideal_work_lower_bound = sum(planner_seconds) / world_size
    timeouts = sum(
        row.get("audit_exact_planner_status_before") == "timeout"
        or row.get("audit_exact_planner_status_after") == "timeout"
        for row in rows
    )
    timeout_turns = sum(
        any(
            row.get("audit_exact_planner_status_before") == "timeout"
            or row.get("audit_exact_planner_status_after") == "timeout"
            for row in rows
            if int(row["audit_turn"]) == turn
        )
        for turn in by_turn
    )
    result = {
        "actions": len(rows),
        "turns": len(by_turn),
        "planner_work_seconds_sum": sum(planner_seconds),
        "planner_seconds_mean": statistics.fmean(planner_seconds),
        "planner_seconds_p50": quantile(planner_seconds, 0.50),
        "planner_seconds_p95": quantile(planner_seconds, 0.95),
        "planner_seconds_p99": quantile(planner_seconds, 0.99),
        "planner_seconds_max": max(planner_seconds),
        "ideal_work_over_world_size_lower_bound_seconds": ideal_work_lower_bound,
        "synchronous_turn_max_critical_path_seconds": synchronous_critical_path,
        "timeout_action_rate": timeouts / len(rows),
        "turns_with_any_timeout_rate": timeout_turns / len(by_turn),
        "planner_cache_hit_rate": statistics.fmean(
            float(bool(row.get("audit_exact_planner_cache_hit"))) for row in rows
        ),
    }
    if logged is not None:
        result.update(logged)
        generation = logged.get("generation_seconds")
        if generation:
            result["critical_path_over_generation_time"] = (
                synchronous_critical_path / generation
            )
            result["ideal_work_bound_over_generation_time"] = (
                ideal_work_lower_bound / generation
            )
    return result


def summarize_arm(
    run_dir: Path,
    log_path: Path,
    *,
    max_step: int,
    world_size: int,
) -> dict[str, Any]:
    auditor = load_auditor()
    _, rows, _, _, failures = auditor.load_rows(str(run_dir), max_step)
    if failures:
        raise ValueError(f"rollout evidence failures: {failures[:3]}")
    by_step = defaultdict(list)
    for row in rows:
        by_step[int(row["step"])].append(row)
    logged = parse_log_times(log_path)
    expected = list(range(1, max_step + 1))
    if sorted(by_step) != expected:
        raise ValueError(f"missing rollout steps: {sorted(by_step)}")
    missing_log = sorted(set(expected).difference(logged))
    if missing_log:
        raise ValueError(f"missing logged timing steps: {missing_log}")
    per_step = {
        str(step): summarize_step(
            by_step[step],
            world_size=world_size,
            logged=logged.get(step),
        )
        for step in expected
    }
    aggregate_fields = (
        "planner_work_seconds_sum",
        "planner_seconds_mean",
        "planner_seconds_p95",
        "planner_seconds_p99",
        "ideal_work_over_world_size_lower_bound_seconds",
        "synchronous_turn_max_critical_path_seconds",
        "timeout_action_rate",
        "turns_with_any_timeout_rate",
        "planner_cache_hit_rate",
        "generation_seconds",
        "step_seconds",
        "reward_seconds",
        "critical_path_over_generation_time",
        "ideal_work_bound_over_generation_time",
    )
    aggregate = {
        field: statistics.fmean(
            per_step[str(step)][field]
            for step in expected
            if field in per_step[str(step)]
        )
        for field in aggregate_fields
    }
    return {"steps": expected, "aggregate_step_mean": aggregate, "per_step": per_step}


def render_markdown(result: dict[str, Any]) -> str:
    lines = [
        "# LexiFlux exact-planner overhead bounds",
        "",
        "| arm | planner work/update | work/128 lower bound | turn-max critical path | generation wall | critical/gen | timeout actions | timeout turns | cache hit |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for label, arm in result["arms"].items():
        row = arm["aggregate_step_mean"]
        lines.append(
            f"| {label} | {row['planner_work_seconds_sum']:.1f}s | "
            f"{row['ideal_work_over_world_size_lower_bound_seconds']:.1f}s | "
            f"{row['synchronous_turn_max_critical_path_seconds']:.1f}s | "
            f"{row['generation_seconds']:.1f}s | "
            f"{row['critical_path_over_generation_time']:.3f} | "
            f"{row['timeout_action_rate']:.3f} | "
            f"{row['turns_with_any_timeout_rate']:.3f} | "
            f"{row['planner_cache_hit_rate']:.3f} |"
        )
    lines.extend(
        [
            "",
            "The sum of per-turn maxima is a synchronous critical-path bound, not "
            "a measured counterfactual speedup: planner calls, environment work and "
            "model generation can overlap differently. The matched beta=0 arm keeps "
            "planner computation for causal comparability, so its wall time is not "
            "an optimized plain-GRPO runtime.",
            "",
            result["interpretation_boundary"],
            "",
        ]
    )
    return "\n".join(lines)


def parse_arm(value: str) -> tuple[str, Path, Path]:
    pieces = value.split("=", 1)
    if len(pieces) != 2 or ":" not in pieces[1]:
        raise argparse.ArgumentTypeError("--arm must be LABEL=RUN_DIR:LOG_PATH")
    label = pieces[0]
    run, log = pieces[1].rsplit(":", 1)
    return label, Path(run), Path(log)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--arm", action="append", required=True, type=parse_arm)
    parser.add_argument("--max-step", required=True, type=int)
    parser.add_argument("--world-size", type=int, default=128)
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--output-md", required=True, type=Path)
    args = parser.parse_args()
    labels = [label for label, _, _ in args.arm]
    if len(labels) != len(set(labels)):
        raise SystemExit("arm labels must be unique")
    arms = {
        label: summarize_arm(
            run, log, max_step=args.max_step, world_size=args.world_size
        )
        for label, run, log in args.arm
    }
    result = {
        "analysis": "exact_planner_work_and_synchronous_critical_path_bounds",
        "max_step": args.max_step,
        "world_size_bound_denominator": args.world_size,
        "arms": arms,
        "interpretation_boundary": (
            "LexiFlux is a planner-available environment specialization. These "
            "bounds do not support calling it a zero-overhead generic GRPO change."
        ),
    }
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_md.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2) + "\n")
    args.output_md.write_text(render_markdown(result))
    print(json.dumps({"arms": labels, "max_step": args.max_step}))


if __name__ == "__main__":
    main()
