"""Noise injectors N(sigma) and placebo controls.

All wrappers take a base estimator and return PhiResults with the *same
availability* as the base (a NaN anywhere in the base stays NaN), so a
placebo never changes which trajectories fall back to outcome-only.

Noise (dose-response, Stage 3):
  StateNoise(sigma)      Phi~(s) = Phi(s) + sigma*delta_scale*z(key(s)); z is
                         a deterministic N(0,1) draw per (game, state key), so
                         the result is still a potential (cycle-safe).
  EventFlip(prec, rec)   detector-style errors on progress *events* (d>0):
                         keep each true event w.p. ``recall``, add false events
                         on non-events so the expected precision is ``precision``;
                         d~ = +unit on flagged turns, min(d,0) elsewhere, then
                         integrated.  Path-dependent: NOT cycle-safe, like E2.

Placebos (Section 6 of RESEARCH_DESIGN.md), all built from the base deltas d:
  shuffle        sum-preserving semantic shuffle: permute d within each
                 (group, outcome) stratum across trajectories (multiset and
                 stratum sum preserved, alignment destroyed);
  marginal       marginal-matched shuffle: permute d across the whole batch;
  chrono         chronological-turn: d~_it = mean_j d_jt (position only);
  noise          iid Gaussian with the batch mean/std of d;
  length         constant per-step d~ = mean(d) (pure length reward/penalty).
Placebo potentials are re-integrated from Phi(s_0): Phi~_{t+1} = Phi~_t + d~_t.
"""
from __future__ import annotations

import hashlib
from typing import Sequence

import numpy as np

from fluxpo.types import PhiResult, Trajectory

from .base import Estimator
from .group_based import abstract_keys, normalize_obs


def _seed(*parts) -> int:
    return int.from_bytes(hashlib.blake2b("|".join(map(str, parts)).encode(), digest_size=8).digest(), "little")


def _integrate(phi0: float, d: np.ndarray) -> np.ndarray:
    return np.concatenate([[phi0], phi0 + np.cumsum(d)])


class _Wrapper(Estimator):
    def __init__(self, base: Estimator):
        self.base = base
        self.delta_scale = base.delta_scale
        self.needs_group = base.needs_group
        self.goal_value = base.goal_value

    def phi(self, trace: Trajectory) -> PhiResult:
        return self.phi_group([trace])[0]


class StateNoise(_Wrapper):
    state_based = True

    def __init__(self, base: Estimator, sigma: float, key: str = "obs", seed: int = 0):
        super().__init__(base)
        self.sigma, self.key, self.seed = sigma, key, seed
        self.name = f"{base.name}+Nstate({sigma:g})"

    def _keys(self, t: Trajectory):
        if self.key == "obs":
            return [normalize_obs(o) for o in t.observations]
        return [repr(k) for k in abstract_keys(t)]

    def phi_group(self, group: Sequence[Trajectory]) -> list[PhiResult]:
        out = []
        for t, r in zip(group, self.base.phi_group(group)):
            z = np.array([np.random.default_rng(_seed(self.seed, t.group_id, k)).standard_normal()
                          for k in self._keys(t)])
            out.append(PhiResult(r.values + self.sigma * self.delta_scale * z, r.uncertainty,
                                 {**r.meta, "noise": "state", "sigma": self.sigma}))
        return out


class EventFlip(_Wrapper):
    """Batch-level: call ``phi_batch`` so precision/recall are calibrated over the batch."""
    state_based = False

    def __init__(self, base: Estimator, precision: float, recall: float, seed: int = 0):
        super().__init__(base)
        self.precision, self.recall, self.seed = precision, recall, seed
        self.name = f"{base.name}+Nflip(p={precision:g},r={recall:g})"

    def phi_batch(self, groups):
        base = [self.base.phi_group(g) for g in groups]
        deltas = [r.deltas() for rs in base for r in rs if r.complete]
        allg = np.concatenate(deltas) if deltas else np.zeros(0)
        P = int(np.sum(allg > 0))
        N = int(np.sum(allg <= 0))
        tp = self.recall * P
        fp = tp * (1 - self.precision) / max(self.precision, 1e-9)
        q = min(1.0, fp / N) if N else 0.0
        unit = self.delta_scale
        rng = np.random.default_rng(_seed(self.seed, "flip", len(allg)))
        out = []
        for rs in base:
            res = []
            for r in rs:
                if not r.complete:
                    res.append(r)
                    continue
                d = r.deltas()
                u = rng.random(len(d))
                flag = np.where(d > 0, u < self.recall, u < q)
                dn = np.where(flag, unit, np.minimum(d, 0.0))
                res.append(PhiResult(_integrate(r.values[0], dn), None,
                                     {**r.meta, "noise": "flip", "q_false": q}))
            out.append(res)
        return out

    def phi_group(self, group):
        return self.phi_batch([group])[0]


PLACEBOS = ("shuffle", "marginal", "chrono", "noise", "length")


