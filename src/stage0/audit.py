"""Stage 0 offline audit: score every estimator / placebo / noise dose against exact h*.

Usage: python -m stage0.audit --rollouts A.jsonl[,B.jsonl] --out results/babel/stage0/audit_<tag>.json
Only train-split base-model rollouts are read.  E6 is cross-fitted: games are split
into two folds by hash; the model fitted on one fold scores the other.
E7 is included when rollouts carry extras['llm_phi'] (see stage0.score_llm).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import time

import numpy as np

from estimators import make_estimator
from estimators.learned import RidgeEnsembleValue
from fluxpo.types import Trajectory
from stage0.metrics import bootstrap, per_group_records, summarize


def load(paths):
    groups = {}
    for p in paths:
        for line in open(p):
            r = json.loads(line)
            h = np.array([np.nan if x is None else x for x in r["hstar"]], dtype=float)
            t = Trajectory(r["group_id"], r["traj_id"], r["task"], r["observations"], r["actions"],
                           bool(r["success"]), hstar=h, action_tokens=r["action_tokens"],
                           extras={"state_hash": r["state_hash"], "valid": r["valid"],
                                   **({"llm_phi": r["llm_phi"]} if "llm_phi" in r else {})})
            groups.setdefault((p, r["group_id"]), []).append(t)
    return list(groups.values())


def fold(gid):
    return int(hashlib.sha1(gid.encode()).hexdigest(), 16) % 2


def e6_crossfit(groups, seed=0):
    phis = [None] * len(groups)
    for k in (0, 1):
        train = [t for g in groups if fold(g[0].group_id) != k for t in g]
        est = RidgeEnsembleValue(seed=seed).fit(train)
        for i, g in enumerate(groups):
            if fold(g[0].group_id) == k:
                phis[i] = [est.phi(t) for t in g]
    return est, phis


SPECS = ["E1", "E2", "E3", "E4", "E4f", "E5", "E5a", "E6", "E7",
         "E1~shuffle", "E1~marginal", "E1~chrono", "E1~noise", "E1~length",
         "E3~shuffle", "E3~chrono",
         "E1+state0.5", "E1+state1", "E1+state2", "E1+state4",
         "E1+flip0.95/0.25", "E1+flip0.95/0.5", "E1+flip0.95/0.9",
         "E1+flip0.8/0.5", "E1+flip0.6/0.5", "E1+flip0.4/0.5"]
KEYS = ["sign_agreement", "sign_agreement_moving", "spearman_delta", "event_precision", "event_recall",
        "event_f1", "allfail_rank_tau", "coupled_sign_C1", "partial_corr_given_outcome"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rollouts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--specs", default=",".join(SPECS))
    ap.add_argument("--n-boot", type=int, default=300)
    a = ap.parse_args()
    groups = load(a.rollouts.split(","))
    trajs = [t for g in groups for t in g]
    out = {"rollouts": a.rollouts, "n_groups": len(groups), "n_traj": len(trajs),
           "success_rate": float(np.mean([t.success for t in trajs])),
           "hstar_coverage": float(np.mean(np.isfinite(np.concatenate([t.hstar for t in trajs])))),
           "group_kinds": {k: sum(1 for g in groups if (not any(t.success for t in g) and k == "all_fail") or
                                  (all(t.success for t in g) and k == "all_success") or
                                  (any(t.success for t in g) and not all(t.success for t in g) and k == "mixed"))
                           for k in ("all_fail", "mixed", "all_success")},
           "estimators": {}}
    has_llm = all("llm_phi" in t.extras for t in trajs)
    for spec in a.specs.split(","):
        if spec == "E7" and not has_llm:
            out["estimators"][spec] = {"skipped": "no llm_phi scores"}
            continue
        t0 = time.time()
        if spec == "E6":
            est, phis = e6_crossfit(groups)
        else:
            est = make_estimator(spec)
            phis = est.phi_batch(groups)
        recs = per_group_records(groups, est, phis)
        s = summarize(recs, est.delta_scale)
        s["ci95"] = bootstrap(recs, est.delta_scale, KEYS, n_boot=a.n_boot)
        s["state_based"] = bool(est.state_based)
        s["seconds"] = round(time.time() - t0, 1)
        out["estimators"][spec] = s
        print(spec, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items()
                     if k in ("coverage_state", "complete_traj_rate", "sign_agreement", "event_precision",
                              "event_recall", "cycle_violation_rate", "allfail_signal_rate", "allfail_rank_tau",
                              "coupled_sign_C1", "partial_corr_given_outcome")}, flush=True)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(out, open(a.out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
