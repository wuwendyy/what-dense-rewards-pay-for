"""Merge the Stage 5 secondary analyses into the progress page's data file.

The page's `data.json` was hand-assembled; this keeps the Stage 5 part of it derived from the result files
instead, so the published artifact cannot drift from the repo. It writes three blocks and leaves every other
key untouched:

  s5_task   valid_seen per ALFWorld task type, with the game-paired difference vs C0   (PREREG_v2 §4 secondary)
  s5_ra     retention / acquisition against the untrained base                          (§4 secondary)
  s5_pen    what the anti-loop term actually penalises, split three ways                (STAGE5_MECHANISM.md)

Sealed valid_unseen is never read here.

PYTHONPATH=src python -m analysis.site_data_stage5
"""
from __future__ import annotations

import glob
import json
import os
import re

import numpy as np

from analysis.endpoint import paired_diff, per_game
from analysis.stage5 import ev, task_type

W = os.environ.get("FX_WORK_DIR") or f"/data/user_data/{os.environ.get('USER', 'wendywu2')}/fluxpo_work"
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(REPO, "analysis/babel/site/data.json")
MECH = os.path.join(REPO, "results/babel/stage5/mechanism.json")
UNSEALED = os.path.join(REPO, "results/babel/eval/unsealed_summary.json")
ARMS = ["s5_B3_MVPO_s0", "s5_N4_C1L_s0", "s5_N7_C0L_s0", "s1_04_E3C1", "s1_01_C0"]


def by_task():
    c0 = ev("seen", "s1_01_C0")
    if not c0:
        return {}
    out = {}
    for t in sorted({task_type(g) for g in c0}):
        games = [g for g in c0 if task_type(g) == t]
        row = {"n": len(games), "c0": float(np.mean([c0[g] for g in games])), "arms": {}}
        for a in ARMS:
            pg = ev("seen", a)
            if not pg:
                continue
            sub = {g: pg[g] for g in games if g in pg}
            if not sub:
                continue
            d = paired_diff(sub, {g: c0[g] for g in sub})
            d.pop("boot")
            row["arms"][a] = {"mean": d["mean_a"], "diff": d["diff"], "ci": d["ci95"]}
        out[t] = row
    return out


def retention():
    if not os.path.exists(UNSEALED):
        return {}
    d = json.load(open(UNSEALED)).get("seen", {})
    keys = ("mean_a", "mean_b", "diff", "retention", "acquisition", "n_base_solved", "n_base_unsolved")
    return {a: {k: d[a][k] for k in keys if k in d[a]} for a in ARMS if a in d}


def penalty():
    if not os.path.exists(MECH):
        return {}
    m = json.load(open(MECH))
    out = {}
    for run, r in m.items():
        # mechanism.json grew a `_drift` block whose shape is different; metadata keys start with "_".
        if run.startswith("_") or not isinstance(r, dict) or "counts" not in r:
            continue
        c = r["counts"]
        p = c.get("penalised", 0)
        if not p:
            continue
        out[run] = {"label": r.get("label", run), "transitions": c["transitions"],
                    "penalised_share": p / c["transitions"],
                    "ineffective": c.get("ineffective", 0) / p,
                    "information": c.get("information", 0) / p,
                    "genuine_return": c.get("genuine_return", 0) / p,
                    "hstar_down": (c.get("pen_hstar_down", 0) / c["pen_hstar_known"]) if c.get("pen_hstar_known") else None,
                    "verbs": r.get("verbs", {})}
    return out


def wave2():
    """Wave-2 progress and the dev curves of whatever has finished (PREREG_v2 §4 secondary, unsealed)."""
    out = {"runs": {}, "dev": {}}
    sel = json.load(open(os.path.join(REPO, "results/babel/stage5/screen_summary.json")))
    stems = [re.sub(r"_s\d+$", "", x) for x in (sel.get("selection_wave2") or [])]
    for stem in stems:
        for seed in (1, 2, 3):
            run = f"{stem}_s{seed}"
            n = len(glob.glob(f"{W}/runs/{run}/fx/traj/step_*.jsonl.gz"))
            out["runs"][run] = {"steps": n, "total": 50,
                                "final": os.path.isdir(f"{W}/runs/{run}/final_hf")}
    # dev curves for every run (wave 1 seed 0 and wave 2) that has a dynamics series
    for p in glob.glob(os.path.join(REPO, "results/babel/dynamics/runs/s5_*.json")) + \
             [os.path.join(REPO, "results/babel/dynamics/runs/s1_01_C0.json")]:
        try:
            s = json.load(open(p))["series"]
        except Exception:
            continue
        dev = {int(k): s[k]["v:val/success_rate"] for k in s if s[k].get("v:val/success_rate") is not None}
        if dev:
            out["dev"][os.path.basename(p)[:-5]] = {str(k): v for k, v in sorted(dev.items())}
    return out


def main():
    d = json.load(open(DATA))
    blocks = {"s5_task": by_task(), "s5_ra": retention(), "s5_pen": penalty(), "s5_w2": wave2()}
    for k, v in blocks.items():
        if v:
            d[k] = v
            print(f"  {k}: {len(v)} entries")
        else:
            print(f"  {k}: no data, left unchanged")
    with open(DATA, "w") as fh:
        json.dump(d, fh, ensure_ascii=False, separators=(",", ":"), default=float)
    print(f"wrote {DATA}")


if __name__ == "__main__":
    main()
