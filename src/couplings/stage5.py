"""Stage 5 couplings (shared/specs/STAGE5_PLAN_v1.md): 2025-26 credit-assignment baselines re-implemented from the
papers' equations, and our fusions on top of them.  Same interface as couplings.core: one GRPO group (the G rollouts
of one prompt) + one PhiResult per trajectory -> per-turn advantages.

Shared pieces
  state key    exact env-state hash (extras['state_hash'], len T+1) when present, else the normalised observation.
  anchor key   GiGPO anchor = normalised observation text of s_t (as verl-agent / couplings.core.C7).
  A^E          episode advantage z(o) over the group (GRPO 'std' normalisation).
  A^S          GiGPO step advantage: discounted return g_t = gamma^(T-1-t) o, z-scored within each anchor group;
               singleton anchor groups get 0 (or, for GACA, are normalised against the prompt group's step returns).
  NLL_t        mean token negative log-likelihood of action a_t under the rollout (old) policy, extras['nll'].

Baselines ("-style" = our reading where the paper leaves a constant unspecified; all such constants are kwargs)
  GRAFT   arXiv 2609.28963. Rollouts merged into a graph over state keys; empirical transition probabilities;
          V(success terminal)=1, other sinks V=0; Gauss-Seidel Bellman iteration V(u)=sum_v P(v|u) gamma V(v);
          delta(u,v)=gamma V(v)-V(u); graph GAE A_t = delta_t + sum_k (gamma lam)^k mean{delta(e): e reachable from
          a_t in exactly k hops}; normalised over the distinct outgoing edges of node s_t (singleton: mean 0,
          std |A|).  gamma=.99, lam=.95.  Paper uses only the step advantage (episode_w=0 default).
  GACA    arXiv 2609.12424. c_t = NLL_t / mean_traj NLL; lambda_t = min(lam0 (1 + alpha c_t), 1);
          A = (1-lambda_t) A^E + lambda_t A^S.  lam0=alpha=.5, gamma=.95.
  MVPO    arXiv 2609.37111 (-style). A = A^E + omega A^route; A^route = A^S where the anchor group is informative
          (n>1, std>eps_r), kappa * z(A^pot) where it is degenerate (n>1, std<=eps_r), 0 for singletons.
          Region potential Phi(c) = mean milestone progress (E3 stage, in [0,1]) - delta * loop fraction (appendix A.3
          form without the recovery term), shrunk to the mean by eta = n/(n+lam_cnt); A^pot_t = gamma Phi(c_t+1) -
          Phi(c_t).  kappa = clip(1 - g, kappa_min, 1), g = clip((EMA batch success - s0)/(1 - s0), 0, 1).
          omega=.5, gamma=.95, delta=.2, kappa_min=.05; lam_cnt=2 and eps_r=1e-6 are ours (not in the text).
  TRCA    arXiv 2608.16156 (-style). Rubric items = E3 stages (+ an invalid-action item).  Coverage = running max
          of the stage fraction; breakthrough r^B_t = r (cov_{t+1} - cov_t); foundational r^F_t = r stage_{t+1} -
          r_inval invalid_t; r_t = (1-lam) r^F + lam r^B; R_t = sum_k gamma^(k-t) (env_k + r_k); A^S z-scored in
          anchor groups (0 if std=0); A^E = z(o), 0 if the group has no success; A = A^E + A^S.
          lam=.8, gamma=.95; the rubric weight r=.5 and r_inval=.1 are ours (not in the text).

Our fusions (N1-N6 in the plan; N3 = native GiGPO + E3 C1 + TMN lives in fluxpo_verl.patches)
  GRAFT-E3 (GRAFT, prior_kappa>0)  failure sinks carry kappa * Phi_E3(sink) instead of 0, so Bellman values exist in
           all-fail groups (65-72% of groups at 1.5B), where every grouping method is otherwise silent.
  C1g      GACA-gated FluxPO: A = A_out + beta g_t p_t, g_t = clip(c_t, 0, 2).  beta < 1/4 keeps outcome order.
  C1L      FluxPO + anti-loop: A = A_out + beta p_t - kappa (l_t - mean_group l), l_t = 1[s_t+1 already visited in
           this trajectory].  Centred within the group, so it redistributes credit away from looping steps instead of
           shifting every step (late in training ~80% of transitions revisit a state).  beta + kappa < 1/2 keeps
           outcome order.  Tests whether C5/C6's gain is anti-looping pressure (Stage 2).
  C6C1     Tev terminal potential (C6) + FluxPO per-step term (C1).
  (E3+max) is an estimator transform (estimators.perturb.RunningMax), used with C1.
"""
from __future__ import annotations

