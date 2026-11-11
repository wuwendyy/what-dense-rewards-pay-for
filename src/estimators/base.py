"""Unified progress-estimator interface.

Every estimator maps a trajectory (``state_trace``) to a potential over its
states: ``phi(state_trace) -> PhiResult(values[T+1], uncertainty|None)``.
Larger Phi means closer to the goal.  NaN marks an unscored state; couplings
treat any NaN as "estimate missing" and fall the whole trajectory back to
outcome-only advantage (FluxPO availability rule).

Some estimators need the other rollouts of the same prompt (hindsight E4,
group Monte-Carlo E5) or a fitted model (E6).  They override ``phi_group``;
``phi`` on a single trajectory then uses whatever context was last provided
via ``fit``/``phi_group``.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable, Sequence

import numpy as np

from fluxpo.types import PhiResult, Trajectory


class Estimator(ABC):
    #: short id used in configs / result files, e.g. "E1"
    name: str = "E?"
    #: natural size of one unit of progress in Phi units.  Couplings normalise
    #: transition deltas by max(delta_scale, max|d| in group) so |p| <= 1.
    delta_scale: float = 1.0
    #: True if Phi is a function of the (abstract) current state only, so any
    #: closed state cycle has zero net potential change.
    state_based: bool = True
    #: True if phi() needs group context (phi_group must be used).
    needs_group: bool = False
    #: Phi value of a goal state if known (used to anchor Phi to [0,1] for C5/C6)
    goal_value: float | None = None

    @abstractmethod
    def phi(self, trace: Trajectory) -> PhiResult:
        """Potential for states s_0..s_T of one trajectory."""

    def phi_group(self, group: Sequence[Trajectory]) -> list[PhiResult]:
        """Potentials for all rollouts of one prompt (default: independent)."""
        return [self.phi(t) for t in group]

    def phi_batch(self, groups: Iterable[Sequence[Trajectory]]) -> list[list[PhiResult]]:
        return [self.phi_group(g) for g in groups]

    def describe(self) -> dict:
        return {"name": self.name, "class": type(self).__name__, "delta_scale": self.delta_scale,
                "state_based": self.state_based, "needs_group": self.needs_group}


def nan_result(T: int, **meta) -> PhiResult:
    return PhiResult(np.full(T + 1, np.nan), None, dict(meta))


def group_by(trajs: Iterable[Trajectory]) -> dict[str, list[Trajectory]]:
    out: dict[str, list[Trajectory]] = {}
    for t in trajs:
        out.setdefault(t.group_id, []).append(t)
    return out
