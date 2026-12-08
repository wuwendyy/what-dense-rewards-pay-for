"""Export the long-horizon and seed-1 numbers the report cannot cite because they live only on the cluster.

Hanyu pulled four things out of `report/final/` on 2026-12-07 for want of a committed source
(`shared/requests/2026-12-07_final_version_for_wendy.md` §4). One of them, the 3.16 loop-closure of the
30%-inert planner, was already committed at results/babel/stage0/audit_q15_err.json under
`E1+err0/0.3/0 -> cycle_violation_mean`; it was findable, not missing. This script writes the other three:

  results/babel/longrun/dev_curves.json   dev success at each evaluated step of every 150-step run
  results/babel/longrun/windows.json      training-task success by matched step window, per run
  results/babel/stage3/seed1.json         dev success for the injected arms on both seeds, and the
                                          game-paired contrast within each seed

Everything here is EXPLORATORY: single seed per run, runs unfinished, and the window table uses the
trainer's own rollout success on training tasks rather than a held-out split. The dev curves are the
held-out-of-training `dev` split, which is the selection split, not the sealed one.

PYTHONPATH=src python -m analysis.export_longrun
"""
from __future__ import annotations

import collections
import glob
import json
import os
import re
import sys
import time

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = "/data/user_data/wendywu2/fluxpo_work"
RES = os.path.join(REPO, "results/babel")
sys.path.insert(0, os.path.join(REPO, "src"))


def _jsonl(p):
    with open(p) as fh:
        return [json.loads(l) for l in fh if l.strip()]


def dev_curves():
    """Dev success at each evaluated checkpoint, for every long run that has one."""
    out = {}
    for d in sorted(glob.glob(f"{W}/runs/h150_*")):
        run = os.path.basename(d)
        pts = {}
        for f in sorted(glob.glob(f"{d}/fx/val/val_step*.jsonl")):
            m = re.search(r"val_step(\d+)\.jsonl$", f)
            if not m:
                continue
            # A val file being written right now can already hold a full 128 rows and still be the
            # record of an INTERRUPTED evaluation: the cut-short episodes land as done with a tiny T,
            # which reads as a policy that ends early rather than as an eval that was killed. Row
            # count is therefore not a completeness check. Skip anything touched in the last 4
            # minutes and say so, rather than publishing a number that will change under us.
            if time.time() - os.path.getmtime(f) < 240:
                print(f"  SKIPPED {run} {os.path.basename(f)}: written {time.time() - os.path.getmtime(f):.0f}s "
                      f"ago, may still be mid-evaluation", file=sys.stderr)
                continue
            rows = _jsonl(f)
            if not rows:
                continue
            # the trainer's val files call it `won`, not `success`; accept either rather than
            # silently writing an empty curve, which is how this was wrong the first time
            key = next((k for k in ("won", "success") if any(k in r for r in rows)), None)
            if key is None:
                print(f"  SKIPPED {os.path.basename(f)}: neither `won` nor `success` in its rows", file=sys.stderr)
                continue
            succ = [1.0 if r.get(key) else 0.0 for r in rows if key in r]
            if not succ:
                continue
            pts[int(m.group(1))] = {"success": round(float(np.mean(succ)), 4),
                                    "n_rows": len(succ), "field": key,
                                    "invalid_mean": round(float(np.mean(
                                        [r.get("invalid", 0) for r in rows])), 3),
                                    "len_mean": round(float(np.mean([r.get("T", 0) for r in rows])), 1)}
        if pts:
            out[run] = pts
    return out


def windows(bounds=((0, 25), (25, 50), (50, 75), (75, 100), (100, 125), (125, 150))):
    """Training-task success / revisit rate / episode length by matched step window."""
    out = {}
    for d in sorted(glob.glob(f"{W}/runs/h150_*")):
        run = os.path.basename(d)
        f = f"{d}/fx/fx_steps.jsonl"
        if not os.path.exists(f):
            continue
        # a requeue re-logs a step; keep the last write for each step number
        series = collections.defaultdict(dict)
        for r in _jsonl(f):
            if not isinstance(r.get("step"), int):
                continue
            for k in ("success", "repeated_state_rate", "mean_len"):
                if r.get(k) is not None:
                    series[k][r["step"]] = r[k]
        if not series.get("success"):
            continue
        rec = {"max_step": max(series["success"]), "n_steps": len(series["success"]), "windows": {}}
        for a, b in bounds:
            w = {}
            for k, d_ in series.items():
                xs = [v for s, v in d_.items() if a <= s < b]
                if xs:
                    w[k] = round(float(np.mean(xs)), 4)
            if w:
                w["n_steps"] = len([s for s in series["success"] if a <= s < b])
                rec["windows"][f"{a}-{b - 1}"] = w
        out[run] = rec
    return out


def _pergame(stem, split="seen", step=30):
    fs = [f for f in glob.glob(f"{W}/eval/{split}_{stem}_step{step}.jsonl") if not f.endswith(".meta.json")]
    if not fs:
        return None
    acc = collections.defaultdict(list)
    for r in _jsonl(fs[0]):
        acc[r["game"]].append(1.0 if r.get("success") else 0.0)
    return {g: float(np.mean(v)) for g, v in acc.items()}


def seed1():
    """The injected-error arms on both seeds, and the paired contrast inside each seed."""
    from analysis.endpoint import paired_diff
    arms = {"inert": "s3_E1err_fpi30", "backward": "s3_E1err_fpb30", "c0": "s1_01_C0"}
    out = {"note": "dev split, 30 updates, exploratory; no C0 on seed 1", "arms": {}, "contrast": {}}
    per = {}
    for name, stem in arms.items():
        for sd, suf in ((0, ""), (1, "_s1")):
            g = _pergame(stem + suf)
            per[(name, sd)] = g
            if g:
                out["arms"].setdefault(name, {})[f"seed{sd}"] = {
                    "mean": round(float(np.mean(list(g.values()))), 4), "n_games": len(g)}
    for sd in (0, 1):
        b, i = per.get(("backward", sd)), per.get(("inert", sd))
        if not b or not i:
            continue
        common = {g for g in b if g in i}
        d = paired_diff({g: b[g] for g in common}, {g: i[g] for g in common})
        out["contrast"][f"seed{sd}"] = {
            "backward_minus_inert": round(d["diff"], 4),
            "ci95": [round(d["ci95"][0], 4), round(d["ci95"][1], 4)],
            "n_games": len(common)}
    return out


def main():
    os.makedirs(f"{RES}/longrun", exist_ok=True)
    for path, data in ((f"{RES}/longrun/dev_curves.json", dev_curves()),
                       (f"{RES}/longrun/windows.json", windows()),
                       (f"{RES}/stage3/seed1.json", seed1())):
        with open(path, "w") as fh:
            json.dump(data, fh, indent=1, default=float)
        print(f"wrote {os.path.relpath(path, REPO)}")
    c = dev_curves()
    for run, pts in c.items():
        print(f"  {run:22} " + "  ".join(f"step {s}: {v['success']:.3f}" for s, v in sorted(pts.items())))
    s = seed1()
    for sd, v in sorted(s["contrast"].items()):
        print(f"  backward - inert {sd}: {v['backward_minus_inert'] * 100:+.1f} "
              f"[{v['ci95'][0] * 100:+.1f}, {v['ci95'][1] * 100:+.1f}]")


if __name__ == "__main__":
    main()