from typing import Optional, Sequence

import numpy as np

from fluxpo.types import PhiResult, Trajectory

from .core import EPS, REGISTRY, C1, C6, Coupling, _broadcast, bounded_progress, outcomes


def _norm_obs(obs: str) -> str:
    from estimators.group_based import normalize_obs
    return normalize_obs(obs)


def state_keys(t: Trajectory) -> list[str]:
    sh = t.extras.get("state_hash")
    if sh is not None and len(sh) == t.T + 1:
        return [str(x) for x in sh]
    return [_norm_obs(o) for o in t.observations]


def anchor_keys(t: Trajectory) -> list[str]:
    return [_norm_obs(o) for o in t.observations[:-1]]


def episode_adv(group) -> np.ndarray:
    o = outcomes(group)
    return (o - o.mean()) / (o.std() + EPS)


def gigpo_step(group, gamma: float = 0.95, singleton: str = "zero", rets=None):
    """GiGPO anchor-state step advantage.  Returns (A^S, anchor-group size n, anchor-group std of returns)."""
    o = outcomes(group)
    if rets is None:
        rets = [oi * gamma ** (t.T - 1 - np.arange(t.T)) for t, oi in zip(group, o)]
    allv = np.concatenate([r for r in rets if r.size]) if any(r.size for r in rets) else np.zeros(1)
    buckets: dict = {}
    for i, t in enumerate(group):
        for k, key in enumerate(anchor_keys(t)):
            buckets.setdefault(key, []).append((i, k))
    step = [np.zeros(t.T) for t in group]
    n = [np.zeros(t.T, dtype=int) for t in group]
    sd = [np.zeros(t.T) for t in group]
    for cells in buckets.values():
        v = np.array([rets[i][k] for i, k in cells])
        if len(cells) >= 2:
            z = (v - v.mean()) / (v.std() + EPS)
            s = float(v.std())
        elif singleton == "prompt":
            z = (v - allv.mean()) / (allv.std() + EPS)
            s = 0.0
        else:
            z = np.zeros(1)
            s = 0.0
        for (i, k), zz in zip(cells, z):
            step[i][k] = zz
            n[i][k] = len(cells)
            sd[i][k] = s
    return step, n, sd


def _nll(t: Trajectory) -> np.ndarray:
    h = t.extras.get("nll")
    if h is None or len(h) != t.T:
        return np.ones(t.T)
    h = np.asarray(h, dtype=np.float64)
    return np.where(np.isfinite(h), h, np.nanmean(h) if np.any(np.isfinite(h)) else 1.0)


def criticality(t: Trajectory) -> np.ndarray:
    """GACA c_t = NLL_t / mean over the trajectory (1 everywhere if NLL is unavailable)."""
    h = _nll(t)
    m = float(np.mean(h)) if h.size else 1.0
    return h / max(m, EPS)


def _phi01(r: PhiResult, goal_value: Optional[float]) -> Optional[np.ndarray]:
    """Potential in [0, 1] (E3 / E1 normalised by its goal value); None if incomplete."""
    if not r.complete:
        return None
    v = np.asarray(r.values, dtype=np.float64)
    if goal_value is not None and goal_value > 0:
        return np.clip(v / goal_value, 0.0, 1.0)
    lo, hi = float(np.min(v)), float(np.max(v))
    return (v - lo) / (hi - lo) if hi - lo > EPS else np.zeros_like(v)


