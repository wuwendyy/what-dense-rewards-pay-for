"""Core data types shared by estimators, couplings and analysis.

A *trajectory* (the ``state_trace`` of the estimator interface) is the
sequence of states s_0..s_T observed by one rollout plus the T actions taken.
Turn t is the transition (s_t, a_t, s_{t+1}).  A *group* is the G rollouts of
one prompt (same game instance), the unit of GRPO normalisation.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional, Sequence

import numpy as np


@dataclass
class Trajectory:
    group_id: str                 # prompt / game instance id (GRPO group)
    traj_id: str                  # unique within the group
    task: str                     # natural-language goal ("put a hot apple in fridge")
    observations: list[str]       # s_0..s_T as text, len T+1
    actions: list[str]            # a_0..a_{T-1}, len T
    success: bool                 # terminal binary outcome
    hstar: Optional[Sequence[float]] = None        # exact planner distance per state, len T+1 (nan = missing)
    action_tokens: Optional[Sequence[int]] = None  # response tokens per turn, len T
    task_type: Optional[str] = None
    extras: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if len(self.observations) != len(self.actions) + 1:
            raise ValueError(
                f"{self.traj_id}: need T+1 observations for T actions, got "
                f"{len(self.observations)} obs / {len(self.actions)} actions")
        if self.hstar is not None and len(self.hstar) != len(self.observations):
            raise ValueError(f"{self.traj_id}: hstar must have length T+1")
        if self.action_tokens is not None and len(self.action_tokens) != len(self.actions):
            raise ValueError(f"{self.traj_id}: action_tokens must have length T")

    @property
    def T(self) -> int:
        return len(self.actions)


@dataclass
class PhiResult:
    """Potential estimate for each state s_0..s_T.

    ``values[k]`` is Phi(s_k) (larger = closer to the goal); NaN marks a state
    the estimator cannot score.  ``uncertainty`` (same shape, >=0) is optional.
    """
    values: np.ndarray
    uncertainty: Optional[np.ndarray] = None
    meta: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.values = np.asarray(self.values, dtype=np.float64).reshape(-1)
        if self.uncertainty is not None:
            self.uncertainty = np.asarray(self.uncertainty, dtype=np.float64).reshape(-1)
            if self.uncertainty.shape != self.values.shape:
                raise ValueError("uncertainty must match values")

    @property
    def complete(self) -> bool:
        """True iff every state is scored (FluxPO availability rule)."""
        return bool(np.all(np.isfinite(self.values)))

    @property
    def coverage(self) -> float:
        return float(np.mean(np.isfinite(self.values))) if self.values.size else 0.0

    def deltas(self) -> np.ndarray:
        """d_t = Phi(s_{t+1}) - Phi(s_t), len T (NaN where either side missing)."""
        return np.diff(self.values)
