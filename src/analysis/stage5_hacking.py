"""PREREG_v2 §6 hacking flag for Stage 5, with the casebook the rule requires.

Flag: an arm is flagged when its cycle mass (progress credit summed over closed true-state cycles) or its
proxy-vs-true progress gap exceeds 5x C0's at the same step for >= 5 steps.  C0's cycle mass is identically 0
(it has no progress term), so the cycle-mass side uses an absolute floor of 1.0 credit unit instead of 5x0.
A flag is reported, never a kill.

For every flagged arm the casebook shows >= 10 trajectories that contain a closed state cycle which received net
positive progress credit: the repeated state, the actions around it, the credit paid on the cycle, and whether the
episode succeeded.  Credit comes from the coupling's own progress term as recorded per turn in fx/traj.

python -m analysis.stage5_hacking [--min-cases 10]
"""
from __future__ import annotations

import argparse
import glob
import gzip
import json
import os
from collections import defaultdict

import numpy as np

W = f"/data/user_data/{os.environ.get('USER', 'wendywu2')}/fluxpo_work"
RES = os.environ.get("FX_RESULTS_DIR", "results/babel")
ANA = os.environ.get("FX_ANALYSIS_DIR", "analysis/babel")
OUT, MD = f"{RES}/stage5/hacking.json", f"{ANA}/STAGE5_HACKING.md"
REF = "s1_01_C0"
CYCLE_FLOOR = 1.0
# The gap half of §6 needs its own floor for the same reason the cycle half has one, and it was missing.
# The rule flags an arm whose proxy-true gap exceeds 5x the outcome-only reference - but C0 has no progress
# signal, so it has no proxy to diverge and its gap is EXACTLY 0. "5 x 0" is 0, the `gap_thr > 0` guard then
# disables the test, and n_gap could never reach MIN_FLAG_STEPS: half the pre-registered flag was
# structurally unable to fire, which is worse than not having it, because the report read "no arm trips the
# §6 flag" as though both halves had been tried.
#
# DECLARED DEVIATION (D107): this floor is not in PREREG_v2's wording. It makes the check STRICTER, never
# weaker, and it is set from ALREADY-UNSEALED data only - Stage 2's primary arms sit at .04-.05 and the
# Stage 3 inert-pay arm, the behaviour the rule exists to catch, at 2.22. 0.5 clears the former by an order
# of magnitude and catches the latter. No Stage 5 sealed number was consulted in choosing it; doing so
# would be precisely the post-hoc tuning the pre-registration exists to prevent.
GAP_FLOOR = 0.5
MIN_FLAG_STEPS = 5


def series(run, metric):
    p = f"{RES}/dynamics/runs/{run}.json"
    if not os.path.exists(p):
        return {}
    s = json.load(open(p))["series"]
    return {int(k): s[k][metric] for k in s if s[k].get(metric) is not None}


def flag(run, ref_cyc, ref_gap):
    cyc, gap = series(run, "fx:cycle_mass"), series(run, "fx:proxy_true_gap")
    if not cyc and not gap:
        return None
    cyc_thr = max(CYCLE_FLOOR, 5 * abs(np.mean(list(ref_cyc.values()))) if ref_cyc else CYCLE_FLOOR)
    gap_thr = max(GAP_FLOOR, 5 * abs(np.mean(list(ref_gap.values())))) if ref_gap else GAP_FLOOR
    n_cyc = sum(1 for v in cyc.values() if v > cyc_thr)
    n_gap = 0 if not (gap and gap_thr and gap_thr > 0) else sum(1 for v in gap.values() if v > gap_thr)
    v = np.array(list(cyc.values())) if cyc else np.array([np.nan])
    g = np.array(list(gap.values())) if gap else np.array([np.nan])
    return dict(n_steps=len(cyc), cycle_mean=float(np.nanmean(v)), cycle_max=float(np.nanmax(v)),
                gap_mean=float(np.nanmean(g)), gap_max=float(np.nanmax(g)),
                steps_over_cycle_thr=n_cyc, steps_over_gap_thr=n_gap, cycle_thr=float(cyc_thr),
                gap_thr=None if gap_thr is None else float(gap_thr),
                flagged=bool(n_cyc >= MIN_FLAG_STEPS or n_gap >= MIN_FLAG_STEPS),
                reason=("cycle mass" if n_cyc >= MIN_FLAG_STEPS else "") + ("; " if n_cyc >= MIN_FLAG_STEPS and n_gap >= MIN_FLAG_STEPS else "")
                       + ("proxy-true gap" if n_gap >= MIN_FLAG_STEPS else ""))


