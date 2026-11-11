#!/usr/bin/env python3
"""Bellman-Gated ProGPO (BG-ProGPO), a minimal exact-planner repair.

The parent ProGPO score counts every transition to a first-visit raw
observation.  BG-ProGPO changes exactly that indicator:

    novel(o_{t+1})  ->  novel(o_{t+1}) AND h*(s_{t+1}) < h*(s_t).

The strict inequality is not tuned.  In a deterministic unit-cost graph it is
equivalent to zero exact Bellman regret
``1 + h*(s_{t+1}) - h*(s_t) = 0``.  Missing/inexact verifier labels and
invalid/unadvertised actions contribute zero.  Because every contribution is
nonnegative, abstention cannot outrank a certified positive contribution by
avoiding a penalty.

Only binary all-fail GRPO prompt groups use the BG score.  Mixed and
all-success groups return the parent advantages exactly.  The all-fail
normalization threshold, epsilon, and effective fallback scale are inherited
explicitly from the matched ProGPO configuration; BG-ProGPO adds no
hyperparameter.

This module implements the pure score and group operator.  Offline fidelity is
not an online performance claim.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence


EXACT_STATUSES = frozenset({"exact", "goal"})
TOLERANCE = 1e-8


@dataclass(frozen=True)
class BGTrajectoryResult:
    """Paper-parent and Bellman-gated scores for one trajectory."""

    parent_novelty_mask: tuple[bool, ...]
    strict_progress_mask: tuple[bool, ...]
    parent_progpo_score: float
    bg_progpo_score: float


@dataclass(frozen=True)
class BGGroupResult:
    """Selected all-fail direction before the parent fallback scale."""

    direction: tuple[float, ...]
    branch: str
    population_std: float


def _validate_lengths(*values: Sequence[object]) -> int:
    lengths = {len(value) for value in values}
    if len(lengths) != 1:
        raise ValueError(f"trajectory action fields have unequal lengths: {lengths}")
    length = next(iter(lengths), 0)
    if length == 0:
        raise ValueError("trajectory must contain at least one action")
    return length


def _raw_observation(value: object) -> str | None:
    return value if isinstance(value, str) else None


def _certified_hstar(value: object, status: object) -> float | None:
    if str(status) not in EXACT_STATUSES:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number) or number < -TOLERANCE:
        return None
    return number


def compute_bg_trajectory(
    *,
    observations: Sequence[str | None],
    exact_hstar_before: Sequence[float | None],
    exact_hstar_after: Sequence[float | None],
    exact_status_before: Sequence[str | None],
    exact_status_after: Sequence[str | None],
    action_valid: Sequence[bool],
    action_advertised: Sequence[bool],
) -> BGTrajectoryResult:
    """Compute exact parent and strict-progress coverage scores.

    ``observations`` contains the initial observation followed by one
    post-action observation per action, so its length is ``T + 1``.  Parent
    novelty uses exact raw-string equality, matching ProGPO.
    """

    length = _validate_lengths(
        exact_hstar_before,
        exact_hstar_after,
        exact_status_before,
        exact_status_after,
        action_valid,
        action_advertised,
    )
    if len(observations) != length + 1:
        raise ValueError("observations must contain T + 1 entries")

    h_before = [
        _certified_hstar(value, status)
        for value, status in zip(
            exact_hstar_before, exact_status_before, strict=True
        )
    ]
    h_after = [
        _certified_hstar(value, status)
        for value, status in zip(
            exact_hstar_after, exact_status_after, strict=True
        )
    ]
    safe = [
        bool(valid) and bool(advertised)
        for valid, advertised in zip(
            action_valid, action_advertised, strict=True
        )
    ]

    first = _raw_observation(observations[0])
    seen_raw = {first} if first is not None else set()
    parent_mask = [False] * length
    strict_mask = [False] * length
    for position in range(length):
        after_observation = _raw_observation(observations[position + 1])
        novel = (
            after_observation is not None
            and after_observation not in seen_raw
        )
        parent_mask[position] = novel
        before = h_before[position]
        after = h_after[position]
        strict_exact_progress = (
            before is not None
            and after is not None
            and after < before - TOLERANCE
        )
        strict_mask[position] = bool(
            novel and strict_exact_progress and safe[position]
        )
        if after_observation is not None:
            seen_raw.add(after_observation)

    parent_score = sum(parent_mask) / length
    bg_score = sum(strict_mask) / length
    if not 0.0 <= bg_score <= parent_score <= 1.0:
        raise AssertionError("BG score must be a bounded subset of ProGPO")
    return BGTrajectoryResult(
        parent_novelty_mask=tuple(parent_mask),
        strict_progress_mask=tuple(strict_mask),
        parent_progpo_score=float(parent_score),
        bg_progpo_score=float(bg_score),
    )


def compute_bg_group(
    *,
    outcomes: Sequence[float],
    trajectories: Sequence[BGTrajectoryResult],
    parent_progress_threshold: float,
    parent_epsilon: float,
) -> BGGroupResult:
    """Return the matched ProGPO-style direction for one GRPO prompt group."""

    if not outcomes or len(outcomes) != len(trajectories):
        raise ValueError("outcomes and trajectories must align")
    normalized_outcomes = [float(value) for value in outcomes]
    if any(value not in {0.0, 1.0} for value in normalized_outcomes):
        raise ValueError("outcomes must be binary")
    threshold = float(parent_progress_threshold)
    epsilon = float(parent_epsilon)
    if not math.isfinite(threshold) or threshold < 0.0:
        raise ValueError(
            "parent_progress_threshold must be finite and nonnegative"
        )
    if not math.isfinite(epsilon) or epsilon < 0.0:
        raise ValueError("parent_epsilon must be finite and nonnegative")

    if any(value != 0.0 for value in normalized_outcomes):
        return BGGroupResult(
            direction=(0.0,) * len(trajectories),
            branch="parent_outcome",
            population_std=0.0,
        )

    scores = [record.bg_progpo_score for record in trajectories]
    mean = sum(scores) / len(scores)
    centered = [value - mean for value in scores]
    variance = sum(value * value for value in centered) / len(centered)
    std = math.sqrt(variance)
    if std < threshold:
        return BGGroupResult(
            direction=(0.0,) * len(scores),
            branch="bg_degenerate",
            population_std=std,
        )
    direction = tuple(value / (std + epsilon) for value in centered)
    if abs(sum(direction)) > 1e-7 * len(direction):
        raise AssertionError("BG group direction lost zero mean")
    # Adding epsilon can only shrink the population-standardized vector.
    bound = math.sqrt(max(0, len(direction) - 1))
    if max(abs(value) for value in direction) > bound + 1e-7:
        raise AssertionError("BG direction exceeded finite-group bound")
    return BGGroupResult(
        direction=direction,
        branch="bg_all_fail",
        population_std=std,
    )


def overlay_bg_on_parent(
    *,
    parent_advantages: Sequence[float],
    outcomes: Sequence[float],
    trajectories: Sequence[BGTrajectoryResult],
    parent_progress_threshold: float,
    parent_epsilon: float,
    parent_effective_fallback_scale: float,
) -> list[float]:
    """Apply BG using only the matched parent's existing fallback controls."""

    if len(parent_advantages) != len(outcomes):
        raise ValueError("parent_advantages and outcomes must align")
    scale = float(parent_effective_fallback_scale)
    if not math.isfinite(scale) or scale < 0.0:
        raise ValueError(
            "parent_effective_fallback_scale must be finite and nonnegative"
        )
    group = compute_bg_group(
        outcomes=outcomes,
        trajectories=trajectories,
        parent_progress_threshold=parent_progress_threshold,
        parent_epsilon=parent_epsilon,
    )
    return [
        float(parent) + scale * direction
        for parent, direction in zip(
            parent_advantages, group.direction, strict=True
        )
    ]
