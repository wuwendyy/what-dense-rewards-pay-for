"""Plan 07 B4 T4: what credit does a learned value give each kind of turn?

Every turn of every logged training trajectory is put in exactly one category, using the same state-key rules as the
main line's anti-loop decomposition (analysis/stage5_mechanism.py), plus validity and the h* instrument:
  invalid         the action was not admissible (fx `valid` = False)
  ineffective     state key unchanged and the environment said "Nothing happens"
  information     state key unchanged, environment answered (examine / look / inventory ...)
  genuine_return  state changed to a state already visited earlier in the trajectory
  progress        state changed to a new state and h* decreased (true progress; the agent never sees h*)
  other_move      state changed to a new state, h* not decreased or unknown
For each category: share of turns, mean advantage actually trained on, and the same restricted to all-fail groups
(where the outcome advantage is exactly 0, so whatever the turn receives comes from the learned signal).

Actual advantage = `adv` for coupling runs (e.g. E6·C1); `adv_native` for native runs (PPO / Turn-PPO), whose `adv`
field is the C0 reference decomposition written by _diag_only.  Reads only training dumps; never any eval file.

  PYTHONPATH=src python -m prm_track.credit_by_kind p5_E6C1_s0 [--early 5 --late 10]   (on Babel: /data needed)
"""
from __future__ import annotations

import argparse
import collections
import glob
import gzip
import json
import os

KINDS = ["invalid", "ineffective", "information", "genuine_return", "progress", "other_move"]


def classify(rec):
    ks, valid, noop, hs = rec["state_hash"], rec.get("valid") or [], rec.get("noop") or [], rec.get("hstar") or []
    seen, out = {ks[0]}, []
    for j in range(len(ks) - 1):
        if j < len(valid) and not valid[j]:
            k = "invalid"
        elif ks[j + 1] == ks[j]:
            k = "ineffective" if (j < len(noop) and noop[j]) else "information"
        elif ks[j + 1] in seen:
            k = "genuine_return"
        elif j + 1 < len(hs) and hs[j] is not None and hs[j + 1] is not None and hs[j + 1] < hs[j]:
            k = "progress"
        else:
            k = "other_move"
        out.append(k)
        seen.add(ks[j + 1])
    return out


def actual_adv(rec):
    # Native runs (PPO / Turn-PPO) are dumped by _diag_only after verl wrote the advantages, so they carry
    # `adv_native`, and their `adv` is only the C0 reference. Coupling runs are dumped before advantages exist in the
    # batch, so they have no `adv_native` and `adv` is the advantage they trained on.
    return rec["adv_native"] if rec.get("adv_native") is not None else rec.get("adv")


def summarise(files):
    n = collections.Counter(); s = collections.defaultdict(float); n_af = collections.Counter(); s_af = collections.defaultdict(float)
    groups = collections.defaultdict(list)
    recs = []
    for p in files:
        for line in gzip.open(p, "rt"):
            r = json.loads(line)
            recs.append(r)
            groups[(r["step"], r["group"])].append(bool(r["success"]))
    for r in recs:
        adv = actual_adv(r)
        if not r.get("state_hash") or adv is None:
            continue
        allfail = not any(groups[(r["step"], r["group"])])
        for k, a in zip(classify(r), adv):
            if a is None:
                continue
            n[k] += 1; s[k] += a
            if allfail:
                n_af[k] += 1; s_af[k] += a
    tot = sum(n.values())
    return {k: dict(share=round(n[k] / tot, 4) if tot else None,
                    mean_adv=round(s[k] / n[k], 5) if n[k] else None,
                    mean_adv_allfail=round(s_af[k] / n_af[k], 5) if n_af[k] else None,
                    n=n[k], n_allfail=n_af[k]) for k in KINDS}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--early", type=int, default=5, help="first N logged steps")
    ap.add_argument("--late", type=int, default=10, help="last N logged steps")
    a = ap.parse_args()
    W = os.environ.get("FX_WORK_DIR") or f"/data/user_data/{os.environ['USER']}/fluxpo_work"
    res = {}
    for run in a.runs:
        files = sorted(glob.glob(f"{W}/runs/{run}/fx/traj/step_*.jsonl.gz"))
        if not files:
            print(f"{run}: no trajectory dumps"); continue
        res[run] = {"n_steps": len(files), "early": summarise(files[:a.early]), "late": summarise(files[-a.late:])}
        print(f"\n== {run} ({len(files)} logged steps): mean advantage per kind of turn")
        print(f"{'kind':16s} {'share e/l':>13s} {'adv early':>10s} {'adv late':>10s} {'all-fail early':>15s} {'all-fail late':>14s}")
        for k in KINDS:
            e, l = res[run]["early"][k], res[run]["late"][k]
            f = lambda v: f"{v:+.4f}" if v is not None else "—"
            print(f"{k:16s} {e['share'] or 0:6.3f}/{l['share'] or 0:5.3f} {f(e['mean_adv']):>10s} {f(l['mean_adv']):>10s} "
                  f"{f(e['mean_adv_allfail']):>15s} {f(l['mean_adv_allfail']):>14s}")
    out = os.environ.get("FX_RESULTS_DIR", "results/babel_prm")
    os.makedirs(os.path.join(out, "credit_by_kind"), exist_ok=True)
    for run, r in res.items():
        json.dump(r, open(os.path.join(out, "credit_by_kind", f"{run}.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
