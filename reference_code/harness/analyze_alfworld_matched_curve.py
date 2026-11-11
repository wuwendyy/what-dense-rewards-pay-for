#!/usr/bin/env python3
"""Analyze a fixed matched ALFWorld development learning curve.

Checkpoint means are equally weighted.  Uncertainty resamples game-identity
clusters while retaining every occurrence of an identity across checkpoints.
This targets sample efficiency on the deterministic development schedule; it
does not turn that schedule into a sealed endpoint.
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
PAIR_ANALYZER = ROOT / "harness/analyze_alfworld_development_pair.py"


def load_pair_module():
    spec = importlib.util.spec_from_file_location(
        "development_pair", PAIR_ANALYZER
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


def curve_statistic(
    records: list[dict[str, Any]], checkpoints: list[int]
) -> float:
    by_checkpoint: dict[int, list[float]] = defaultdict(list)
    for record in records:
        by_checkpoint[int(record["checkpoint"])].append(float(record["delta"]))
    if any(not by_checkpoint[checkpoint] for checkpoint in checkpoints):
        raise ValueError("curve draw omitted every observation at a checkpoint")
    return statistics.fmean(
        statistics.fmean(by_checkpoint[checkpoint])
        for checkpoint in checkpoints
    )


def cluster_bootstrap(
    records: list[dict[str, Any]],
    checkpoints: list[int],
    *,
    samples: int,
    seed: int,
) -> list[float]:
    clusters: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        clusters[str(record["identity"])].append(record)
    keys = sorted(clusters)
    rng = random.Random(seed)
    draws = []
    while len(draws) < samples:
        selected = [rng.choice(keys) for _ in keys]
        sample = [record for key in selected for record in clusters[key]]
        try:
            draws.append(curve_statistic(sample, checkpoints))
        except ValueError:
            # With 128 occurrences/checkpoint this is practically unreachable,
            # but fail-safe resampling avoids emitting a malformed statistic.
            continue
    return [quantile(draws, 0.025), quantile(draws, 0.975)]


def cluster_sign_flip_p(
    records: list[dict[str, Any]],
    checkpoints: list[int],
    *,
    samples: int,
    seed: int,
) -> float:
    counts = defaultdict(int)
    cluster_contributions = defaultdict(float)
    for record in records:
        counts[int(record["checkpoint"])] += 1
    for record in records:
        checkpoint = int(record["checkpoint"])
        cluster_contributions[str(record["identity"])] += (
            float(record["delta"])
            / counts[checkpoint]
            / len(checkpoints)
        )
    observed = abs(sum(cluster_contributions.values()))
    rng = random.Random(seed)
    extreme = 0
    contributions = list(cluster_contributions.values())
    for _ in range(samples):
        value = sum(
            contribution if rng.random() < 0.5 else -contribution
            for contribution in contributions
        )
        extreme += abs(value) >= observed - 1e-15
    return (extreme + 1) / (samples + 1)


def analyze_records(
    checkpoint_pairs: dict[int, list[tuple[dict, dict]]],
    *,
    bootstrap: int,
    permutations: int,
    seed: int,
) -> dict[str, Any]:
    checkpoints = sorted(checkpoint_pairs)
    records = []
    per_checkpoint = {}
    left_curve = []
    right_curve = []
    for checkpoint in checkpoints:
        pairs = checkpoint_pairs[checkpoint]
        if len(pairs) != 128:
            raise ValueError(
                f"checkpoint {checkpoint}: expected 128 pairs, found {len(pairs)}"
            )
        left_rate = statistics.fmean(
            float(left["success"]) for left, _ in pairs
        )
        right_rate = statistics.fmean(
            float(right["success"]) for _, right in pairs
        )
        gains = sum(
            left["success"] == 0 and right["success"] == 1
            for left, right in pairs
        )
        losses = sum(
            left["success"] == 1 and right["success"] == 0
            for left, right in pairs
        )
        per_checkpoint[str(checkpoint)] = {
            "left_rate": left_rate,
            "right_rate": right_rate,
            "delta": right_rate - left_rate,
            "gains": gains,
            "losses": losses,
        }
        left_curve.append(left_rate)
        right_curve.append(right_rate)
        for occurrence, (left, right) in enumerate(pairs):
            if left["identity"] != right["identity"]:
                raise ValueError("pair identity mismatch")
            records.append(
                {
                    "checkpoint": checkpoint,
                    "identity": left["identity"],
                    "occurrence": occurrence,
                    "delta": float(right["success"] - left["success"]),
                }
            )
    curve_delta = curve_statistic(records, checkpoints)
    return {
        "analysis": "equal_checkpoint_matched_development_curve",
        "checkpoints": checkpoints,
        "checkpoint_weighting": "equal",
        "left_mean_success": statistics.fmean(left_curve),
        "right_mean_success": statistics.fmean(right_curve),
        "right_minus_left_curve_delta": curve_delta,
        "game_identity_cluster_bootstrap_95": cluster_bootstrap(
            records,
            checkpoints,
            samples=bootstrap,
            seed=seed,
        ),
        "game_identity_cluster_sign_flip_two_sided_p": cluster_sign_flip_p(
            records,
            checkpoints,
            samples=permutations,
            seed=seed + 1,
        ),
        "unique_game_identity_clusters": len(
            {str(record["identity"]) for record in records}
        ),
        "occurrences": len(records),
        "per_checkpoint": per_checkpoint,
        "interpretation_boundary": (
            "This is a development learning-curve/sample-efficiency diagnostic. "
            "It is not a sealed endpoint, and a partially observed curve is not "
            "a fully prospective performance claim."
        ),
    }


def analyze_runs(
    left_run: Path,
    right_run: Path,
    checkpoints: list[int],
    *,
    bootstrap: int,
    permutations: int,
    seed: int,
) -> dict[str, Any]:
    module = load_pair_module()
    checkpoint_pairs = {}
    for checkpoint in checkpoints:
        left_path = left_run / "validation" / f"{checkpoint}_0000.jsonl"
        right_path = right_run / "validation" / f"{checkpoint}_0000.jsonl"
        if not left_path.exists() or not right_path.exists():
            raise FileNotFoundError(
                f"checkpoint {checkpoint} missing: {left_path} / {right_path}"
            )
        left = module.load_trajectories(left_path)
        right = module.load_trajectories(right_path)
        checkpoint_pairs[checkpoint] = module.matched_occurrences(left, right)
    return analyze_records(
        checkpoint_pairs,
        bootstrap=bootstrap,
        permutations=permutations,
        seed=seed,
    )


def render_markdown(result: dict[str, Any]) -> str:
    interval = result["game_identity_cluster_bootstrap_95"]
    lines = [
        "# LexiFlux matched development learning curve",
        "",
        f"- checkpoints: `{result['checkpoints']}`",
        f"- left mean success: `{result['left_mean_success']:.6f}`",
        f"- right mean success: `{result['right_mean_success']:.6f}`",
        (
            "- equal-checkpoint right−left: "
            f"`{100 * result['right_minus_left_curve_delta']:+.4f} pp`"
        ),
        (
            "- game-identity cluster bootstrap CI95: "
            f"`[{100 * interval[0]:+.4f},{100 * interval[1]:+.4f}] pp`"
        ),
        (
            "- game-identity cluster sign-flip two-sided p: "
            f"`{result['game_identity_cluster_sign_flip_two_sided_p']:.6g}`"
        ),
        "",
        "| checkpoint | left | right | delta | gains/losses |",
        "|---:|---:|---:|---:|---:|",
    ]
    for checkpoint in result["checkpoints"]:
        row = result["per_checkpoint"][str(checkpoint)]
        lines.append(
            f"| {checkpoint} | {row['left_rate']:.4f} | "
            f"{row['right_rate']:.4f} | {100 * row['delta']:+.3f} pp | "
            f"{row['gains']}/{row['losses']} |"
        )
    lines.extend(["", result["interpretation_boundary"], ""])
    return "\n".join(lines)


def parse_checkpoints(value: str) -> list[int]:
    checkpoints = [int(item) for item in value.split(",") if item]
    if not checkpoints or checkpoints != sorted(set(checkpoints)):
        raise argparse.ArgumentTypeError(
            "checkpoints must be a nonempty sorted unique comma list"
        )
    return checkpoints


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--left-run", required=True, type=Path)
    parser.add_argument("--right-run", required=True, type=Path)
    parser.add_argument("--checkpoints", required=True, type=parse_checkpoints)
    parser.add_argument("--bootstrap", type=int, default=100_000)
    parser.add_argument("--permutations", type=int, default=100_000)
    parser.add_argument("--seed", type=int, default=20_260_728)
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--output-md", required=True, type=Path)
    args = parser.parse_args()
    result = analyze_runs(
        args.left_run,
        args.right_run,
        args.checkpoints,
        bootstrap=args.bootstrap,
        permutations=args.permutations,
        seed=args.seed,
    )
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_md.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2) + "\n")
    args.output_md.write_text(render_markdown(result))
    print(json.dumps({"checkpoints": result["checkpoints"], "status": "completed"}))


if __name__ == "__main__":
    main()
