#!/usr/bin/env python3
"""Certified-First ProGPO (CF-ProGPO), a pure all-fail operator.

The operator is deliberately conservative.  In an all-failed prompt group,
it first asks whether trajectories differ in *certified* best-so-far
shortest-path progress.  If they do not, it returns the released ProGPO
first-visit direction exactly.  If they do, it ranks trajectories by

    certified_record_count + coverage_count / (shared_horizon + 1).

The first term is a fail-closed, safe, exact-planner ratchet inherited from
Certified Ratchet ProGPO.  The second term is strictly smaller than one and
therefore cannot overturn one unit of certified progress.  Its shared
denominator also prevents a short failed trajectory from winning merely
because its own denominator is small.

Consequently:

* mixed-outcome and all-success groups preserve parent advantages exactly;
* all-fail groups without certified contrast preserve ProGPO exactly;
* only all-fail groups with certified contrast are re-ranked;
* no tuned mixing coefficient is introduced.

This is a pure operator and not evidence of online effectiveness.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

from agentic_ratchet_progpo_algo import (
    RatchetTrajectoryResult,
    compute_ratchet_trajectory,
)


@dataclass(frozen=True)
class CertifiedFirstTrajectoryResult:
    """Trajectory evidence reused by the group-level branch."""

    ratchet: RatchetTrajectoryResult
    coverage_count: int
    length: int

    @property
    def certified_record_count(self) -> int:
        return self.ratchet.certified_record_count

    @property
    def parent_progpo_score(self) -> float:
        return self.ratchet.parent_progpo_score


@dataclass(frozen=True)
class CertifiedFirstGroupResult:
    """Selected direction and an auditable branch label."""

    direction: tuple[float, ...]
    scores: tuple[float, ...]
    branch: str
    population_std: float
    certified_population_std: float
    shared_horizon: int


def compute_certified_first_trajectory(
    *,
    observations: Sequence[str | None],
    exact_hstar_before: Sequence[float | None],
    exact_hstar_after: Sequence[float | None],
    exact_status_before: Sequence[str | None],
    exact_status_after: Sequence[str | None],
    action_valid: Sequence[bool],
    action_advertised: Sequence[bool],
) -> CertifiedFirstTrajectoryResult:
    """Compute parent coverage and certified ratchet evidence once."""

    ratchet = compute_ratchet_trajectory(
        observations=observations,
        exact_hstar_before=exact_hstar_before,
        exact_hstar_after=exact_hstar_after,
        exact_status_before=exact_status_before,
        exact_status_after=exact_status_after,
        action_valid=action_valid,
        action_advertised=action_advertised,
    )
    length = len(ratchet.parent_novelty_mask)
    coverage_count = sum(ratchet.parent_novelty_mask)
    if length <= 0:
        raise AssertionError("ratchet trajectory must be nonempty")
    if not 0 <= coverage_count <= length:
        raise AssertionError("coverage count left [0,T]")
    return CertifiedFirstTrajectoryResult(
        ratchet=ratchet,
        coverage_count=int(coverage_count),
        length=int(length),
    )


def _validate_nonnegative(name: str, value: float) -> float:
    number = float(value)
    if not math.isfinite(number) or number < 0.0:
        raise ValueError(f"{name} must be finite and nonnegative")
    return number


def _population_std(values: Sequence[float]) -> float:
    mean = sum(values) / len(values)
    return math.sqrt(
        sum((value - mean) ** 2 for value in values) / len(values)
    )


def _standardize(
    values: Sequence[float],
    *,
    epsilon: float,
) -> tuple[float, ...]:
    mean = sum(values) / len(values)
    std = _population_std(values)
    direction = tuple(
        (value - mean) / (std + epsilon) for value in values
    )
    if abs(sum(direction)) > 1e-7 * len(direction):
        raise AssertionError("group direction lost zero mean")
    bound = math.sqrt(max(0, len(direction) - 1))
    if max(abs(value) for value in direction) > bound + 1e-7:
        raise AssertionError("group direction exceeded finite-group bound")
    return direction


def compute_certified_first_group(
    *,
    outcomes: Sequence[float],
    trajectories: Sequence[CertifiedFirstTrajectoryResult],
    parent_progress_threshold: float,
    parent_epsilon: float,
) -> CertifiedFirstGroupResult:
    """Select certified-first credit or the exact ProGPO fallback."""

    if not outcomes or len(outcomes) != len(trajectories):
        raise ValueError("outcomes and trajectories must align")
    normalized_outcomes = [float(value) for value in outcomes]
    if any(value not in {0.0, 1.0} for value in normalized_outcomes):
        raise ValueError("outcomes must be binary")
    threshold = _validate_nonnegative(
        "parent_progress_threshold",
        parent_progress_threshold,
    )
    epsilon = _validate_nonnegative("parent_epsilon", parent_epsilon)
    shared_horizon = max(record.length for record in trajectories)
    if shared_horizon <= 0:
        raise AssertionError("trajectories must be nonempty")

    if any(value != 0.0 for value in normalized_outcomes):
        return CertifiedFirstGroupResult(
            direction=(0.0,) * len(trajectories),
            scores=(0.0,) * len(trajectories),
            branch="parent_outcome",
            population_std=0.0,
            certified_population_std=0.0,
            shared_horizon=shared_horizon,
        )

    certified = [
        float(record.certified_record_count)
        for record in trajectories
    ]
    certified_std = _population_std(certified)
    if certified_std < threshold:
        # This branch intentionally uses the parent's own normalized
        # trajectory score and the parent's epsilon.  It is not merely
        # rank-equivalent: its direction is exactly the ProGPO direction.
        scores = [
            float(record.parent_progpo_score)
            for record in trajectories
        ]
        parent_std = _population_std(scores)
        if parent_std < threshold:
            return CertifiedFirstGroupResult(
                direction=(0.0,) * len(scores),
                scores=tuple(scores),
                branch="certified_and_parent_degenerate",
                population_std=parent_std,
                certified_population_std=certified_std,
                shared_horizon=shared_horizon,
            )
        return CertifiedFirstGroupResult(
            direction=_standardize(scores, epsilon=epsilon),
            scores=tuple(scores),
            branch="parent_all_fail_fallback",
            population_std=parent_std,
            certified_population_std=certified_std,
            shared_horizon=shared_horizon,
        )

    scores = [
        record.certified_record_count
        + record.coverage_count / (shared_horizon + 1)
        for record in trajectories
    ]
    for record, score in zip(trajectories, scores, strict=True):
        lower = record.certified_record_count
        if not lower <= score < lower + 1.0:
            raise AssertionError(
                "certified-first lexicographic encoding failed"
            )
    score_std = _population_std(scores)
    if score_std < threshold:
        raise AssertionError(
            "certified contrast vanished after lexicographic encoding"
        )
    return CertifiedFirstGroupResult(
        direction=_standardize(scores, epsilon=epsilon),
        scores=tuple(float(value) for value in scores),
        branch="certified_first_all_fail",
        population_std=score_std,
        certified_population_std=certified_std,
        shared_horizon=shared_horizon,
    )


def overlay_certified_first_on_parent(
    *,
    parent_advantages: Sequence[float],
    outcomes: Sequence[float],
    trajectories: Sequence[CertifiedFirstTrajectoryResult],
    parent_progress_threshold: float,
    parent_epsilon: float,
    parent_effective_fallback_scale: float,
) -> list[float]:
    """Preserve parent outcome credit and replace only all-fail credit."""

    if len(parent_advantages) != len(outcomes):
        raise ValueError("parent_advantages and outcomes must align")
    scale = _validate_nonnegative(
        "parent_effective_fallback_scale",
        parent_effective_fallback_scale,
    )
    result = compute_certified_first_group(
        outcomes=outcomes,
        trajectories=trajectories,
        parent_progress_threshold=parent_progress_threshold,
        parent_epsilon=parent_epsilon,
    )
    if result.branch == "parent_outcome":
        return [float(value) for value in parent_advantages]
    return [scale * value for value in result.direction]
