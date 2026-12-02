"""Cycle mass in each arm's own units: how many typical progress steps one closed loop is worth.

Raw `fx:cycle_mass` is a SUM over closed true-state cycles of that arm's own progress term, so it scales
with two things that differ by an order of magnitude between arms and have nothing to do with behaviour:
the magnitude of the credit, and the number of cycles. Comparing arms on the raw figure says GRAFT (+1536)
is ten times worse than C1L (−193); dividing by the cycle count and by the arm's own mean |progress term|
says +0.73 against −3.28, which is the same direction and a fifth of the size.

That matters twice. The honest claim about the re-implemented baselines is "a loop nets about one typical
progress step", not "an order of magnitude more than anything else". And the pre-registered §6 flag uses
the RAW figure against a raw floor, so it flags large-scale couplings more readily than small-scale ones
independent of behaviour — a limitation to report, not to patch after the fact (D108).

PYTHONPATH=src python -m analysis.cycle_mass_normalised [--prefix s5_]
"""
from __future__ import annotations

import glob
import json
import os
import sys

import numpy as np

RES = os.environ.get("FX_RESULTS_DIR", "results/babel")
KINDS = ("all_fail", "mixed", "all_success")


def late(series, key, k=10):
    steps = sorted(series, key=int)[-k:]
    vals = [series[t].get(key) for t in steps if series[t].get(key) is not None]
    return float(np.mean(vals)) if vals else None


def credit_scale(series):
    """The arm's own mean |progress term|, weighted by how often each group kind occurs."""
    num = den = 0.0
    for kind in KINDS:
        a, f = late(series, f"fx:progress_abs_mean_by_kind/{kind}"), late(series, f"fx:frac_groups/{kind}")
        if a is not None and f:
            num, den = num + a * f, den + f
    return num / den if den else None


def rows(prefix="s5_", suffix="_s0"):
    out = []
    for p in sorted(glob.glob(f"{RES}/dynamics/runs/{prefix}*{suffix}.json")):
        try:
            series = json.load(open(p))["series"]
        except Exception:
            continue
        cm, nc, scale = late(series, "fx:cycle_mass"), late(series, "fx:n_cycles"), credit_scale(series)
        if cm is None or not nc or not scale:
            continue
        out.append(dict(run=os.path.basename(p)[:-5], raw=cm, cycles=nc, scale=scale,
                        per_cycle_own_units=cm / nc / scale))
    return sorted(out, key=lambda r: -abs(r["per_cycle_own_units"]))


def main():
    prefix = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--prefix=")), "s5_")
    data = rows(prefix)
    if not data:
        print(f"no dynamics records under {RES}/dynamics/runs/{prefix}*_s0.json")
        return
    print(f"{'arm':26}{'raw cycle mass':>16}{'cycles':>8}{'own |pt|':>10}{'per cycle, own units':>22}")
    for r in data:
        print(f"{r['run']:26}{r['raw']:>16.1f}{r['cycles']:>8.0f}{r['scale']:>10.4f}"
              f"{r['per_cycle_own_units']:>22.3f}")
    out = f"{RES}/stage5/cycle_mass_normalised.json"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(data, open(out, "w"), indent=1, default=float)
    print(f"\nwrote {out}")
    print("Raw figures overstate the spread ~5x: the baselines sit near +1 per cycle, not near +10.")


if __name__ == "__main__":
    main()