class Placebo(_Wrapper):
    state_based = False

    def __init__(self, base: Estimator, kind: str, seed: int = 0):
        if kind not in PLACEBOS:
            raise ValueError(kind)
        super().__init__(base)
        self.kind, self.seed = kind, seed
        self.name = f"{base.name}~{kind}"

    def phi_group(self, group):
        return self.phi_batch([group])[0]

    def phi_batch(self, groups):
        groups = [list(g) for g in groups]
        base = [self.base.phi_group(g) for g in groups]
        rng = np.random.default_rng(_seed(self.seed, self.kind, *(g[0].group_id for g in groups if g)))
        D = [[r.deltas() if r.complete else None for r in rs] for rs in base]
        pooled = np.concatenate([d for ds in D for d in ds if d is not None]) if any(
            d is not None for ds in D for d in ds) else np.zeros(0)
        newD = [[None if d is None else d.copy() for d in ds] for ds in D]

        if self.kind == "shuffle":
            for gi, g in enumerate(groups):
                for outcome in (True, False):
                    idx = [i for i, t in enumerate(g) if t.success == outcome and D[gi][i] is not None]
                    if not idx:
                        continue
                    cells = [(i, k) for i in idx for k in range(len(D[gi][i]))]
                    vals = np.array([D[gi][i][k] for i, k in cells])
                    perm = rng.permutation(len(vals))
                    if len(idx) > 1:   # prefer donors from other trajectories
                        owner = np.array([i for i, _ in cells])
                        for _ in range(8):
                            if np.mean(owner[perm] != owner) >= 0.5:
                                break
                            perm = rng.permutation(len(vals))
                    for (i, k), v in zip(cells, vals[perm]):
                        newD[gi][i][k] = v
        elif self.kind == "marginal":
            perm = rng.permutation(pooled)
            pos = 0
            for ds in newD:
                for d in ds:
                    if d is not None:
                        d[:] = perm[pos:pos + len(d)]
                        pos += len(d)
        elif self.kind == "chrono":
            for gi, ds in enumerate(D):
                L = max((len(d) for d in ds if d is not None), default=0)
                sums, cnt = np.zeros(L), np.zeros(L)
                for d in ds:
                    if d is not None:
                        sums[:len(d)] += d
                        cnt[:len(d)] += 1
                mean_t = np.divide(sums, np.maximum(cnt, 1))
                for d in newD[gi]:
                    if d is not None:
                        d[:] = mean_t[:len(d)]
        elif self.kind == "noise":
            mu, sd = (float(pooled.mean()), float(pooled.std())) if pooled.size else (0.0, 0.0)
            for ds in newD:
                for d in ds:
                    if d is not None:
                        d[:] = rng.normal(mu, sd, size=len(d))
        elif self.kind == "length":
            mu = float(pooled.mean()) if pooled.size else 0.0
            for ds in newD:
                for d in ds:
                    if d is not None:
                        d[:] = mu

        out = []
        for rs, ds in zip(base, newD):
            out.append([r if d is None else PhiResult(_integrate(r.values[0], d), None,
                                                       {**r.meta, "placebo": self.kind})
                        for r, d in zip(rs, ds)])
        return out


class ErrorTypeNoise(_Wrapper):
    """Detector-style errors with separately controlled types (DECISIONS D6/N1).

    On the base deltas d (true progress events are d > 0):
      fn  - each true event is dropped (paid 0) with prob fn          (missed progress)
      fpi - each inert transition (d == 0) is paid +unit w.p. fpi      (ProGPO-style inert pay)
      fpb - each backward transition (d < 0) is paid +unit w.p. fpb    (BEACON-described-style)
    Non-flagged backward moves keep their negative delta.  Path-dependent (re-integrated).
    """
    state_based = False

    def __init__(self, base: Estimator, fn: float, fpi: float, fpb: float, seed: int = 0):
        super().__init__(base)
        self.fn, self.fpi, self.fpb, self.seed = fn, fpi, fpb, seed
        self.name = f"{base.name}+err({fn:g}/{fpi:g}/{fpb:g})"

    def phi_group(self, group):
        out = []
        unit = self.delta_scale
        for t, r in zip(group, self.base.phi_group(group)):
            if not r.complete:
                out.append(r)
                continue
            d = r.deltas()
            rng = np.random.default_rng(_seed(self.seed, "err", t.group_id, t.traj_id))
            u = rng.random(len(d))
            dn = d.copy()
            dn[(d > 0) & (u < self.fn)] = 0.0
            dn[(d == 0) & (u < self.fpi)] = unit
            dn[(d < 0) & (u < self.fpb)] = unit
            out.append(PhiResult(_integrate(r.values[0], dn), None, {**r.meta, "noise": "errtype"}))
        return out


class RunningMax(_Wrapper):
    """Coverage transform (TRCA-style, arXiv 2608.16156): Phi~_t = max_{k<=t} Phi_k.

    Progress is paid once per stage; leaving the target location (E3 drops back a stage) no longer produces negative
    deltas, and regaining a stage already reached pays nothing.  Not state-based (history-dependent)."""
    state_based = False

    def __init__(self, base: Estimator):
        super().__init__(base)
        self.name = f"{base.name}+max"

    def phi_group(self, group: Sequence[Trajectory]) -> list[PhiResult]:
        base = self.base.phi_group(group) if self.base.needs_group else [self.base.phi(t) for t in group]
        out = []
        for r in base:
            v = np.asarray(r.values, dtype=np.float64)
            if r.complete and v.size:
                v = np.maximum.accumulate(v)
            out.append(PhiResult(v, r.uncertainty, {**(r.meta or {}), "transform": "running_max"}))
        return out