# ------------------------------------------------------------------ GRAFT / GRAFT-E3
class GRAFT(Coupling):
    name = "GRAFT"
    order_preserving = False
    cycle_safe = False
    uses_phi = False

    def __init__(self, gamma: float = 0.99, lam: float = 0.95, prior_kappa: float = 0.0, episode_w: float = 0.0,
                 tol: float = 1e-8, **kw):
        kw.setdefault("outcome_norm", "std")
        super().__init__(**kw)
        self.gamma, self.lam, self.prior_kappa, self.episode_w, self.tol = gamma, lam, prior_kappa, episode_w, tol
        if prior_kappa > 0:
            self.name = "GRAFT-E3"

    def values(self, group, phis, goal_value):
        keys = [state_keys(t) for t in group]
        idx: dict = {}
        for ks in keys:
            for k in ks:
                idx.setdefault(k, len(idx))
        N = len(idx)
        succ_count = [dict() for _ in range(N)]
        for ks in keys:
            for a, b in zip(ks[:-1], ks[1:]):
                u, v = idx[a], idx[b]
                succ_count[u][v] = succ_count[u].get(v, 0) + 1
        sink_val = np.zeros(N)
        is_sink = np.array([len(s) == 0 for s in succ_count])
        if self.prior_kappa > 0:                       # failure sinks carry the stage prior (GRAFT-E3)
            pv = np.zeros(N); pn = np.zeros(N)
            for ks, r in zip(keys, phis):
                p = _phi01(r, goal_value)
                if p is None:
                    continue
                for k, x in zip(ks, p):
                    pv[idx[k]] += x; pn[idx[k]] += 1
            prior = np.where(pn > 0, pv / np.maximum(pn, 1), 0.0)
            sink_val = np.where(is_sink, self.prior_kappa * prior, 0.0)
        for t, ks in zip(group, keys):                 # success terminals: absorbing, V = R = 1
            if t.success:
                u = idx[ks[-1]]
                is_sink[u] = True
                sink_val[u] = 1.0
                succ_count[u] = {}
        V = sink_val.copy()
        probs = [{v: c / sum(s.values()) for v, c in s.items()} if s else {} for s in succ_count]
        kmax = int(np.ceil(np.log(self.tol) / np.log(self.gamma))) + 50
        for _ in range(kmax):
            diff = 0.0
            for u in range(N):
                if is_sink[u]:
                    continue
                new = self.gamma * sum(p * V[v] for v, p in probs[u].items())
                diff = max(diff, abs(new - V[u]))
                V[u] = new
            if diff < self.tol:
                break
        return keys, idx, V, probs

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        keys, idx, V, probs = self.values(group, phis, goal_value)
        g, gl = self.gamma, self.gamma * self.lam
        delta = lambda u, v: g * V[v] - V[u]
        Tmax = max((t.T for t in group), default=0)
        cache: dict = {}

        def hop_means(v):                              # mean delta over edges reachable in exactly k hops from node v
            if v in cache:
                return cache[v]
            out, frontier = [], {v}
            for _ in range(Tmax):
                edges = [(u, w) for u in frontier for w in probs[u]]
                if not edges:
                    break
                out.append(float(np.mean([delta(u, w) for u, w in edges])))
                frontier = {w for _, w in edges}
            cache[v] = out
            return out

        edge_A: dict = {}
        for ks in keys:
            for a, b in zip(ks[:-1], ks[1:]):
                u, v = idx[a], idx[b]
                if (u, v) in edge_A:
                    continue
                hm = hop_means(v)
                edge_A[(u, v)] = delta(u, v) + sum(gl ** (k + 1) * m for k, m in enumerate(hm))
        out_edges: dict = {}
        for (u, v), A in edge_A.items():
            out_edges.setdefault(u, []).append(A)
        norm = {}
        for (u, v), A in edge_A.items():
            sib = np.array(out_edges[u])
            if len(sib) >= 2:
                norm[(u, v)] = (A - sib.mean()) / (sib.std() + EPS)
            else:
                norm[(u, v)] = A / (abs(A) + EPS) if abs(A) > EPS else 0.0
        adv = []
        for ks, ae in zip(keys, episode_adv(group)):
            a = np.array([norm[(idx[x], idx[y])] for x, y in zip(ks[:-1], ks[1:])])
            adv.append(a + self.episode_w * ae)
        reach = float(np.mean(V > 1e-9)) if V.size else 0.0
        return adv, [True] * len(group), {"graft_nodes": float(len(idx)), "graft_value_coverage": reach}


