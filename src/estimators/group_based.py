"""Estimators that need the sibling rollouts of the same prompt.

E4  Hindsight distance.  For every successful sibling (plus an optional replay
    buffer of earlier successes on the same game), each visited abstract state
    key gets "steps remaining to success"; Phi(s) = -min remaining / H.
    States never visited by a success are unscored (NaN) unless
    ``fill='floor'``, which assigns -1 with uncertainty 1.
E5  Group Monte-Carlo state value (GiGPO/PGPO direction).  Phi(s) = success
    rate of the rollouts in the group that pass through anchor(s).  Always
    defined for visited states, but identically 0 in all-fail groups.
"""
from __future__ import annotations

import re
from collections import defaultdict
from typing import Optional, Sequence

import numpy as np

from fluxpo.alfworld_text import parse_goal, state_trace
from fluxpo.types import PhiResult, Trajectory

from .base import Estimator, nan_result


def normalize_obs(obs: str) -> str:
    """GiGPO-style anchor: whitespace/case-normalised observation text."""
    return re.sub(r"\s+", " ", (obs or "").strip().lower())


def abstract_keys(trace: Trajectory, include_location: bool = True) -> list[tuple]:
    goal = parse_goal(trace.task) or parse_goal(trace.observations[0])
    return [st.key(goal, include_location) for st in state_trace(trace.observations)]


class HindsightDistance(Estimator):
    name = "E4"
    goal_value = 0.0
    state_based = True
    needs_group = True

    def __init__(self, horizon: int = 50, fill: Optional[str] = None,
                 include_location: bool = True, use_buffer: bool = True,
                 buffer_per_game: int = 8):
        self.H = float(horizon)
        self.delta_scale = 1.0 / horizon
        self.fill = fill
        self.include_location = include_location
        self.use_buffer = use_buffer
        self.buffer_per_game = buffer_per_game
        self._buffer: dict[str, list[list[tuple]]] = defaultdict(list)  # game -> list of key sequences

    def _table(self, success_keyseqs: Sequence[Sequence[tuple]]) -> dict[tuple, int]:
        table: dict[tuple, int] = {}
        for keys in success_keyseqs:
            T = len(keys) - 1
            for k, key in enumerate(keys):
                rem = T - k
                if key not in table or rem < table[key]:
                    table[key] = rem
        return table

    def remember(self, group: Sequence[Trajectory]) -> None:
        """Add the group's successes to the per-game replay buffer."""
        for t in group:
            if t.success:
                buf = self._buffer[t.group_id]
                buf.append(abstract_keys(t, self.include_location))
                del buf[:-self.buffer_per_game]

    def phi_group(self, group: Sequence[Trajectory]) -> list[PhiResult]:
        keyseqs = [abstract_keys(t, self.include_location) for t in group]
        succ = [ks for ks, t in zip(keyseqs, group) if t.success]
        if self.use_buffer and group:
            succ = succ + list(self._buffer.get(group[0].group_id, []))
        table = self._table(succ)
        out = []
        for ks, t in zip(keyseqs, group):
            vals = np.full(len(ks), np.nan)
            unc = np.zeros(len(ks))
            for k, key in enumerate(ks):
                if key in table:
                    vals[k] = -table[key] / self.H
                elif self.fill == "floor":
                    vals[k] = -1.0
                    unc[k] = 1.0
            out.append(PhiResult(vals, unc if self.fill else None,
                                 {"n_success_sources": len(succ)}))
        return out

    def phi(self, trace: Trajectory) -> PhiResult:
        return self.phi_group([trace])[0]


class GroupMonteCarlo(Estimator):
    name = "E5"
    goal_value = 1.0
    state_based = True
    needs_group = True
    delta_scale = 0.25

    def __init__(self, anchor: str = "obs", leave_one_out: bool = False):
        if anchor not in ("obs", "abstract"):
            raise ValueError(anchor)
        self.anchor = anchor
        self.loo = leave_one_out

    def _keys(self, t: Trajectory) -> list:
        if self.anchor == "obs":
            # first observation contains the room description + task: shared by all siblings
            return [normalize_obs(o) for o in t.observations]
        return abstract_keys(t, True)

    def phi_group(self, group: Sequence[Trajectory]) -> list[PhiResult]:
        keyseqs = [self._keys(t) for t in group]
        visits: dict = defaultdict(set)   # key -> set of trajectory indices visiting it
        for i, ks in enumerate(keyseqs):
            for key in ks:
                visits[key].add(i)
        out = []
        for i, ks in enumerate(keyseqs):
            vals = np.full(len(ks), np.nan)
            unc = np.full(len(ks), np.nan)
            for k, key in enumerate(ks):
                idx = visits[key] - ({i} if self.loo else set())
                if idx:
                    s = np.array([group[j].success for j in idx], dtype=np.float64)
                    vals[k] = s.mean()
                    # binomial standard error with a Jeffreys-style floor
                    n = len(s)
                    p = (s.sum() + 0.5) / (n + 1.0)
                    unc[k] = np.sqrt(p * (1 - p) / n)
            out.append(PhiResult(vals, unc, {}))
        return out

    def phi(self, trace: Trajectory) -> PhiResult:
        return self.phi_group([trace])[0]
