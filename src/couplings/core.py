"""Couplings: how a progress potential enters the per-turn advantage.

Input for one GRPO group (the G rollouts of one prompt): the trajectories and
one PhiResult per trajectory.  Output: a per-turn advantage array for every
trajectory (``A[i][t]`` for turn t = transition s_t -> s_{t+1}).

Shared conventions
  o_i        binary terminal outcome
  A_out      outcome advantage, one vote per trajectory:
             'mean' -> o_i - mean_j o_j          (success-failure gap = 1)
             'std'  -> (o_i - mean)/(std + eps)  (standard GRPO)
  d_it       Phi(s_{i,t+1}) - Phi(s_{i,t})
  p_it       bounded progress, |p| <= 1:
             'action' measure: d / H_g
             'token'  measure: L_g d / (H_g w_it), w = action tokens,
                      L_g = min w in the group  (FluxPO: every action's total
                      token-mean loss weight is proportional to d, so the
                      scalar process coefficient of any closed state cycle is
                      exactly zero under a global token-mean actor loss)
             H_g = max(delta_scale, max |d| over complete trajectories)
  Missing:   a trajectory with any NaN in Phi receives pure A_out (every
             coupling), and is excluded from all progress statistics.

Couplings (ids follow docs/RESEARCH_DESIGN.md section 4; C9/C4s are ours):
  C0 outcome only                         A = A_out
  C1 additive bounded (FluxPO)            A = A_out + beta p          (beta < 1/2)
  C2 tie-break only                       A = A_out + eta r_i, r_i = centred rank of
                                          net progress within the (group, outcome) class
  C3 multiplicative redistribution        A = A_out (1 + gamma p~), p~ trajectory-centred
  C4 confidence-weighted additive         C1 on a shrunk potential
                                          Phi~ = c Phi + (1-c) mean_group(Phi),
                                          c = 1/(1+(u/u0)^2) from the estimator's
                                          uncertainty (or a calibrated constant).
                                          Shrinking the *potential* (not the per-
                                          step weight) keeps C4 cycle-safe.
  C5 ProCredit-style reward-space         S = o + c Phi~_T, A_traj = z(S),
                                          G_t = o + c(Phi~_T - Phi~_t), A_turn = G - mean,
                                          A = A_traj + A_turn
  C6 Tev-style terminal potential         R = o + lambda clip(Phi~_T,0,1), A = norm(R)
  C7 GiGPO (reference implementation)     A = z(o) + omega z_anchor(gamma^(T-1-t) o)
  C8 hybrid                               uniform-outcome group -> C2, mixed -> C1(beta_mixed)
  C9 uniform-only additive (new)          uniform-outcome group -> C1, mixed -> C0
Phi~ (C5/C6) is the anchored potential: (Phi - Phi_0)/(goal - Phi_0), so
Phi~_0 = 0 and the goal state maps to 1 when the estimator declares a goal value.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional, Sequence

import numpy as np

from fluxpo.types import PhiResult, Trajectory

EPS = 1e-6


@dataclass
class CouplingOutput:
    advantages: list[np.ndarray]
    outcome_adv: list[np.ndarray]
    complete: list[bool]
    diagnostics: dict = field(default_factory=dict)

    @property
    def progress_term(self) -> list[np.ndarray]:
        return [a - b for a, b in zip(self.advantages, self.outcome_adv)]


# ------------------------------------------------------------------ helpers
def outcomes(group: Sequence[Trajectory]) -> np.ndarray:
    """Binary success, or a graded outcome in [0, 1] when extras['outcome'] is set (WebShop score arm)."""
    return np.array([float(t.extras["outcome"]) if "outcome" in t.extras else (1.0 if t.success else 0.0)
                     for t in group])


def outcome_advantage(group: Sequence[Trajectory], norm: str = "mean") -> np.ndarray:
    o = outcomes(group)
    a = o - o.mean()
    if norm == "std":
        a = a / (o.std() + EPS)
    elif norm != "mean":
        raise ValueError(norm)
    return a


def group_kind(group: Sequence[Trajectory]) -> str:
    o = outcomes(group)
    if o.max() == 0:
        return "all_fail"
    if o.min() == 1:
        return "all_success"
    return "mixed"


def bounded_progress(group, phis, delta_scale: float, measure: str = "action"):
    """Return (p list, complete list). |p| <= 1; zeros for incomplete trajectories."""
    complete = [bool(r.complete) for r in phis]
    ds = [r.deltas() if c else None for r, c in zip(phis, complete)]
    absmax = max((np.max(np.abs(d)) for d in ds if d is not None and d.size), default=0.0)
    H = max(float(delta_scale), float(absmax), EPS)
    ps = []
    if measure == "action":
        for t, d in zip(group, ds):
            ps.append(np.zeros(t.T) if d is None else d / H)
    elif measure == "token":
        ws = []
        for t, d in zip(group, ds):
            if d is not None:
                if t.action_tokens is None:
                    raise ValueError("token measure needs action_tokens")
                w = np.asarray(t.action_tokens, dtype=np.float64)
                if np.any(w <= 0):
                    raise ValueError("action token counts must be positive")
                ws.append(w)
        L = min((w.min() for w in ws if w.size), default=1.0)
        for t, d in zip(group, ds):
            if d is None:
                ps.append(np.zeros(t.T))
            else:
                w = np.asarray(t.action_tokens, dtype=np.float64)
                ps.append(L * d / (H * w))
    else:
        raise ValueError(measure)
    return ps, complete


def anchored_potential(group, phis, goal_value: Optional[float], delta_scale: float):
    """Phi~ with Phi~(s_0)=0 and Phi~(goal)=1 (zeros for incomplete trajectories)."""
    out, complete = [], []
    rng = 0.0
    for r in phis:
        if r.complete and r.values.size:
            rng = max(rng, float(np.max(np.abs(r.values - r.values[0]))))
    for t, r in zip(group, phis):
        if not r.complete:
            out.append(np.zeros(t.T + 1)); complete.append(False); continue
        v = r.values
        if goal_value is not None and goal_value - v[0] > EPS:
            scale = goal_value - v[0]
        else:
            scale = max(rng, delta_scale, EPS)
        out.append((v - v[0]) / scale)
        complete.append(True)
    return out, complete


def _broadcast(group, per_traj) -> list[np.ndarray]:
    return [np.full(t.T, float(a)) for t, a in zip(group, per_traj)]


def centred_rank(x: np.ndarray) -> np.ndarray:
    """Average-tie ranks mapped to [-1, 1], mean zero; zeros when n<2 or all equal."""
    n = len(x)
    if n < 2 or np.allclose(x, x[0]):
        return np.zeros(n)
    order = np.argsort(x, kind="mergesort")
    ranks = np.empty(n)
    i = 0
    xs = x[order]
    while i < n:
        j = i
        while j + 1 < n and xs[j + 1] == xs[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2.0
        i = j + 1
    return (ranks - (n - 1) / 2.0) / ((n - 1) / 2.0)


# ------------------------------------------------------------------ couplings
class Coupling:
    name = "C?"
    #: preserves 'every success turn > every failure turn' in mixed groups
    order_preserving = True
    #: progress term sums to zero over any closed state cycle (for state-based Phi)
    cycle_safe = True
    #: False for couplings that ignore Phi (C0, C7): no missing-estimate fallback needed
    uses_phi = True

    def __init__(self, outcome_norm: str = "mean", **kw):
        self.outcome_norm = outcome_norm
        self.kw = kw

    def __call__(self, group: Sequence[Trajectory], phis: Sequence[PhiResult],
                 delta_scale: float = 1.0, goal_value: Optional[float] = None) -> CouplingOutput:
        group = list(group)
        phis = list(phis)
        if len(group) != len(phis):
            raise ValueError("one PhiResult per trajectory")
        for t, r in zip(group, phis):
            if r.values.shape[0] != t.T + 1:
                raise ValueError(f"{t.traj_id}: phi has {r.values.shape[0]} values, need {t.T + 1}")
        a_out = outcome_advantage(group, self.outcome_norm)
        base = _broadcast(group, a_out)
        adv, _, diag = self.compute(group, phis, a_out, delta_scale, goal_value)
        complete = [bool(r.complete) for r in phis]
        # missing-estimate fallback is enforced here for every Phi-using coupling
        if self.uses_phi:
            adv = [a if c else b.copy() for a, b, c in zip(adv, base, complete)]
        diag = {"group_kind": group_kind(group), "complete_rate": float(np.mean(complete)), **diag}
        return CouplingOutput(adv, base, complete, diag)

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        raise NotImplementedError


class C0(Coupling):
    name = "C0"
    uses_phi = False

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        return _broadcast(group, a_out), [True] * len(group), {}


class C1(Coupling):
    """FluxPO additive bounded."""
    name = "C1"

    def __init__(self, beta: float = 0.25, measure: str = "token", **kw):
        super().__init__(**kw)
        self.beta, self.measure = beta, measure
        self.order_preserving = beta < 0.5 and self.outcome_norm == "mean"

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        ps, complete = bounded_progress(group, phis, delta_scale, self.measure)
        adv = [a + self.beta * p for a, p in zip(_broadcast(group, a_out), ps)]
        return adv, complete, {}


class C2(Coupling):
    """Tie-break only: progress ranks trajectories *within* an outcome class."""
    name = "C2"

    def __init__(self, eta: float = 0.25, score: str = "net", **kw):
        super().__init__(**kw)
        self.eta, self.score = eta, score
        self.order_preserving = eta < 0.5 and self.outcome_norm == "mean"

    def traj_scores(self, phis):
        if self.score == "net":           # telescoped: cycle-safe
            return np.array([r.values[-1] - r.values[0] if r.complete else np.nan for r in phis])
        if self.score == "max":           # best potential reached (not cycle-safe, but farming-proof)
            return np.array([np.max(r.values) - r.values[0] if r.complete else np.nan for r in phis])
        raise ValueError(self.score)

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        o = outcomes(group)
        s = self.traj_scores(phis)
        r = np.zeros(len(group))
        complete = [bool(p.complete) for p in phis]
        for cls in (0.0, 1.0):
            idx = [i for i in range(len(group)) if o[i] == cls and complete[i]]
            if len(idx) >= 2:
                r[idx] = centred_rank(s[idx])
        adv = _broadcast(group, a_out + self.eta * r)
        return adv, complete, {"tiebreak_active": float(np.mean(r != 0))}


class C3(Coupling):
    """Multiplicative redistribution within each trajectory; sign of A_out kept."""
    name = "C3"

    def __init__(self, gamma: float = 0.5, measure: str = "action", **kw):
        super().__init__(**kw)
        self.gamma, self.measure = gamma, measure

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        ps, complete = bounded_progress(group, phis, delta_scale, "action")
        adv = []
        for t, p, a, c in zip(group, ps, a_out, complete):
            if not c or t.T == 0:
                adv.append(np.full(t.T, a)); continue
            pt = p - p.mean()
            w = np.clip(1.0 + self.gamma * pt, 0.05, 1.95)
            w = w / w.mean()
            adv.append(a * w)
        return adv, complete, {}


class C4(Coupling):
    """Confidence-weighted additive, implemented as potential shrinkage."""
    name = "C4"

    def __init__(self, beta: float = 0.25, u0: Optional[float] = None, c_const: float = 1.0,
                 measure: str = "token", **kw):
        super().__init__(**kw)
        self.beta, self.u0, self.c_const, self.measure = beta, u0, c_const, measure
        self.order_preserving = beta < 0.5 and self.outcome_norm == "mean"

    def shrink(self, phis, delta_scale):
        comp = [r for r in phis if r.complete]
        mean = float(np.mean(np.concatenate([r.values for r in comp]))) if comp else 0.0
        u0 = self.u0 if self.u0 is not None else delta_scale
        out, cs = [], []
        for r in phis:
            if r.uncertainty is not None and np.all(np.isfinite(r.uncertainty)):
                c = 1.0 / (1.0 + (r.uncertainty / max(u0, EPS)) ** 2)
            else:
                c = np.full_like(r.values, self.c_const)
            cs.append(c)
            out.append(PhiResult(c * r.values + (1 - c) * mean, None, r.meta))
        return out, cs

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        shr, cs = self.shrink(phis, delta_scale)
        ps, complete = bounded_progress(group, shr, delta_scale, self.measure)
        adv = [a + self.beta * p for a, p in zip(_broadcast(group, a_out), ps)]
        cc = [c for c, ok in zip(cs, complete) if ok]
        return adv, complete, {"confidence_mean": float(np.mean(np.concatenate(cc))) if cc else None}


class C5(Coupling):
    """ProCredit-style: turn-level return-to-go of c * dPhi in reward space."""
    name = "C5"
    order_preserving = False
    cycle_safe = False

    def __init__(self, c: float = 0.5, **kw):
        kw.setdefault("outcome_norm", "std")
        super().__init__(**kw)
        self.c = c

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        phin, complete = anchored_potential(group, phis, goal_value, delta_scale)
        o = outcomes(group)
        S = np.array([oi + self.c * v[-1] for oi, v in zip(o, phin)])
        a_traj = (S - S.mean()) / (S.std() + EPS)
        G = [oi + self.c * (v[-1] - v[:-1]) for oi, v in zip(o, phin)]
        allG = np.concatenate([g for g in G if g.size]) if any(g.size for g in G) else np.zeros(1)
        adv = [a + (g - allG.mean()) for a, g in zip(a_traj, G)]
        # incomplete trajectories: fall back handled by caller (pure A_out)
        return adv, complete, {}


class C6(Coupling):
    """Tev-style terminal potential in reward space."""
    name = "C6"
    order_preserving = True   # every success scores >= 1 > any failure (lambda < 1)
    cycle_safe = True

    def __init__(self, lam: float = 0.25, **kw):
        kw.setdefault("outcome_norm", "std")
        super().__init__(**kw)
        self.lam = lam

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        phin, complete = anchored_potential(group, phis, goal_value, delta_scale)
        o = outcomes(group)
        R = np.array([oi + self.lam * np.clip(v[-1], 0.0, 1.0) for oi, v in zip(o, phin)])
        a = R - R.mean()
        if self.outcome_norm == "std":
            a = a / (R.std() + EPS)
        return _broadcast(group, a), complete, {}


class C7(Coupling):
    """GiGPO reference implementation (episode + anchor-state step advantage)."""
    name = "C7"
    order_preserving = False
    cycle_safe = False
    uses_phi = False

    def __init__(self, omega: float = 1.0, gamma: float = 0.95, **kw):
        kw.setdefault("outcome_norm", "std")
        super().__init__(**kw)
        self.omega, self.gamma = omega, gamma

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        from estimators.group_based import normalize_obs
        o = outcomes(group)
        rets, keys = [], []
        for t, oi in zip(group, o):
            T = t.T
            rets.append(oi * self.gamma ** (T - 1 - np.arange(T)))
            keys.append([normalize_obs(x) for x in t.observations[:-1]])
        buckets: dict = {}
        for i, ks in enumerate(keys):
            for k, key in enumerate(ks):
                buckets.setdefault(key, []).append((i, k))
        step = [np.zeros(t.T) for t in group]
        for cells in buckets.values():
            if len(cells) < 2:
                continue
            v = np.array([rets[i][k] for i, k in cells])
            z = (v - v.mean()) / (v.std() + EPS)
            for (i, k), zz in zip(cells, z):
                step[i][k] = zz
        adv = [a + self.omega * s for a, s in zip(_broadcast(group, a_out), step)]
        return adv, [True] * len(group), {}


class C8(Coupling):
    """Hybrid: tie-break in uniform-outcome groups, small additive in mixed groups."""
    name = "C8"

    def __init__(self, eta: float = 0.25, beta_mixed: float = 0.1, measure: str = "token", **kw):
        super().__init__(**kw)
        self.c2 = C2(eta=eta, outcome_norm=self.outcome_norm)
        self.c1 = C1(beta=beta_mixed, measure=measure, outcome_norm=self.outcome_norm)
        self.order_preserving = self.c2.order_preserving and self.c1.order_preserving

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        sub = self.c2 if group_kind(group) != "mixed" else self.c1
        return sub.compute(group, phis, a_out, delta_scale, goal_value)


class C9(Coupling):
    """Additive progress only where outcome carries no signal (uniform groups)."""
    name = "C9"

    def __init__(self, beta: float = 0.25, measure: str = "token", **kw):
        super().__init__(**kw)
        self.c1 = C1(beta=beta, measure=measure, outcome_norm=self.outcome_norm)

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        if group_kind(group) == "mixed":
            return _broadcast(group, a_out), [True] * len(group), {}
        return self.c1.compute(group, phis, a_out, delta_scale, goal_value)


REGISTRY = {c.name: c for c in (C0, C1, C2, C3, C4, C5, C6, C7, C8, C9)}


def make_coupling(name: str, **kw) -> Coupling:
    return REGISTRY[name](**kw)


# ------------------------------------------------------------------ diagnostics
def success_failure_margin(group, adv) -> Optional[float]:
    """min over success turns minus max over failure turns (mixed groups only)."""
    s = [a for t, a in zip(group, adv) if t.success and a.size]
    f = [a for t, a in zip(group, adv) if not t.success and a.size]
    if not s or not f:
        return None
    return float(min(x.min() for x in s) - max(x.max() for x in f))


def batch_diagnostics(groups, outputs: Sequence[CouplingOutput]) -> dict:
    """Per group-kind contribution of the progress term and other dynamics proxies."""
    by_kind: dict = {"all_fail": [], "mixed": [], "all_success": []}
    zero_adv, n_adv, margins = 0, 0, []
    out_mag, prog_mag = [], []
    for g, o in zip(groups, outputs):
        kind = o.diagnostics["group_kind"]
        pt = np.concatenate(o.progress_term) if o.progress_term else np.zeros(0)
        by_kind[kind].append(float(np.mean(np.abs(pt))) if pt.size else 0.0)
        A = np.concatenate(o.advantages) if o.advantages else np.zeros(0)
        zero_adv += int(np.sum(np.abs(A) < 1e-9)); n_adv += A.size
        out_mag.append(np.mean(np.abs(np.concatenate(o.outcome_adv)))) if A.size else None
        prog_mag.append(np.mean(np.abs(pt))) if pt.size else None
        m = success_failure_margin(g, o.advantages)
        if m is not None:
            margins.append(m)
    n = sum(len(v) for v in by_kind.values())
    cdiag: dict = {}                      # coupling-internal quantities (gates, routing shares, graph coverage...)
    for o in outputs:
        for k, v in o.diagnostics.items():
            if k not in ("group_kind", "complete_rate") and isinstance(v, (int, float)) and np.isfinite(v):
                cdiag.setdefault(k, []).append(float(v))
    return {
        "coupling_diag": {k: float(np.mean(v)) for k, v in cdiag.items()},
        "frac_groups": {k: len(v) / max(n, 1) for k, v in by_kind.items()},
        "progress_abs_mean_by_kind": {k: (float(np.mean(v)) if v else None) for k, v in by_kind.items()},
        "zero_advantage_rate": zero_adv / max(n_adv, 1),
        "progress_to_outcome_ratio": float(np.mean(prog_mag) / max(np.mean(out_mag), EPS)) if out_mag else None,
        "min_success_failure_margin": float(min(margins)) if margins else None,
        "complete_rate": float(np.mean([np.mean(o.complete) for o in outputs])) if outputs else None,
    }
