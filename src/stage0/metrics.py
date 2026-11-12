"""Stage 0 offline estimator-quality metrics against the exact planner h*.

Inputs are groups of Trajectory objects that carry ``hstar`` (exact planner
distance, NaN where the planner failed) and ``extras['state_hash']`` (hash of
the true PDDL world state per state, used to find closed state cycles).

Metrics per estimator (all computed only where both h* and Phi exist):
  coverage              fraction of states scored; complete-trajectory rate
  sign_agreement        P(sign(dPhi) == sign(dTrue)), dTrue = h*(s_t)-h*(s_t+1)
  sign_agreement_moving same, restricted to transitions with dTrue != 0
  spearman_delta        Spearman(dPhi, dTrue) over transitions (pooled)
  spearman_state_within within-group Spearman(Phi(s), -h*(s)), averaged over groups
  event precision/recall/F1/backpay   events: dPhi>0 vs dTrue>0; backpay = P(dTrue<0 | flagged)
  cycle_violation       over closed true-state cycles (s_i == s_j, i<j, same trajectory):
                        mean |Phi(s_j)-Phi(s_i)| / delta_scale and rate of nonzero violation
  calibration_mae       |anchored Phi~ - true progress fraction| averaged over 10 bins of Phi~
  allfail_signal_rate   fraction of all-fail groups where the estimator separates >=2 trajectories
  allfail_rank_tau      Kendall tau between estimator and exact net progress inside all-fail groups
  coupled_sign_C1       sign agreement of the C1 progress term vs the same term under E1
Bootstrap CIs resample games (clusters).
"""
from __future__ import annotations

from typing import Callable, Sequence

import numpy as np
from scipy import stats

from couplings import C1
from estimators.base import Estimator
from fluxpo.types import PhiResult, Trajectory


def _sgn(x, tol=1e-9):
    return np.where(x > tol, 1, np.where(x < -tol, -1, 0))


def per_group_records(groups: Sequence[Sequence[Trajectory]], est: Estimator,
                      phis: Sequence[Sequence[PhiResult]] | None = None) -> list[dict]:
    """One record per group with the raw arrays needed for every metric."""
    if phis is None:
        phis = [est.phi_group(g) for g in groups]
    exact = C1(beta=1.0, measure="action")
    recs = []
    for g, rs in zip(groups, phis):
        h_list = [np.asarray(t.hstar, float) if t.hstar is not None else np.full(t.T + 1, np.nan) for t in g]
        dt, de, cyc_v, states_phi, states_h, oc = [], [], [], [], [], []
        for t, r, h in zip(g, rs, h_list):
            d_true = h[:-1] - h[1:]
            d_est = r.deltas()
            ok = np.isfinite(d_true) & np.isfinite(d_est)
            dt.append(d_true[ok]); de.append(d_est[ok]); oc.append(np.full(int(ok.sum()), float(t.success)))
            oks = np.isfinite(h) & np.isfinite(r.values)
            states_phi.append(r.values[oks]); states_h.append(h[oks])
            sh = t.extras.get("state_hash")
            if sh is not None:
                first = {}
                for k, key in enumerate(sh):
                    if key in first and np.isfinite(r.values[k]) and np.isfinite(r.values[first[key]]):
                        cyc_v.append(abs(r.values[k] - r.values[first[key]]))
                    first.setdefault(key, k)
        # trajectory-level net progress (exact vs estimator), complete trajectories only
        net_e = np.array([r.values[-1] - r.values[0] if r.complete else np.nan for r in rs])
        net_t = np.array([h[0] - h[-1] if np.all(np.isfinite(h)) else np.nan for h in h_list])
        # coupled agreement under C1 (action measure, beta=1 -> progress term = p)
        e1 = [PhiResult(-h) for h in h_list]
        pe = exact(g, rs, delta_scale=est.delta_scale, goal_value=est.goal_value).progress_term
        pt = exact(g, e1, delta_scale=1.0, goal_value=0.0).progress_term
        both = [(a, b) for a, b, r, h in zip(pe, pt, rs, h_list) if r.complete and np.all(np.isfinite(h))]
        recs.append(dict(
            game=g[0].group_id,
            kind=("all_fail" if not any(t.success for t in g) else
                  "all_success" if all(t.success for t in g) else "mixed"),
            d_true=np.concatenate(dt) if dt else np.zeros(0),
            d_est=np.concatenate(de) if de else np.zeros(0),
            outc=np.concatenate(oc) if oc else np.zeros(0),
            cyc=np.asarray(cyc_v, float),
            states=[(a, b) for a, b in zip(states_phi, states_h) if a.size],
            n_states=sum(t.T + 1 for t in g),
            n_scored=int(sum(np.isfinite(r.values).sum() for r in rs)),
            n_traj=len(g), n_complete=int(sum(r.complete for r in rs)),
            net_e=net_e, net_t=net_t,
            coupled=(np.concatenate([a for a, _ in both]), np.concatenate([b for _, b in both]))
            if both else (np.zeros(0), np.zeros(0)),
            anchored=_anchored_pairs(rs, h_list, est.goal_value),
        ))
    return recs


