"""Stage 4 (exploratory) offline audit on WebShop: planner-free W2/W3 vs the Phi_env instrument.

The instrument enters the shared metric code as hstar := 1 - Phi_env (so a drop = progress).
Outcome for group kinds / partial correlation: --outcome success (score == 1, WebShop standard)
or --outcome score>=X (graded threshold), reported separately.
Usage: python -m stage0.audit_webshop --rollouts ws_q1.5B.jsonl --out results/babel/stage4/audit_ws_q15.json
"""
from __future__ import annotations

import argparse
import json
import os

import numpy as np

from couplings import make_coupling
from estimators import make_estimator
from estimators.base import Estimator
from estimators.perturb import Placebo, StateNoise
from fluxpo.types import PhiResult, Trajectory
from stage0.metrics import bootstrap, coupling_fidelity, per_group_records, summarize

KEYS = ["sign_agreement", "sign_agreement_moving", "spearman_delta", "event_precision", "event_recall",
        "event_f1", "allfail_rank_tau", "coupled_sign_C1", "partial_corr_given_outcome"]


class Instrument(Estimator):
    name = "X"
    goal_value = 1.0
    delta_scale = 0.1

    def phi(self, t: Trajectory) -> PhiResult:
        return PhiResult(1.0 - np.asarray(t.hstar, float))


def load(path, outcome):
    groups = {}
    for line in open(path):
        r = json.loads(line)
        ok = bool(r["success"]) if outcome == "success" else r["task_score"] >= float(outcome.split(">=")[1])
        sh = [f"{o}" for o in r["observations"]]
        t = Trajectory(r["group_id"], r["traj_id"], r["task"], r["observations"], r["actions"], ok,
                       hstar=1.0 - np.asarray(r["phi_env"], float), action_tokens=r["action_tokens"],
                       extras={"state_hash": sh, "valid": r["valid"], "score": r["task_score"]})
        groups.setdefault(r["group_id"], []).append(t)
    return list(groups.values())


def build(spec):
    if spec == "X":
        return Instrument()
    if spec.startswith("X~"):
        return Placebo(Instrument(), spec[2:])
    if spec.startswith("X+state"):
        return StateNoise(Instrument(), float(spec[7:]))
    return make_estimator(spec)


SPECS = ["X", "W3", "W2", "W3~shuffle", "W3~chrono", "X~shuffle", "X~chrono", "X+state0.1", "X+state0.3"]
COUP = {"C1": {"beta": 0.25}, "C2": {"eta": 0.25}, "C5": {"c": 0.5}, "C6": {"lam": 0.25}, "C7": {"omega": 1.0}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rollouts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--outcome", default="success")
    ap.add_argument("--n-boot", type=int, default=200)
    a = ap.parse_args()
    groups = load(a.rollouts, a.outcome)
    trajs = [t for g in groups for t in g]
    scores = [t.extras["score"] for t in trajs]
    out = {"rollouts": a.rollouts, "outcome": a.outcome, "n_groups": len(groups), "n_traj": len(trajs),
           "success_rate": float(np.mean([t.success for t in trajs])), "mean_score": float(np.mean(scores)),
           "valid_action_rate": float(np.mean([v for t in trajs for v in t.extras["valid"]])),
           "group_kinds": {"all_fail": sum(not any(t.success for t in g) for g in groups),
                           "mixed": sum(any(t.success for t in g) and not all(t.success for t in g) for g in groups),
                           "all_success": sum(all(t.success for t in g) for g in groups)},
           "estimators": {}, "couplings": {}}
    for spec in SPECS:
        est = build(spec)
        phis = est.phi_batch(groups)
        recs = per_group_records(groups, est, phis)
        s = summarize(recs, est.delta_scale)
        s["ci95"] = bootstrap(recs, est.delta_scale, KEYS, n_boot=a.n_boot)
        out["estimators"][spec] = s
        print(spec, {k: round(s[k], 3) for k in KEYS if isinstance(s.get(k), float)}, flush=True)
        if spec in ("X", "W3", "W2"):
            out["couplings"][spec] = {cn: coupling_fidelity(groups, phis, est, make_coupling(cn, **kw))
                                      for cn, kw in COUP.items()}
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(out, open(a.out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