# ------------------------------------------------------------------ GACA
class GACA(Coupling):
    name = "GACA"
    order_preserving = False
    cycle_safe = False
    uses_phi = False

    def __init__(self, lam0: float = 0.5, alpha: float = 0.5, gamma: float = 0.95, **kw):
        kw.setdefault("outcome_norm", "std")
        super().__init__(**kw)
        self.lam0, self.alpha, self.gamma = lam0, alpha, gamma

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        aE = episode_adv(group)
        step, _, _ = gigpo_step(group, self.gamma, singleton="prompt")
        adv, lams = [], []
        for t, ae, s in zip(group, aE, step):
            lam = np.minimum(self.lam0 * (1.0 + self.alpha * criticality(t)), 1.0)
            lams.append(lam)
            adv.append((1.0 - lam) * ae + lam * s)
        L = np.concatenate(lams) if lams else np.zeros(1)
        return adv, [True] * len(group), {"gaca_lambda_mean": float(L.mean()), "gaca_lambda_at_cap": float(np.mean(L >= 1.0))}


# ------------------------------------------------------------------ MVPO-style

class MVPO(Coupling):
    name = "MVPO"
    order_preserving = False
    cycle_safe = False

    def __init__(self, omega: float = 0.5, gamma: float = 0.95, delta: float = 0.2, lam_cnt: float = 2.0,
                 eps_r: float = 1e-6, kappa_min: float = 0.05, ema: float = 0.9, **kw):
        kw.setdefault("outcome_norm", "std")
        super().__init__(**kw)
        self.omega, self.gamma, self.delta, self.lam_cnt = omega, gamma, delta, lam_cnt
        self.eps_r, self.kappa_min, self.ema = eps_r, kappa_min, ema
        self.s_ema: Optional[float] = None
        self.s0: Optional[float] = None

    def begin_batch(self, groups):
        s = float(np.mean([t.success for g in groups for t in g])) if groups else 0.0
        self.s_ema = s if self.s_ema is None else self.ema * self.s_ema + (1 - self.ema) * s
        if self.s0 is None:
            self.s0 = self.s_ema

    def kappa(self) -> float:
        if self.s_ema is None or self.s0 is None:
            return 1.0
        g = float(np.clip((self.s_ema - self.s0) / (1 - self.s0 + EPS), 0.0, 1.0))
        return float(np.clip(1.0 - g, self.kappa_min, 1.0))

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        aE = episode_adv(group)
        step, n, sd = gigpo_step(group, self.gamma, singleton="zero")
        # region potential over anchor keys (all states s_0..s_T)
        stats: dict = {}
        regions = []
        for t, r in zip(group, phis):
            p = _phi01(r, goal_value)
            ks = [_norm_obs(o) for o in t.observations]
            sk = state_keys(t)
            regions.append(ks)
            seen = set()
            for j, (k, s) in enumerate(zip(ks, sk)):
                st = stats.setdefault(k, [0.0, 0, 0])
                st[0] += 0.0 if p is None else float(p[j])
                st[1] += 1
                st[2] += int(s in seen)
                seen.add(s)
        raw = {k: (v[0] / v[1]) - self.delta * (v[2] / v[1]) for k, v in stats.items()}
        mean_phi = float(np.mean(list(raw.values()))) if raw else 0.0
        shr = {k: (stats[k][1] / (stats[k][1] + self.lam_cnt)) * raw[k]
               + (1 - stats[k][1] / (stats[k][1] + self.lam_cnt)) * mean_phi for k in raw}
        pot = [np.array([self.gamma * shr[ks[j + 1]] - shr[ks[j]] for j in range(t.T)]) for t, ks in zip(group, regions)]
        allp = np.concatenate([p for p in pot if p.size]) if any(p.size for p in pot) else np.zeros(1)
        potz = [(p - allp.mean()) / (allp.std() + EPS) for p in pot]
        kap = self.kappa()
        adv, n_inf, n_deg, n_single = [], 0, 0, 0
        for ae, s, nn, ss, pz in zip(aE, step, n, sd, potz):
            route = np.where((nn > 1) & (ss > self.eps_r), s, np.where(nn > 1, kap * pz, 0.0))
            n_inf += int(np.sum((nn > 1) & (ss > self.eps_r))); n_deg += int(np.sum((nn > 1) & (ss <= self.eps_r)))
            n_single += int(np.sum(nn <= 1))
            adv.append(ae + self.omega * route)
        tot = max(n_inf + n_deg + n_single, 1)
        complete = [bool(r.complete) for r in phis]
        return adv, complete, {"mvpo_route_anchor": n_inf / tot, "mvpo_route_potential": n_deg / tot,
                               "mvpo_route_singleton": n_single / tot, "mvpo_kappa": kap}


