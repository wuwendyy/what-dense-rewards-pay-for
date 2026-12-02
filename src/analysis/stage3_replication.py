"""Does the poster's headline contrast survive a second seed?

The claim is NOT "arm X beats arm Y". It is that two false-positive rates of the SAME size have opposite
consequences: over-paying genuinely backward steps is tolerated, while paying for steps where nothing
changes makes the policy farm loops. That is a contrast BETWEEN two arms, so replicating it needs those two
arms on another seed and no new C0 — which is why `launch_stage3_rep.sh` submits two runs, not four.

What this prints, per seed and then across seeds:
  gain            dev@30 against the seed-matched C0 where one exists, else the raw dev@30
  cycle mass      reward collected by going in circles, late-phase mean
  proxy-true gap  credit earned that was not real progress, late-phase mean
  contrast        backward-pay minus inert-pay, the quantity the claim is actually about

EXPLORATORY. Stage 3 is single-seed by design (PREREG_v1 §3). A replication seed on an exploratory result
stays exploratory: it must never enter P1/P2, and the report must state n and the origin (D87).

python -m analysis.stage3_replication
"""
from __future__ import annotations

import json
import os

from analysis.stage3 import dev, late, seen_vs

ARMS = {"inert": "s3_E1err_fpi30", "backward": "s3_E1err_fpb30"}
OUT = "results/babel/stage3/replication.json"
CYC, GAP = "fx:cycle_mass", "fx:proxy_true_gap"


def run_name(stem, seed):
    """Seed 0 was submitted without a suffix; later seeds carry one. Honouring both keeps the original
    exploratory run usable as the first seed instead of making it a special case at the call site."""
    return stem if seed == 0 else f"{stem}_s{seed}"


def one(stem, seed):
    run = run_name(stem, seed)
    if not os.path.exists(f"results/babel/dynamics/runs/{run}.json"):
        return None
    d, lt = dev(run), late(run)
    c0 = run_name("s1_01_C0", seed)
    ref = dev(c0) if os.path.exists(f"results/babel/dynamics/runs/{c0}.json") else None
    g30 = d["dev"].get(30)
    return {"run": run,
            "dev30": g30,
            "gain": (g30 - ref["dev"][30]) if (ref and g30 is not None and 30 in ref["dev"]) else None,
            "gain_ref": c0 if ref else None,
            "cycle_mass": lt.get(CYC),
            "proxy_true_gap": lt.get(GAP),
            "seen_vs_C0": seen_vs(run, c0) if ref else None}


def main():
    seeds, out = [], {"arms": ARMS, "seeds": {}}
    for seed in (0, 1, 2, 3):
        got = {k: one(stem, seed) for k, stem in ARMS.items()}
        if not all(got.values()):
            continue
        seeds.append(seed)
        b, i = got["backward"], got["inert"]
        contrast = {m: (b[m] - i[m]) if (b[m] is not None and i[m] is not None) else None
                    for m in ("gain", "cycle_mass", "proxy_true_gap")}
        out["seeds"][seed] = {**got, "contrast": contrast}
        print(f"\nseed {seed}")
        for k in ("backward", "inert"):
            r = got[k]
            f = lambda v, d=2: "    —" if v is None else f"{v:+.{d}f}"
            print(f"  {k:9} {r['run']:24} dev@30 {r['dev30'] if r['dev30'] is not None else '—'}"
                  f"  gain {f(r['gain'], 3)}  cycle {f(r['cycle_mass'], 1)}  gap {f(r['proxy_true_gap'], 3)}")
        print(f"  contrast (backward − inert): " + "  ".join(
            f"{m} {'—' if contrast[m] is None else f'{contrast[m]:+.3f}'}" for m in contrast))

    if not seeds:
        print("no seed has both arms with a dynamics record yet")
        return
    print(f"\nseeds with both arms: {seeds}")
    for m, name in (("cycle_mass", "cycle mass"), ("proxy_true_gap", "proxy−true gap"), ("gain", "gain")):
        vs = [out["seeds"][s]["contrast"][m] for s in seeds if out["seeds"][s]["contrast"][m] is not None]
        if not vs:
            continue
        # With one seed "all seeds agree" is vacuously true and reads like a replication claim, so say
        # nothing about agreement until there are two. Caught in this module's own first output.
        if len(vs) < 2:
            print(f"  {name:15} contrast {[round(v, 3) for v in vs]}  -> n=1, no agreement to assess")
            continue
        agree = all(v < 0 for v in vs) or all(v > 0 for v in vs)
        print(f"  {name:15} contrast per seed {[round(v, 3) for v in vs]}  -> "
              f"{'same sign on every seed' if agree else 'SEED-DEPENDENT: do not state it as replicated'}")
    if len(seeds) < 2:
        print("\n  One seed only, so nothing is replicated yet: the contrast remains a single-seed")
        print("  observation and must be reported as one.")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=1, default=float)
    print(f"\nwrote {OUT}  (exploratory; never enters P1/P2 — D87)")


if __name__ == "__main__":
    main()