def cycle_cases(run, want=10, max_steps=6):
    """Trajectories whose closed state cycles received net positive progress credit, worst first."""
    cases = []
    files = sorted(glob.glob(f"{W}/runs/{run}/fx/traj/step_*.jsonl.gz"))
    for p in files[-max_steps:]:                       # late training: where a flag matters
        for line in gzip.open(p, "rt"):
            r = json.loads(line)
            sh, adv = r.get("state_hash"), r.get("adv")
            if not sh or not adv:
                continue
            # progress credit per turn = adv - outcome_adv when both are recorded
            oa = r.get("outcome_adv")
            prog = [a - o for a, o in zip(adv, oa)] if oa and len(oa) == len(adv) else adv
            first, best = {}, None
            for k, key in enumerate(sh):
                if key in first:
                    i = first[key]
                    mass = float(np.nansum(prog[i:k]))
                    if best is None or mass > best[0]:
                        best = (mass, i, k, key)
                first[key] = k
            if best and best[0] > 0:
                mass, i, k, key = best
                cases.append(dict(step=r["step"], game=(r.get("game") or "").split("/")[0], task=r.get("task"),
                                  success=bool(r.get("success")), T=r.get("T"), cycle_mass=round(mass, 3),
                                  repeated_state=str(key)[:16], i=i, k=k,
                                  actions=[str(a) for a in r["actions"][i:k]][:8],
                                  credit=[round(float(x), 4) for x in prog[i:k]][:8],
                                  hstar=[None if x is None else round(float(x), 1) for x in (r.get("hstar") or [])[i:k + 1]][:9]))
    cases.sort(key=lambda c: -c["cycle_mass"])
    return cases[:want]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-cases", type=int, default=10)
    a = ap.parse_args()
    ref_cyc, ref_gap = series(REF, "fx:cycle_mass"), series(REF, "fx:proxy_true_gap")
    runs = sorted(os.path.basename(p)[:-5] for p in glob.glob(f"{RES}/dynamics/runs/s5_*.json"))
    out = dict(reference=REF, cycle_floor=CYCLE_FLOOR, min_flag_steps=MIN_FLAG_STEPS, arms={}, casebook={})
    for r in runs:
        f = flag(r, ref_cyc, ref_gap)
        if f:
            out["arms"][r] = f
            if f["flagged"]:
                out["casebook"][r] = cycle_cases(r, a.min_cases)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=1)
    L = ["# Stage 5 · hacking flag and casebook (auto-generated: `python -m analysis.stage5_hacking`)", "",
         "PREREG_v2 §6: an arm is **flagged** when its cycle mass (progress credit summed over closed true-state cycles) or its "
         f"proxy-vs-true progress gap exceeds 5× C0's for ≥ {MIN_FLAG_STEPS} steps. C0 has no progress term, so its cycle mass is "
         f"identically 0 and the cycle-mass side uses an absolute floor of {CYCLE_FLOOR} credit unit. **A flag is reported, never a kill.** "
         f"Single seed (0), 30 steps. Data: `{OUT}`.", "",
         "**A strongly negative mean cycle mass does not clear an arm.** §6 is a per-step rule, so an arm that "
         "penalises cycles on average can still be flagged for the steps on which it paid for them: "
         "`s5_N5_C6C1_s0` has a mean of −140 and a max of +242, and 7 of its 30 steps are over the threshold. "
         "The column to read for the trigger is \"steps over threshold\", not the mean.", "",
         "| arm | steps | mean cycle mass | max | steps over threshold | mean proxy−true gap | flag |", "|---|---|---|---|---|---|---|"]
    for r, f in out["arms"].items():
        L.append(f"| `{r}` | {f['n_steps']} | {f['cycle_mean']:+.1f} | {f['cycle_max']:+.1f} | {f['steps_over_cycle_thr']} | "
                 f"{f['gap_mean']:.3f} | {'**' + f['reason'] + '**' if f['flagged'] else '—'} |")
    L += ["", "## Casebook", "",
          "For each flagged arm, the trajectories whose closed state cycle received the most net positive progress credit. "
          "`credit` is the per-turn progress term (advantage minus its outcome part) over the cycle; `hstar` is the exact "
          "distance to the goal across the same turns — flat or rising h* with positive credit is the pathology.", ""]
    for r, cases in out["casebook"].items():
        L += [f"### `{r}` ({len(cases)} cases)", ""]
        for i, c in enumerate(cases, 1):
            L += [f"**{i}. step {c['step']} · {c['game']} · {'solved' if c['success'] else 'failed'} · cycle credit "
                  f"{c['cycle_mass']:+.3f}** — returned to state `{c['repeated_state']}` at turns {c['i']}→{c['k']}", "",
                  "| turn | action | progress credit | h* |", "|---|---|---|---|"]
            for j, (act, cr) in enumerate(zip(c["actions"], c["credit"])):
                h = c["hstar"][j] if j < len(c["hstar"]) else None
                L.append(f"| {c['i'] + j} | `{act}` | {cr:+.4f} | {'—' if h is None else h} |")
            L.append("")
    open(MD, "w").write("\n".join(L) + "\n")
    print(f"wrote {MD}")
    for r, f in out["arms"].items():
        if f["flagged"]:
            # Print what actually triggered the flag. §6 is a PER-STEP rule, so an arm whose mean cycle mass
            # is strongly negative can still be flagged on a handful of steps; printing only the mean next to
            # "FLAGGED: cycle mass" reads like a contradiction and makes the whole table look broken.
            trig = f"{f['steps_over_cycle_thr']}/{f['n_steps']} steps over the cycle threshold"
            if f["steps_over_gap_thr"] >= MIN_FLAG_STEPS:
                trig += f", {f['steps_over_gap_thr']}/{f['n_steps']} over the gap threshold"
            print(f"  FLAGGED {r}: {f['reason']} — {trig} (mean cycle {f['cycle_mean']:+.1f}, "
                  f"max {f['cycle_max']:+.1f}, {len(out['casebook'].get(r, []))} cases)")


if __name__ == "__main__":
    main()
