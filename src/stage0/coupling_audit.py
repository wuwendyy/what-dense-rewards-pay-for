"""Stage 0 coupling audit (N2): how each coupling turns an estimator into per-turn credit.

For estimators x couplings, report coupling_fidelity (neg_on_progress, pos_on_backward,
sign_agree) on the base-model rollouts, separately for all-fail and mixed groups.
Usage: python -m stage0.coupling_audit --rollouts A.jsonl --out results/babel/stage0/coupling_audit_<tag>.json
"""
import argparse
import json
import os

from couplings import make_coupling
from estimators import make_estimator
from stage0.audit import e6_crossfit, load
from stage0.metrics import coupling_fidelity

COUPLINGS = {"C1": {"beta": 0.25}, "C2": {"eta": 0.25}, "C3": {"gamma": 0.5}, "C4": {"beta": 0.25},
             "C5": {"c": 0.5}, "C6": {"lam": 0.25}, "C7": {"omega": 1.0}, "C8": {}}
ESTS = ["E1", "E2", "E3", "E4f", "E5", "E6", "E1~shuffle", "E1+err0.75/0/0", "E1+err0/0.3/0", "E1+err0/0/0.3"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rollouts", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    groups = load(a.rollouts.split(","))
    kinds = {"all": lambda g: True,
             "all_fail": lambda g: not any(t.success for t in g),
             "mixed": lambda g: any(t.success for t in g) and not all(t.success for t in g)}
    res = {}
    for spec in ESTS:
        if spec == "E6":
            est, phis = e6_crossfit(groups)
        else:
            est = make_estimator(spec)
            phis = est.phi_batch(groups)
        res[spec] = {}
        for cn, kw in COUPLINGS.items():
            c = make_coupling(cn, **kw)
            res[spec][cn] = {k: coupling_fidelity([g for g in groups if f(g)],
                                                  [p for g, p in zip(groups, phis) if f(g)], est, c)
                             for k, f in kinds.items()}
        print(spec, {cn: res[spec][cn]["all"] for cn in COUPLINGS}, flush=True)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(res, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