def _anchored_pairs(rs, h_list, goal_value):
    """(Phi~, true progress fraction) pairs for calibration."""
    a, b = [], []
    for r, h in zip(rs, h_list):
        if not (r.complete and np.all(np.isfinite(h))) or h[0] <= 0:
            continue
        v = r.values
        if goal_value is not None and goal_value - v[0] > 1e-9:
            phit = (v - v[0]) / (goal_value - v[0])
        else:
            continue
        a.append(phit); b.append(1 - h / h[0])
    return (np.concatenate(a), np.concatenate(b)) if a else (np.zeros(0), np.zeros(0))


def summarize(recs: Sequence[dict], delta_scale: float) -> dict:
    if not recs:
        return {}
    dt = np.concatenate([r["d_true"] for r in recs])
    de = np.concatenate([r["d_est"] for r in recs])
    out: dict = {}
    out["coverage_state"] = sum(r["n_scored"] for r in recs) / max(1, sum(r["n_states"] for r in recs))
    out["complete_traj_rate"] = sum(r["n_complete"] for r in recs) / max(1, sum(r["n_traj"] for r in recs))
    out["n_transitions"] = int(dt.size)
    if dt.size:
        st, se = _sgn(dt), _sgn(de)
        out["sign_agreement"] = float(np.mean(st == se))
        mv = st != 0
        out["sign_agreement_moving"] = float(np.mean(st[mv] == se[mv])) if mv.any() else None
        out["spearman_delta"] = float(stats.spearmanr(de, dt).statistic) if np.std(de) > 0 and np.std(dt) > 0 else None
        flag, true = de > 1e-9, dt > 0
        tp = int(np.sum(flag & true))
        out["event_precision"] = tp / flag.sum() if flag.sum() else None
        out["event_recall"] = tp / true.sum() if true.sum() else None
        p, rc = out["event_precision"], out["event_recall"]
        out["event_f1"] = 2 * p * rc / (p + rc) if p and rc else 0.0
        out["event_backpay"] = float(np.mean(dt[flag] < 0)) if flag.any() else None
        out["event_inertpay"] = float(np.mean(dt[flag] == 0)) if flag.any() else None
        out["firing_rate"] = float(np.mean(flag))
        out["base_rate"] = float(np.mean(true))
    oc = np.concatenate([r["outc"] for r in recs])
    if dt.size > 3 and np.std(de) > 0:
        # partial correlation of estimated and true progress, controlling for trajectory outcome
        X = np.c_[np.ones_like(oc), oc]
        res = lambda y: y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
        a_, b_ = res(de.astype(float)), res(dt.astype(float))
        out["partial_corr_given_outcome"] = float(np.corrcoef(a_, b_)[0, 1]) if np.std(a_) > 0 and np.std(b_) > 0 else None
        out["corr_with_outcome"] = float(np.corrcoef(de, oc)[0, 1]) if np.std(oc) > 0 else None
    rhos = []
    for r in recs:
        phi = np.concatenate([a for a, _ in r["states"]]) if r["states"] else np.zeros(0)
        hh = np.concatenate([b for _, b in r["states"]]) if r["states"] else np.zeros(0)
        if phi.size > 2 and np.std(phi) > 0 and np.std(hh) > 0:
            rhos.append(stats.spearmanr(phi, -hh).statistic)
    out["spearman_state_within"] = float(np.nanmean(rhos)) if rhos else None
    cyc = np.concatenate([r["cyc"] for r in recs])
    out["n_cycles"] = int(cyc.size)
    out["cycle_violation_mean"] = float(np.mean(cyc) / delta_scale) if cyc.size else None
    out["cycle_violation_rate"] = float(np.mean(cyc > 1e-9)) if cyc.size else None
    a = np.concatenate([r["anchored"][0] for r in recs]); b = np.concatenate([r["anchored"][1] for r in recs])
    if a.size:
        edges = np.quantile(a, np.linspace(0, 1, 11))
        idx = np.clip(np.searchsorted(edges, a, side="right") - 1, 0, 9)
        errs = [abs(a[idx == k].mean() - b[idx == k].mean()) for k in range(10) if np.any(idx == k)]
        out["calibration_mae"] = float(np.mean(errs))
    else:
        out["calibration_mae"] = None
    af = [r for r in recs if r["kind"] == "all_fail"]
    out["n_allfail_groups"] = len(af)
    if af:
        sig, taus = [], []
        for r in af:
            ok = np.isfinite(r["net_e"])
            ne = r["net_e"][ok]
            sig.append(ne.size >= 2 and np.ptp(ne) > 1e-9)
            both = ok & np.isfinite(r["net_t"])
            if both.sum() >= 2 and np.ptp(r["net_e"][both]) > 0 and np.ptp(r["net_t"][both]) > 0:
                taus.append(stats.kendalltau(r["net_e"][both], r["net_t"][both]).statistic)
        out["allfail_signal_rate"] = float(np.mean(sig))
        out["allfail_rank_tau"] = float(np.nanmean(taus)) if taus else None
    ce = np.concatenate([r["coupled"][0] for r in recs]); ct = np.concatenate([r["coupled"][1] for r in recs])
    out["coupled_sign_C1"] = float(np.mean(_sgn(ce) == _sgn(ct))) if ce.size else None
    return out