# ------------------------------------------------------------------ TRCA-style
class TRCA(Coupling):
    name = "TRCA"
    order_preserving = False
    cycle_safe = True       # breakthrough part pays each stage once (coverage = running max)

    def __init__(self, lam: float = 0.8, gamma: float = 0.95, r_rubric: float = 0.5, r_inval: float = 0.1, **kw):
        kw.setdefault("outcome_norm", "std")
        super().__init__(**kw)
        self.lam, self.gamma, self.r, self.r_inval = lam, gamma, r_rubric, r_inval

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        o = outcomes(group)
        aE = (o - o.mean()) / (o.std() + EPS) if o.max() > 0 else np.zeros(len(group))
        rets, complete = [], []
        for t, r, oi in zip(group, phis, o):
            p = _phi01(r, goal_value)
            complete.append(p is not None)
            if p is None:
                p = np.zeros(t.T + 1)
            cov = np.maximum.accumulate(p)
            inval = np.array([0.0 if v else 1.0 for v in t.extras.get("valid", [True] * t.T)], dtype=np.float64)
            rB = self.r * (cov[1:] - cov[:-1])
            rF = self.r * p[1:] - self.r_inval * inval
            rt = (1 - self.lam) * rF + self.lam * rB
            env = np.zeros(t.T)
            if t.T:
                env[-1] = oi
            R = np.zeros(t.T)
            acc = 0.0
            for k in range(t.T - 1, -1, -1):
                acc = env[k] + rt[k] + self.gamma * acc
                R[k] = acc
            rets.append(R)
        buckets: dict = {}
        for i, t in enumerate(group):
            for k, key in enumerate(anchor_keys(t)):
                buckets.setdefault(key, []).append((i, k))
        step = [np.zeros(t.T) for t in group]
        for cells in buckets.values():
            if len(cells) < 2:
                continue
            v = np.array([rets[i][k] for i, k in cells])
            if v.std() < EPS:
                continue
            z = (v - v.mean()) / (v.std() + EPS)
            for (i, k), zz in zip(cells, z):
                step[i][k] = zz
        adv = [ae + s for ae, s in zip(aE, step)]
        return adv, complete, {}


# ------------------------------------------------------------------ our fusions
class C1g(C1):
    """GACA-gated FluxPO: progress credit scaled by the policy's step criticality (NLL / trajectory mean)."""
    name = "C1g"

    def __init__(self, beta: float = 0.2, g_max: float = 2.0, measure: str = "token", **kw):
        super().__init__(beta=beta, measure=measure, **kw)
        self.g_max = g_max
        self.order_preserving = beta * g_max < 0.5 and self.outcome_norm == "mean"

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        ps, complete = bounded_progress(group, phis, delta_scale, self.measure)
        adv, gs = [], []
        for t, a, p in zip(group, _broadcast(group, a_out), ps):
            gt = np.clip(criticality(t), 0.0, self.g_max)
            gs.append(gt)
            adv.append(a + self.beta * gt * p)
        G = np.concatenate(gs) if gs else np.zeros(1)
        return adv, complete, {"gate_mean": float(G.mean()), "gate_at_cap": float(np.mean(G >= self.g_max))}