def bootstrap(recs: Sequence[dict], delta_scale: float, keys: Sequence[str], n_boot: int = 500,
              seed: int = 0) -> dict:
    """Game-clustered percentile bootstrap 95% CI for selected summary keys."""
    rng = np.random.default_rng(seed)
    games = sorted({r["game"] for r in recs})
    by_game: dict = {}
    for r in recs:
        by_game.setdefault(r["game"], []).append(r)
    draws = {k: [] for k in keys}
    for _ in range(n_boot):
        pick = rng.choice(len(games), size=len(games), replace=True)
        sample = [rr for i in pick for rr in by_game[games[i]]]
        s = summarize(sample, delta_scale)
        for k in keys:
            if s.get(k) is not None:
                draws[k].append(s[k])
    return {k: ([float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] if v else None)
            for k, v in draws.items()}


def coupling_fidelity(groups, phis, est, coupling) -> dict:
    """How the coupled progress term treats true progress (N2).

    neg_on_progress  P(progress term < 0 | dTrue > 0)  ("silence/normalisation makes progress negative")
    pos_on_backward  P(progress term > 0 | dTrue < 0)
    sign_agree       P(sign(progress term) == sign(dTrue)) over moving transitions
    Uses complete trajectories with complete h* only."""
    neg = pos = n_p = n_b = agree = n_m = 0
    for g, ph in zip(groups, phis):
        o = coupling(g, ph, delta_scale=est.delta_scale, goal_value=est.goal_value)
        for t, r, pt in zip(g, ph, o.progress_term):
            h = np.asarray(t.hstar, float)
            if not (r.complete and np.all(np.isfinite(h))):
                continue
            dtr = h[:-1] - h[1:]
            n_p += int(np.sum(dtr > 0)); neg += int(np.sum((dtr > 0) & (pt < -1e-12)))
            n_b += int(np.sum(dtr < 0)); pos += int(np.sum((dtr < 0) & (pt > 1e-12)))
            mv = dtr != 0
            n_m += int(mv.sum()); agree += int(np.sum(_sgn(pt[mv]) == _sgn(dtr[mv])))
    return {"neg_on_progress": neg / n_p if n_p else None, "pos_on_backward": pos / n_b if n_b else None,
            "sign_agree": agree / n_m if n_m else None}