class C1L(C1):
    """FluxPO + anti-loop penalty on transitions into an already-visited state of the same trajectory."""
    name = "C1L"

    def __init__(self, beta: float = 0.25, kappa: float = 0.15, measure: str = "token", **kw):
        super().__init__(beta=beta, measure=measure, **kw)
        self.kappa = kappa
        self.order_preserving = beta + kappa < 0.5 and self.outcome_norm == "mean"

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        adv, complete, d = super().compute(group, phis, a_out, delta_scale, goal_value)
        loops = []
        for t in group:
            ks = state_keys(t)
            seen, lp = {ks[0]}, np.zeros(t.T)
            for j in range(t.T):
                lp[j] = float(ks[j + 1] in seen)
                seen.add(ks[j + 1])
            loops.append(lp)
        L = np.concatenate(loops) if loops else np.zeros(1)
        m = float(L.mean()) if L.size else 0.0
        out = [a - self.kappa * (lp - m) for a, lp in zip(adv, loops)]
        return out, complete, {**d, "loop_rate": m}


class C1Lret(C1L):
    """C1L, but the anti-loop penalty fires ONLY on a return to an earlier DIFFERENT state.

    D55. `C1L`'s condition is "the next state key was already seen in this trajectory", which the mechanism
    decomposition (`analysis/stage5_mechanism.py`) showed covers three different behaviours: ~31% of the
    penalised steps are the agent failing to change the world at all ("Nothing happens"), ~9% are
    information-gathering whose effect the state key does not encode (`examine`, `inventory`, `look`, and
    also `clean`/`cool`), and ~60% are genuine navigational returns. The headline therefore cannot say which
    of the three carries the gain.

    This arm isolates the third: a transition is penalised only when the state actually changed
    (`key[j+1] != key[j]`) and the new state was seen earlier. No-ops and information-gathering are left
    alone. Exploratory, outside the PREREG_v2 arm family; it answers a mechanism question, it is not part of
    the pre-registered confirmation.
    """
    name = "C1Lret"

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        adv, complete, d = C1.compute(self, group, phis, a_out, delta_scale, goal_value)
        loops, n_self, n_ret = [], 0, 0
        for t in group:
            ks = state_keys(t)
            seen, lp = {ks[0]}, np.zeros(t.T)
            for j in range(t.T):
                changed = ks[j + 1] != ks[j]
                revisit = ks[j + 1] in seen
                lp[j] = float(changed and revisit)          # genuine return only
                n_self += int(revisit and not changed)
                n_ret += int(revisit and changed)
                seen.add(ks[j + 1])
            loops.append(lp)
        L = np.concatenate(loops) if loops else np.zeros(1)
        m = float(L.mean()) if L.size else 0.0
        out = [a - self.kappa * (lp - m) for a, lp in zip(adv, loops)]
        tot = max(n_self + n_ret, 1)
        return out, complete, {**d, "loop_rate": m, "ret_share_of_revisits": n_ret / tot,
                               "selfloop_revisits_ignored": n_self}


class C6C1(Coupling):
    """Tev-style terminal potential (C6) plus the FluxPO bounded per-step term (C1)."""
    name = "C6C1"
    order_preserving = False

    def __init__(self, lam: float = 0.25, beta: float = 0.25, measure: str = "token", **kw):
        kw.setdefault("outcome_norm", "std")
        super().__init__(**kw)
        self.c6 = C6(lam=lam, outcome_norm=self.outcome_norm)
        self.beta, self.measure = beta, measure

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        a6, complete, _ = self.c6.compute(group, phis, a_out, delta_scale, goal_value)
        ps, _ = bounded_progress(group, phis, delta_scale, self.measure)
        return [a + self.beta * p for a, p in zip(a6, ps)], complete, {}


STAGE5 = {c.name: c for c in (GRAFT, GACA, MVPO, TRCA, C1g, C1L, C1Lret, C6C1)}
REGISTRY.update(STAGE5)
